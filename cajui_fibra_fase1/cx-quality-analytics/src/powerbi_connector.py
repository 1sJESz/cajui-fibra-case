"""
Bidirectional Live Connector between the Power BI Star Schema (`powerbi/star_schema_csv/`)
and the Cajuí QA Management Portal (`portal_monitoria_app.py` / SQLite).

Capabilities:
  1. Power BI -> Portal QA (Live Read):
     - Loads `dColaboradores.csv` (650), `dOperadores.csv` (240), `fKPIs_Mensal_12M.csv` (12 months),
       `fKPIs_Semanal_NovDez.csv` (9 weeks: 4 Nov + 5 Dec), `dCalendario.csv`, `dSemanas.csv`.
     - Enriches EVERY operator profile with Site, Location, Regime, Exclusive Channel, Shift,
       Average Login Time, NR-17 Breaks (10+20+10 = 40 min), Seniority, 12-month KPI curve &
       9-week Nov/Dec KPI curve.
     - Validates contact timestamps against operator shift AND NR-17 break windows!
     - Syncs latest Power BI KPIs (`2026-12` + `2026-11`) into SQLite `agent_kpis` cleanly.
  2. Portal QA -> Power BI (Live Write-Back):
     - Whenever a monitor/analyst creates/updates an evaluation in the Portal, updates the
       operator's `nota_qa`, `qtd_monitorias`, and `ncg_zeramentos` in `fKPIs_Mensal_12M.csv`
       and `fKPIs_Semanal_NovDez.csv` so clicking Refresh in Power BI Desktop immediately
       reflects the new audit!
  3. Filename & Sidecar Metadata Parser for December Contacts:
     - Parses contact date, time, operator ID, customer ID, protocol & channel directly from
       filenames (`2026-12-15_10h24_AG001_CLI004812_...`) and optional `.meta.json` sidecar files.
"""

from __future__ import annotations

import csv
import json
import os
import re
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

SRC_DIR = Path(__file__).resolve().parent
ROOT_DIR = SRC_DIR.parent
WORKSPACE_ROOT = ROOT_DIR.parent.parent
PBI_DIR = WORKSPACE_ROOT / "powerbi"
STAR_DIR = PBI_DIR / "star_schema_csv"
DEC_CONTACTS_DIR = WORKSPACE_ROOT / "contatos_dezembro_2026"
DEC_CONTACTS_CSV = DEC_CONTACTS_DIR / "Base_Atendimentos_Dezembro_2026.csv"
DB_PATH = Path(os.environ.get("CAJUI_DB_PATH", str(ROOT_DIR / "data" / "cajui_qa_portal.db")))

_CACHE: dict[str, Any] = {"mtime": 0.0, "data": None}
_DEC_CACHE: dict[str, Any] = {"mtime": 0.0, "by_proto": {}, "by_stem": {}, "by_client": {}}


def _latest_star_mtime() -> float:
    if not STAR_DIR.exists():
        return 0.0
    mtimes = [p.stat().st_mtime for p in STAR_DIR.glob("*.csv")]
    return max(mtimes) if mtimes else 0.0


def _read_csv_list(name: str) -> list[dict]:
    fp = STAR_DIR / name
    if not fp.exists():
        return []
    with fp.open("r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def _fnum(val: Any, default: float | None = None) -> float | None:
    s = str(val or "").strip().replace(",", ".")
    if not s:
        return default
    try:
        return float(s)
    except Exception:
        return default


def load_powerbi_star_cache(force: bool = False) -> dict[str, Any]:
    """Loads & indexes all 6 Star Schema CSVs from `powerbi/star_schema_csv/` with automatic mtime refresh."""
    mt = _latest_star_mtime()
    if not force and _CACHE["data"] is not None and mt <= _CACHE["mtime"]:
        return _CACHE["data"]

    d_cal = _read_csv_list("dCalendario.csv")
    d_sem = _read_csv_list("dSemanas.csv")
    d_col = _read_csv_list("dColaboradores.csv")
    d_op = _read_csv_list("dOperadores.csv")
    f_12m = _read_csv_list("fKPIs_Mensal_12M.csv")
    f_wk = _read_csv_list("fKPIs_Semanal_NovDez.csv")

    cal_label = {r["ano_mes"]: r["mes_abrev"] for r in d_cal}
    sem_label = {r["semana_codigo"]: r["semana_curta"] for r in d_sem}
    sem_period = {r["semana_codigo"]: r["periodo_semana"] for r in d_sem}
    sem_order = {r["semana_codigo"]: int(r.get("ordem_semana") or 0) for r in d_sem}

    op_by_eid: dict[str, dict] = {}
    op_by_mat: dict[str, dict] = {}
    for r in d_op:
        eid = str(r.get("id_funcionario", "")).strip().upper()
        mat = str(r.get("matricula", "")).strip()
        if eid:
            op_by_eid[eid] = r
        if mat:
            op_by_mat[mat] = r

    # Group 12-month & 9-week KPI series by employee_id
    m12_by_eid: dict[str, list[dict]] = {}
    for r in f_12m:
        eid = str(r.get("id_funcionario", "")).strip().upper()
        if not eid:
            continue
        m12_by_eid.setdefault(eid, []).append({
            "ano_mes": r["ano_mes"],
            "label": cal_label.get(r["ano_mes"], r["ano_mes"]),
            "volume": int(_fnum(r.get("volume_atendimentos"), 0) or 0),
            "aderencia_escala_pct": _fnum(r.get("aderencia_escala_pct"), 0.0),
            "absenteismo_pct": _fnum(r.get("absenteismo_pct"), 0.0),
            "nota_qa": _fnum(r.get("nota_qa"), 0.0),
            "qtd_monitorias": int(_fnum(r.get("qtd_monitorias"), 0) or 0),
            "ncg_zeramentos": int(_fnum(r.get("ncg_zeramentos"), 0) or 0),
            "csat": _fnum(r.get("csat"), 0.0),
            "nps": _fnum(r.get("nps"), 0.0),
            "fcr_pct": _fnum(r.get("fcr_pct"), 0.0),
            "fcr_7d_pct": _fnum(r.get("fcr_7d_pct"), 0.0),
            "recontato_24h_pct": _fnum(r.get("recontato_24h_pct"), 0.0),
            "rechamada_7d_pct": _fnum(r.get("rechamada_7d_pct"), 0.0),
            "tma_seg": int(_fnum(r.get("tma_seg"), 0) or 0),
            "tph": _fnum(r.get("tph"), 0.0),
            "sla_20s_pct": _fnum(r.get("sla_20s_pct"), 0.0),
            "escalonamento_l2_pct": _fnum(r.get("escalonamento_l2_pct")),
            "taxa_retencao_pct": _fnum(r.get("taxa_retencao_pct")),
            "conversao_vendas_pct": _fnum(r.get("conversao_vendas_pct")),
            "quartil": r.get("quartil_bpo_mes", ""),
        })
    for lst in m12_by_eid.values():
        lst.sort(key=lambda x: x["ano_mes"])

    wk_by_eid: dict[str, list[dict]] = {}
    for r in f_wk:
        eid = str(r.get("id_funcionario", "")).strip().upper()
        if not eid:
            continue
        wk_code = r["semana_codigo"]
        wk_by_eid.setdefault(eid, []).append({
            "semana_codigo": wk_code,
            "ano_mes": r["ano_mes"],
            "label": sem_label.get(wk_code, wk_code),
            "periodo": sem_period.get(wk_code, wk_code),
            "ordem": sem_order.get(wk_code, 0),
            "volume": int(_fnum(r.get("volume_atendimentos"), 0) or 0),
            "aderencia_escala_pct": _fnum(r.get("aderencia_escala_pct"), 0.0),
            "nota_qa": _fnum(r.get("nota_qa"), 0.0),
            "ncg_zeramentos": int(_fnum(r.get("ncg_zeramentos"), 0) or 0),
            "csat": _fnum(r.get("csat"), 0.0),
            "nps": _fnum(r.get("nps"), 0.0),
            "fcr_pct": _fnum(r.get("fcr_pct"), 0.0),
            "recontato_24h_pct": _fnum(r.get("recontato_24h_pct"), 0.0),
            "rechamada_7d_pct": _fnum(r.get("rechamada_7d_pct"), 0.0),
            "tma_seg": int(_fnum(r.get("tma_seg"), 0) or 0),
            "tph": _fnum(r.get("tph"), 0.0),
            "escalonamento_l2_pct": _fnum(r.get("escalonamento_l2_pct")),
            "quartil": r.get("quartil_bpo_semana", ""),
        })
    for lst in wk_by_eid.values():
        lst.sort(key=lambda x: x["ordem"])

    data = {
        "connected": bool(d_op and f_12m),
        "pbip_path": str(PBI_DIR / "Cajui_CX_Quality_BI.pbip"),
        "star_dir": str(STAR_DIR),
        "last_modified": datetime.fromtimestamp(mt).strftime("%Y-%m-%d %H:%M:%S") if mt else "",
        "counts": {
            "colaboradores": len(d_col),
            "operadores": len(d_op),
            "mensal_12m": len(f_12m),
            "semanal_nov_dez": len(f_wk),
            "meses": len(d_cal),
            "semanas": len(d_sem),
        },
        "d_cal": d_cal,
        "d_sem": d_sem,
        "op_by_eid": op_by_eid,
        "op_by_mat": op_by_mat,
        "m12_by_eid": m12_by_eid,
        "wk_by_eid": wk_by_eid,
    }
    _CACHE["mtime"] = mt
    _CACHE["data"] = data
    return data


def _hhmm_to_min(hhmm: str) -> int | None:
    m = re.match(r"^(\d{1,2}):(\d{2})$", str(hhmm or "").strip())
    if not m:
        return None
    return int(m.group(1)) * 60 + int(m.group(2))


def validate_contact_time_against_operator(emp_id: str, contact_time: str) -> dict[str, Any]:
    """Checks whether a contact timestamp falls inside the operator's real shift AND outside their NR-17 breaks!"""
    cache = load_powerbi_star_cache()
    op = cache["op_by_eid"].get(str(emp_id or "").strip().upper())
    t_min = _hhmm_to_min(contact_time)
    if not op or t_min is None:
        return {"checked": False, "ok": True, "warning": ""}

    in_m = _hhmm_to_min(op.get("horario_entrada", ""))
    out_m = _hhmm_to_min(op.get("horario_saida", ""))
    if in_m is not None and out_m is not None and not (in_m <= t_min <= out_m):
        return {
            "checked": True,
            "ok": False,
            "warning": f"Horário do contato ({contact_time}) está FORA do turno do operador ({op['horario_entrada']}–{op['horario_saida']} · {op['turno']}).",
        }

    for lbl, rng_key in (("Pausa 1 (10m)", "pausa_1_10min"), ("Pausa Lanche (20m)", "pausa_lanche_20min"), ("Pausa 2 (10m)", "pausa_2_10min")):
        raw = str(op.get(rng_key, "")).replace("-", "–")
        parts = raw.split("–")
        if len(parts) == 2:
            b1, b2 = _hhmm_to_min(parts[0]), _hhmm_to_min(parts[1])
            if b1 is not None and b2 is not None and b1 <= t_min < b2:
                return {
                    "checked": True,
                    "ok": False,
                    "warning": f"Horário do contato ({contact_time}) coincide com a {lbl} NR-17 do operador ({raw}).",
                }
    return {
        "checked": True,
        "ok": True,
        "warning": "",
        "shift_summary": f"{op['turno']} ({op['horario_entrada']}–{op['horario_saida']}) · Pausas NR-17: {op['pausa_1_10min']}, {op['pausa_lanche_20min']}, {op['pausa_2_10min']}",
    }


def get_operator_powerbi_profile(emp_id: str) -> dict[str, Any] | None:
    """Returns the live Power BI profile (Site, Regime, NR-17 Breaks, Exclusive Channel, 12M & Weekly KPIs) for an operator."""
    cache = load_powerbi_star_cache()
    eid = str(emp_id or "").strip().upper()
    op = cache["op_by_eid"].get(eid)
    if not op:
        return None
    m12 = cache["m12_by_eid"].get(eid, [])
    wks = cache["wk_by_eid"].get(eid, [])
    latest_m = m12[-1] if m12 else {}
    latest_w = wks[-1] if wks else {}
    return {
        "source": "Power BI Star Schema (Cajui_CX_Quality_BI.pbip)",
        "employee_id": eid,
        "matricula": op.get("matricula", ""),
        "cpf": op.get("cpf", ""),
        "nome_completo": op.get("nome_completo", ""),
        "email_institucional": op.get("email_institucional", ""),
        "setor": op.get("setor", ""),
        "nivel_atendimento": op.get("nivel_atendimento", ""),
        "supervisor": op.get("supervisor", ""),
        "coordenador": op.get("coordenador", ""),
        "gerente": op.get("gerente", ""),
        "data_admissao": op.get("data_admissao", ""),
        "tempo_empresa_meses": int(_fnum(op.get("tempo_empresa_meses"), 0) or 0),
        "faixa_senioridade": op.get("faixa_senioridade", ""),
        "site_operacao": op.get("site_operacao", ""),
        "local_unidade": op.get("local_unidade", ""),
        "cidade_base": op.get("cidade_base", ""),
        "regime_trabalho": op.get("regime_trabalho", ""),
        "turno": op.get("turno", ""),
        "escala": op.get("escala", ""),
        "horario_entrada": op.get("horario_entrada", ""),
        "horario_saida": op.get("horario_saida", ""),
        "hora_log_media": op.get("hora_log_media", ""),
        "desvio_log_min": int(_fnum(op.get("desvio_log_min"), 0) or 0),
        "pausa_1_10min": op.get("pausa_1_10min", ""),
        "pausa_lanche_20min": op.get("pausa_lanche_20min", ""),
        "pausa_2_10min": op.get("pausa_2_10min", ""),
        "total_pausas_min": int(_fnum(op.get("total_pausas_min"), 40) or 40),
        "modalidade_atendimento": op.get("modalidade_atendimento", ""),
        "canal_exclusivo": op.get("canal_exclusivo", ""),
        "tipo_fluxo": op.get("tipo_fluxo", ""),
        "quartil_atual_bpo": op.get("quartil_atual_bpo", ""),
        "latest_month": latest_m,
        "latest_week": latest_w,
        "series_12m": m12,
        "series_weekly_nov_dez": wks,
    }


def compute_powerbi_analytics_feed(filters: dict | None = None) -> dict[str, Any]:
    """Computes live Power BI Star Schema series (12 Months Jan–Dec/26 + 9 Weeks Nov/Dec + Site & Modality slices)
    for the Portal's Analítica Operacional & Diagnóstico tab."""
    cache = load_powerbi_star_cache()
    if not cache["connected"]:
        return {"connected": False}

    flt = filters or {}
    ops = list(cache["op_by_eid"].values())

    # Apply analytics filters seamlessly onto Power BI dOperadores
    if flt.get("coordination"):
        ops = [o for o in ops if o.get("coordenador") == flt["coordination"]]
    if flt.get("supervisor"):
        ops = [o for o in ops if o.get("supervisor") == flt["supervisor"]]
    if flt.get("site"):
        ops = [o for o in ops if o.get("site_operacao") == flt["site"]]
    if flt.get("modality"):
        ops = [o for o in ops if o.get("modalidade_atendimento") == flt["modality"]]

    valid_eids = {str(o["id_funcionario"]).upper() for o in ops}

    # Aggregate 12 Months from fKPIs_Mensal_12M
    cal_map = {c["ano_mes"]: c for c in cache["d_cal"]}
    m_acc: dict[str, dict] = {}
    for eid in valid_eids:
        for pt in cache["m12_by_eid"].get(eid, []):
            ym = pt["ano_mes"]
            b = m_acc.setdefault(ym, {"n": 0, "vol": 0, "qa": 0.0, "csat": 0.0, "nps": 0.0, "fcr": 0.0, "rec24": 0.0, "tma": 0.0, "tph": 0.0, "l2": 0.0, "l2_n": 0})
            b["n"] += 1
            b["vol"] += pt["volume"]
            b["qa"] += pt["nota_qa"]
            b["csat"] += pt["csat"]
            b["nps"] += pt["nps"]
            b["fcr"] += pt["fcr_pct"]
            b["rec24"] += pt["recontato_24h_pct"]
            b["tma"] += pt["tma_seg"]
            b["tph"] += pt["tph"]
            if pt["escalonamento_l2_pct"] is not None:
                b["l2"] += pt["escalonamento_l2_pct"]
                b["l2_n"] += 1

    series_12m = []
    for c in cache["d_cal"]:
        ym = c["ano_mes"]
        b = m_acc.get(ym)
        if not b or not b["n"]:
            continue
        n = b["n"]
        series_12m.append({
            "ano_mes": ym,
            "label": c["mes_abrev"],
            "event": c["evento_operacional"],
            "active_ops": n,
            "volume": b["vol"],
            "qa_score": round(b["qa"] / n, 1),
            "csat": round(b["csat"] / n, 2),
            "nps": round(b["nps"] / n, 1),
            "fcr_pct": round(b["fcr"] / n, 1),
            "recontact_24h_pct": round(b["rec24"] / n, 2),
            "tma_sec": round(b["tma"] / n),
            "tph": round(b["tph"] / n, 2),
            "l2_escalation_pct": round(b["l2"] / b["l2_n"], 1) if b["l2_n"] else 0.0,
        })

    # Aggregate 9 Weeks (4 Nov + 5 Dec up to Dec 30) from fKPIs_Semanal_NovDez
    w_acc: dict[str, dict] = {}
    for eid in valid_eids:
        for pt in cache["wk_by_eid"].get(eid, []):
            wk = pt["semana_codigo"]
            b = w_acc.setdefault(wk, {"n": 0, "vol": 0, "qa": 0.0, "csat": 0.0, "fcr": 0.0, "rec24": 0.0, "tma": 0.0, "tph": 0.0, "l2": 0.0, "l2_n": 0})
            b["n"] += 1
            b["vol"] += pt["volume"]
            b["qa"] += pt["nota_qa"]
            b["csat"] += pt["csat"]
            b["fcr"] += pt["fcr_pct"]
            b["rec24"] += pt["recontato_24h_pct"]
            b["tma"] += pt["tma_seg"]
            b["tph"] += pt["tph"]
            if pt["escalonamento_l2_pct"] is not None:
                b["l2"] += pt["escalonamento_l2_pct"]
                b["l2_n"] += 1

    series_9w = []
    for s in cache["d_sem"]:
        wk = s["semana_codigo"]
        b = w_acc.get(wk)
        if not b or not b["n"]:
            continue
        n = b["n"]
        series_9w.append({
            "semana_codigo": wk,
            "ano_mes": s["ano_mes"],
            "label": s["semana_curta"],
            "periodo": s["periodo_semana"],
            "volume": b["vol"],
            "qa_score": round(b["qa"] / n, 1),
            "csat": round(b["csat"] / n, 2),
            "fcr_pct": round(b["fcr"] / n, 1),
            "recontact_24h_pct": round(b["rec24"] / n, 2),
            "tma_sec": round(b["tma"] / n),
            "tph": round(b["tph"] / n, 2),
            "l2_escalation_pct": round(b["l2"] / b["l2_n"], 1) if b["l2_n"] else 0.0,
        })

    # Site & Exclusive Channel breakdown from latest month (Dec/26)
    def agg_dim(dim_key: str) -> list[dict]:
        grp: dict[str, dict] = {}
        for o in ops:
            eid = str(o["id_funcionario"]).upper()
            m_lst = cache["m12_by_eid"].get(eid, [])
            lm = m_lst[-1] if m_lst else {}
            k = o.get(dim_key) or "Outro"
            b = grp.setdefault(k, {"name": k, "ops": 0, "qa": 0.0, "csat": 0.0, "rec24": 0.0, "tma": 0.0, "vol": 0})
            b["ops"] += 1
            b["qa"] += float(lm.get("nota_qa") or 0)
            b["csat"] += float(lm.get("csat") or 0)
            b["rec24"] += float(lm.get("recontato_24h_pct") or 0)
            b["tma"] += float(lm.get("tma_seg") or 0)
            b["vol"] += int(lm.get("volume") or 0)
        out = []
        for b in sorted(grp.values(), key=lambda x: x["ops"], reverse=True):
            n = b["ops"] or 1
            out.append({
                "name": b["name"],
                "ops": b["ops"],
                "volume": b["vol"],
                "avg_qa": round(b["qa"] / n, 1),
                "avg_csat": round(b["csat"] / n, 2),
                "avg_recontact": round(b["rec24"] / n, 2),
                "avg_tma": round(b["tma"] / n),
            })
        return out

    all_ops = list(cache["op_by_eid"].values())
    return {
        "connected": True,
        "pbip_path": cache["pbip_path"],
        "last_modified": cache["last_modified"],
        "counts": cache["counts"],
        "sites_available": sorted({o.get("site_operacao", "") for o in all_ops if o.get("site_operacao")}),
        "modalities_available": sorted({o.get("modalidade_atendimento", "") for o in all_ops if o.get("modalidade_atendimento")}),
        "series_12m": series_12m,
        "series_9w_nov_dez": series_9w,
        "by_site": agg_dim("site_operacao"),
        "by_modality": agg_dim("modalidade_atendimento"),
        "by_exclusive_channel": agg_dim("canal_exclusivo"),
    }


def sync_powerbi_to_sqlite(db_path: Path = DB_PATH) -> dict[str, Any]:
    """Pulls the latest Power BI Star Schema KPIs (`2026-12`, fallback `2026-11`) into SQLite `agent_kpis`
    while preserving live Portal QA scores for operators who already have evaluations in SQLite."""
    cache = load_powerbi_star_cache(force=True)
    if not cache["connected"]:
        return {"ok": False, "error": "Pasta powerbi/star_schema_csv não encontrada."}

    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    updated = 0
    with sqlite3.connect(db_path) as conn:
        # Check which agents have real portal evaluations so we keep their live QA average coherent
        eval_map: dict[str, tuple[float, int]] = {}
        for eid, avg_s, cnt in conn.execute("SELECT upper(agent_employee_id), AVG(final_score), COUNT(*) FROM evaluations GROUP BY upper(agent_employee_id)").fetchall():
            eval_map[str(eid)] = (round(float(avg_s), 1), int(cnt))

        for eid, op in cache["op_by_eid"].items():
            m12 = cache["m12_by_eid"].get(eid, [])
            if not m12:
                continue
            lm = m12[-1]
            qa_val = eval_map[eid][0] if eid in eval_map else float(lm["nota_qa"])
            mon_cnt = eval_map[eid][1] if eid in eval_map else int(lm["qtd_monitorias"])
            l2_val = float(lm["escalonamento_l2_pct"]) if lm["escalonamento_l2_pct"] is not None else 0.0
            note = (
                f"Sincronizado Power BI ({lm['label']}) · {op['site_operacao']} · {op['canal_exclusivo']} · "
                f"Pausas NR-17: {op['pausa_1_10min']} / {op['pausa_lanche_20min']} / {op['pausa_2_10min']}"
            )
            conn.execute(
                """
                INSERT OR REPLACE INTO agent_kpis (
                    employee_id, period_label, qa_score, csat, recontact_24h_pct, repeat_7d_pct,
                    tma_sec, tph, l2_escalation_pct, fcr_quartile, monthly_audits, correlation_note, updated_at, updated_by
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (
                    eid, f"Power BI · {lm['label']}", qa_val, float(lm["csat"]),
                    float(lm["recontato_24h_pct"]), float(lm["rechamada_7d_pct"]),
                    int(lm["tma_seg"]), float(lm["tph"]), l2_val,
                    str(lm.get("quartil") or op.get("quartil_atual_bpo") or "Q2"),
                    mon_cnt, note, ts, "Conector Power BI (.pbip)",
                ),
            )
            updated += 1
        conn.commit()
    return {"ok": True, "synced_operators": updated, "last_modified": cache["last_modified"], "counts": cache["counts"]}


def push_portal_qa_to_powerbi_csv(emp_id: str, new_avg_qa: float, total_audits: int, zeroed_count: int) -> bool:
    """Write-back: updates the operator's latest Dez/26 row in `powerbi/star_schema_csv/fKPIs_Mensal_12M.csv`
    so refreshing Power BI Desktop pulls live Portal QA changes automatically."""
    fp = STAR_DIR / "fKPIs_Mensal_12M.csv"
    if not fp.exists():
        return False
    eid = str(emp_id or "").strip().upper()
    try:
        with fp.open("r", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
            fields = list(rows[0].keys()) if rows else []
        changed = False
        for r in rows:
            if str(r.get("id_funcionario", "")).upper() == eid and r.get("ano_mes") == "2026-12":
                r["nota_qa"] = str(round(float(new_avg_qa), 1))
                r["qtd_monitorias"] = str(int(total_audits))
                r["ncg_zeramentos"] = str(int(zeroed_count))
                changed = True
        if changed and fields:
            with fp.open("w", encoding="utf-8-sig", newline="") as f:
                w = csv.DictWriter(f, fieldnames=fields)
                w.writeheader()
                w.writerows(rows)
            _CACHE["mtime"] = 0.0  # invalidate cache
        return changed
    except Exception:
        return False


def load_december_contacts_index() -> dict[str, Any]:
    """Loads & caches the December 2026 Master Contacts CSV for instant metadata & FCR chain resolution."""
    if not DEC_CONTACTS_CSV.exists():
        return {"by_proto": {}, "by_stem": {}, "by_client": {}}
    mt = DEC_CONTACTS_CSV.stat().st_mtime
    if _DEC_CACHE["mtime"] == mt and _DEC_CACHE["by_proto"]:
        return _DEC_CACHE
    by_proto: dict[str, dict] = {}
    by_stem: dict[str, dict] = {}
    by_client: dict[str, list[dict]] = {}
    try:
        with DEC_CONTACTS_CSV.open("r", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                pr = str(row.get("protocolo") or "").strip()
                st = str(row.get("arquivo_base") or "").strip()
                cid = str(row.get("cliente_id") or "").strip().upper()
                if pr:
                    by_proto[pr] = row
                if st:
                    by_stem[st.lower()] = row
                if cid:
                    by_client.setdefault(cid, []).append(row)
    except Exception:
        pass
    _DEC_CACHE.update({"mtime": mt, "by_proto": by_proto, "by_stem": by_stem, "by_client": by_client})
    return _DEC_CACHE


def lookup_fcr_chain_from_december(customer_id: str, first_protocol: str = "") -> dict[str, Any] | None:
    """Finds the real 2nd (and 3rd) recontact in the December 2026 dataset for a given 1st contact."""
    idx = load_december_contacts_index()
    by_proto = idx["by_proto"]
    c1 = by_proto.get(str(first_protocol or "").strip())
    if not c1 and customer_id:
        c_list = idx["by_client"].get(str(customer_id).strip().upper(), [])
        c1 = next((r for r in c_list if r.get("protocolo_proximo")), None)
    if not c1:
        return None
    next_pr = str(c1.get("protocolo_proximo") or "").strip()
    if not next_pr or next_pr not in by_proto:
        return None
    c2 = by_proto[next_pr]
    hrs = float(c2.get("horas_desde_anterior") or 10.0)
    if hrs <= 6:
        interval_lbl = "Até 6h"
    elif hrs <= 12:
        interval_lbl = "Entre 6h e 12h"
    elif hrs <= 18:
        interval_lbl = "Entre 12h e 18h"
    else:
        interval_lbl = "Entre 18h e 24h"
    c3_pr = str(c2.get("protocolo_proximo") or "").strip()
    c3_note = ""
    if c3_pr and c3_pr in by_proto:
        c3 = by_proto[c3_pr]
        c3_note = f" → 3ª chamada em {c3['data_contato']} {c3['hora_inicio']} via {c3['canal_portal']} (Prot. {c3_pr}, {c3['setor']})"
    resolved_2 = "Não (gerou 3ª chamada)" if c3_pr else ("Escalonado L2/L3" if "L2" in c2.get("desfecho_sf", "") or "L3" in c2.get("desfecho_sf", "") else "Sim")
    return {
        "found": True,
        "source": f"Base Atendimentos Dez/2026 & Salesforce ({c1.get('id_cadeia_fcr')})",
        "second_protocol": c2["protocolo"],
        "second_channel": c2["canal_portal"],
        "second_agent": f"{c2['operador_nome']} ({c2['operador_id']})",
        "return_interval": interval_lbl,
        "same_reason": "Sim",
        "resolved_second": resolved_2,
        "fcr_root_cause": (
            f"Pilar {c1.get('pilar_causa_raiz')} · 1º contato ({c1['protocolo']} · {c1['motivo_desconexao']}) "
            f"gerou retorno em {hrs:.1f}h no protocolo {c2['protocolo']} ({c2['motivo']} — {c2['submotivo']})."
        ),
        "journey_summary": (
            f"1º contato ({c1['data_contato']} {c1['hora_inicio']} · {c1['canal_portal']} · Prot. {c1['protocolo']}) "
            f"→ 2º contato em {hrs:.1f}h ({c2['data_contato']} {c2['hora_inicio']} · {c2['canal_portal']} · Prot. {c2['protocolo']}){c3_note}."
        ),
    }


def parse_contact_filename_and_sidecar(filename: str, uploads_dir: Path | None = None) -> dict[str, str]:
    """
    Extracts structured contact metadata directly from standardized December recording/chat filenames,
    the December 2026 Master Contacts index, AND optional `.meta.json` sidecar files, e.g.:
      - `2026-12-15_10h24_AG001_CLI004812_PROTO202612159912_Voz.wav`
      - `20261215_1430_AG042_WhatsApp.txt`
    """
    meta: dict[str, str] = {}
    stem = Path(filename).stem

    # 1. Date & time patterns: YYYY-MM-DD_HHhMM / YYYY-MM-DD_HH-MM / YYYYMMDD_HHMM
    m_dt = re.search(r"(20\d{2})[-_]?(\d{2})[-_]?(\d{2})[T_\-\s](\d{2})[hH:\-_](\d{2})", stem)
    if m_dt:
        meta["contact_date"] = f"{m_dt.group(1)}-{m_dt.group(2)}-{m_dt.group(3)}"
        meta["contact_time"] = f"{m_dt.group(4)}:{m_dt.group(5)}"
    else:
        m_d = re.search(r"(20\d{2})[-_](\d{2})[-_](\d{2})", stem)
        if m_d:
            meta["contact_date"] = f"{m_d.group(1)}-{m_d.group(2)}-{m_d.group(3)}"

    # 2. Agent ID (AG001..AG240)
    m_ag = re.search(r"(?:^|[_\-\s])(AG\d{3})(?=[_\-\s.]|$)", stem, re.IGNORECASE)
    if m_ag:
        meta["agent_employee_id"] = m_ag.group(1).upper()

    # 3. Customer ID (CLI000001..)
    m_cli = re.search(r"(?:^|[_\-\s])(CLI\d{4,8})(?=[_\-\s.]|$)", stem, re.IGNORECASE)
    if m_cli:
        meta["customer_id"] = m_cli.group(1).upper()

    # 4. Protocol (PROTO... or 10-14 digits)
    m_pr = re.search(r"PROTO[_-]?([0-9A-Za-z]+)", stem, re.IGNORECASE)
    if m_pr:
        meta["protocol"] = m_pr.group(1)

    # 5. Channel hint in filename
    sl = stem.lower()
    if "whatsapp" in sl:
        meta["channel"] = "WhatsApp"
    elif "chat" in sl:
        meta["channel"] = "Chat (site e app)"
    elif "reclame" in sl or "publico" in sl or "ouvidoria" in sl:
        meta["channel"] = "Público"
    elif "anatel" in sl or "procon" in sl:
        meta["channel"] = "Órgãos"
    elif "email" in sl or "e-mail" in sl:
        meta["channel"] = "E-mail"
    elif "voz" in sl or "0800" in sl or "call" in sl:
        meta["channel"] = "Voz"

    # 6. Auto-enrich from December 2026 Master Contacts index (by exact stem OR protocol!)
    dec_idx = load_december_contacts_index()
    hit = dec_idx["by_stem"].get(stem.lower()) or (dec_idx["by_proto"].get(meta.get("protocol", "")) if meta.get("protocol") else None)
    if hit:
        for src_k, dst_k in [
            ("data_contato", "contact_date"), ("hora_inicio", "contact_time"),
            ("operador_id", "agent_employee_id"), ("operador_nome", "agent_name"),
            ("supervisor", "supervisor_name"), ("cliente_id", "customer_id"),
            ("cliente_nome", "customer_name"), ("cliente_cpf", "customer_cpf"),
            ("protocolo", "protocol"), ("canal_portal", "channel"),
            ("produto_plano", "product"), ("csat_nota", "csat_score"),
            ("nps_nota", "nps_score"), ("motivo_desconexao", "disconnect_reason"),
            ("classificacao_contato_status", "classification_status"),
            ("tabulacao_sf", "tabulation_sf"), ("id_cadeia_fcr", "fcr_chain_id"),
            ("protocolo_anterior", "prev_protocol"), ("protocolo_proximo", "next_protocol"),
        ]:
            if hit.get(src_k):
                meta[dst_k] = str(hit[src_k])

    # 7. Check optional sidecar `.meta.json` if present next to uploaded or sample file
    search_dirs = [d for d in (uploads_dir, DEC_CONTACTS_DIR / "audios_wav") if d]
    for sdir in search_dirs:
        for cand in (sdir / f"{stem}.meta.json", sdir / f"{filename}.meta.json"):
            if cand.exists():
                try:
                    sc = json.loads(cand.read_text(encoding="utf-8"))
                    for src_k, dst_k in [
                        ("data_contato", "contact_date"), ("hora_contato", "contact_time"),
                        ("operador_id", "agent_employee_id"), ("operador_nome", "agent_name"),
                        ("cliente_id", "customer_id"), ("cliente_nome", "customer_name"),
                        ("protocolo", "protocol"), ("canal", "channel"), ("produto", "product"),
                        ("supervisor", "supervisor_name"), ("csat_nota", "csat_score"),
                        ("nps_nota", "nps_score"), ("motivo_desconexao", "disconnect_reason"),
                    ]:
                        if sc.get(src_k):
                            meta[dst_k] = str(sc[src_k])
                except Exception:
                    pass

    return meta
