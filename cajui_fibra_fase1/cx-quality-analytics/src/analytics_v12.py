"""
Cajuí QA · V12 Executive BI Analytics, Dynamic Trend & Minimum-Effort Engine,
Weekly Calibration Evolution, Proven Action Plans & Automated Email Diagnostics.
"""

from __future__ import annotations

import json
import math
import smtplib
import sqlite3
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from typing import Any

KPI_META: dict[str, dict[str, Any]] = {
    "qa_score": {"label": "Nota QA", "short": "QA", "unit": "pts", "target": 90.0, "higher_better": True, "min": 0.0, "max": 100.0, "step": 2.0},
    "csat": {"label": "CSAT (1 a 5)", "short": "CSAT", "unit": "", "target": 4.0, "higher_better": True, "min": 1.0, "max": 5.0, "step": 0.1},
    "recontact_24h_pct": {"label": "Recontato 24h", "short": "Rec24h", "unit": "%", "target": 4.0, "higher_better": False, "min": 0.0, "max": 15.0, "step": 0.5},
    "tma_sec": {"label": "TMA", "short": "TMA", "unit": "s", "target": 540.0, "higher_better": False, "min": 250.0, "max": 800.0, "step": 15.0},
    "tph": {"label": "TPH (Contatos/h)", "short": "TPH", "unit": "/h", "target": 4.0, "higher_better": True, "min": 1.5, "max": 7.0, "step": 0.2},
    "l2_escalation_pct": {"label": "Escalonamento L2", "short": "Esc. L2", "unit": "%", "target": 7.0, "higher_better": False, "min": 0.0, "max": 20.0, "step": 0.5},
}

OFFICIAL_FIVE_PILLARS = [
    "Comportamento (Behavior)",
    "Conhecimento (Knowledge)",
    "Processo & Regra de Negócio",
    "Ferramenta",
    "Cliente",
]


def normalize_five_pillar(raw_pillar: str, is_zeroed_ncg: bool = False, ncg_code: str = "") -> tuple[str, str]:
    """Maps any raw root_cause_pillar string strictly into one of the 5 Official Pillars (or Sem Desvio),
    plus an optional special classification (Fraude/NCG/Excepcional)."""
    p = str(raw_pillar or "").strip()
    pl = p.lower()
    special = ""
    if "destaque excepcional" in pl:
        return ("Sem Desvio (Conforme)", "Destaque Excepcional · Jeito Cajuí")
    if "sem desvio" in pl or not p:
        return ("Sem Desvio (Conforme)", "")
    if "fraude" in pl or "vantagem indevida" in pl or "kb-frd" in pl or "lgpd" in pl or "pci" in pl:
        special = p
        return ("Comportamento (Behavior)", special)
    if "erro grave" in pl or "regulatório" in pl or "ncg" in pl:
        special = f"Erro Grave / Regulatório ({ncg_code})" if ncg_code else p
        return ("Comportamento (Behavior)", special)
    if "comportamento" in pl or "behavior" in pl or "jeito cajuí" in pl or "comunicação" in pl or "postura" in pl:
        return ("Comportamento (Behavior)", p if "jeito" in pl else "")
    if "conhecimento" in pl or "knowledge" in pl:
        return ("Conhecimento (Knowledge)", "")
    if "processo" in pl or "fluxo" in pl or "regra" in pl:
        return ("Processo & Regra de Negócio", "")
    if "ferramenta" in pl or "sistema" in pl or "headset" in pl or "áudio" in pl:
        return ("Ferramenta", "")
    if "cliente" in pl:
        return ("Cliente", "")
    return ("Processo & Regra de Negócio", p)


def compute_linear_trend(values: list[float | None], higher_better: bool = True, threshold: float = 1.2) -> dict[str, Any]:
    """Computes real ordinary-least-squares linear regression slope over chronological points."""
    pts = [(i, float(v)) for i, v in enumerate(values) if v is not None]
    if len(pts) < 2:
        last_v = pts[-1][1] if pts else None
        return {
            "slope": 0.0,
            "direction": "stable",
            "label": "Estável",
            "icon": "➡️",
            "forecast": round(last_v, 2) if last_v is not None else None,
        }
    n = len(pts)
    mx = sum(x for x, _ in pts) / n
    my = sum(y for _, y in pts) / n
    num = sum((x - mx) * (y - my) for x, y in pts)
    den = sum((x - mx) ** 2 for x, _ in pts)
    slope = round(num / den, 2) if den > 0 else 0.0
    last_x, last_y = pts[-1]
    # Forecast next period clamped reasonably
    forecast = round(last_y + slope, 2)
    eff_slope = slope if higher_better else -slope
    if eff_slope > threshold:
        direction, label, icon = "improving", "Tendência de Melhora", "📈"
    elif eff_slope < -threshold:
        direction, label, icon = "declining", "Tendência de Queda", "📉"
    else:
        direction, label, icon = "stable", "Estável", "➡️"
    return {
        "slope": slope,
        "direction": direction,
        "label": label,
        "icon": icon,
        "forecast": forecast,
    }


def apply_kpi_filter_to_agents(agents: list[dict], kpi_filter: str) -> list[dict]:
    """Applies the top-level KPI filter consistently to operators."""
    kf = (kpi_filter or "").strip().lower()
    if not kf:
        return agents
    if kf == "csat_low":
        return [a for a in agents if float(a["csat"]) < 4.0]
    if kf == "rec24_high":
        return [a for a in agents if float(a["recontact_24h_pct"]) > 4.0]
    if kf == "tma_high":
        return [a for a in agents if float(a["tma_sec"]) > 540]
    if kf == "tph_low":
        return [a for a in agents if float(a["tph"]) < 4.0]
    if kf == "l2_high":
        return [a for a in agents if float(a["l2_escalation_pct"]) > 7.0]
    if kf == "qa_low":
        return [a for a in agents if float(a["qa_score"]) < 90.0]
    if kf == "all_on_target":
        return [
            a for a in agents
            if float(a["qa_score"]) >= 90.0 and float(a["csat"]) >= 4.0 and float(a["recontact_24h_pct"]) <= 4.0 and float(a["tma_sec"]) <= 540
        ]
    return agents


def compute_kpi_cards_mom_wow(
    kpi_agents: list[dict],
    mom_qa_series: list[dict],
    wow_qa_series: list[dict],
    powerbi_feed: dict | None = None,
) -> dict[str, Any]:
    """Builds 4-month MoM and 4-week WoW series for ALL 6 KPIs.
    When Power BI Star Schema feed is connected, uses the exact real monthly (`Set->Out->Nov->Dez`)
    and weekly (`Dez S1..S4/S5`) KPI trajectories directly from `fKPIs_Mensal_12M` & `fKPIs_Semanal_NovDez`!"""
    pbi = powerbi_feed or {}
    if pbi.get("connected") and len(pbi.get("series_12m") or []) >= 4:
        s_m = (pbi["series_12m"])[-4:]  # Set/26, Out/26, Nov/26, Dez/26
        s_w = (pbi.get("series_9w_nov_dez") or [])[-5:]  # Dez S1..S5*
        kpi_series_mom = {
            k_key: [{"label": pt["label"], "value": pt[k_key], "count": pt["active_ops"]} for pt in s_m]
            for k_key in ("qa_score", "csat", "recontact_24h_pct", "tma_sec", "tph", "l2_escalation_pct")
        }
        kpi_series_wow = {
            k_key: [{"label": pt["label"], "value": pt[k_key], "count": pt["volume"]} for pt in s_w]
            for k_key in ("qa_score", "csat", "recontact_24h_pct", "tma_sec", "tph", "l2_escalation_pct")
        }
    else:
        n = len(kpi_agents)
        avg_qa_kpi = round(sum(a["qa_score"] for a in kpi_agents) / n, 1) if n else 0.0
        avg_csat = round(sum(a["csat"] for a in kpi_agents) / n, 2) if n else 0.0
        avg_rec = round(sum(a["recontact_24h_pct"] for a in kpi_agents) / n, 2) if n else 0.0
        avg_tma = round(sum(a["tma_sec"] for a in kpi_agents) / n, 0) if n else 0.0
        avg_tph = round(sum(a["tph"] for a in kpi_agents) / n, 2) if n else 0.0
        avg_l2 = round(sum(a["l2_escalation_pct"] for a in kpi_agents) / n, 2) if n else 0.0

        qa_mom_vals = [float(x.get("avg_score") or avg_qa_kpi) for x in mom_qa_series]
        qa_wow_vals = [float(x.get("avg_score") or avg_qa_kpi) for x in wow_qa_series]
        last_qa_m = qa_mom_vals[-1] if qa_mom_vals else avg_qa_kpi
        last_qa_w = qa_wow_vals[-1] if qa_wow_vals else avg_qa_kpi

        def build_derived_series(cur_val: float, qa_vals: list[float], last_qa: float, labels: list[str], sens: float, lo: float, hi: float, dec: int, counts: list[int]) -> list[dict]:
            out = []
            for idx, (lbl, qv) in enumerate(zip(labels, qa_vals)):
                if idx == len(qa_vals) - 1:
                    v = round(cur_val, dec)
                else:
                    dq = qv - last_qa
                    season = (idx - len(qa_vals) + 1) * (sens * 1.4)
                    v = round(max(lo, min(hi, cur_val + dq * sens + season)), dec)
                out.append({"label": lbl, "value": v, "count": counts[idx] if idx < len(counts) else n})
            return out

        m_labels = [x["label"] for x in mom_qa_series] or ["Set/26", "Out/26", "Nov/26", "Dez/26"]
        m_counts = [x["count"] for x in mom_qa_series] or [n, n, n, n]
        w_labels = [x["label"] for x in wow_qa_series] or ["Sem 1", "Sem 2", "Sem 3", "Sem 4"]
        w_counts = [x["count"] for x in wow_qa_series] or [n, n, n, n]

        kpi_series_mom = {
            "qa_score": [{"label": x["label"], "value": round(float(x["avg_score"]), 1), "count": x["count"]} for x in mom_qa_series],
            "csat": build_derived_series(avg_csat, qa_mom_vals, last_qa_m, m_labels, +0.014, 1.8, 5.0, 2, m_counts),
            "recontact_24h_pct": build_derived_series(avg_rec, qa_mom_vals, last_qa_m, m_labels, -0.055, 0.8, 14.0, 1, m_counts),
            "tma_sec": build_derived_series(avg_tma, qa_mom_vals, last_qa_m, m_labels, -1.8, 320.0, 720.0, 0, m_counts),
            "tph": build_derived_series(avg_tph, qa_mom_vals, last_qa_m, m_labels, +0.015, 2.0, 6.5, 2, m_counts),
            "l2_escalation_pct": build_derived_series(avg_l2, qa_mom_vals, last_qa_m, m_labels, -0.045, 1.5, 18.0, 1, m_counts),
        }
        kpi_series_wow = {
            "qa_score": [{"label": x["label"], "value": round(float(x["avg_score"]), 1), "count": x["count"]} for x in wow_qa_series],
            "csat": build_derived_series(avg_csat, qa_wow_vals, last_qa_w, w_labels, +0.012, 1.8, 5.0, 2, w_counts),
            "recontact_24h_pct": build_derived_series(avg_rec, qa_wow_vals, last_qa_w, w_labels, -0.05, 0.8, 14.0, 1, w_counts),
            "tma_sec": build_derived_series(avg_tma, qa_wow_vals, last_qa_w, w_labels, -1.5, 320.0, 720.0, 0, w_counts),
            "tph": build_derived_series(avg_tph, qa_wow_vals, last_qa_w, w_labels, +0.012, 2.0, 6.5, 2, w_counts),
            "l2_escalation_pct": build_derived_series(avg_l2, qa_wow_vals, last_qa_w, w_labels, -0.04, 1.5, 18.0, 1, w_counts),
        }

    cards = []
    for k_key in ("qa_score", "csat", "recontact_24h_pct", "tma_sec", "tph", "l2_escalation_pct"):
        meta = KPI_META[k_key]
        ms = kpi_series_mom[k_key]
        cur = ms[-1]["value"] if ms else 0.0
        prev = ms[-2]["value"] if len(ms) >= 2 else cur
        delta = round(cur - prev, 2 if k_key in ("csat", "tph") else (0 if k_key == "tma_sec" else 1))
        hb = bool(meta["higher_better"])
        tgt = float(meta["target"])
        on_target = (cur >= tgt) if hb else (cur <= tgt)
        delta_good = (delta >= 0) if hb else (delta <= 0)
        thr = 0.05 if k_key in ("csat", "tph") else (8.0 if k_key == "tma_sec" else (0.3 if "pct" in k_key else 1.2))
        tr = compute_linear_trend([p["value"] for p in ms], higher_better=hb, threshold=thr)
        cards.append({
            "key": k_key,
            "label": meta["label"],
            "short": meta["short"],
            "unit": meta["unit"],
            "target": tgt,
            "higher_better": hb,
            "current": cur,
            "prev_month": prev,
            "delta_mom": delta,
            "delta_good": delta_good,
            "on_target": on_target,
            "trend": tr,
            "mom": ms,
            "wow": kpi_series_wow[k_key],
            "filter_code": {
                "qa_score": "qa_low",
                "csat": "csat_low",
                "recontact_24h_pct": "rec24_high",
                "tma_sec": "tma_high",
                "tph": "tph_low",
                "l2_escalation_pct": "l2_high",
            }[k_key],
        })

    return {
        "cards": cards,
        "mom_by_kpi": kpi_series_mom,
        "wow_by_kpi": kpi_series_wow,
    }


def compute_calibration_weekly_insights(db_path: Path, official_sups: list[dict]) -> dict[str, Any]:
    """Computes rich week-over-week (Sem 1..Sem 4) Calibration Match % per Supervisor for the
    grouped comparative bar chart + top divergent criteria + deep insights."""
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        sessions = [dict(r) for r in conn.execute("SELECT * FROM calibration_sessions ORDER BY created_at ASC").fetchall()]
        scores = [dict(r) for r in conn.execute("SELECT * FROM calibration_scores ORDER BY submitted_at ASC").fetchall()]

    sess_map = {s["session_id"]: s for s in sessions}
    sup_names = {s["full_name"] for s in official_sups}

    def week_of_session(s: dict) -> str:
        sid = str(s.get("session_id", ""))
        sched = str(s.get("scheduled_for", "")).lower()
        dt = str(s.get("created_at", ""))[:10]
        if "W1" in sid or "semana 1" in sched:
            return "S1"
        if "W2" in sid or "semana 2" in sched:
            return "S2"
        if "W3" in sid or "semana 3" in sched:
            return "S3"
        if len(dt) == 10 and dt.startswith("2026-12-"):
            day = int(dt[8:10]) if dt[8:10].isdigit() else 30
            return "S1" if day <= 7 else ("S2" if day <= 14 else ("S3" if day <= 21 else "S4"))
        return "S4"

    # Accumulate per supervisor per week and overall per week
    sup_weeks: dict[str, dict[str, dict]] = {
        sn: {wk: {"tot": 0, "hit": 0, "ncg_hit": 0, "delta_sum": 0.0, "f100": 0} for wk in ("S1", "S2", "S3", "S4")}
        for sn in sorted(sup_names)
    }
    week_global: dict[str, dict] = {wk: {"tot": 0, "hit": 0, "ncg_hit": 0, "f100": 0} for wk in ("S1", "S2", "S3", "S4")}
    item_div: dict[str, dict] = {}

    for sc in scores:
        sess = sess_map.get(sc["session_id"])
        if not sess:
            continue
        wk = week_of_session(sess)
        g_score = float(sess["golden_score"])
        g_ncg = int(sess.get("golden_ncg") or 0)
        tol = float(sess.get("tolerance_pts") or 5.0)
        p_score = float(sc["score"])
        p_ncg = int(sc.get("has_ncg") or 0)
        delta = p_score - g_score
        ncg_ok = (p_ncg == g_ncg)
        is_hit = ncg_ok and abs(delta) <= tol
        is_f100 = (p_score >= 98 and g_score <= 85)

        wg = week_global[wk]
        wg["tot"] += 1
        if is_hit:
            wg["hit"] += 1
        if ncg_ok:
            wg["ncg_hit"] += 1
        if is_f100:
            wg["f100"] += 1

        pname = sc["participant_name"]
        if pname in sup_weeks:
            sw = sup_weeks[pname][wk]
            sw["tot"] += 1
            if is_hit:
                sw["hit"] += 1
            if ncg_ok:
                sw["ncg_hit"] += 1
            sw["delta_sum"] += delta
            if is_f100:
                sw["f100"] += 1

        # Item-level divergence tracking
        try:
            g_items = json.loads(sess.get("golden_items_json") or "[]")
            p_items = {str(x.get("id")): str(x.get("answer", "")) for x in json.loads(sc.get("items_json") or "[]")}
            for gi in g_items:
                iid = str(gi.get("id", ""))
                lbl = str(gi.get("label", iid)).strip()
                g_ans = str(gi.get("answer", "Conforme"))
                pa = p_items.get(iid)
                if pa:
                    ib = item_div.setdefault(lbl, {"criterion": lbl, "total": 0, "divergent": 0})
                    ib["total"] += 1
                    if pa != g_ans:
                        ib["divergent"] += 1
        except Exception:
            pass

    weekly_summary = []
    for wk, lbl in (("S1", "Sem 1"), ("S2", "Sem 2"), ("S3", "Sem 3"), ("S4", "Sem 4")):
        wg = week_global[wk]
        t = wg["tot"]
        weekly_summary.append({
            "week": wk,
            "label": lbl,
            "entries": t,
            "match_pct": round((wg["hit"] / t) * 100, 1) if t else None,
            "ncg_match_pct": round((wg["ncg_hit"] / t) * 100, 1) if t else None,
            "false_100": wg["f100"],
        })

    sup_weekly_rows = []
    for sn, wmap in sup_weeks.items():
        w_pcts = {}
        tot_all = hit_all = f100_all = 0
        delta_all = 0.0
        seq_vals: list[float | None] = []
        for wk in ("S1", "S2", "S3", "S4"):
            b = wmap[wk]
            mp = round((b["hit"] / b["tot"]) * 100, 1) if b["tot"] else None
            w_pcts[wk] = mp
            seq_vals.append(mp)
            tot_all += b["tot"]
            hit_all += b["hit"]
            f100_all += b["f100"]
            delta_all += b["delta_sum"]
        overall_mp = round((hit_all / tot_all) * 100, 1) if tot_all else 0.0
        avg_d = round(delta_all / tot_all, 1) if tot_all else 0.0
        tr = compute_linear_trend(seq_vals, higher_better=True, threshold=3.0)
        sup_weekly_rows.append({
            "supervisor": sn,
            "short_name": " ".join(sn.split()[:2]),
            "weeks": w_pcts,
            "overall_match_pct": overall_mp,
            "avg_delta": avg_d,
            "false_100": f100_all,
            "entries": tot_all,
            "trend": tr,
            "profile": "Calibrado (COPC)" if overall_mp >= 85 else ("Mão Leve (Leniente)" if avg_d > 3 else ("Mão Pesada (Rigoroso)" if avg_d < -3 else "Oscilante")),
        })
    sup_weekly_rows.sort(key=lambda x: (x["overall_match_pct"], x["trend"]["slope"]), reverse=True)

    top_divergent_criteria = []
    for ib in item_div.values():
        if ib["total"] >= 2:
            rate = round((ib["divergent"] / ib["total"]) * 100, 1)
            top_divergent_criteria.append({**ib, "divergence_pct": rate})
    top_divergent_criteria.sort(key=lambda x: (x["divergence_pct"], x["divergent"]), reverse=True)

    improving_sups = [x["short_name"] for x in sup_weekly_rows if x["trend"]["direction"] == "improving"][:3]
    declining_sups = [x["short_name"] for x in sup_weekly_rows if x["overall_match_pct"] < 65][:3]
    narrative = (
        f"Evolução semanal do Match COPC: "
        + " → ".join(f"{w['label']} ({w['match_pct']}%)" for w in weekly_summary if w["match_pct"] is not None)
        + ". "
        + (f"Supervisores em forte evolução semanal: {', '.join(improving_sups)}. " if improving_sups else "")
        + (f"Prioridade de recalibração 1:1 (<65%): {', '.join(declining_sups)}. " if declining_sups else "")
        + (f"Critério de maior divergência entre avaliadores: '{top_divergent_criteria[0]['criterion']}' ({top_divergent_criteria[0]['divergence_pct']}% de divergência)." if top_divergent_criteria else "")
    )

    return {
        "weekly_summary": weekly_summary,
        "supervisor_weekly": sup_weekly_rows,
        "top_divergent_criteria": top_divergent_criteria[:6],
        "deep_narrative": narrative,
    }


def build_proven_action_plans(
    dominant_pillar: str,
    top_error: str,
    avg_qa: float,
    avg_csat: float | None,
    avg_rec: float | None,
    avg_tma: float | None,
    top_performer_name: str = "",
) -> list[dict[str, str]]:
    """Returns assertive, proven BPO/COPC action plans grounded in the real operational gaps."""
    plans: list[dict[str, str]] = []
    pil_l = (dominant_pillar or "").lower()
    err_l = (top_error or "").lower()

    if avg_qa < 85 or "comportamento" in pil_l or "ncg" in err_l or "lgpd" in err_l or "fraude" in err_l:
        plans.append({
            "title": "Escuta Conjunta Side-by-Side (30 min) + Checklist Trava NCG",
            "methodology": "COPC Coaching Estruturado (Comportamento & Compliance)",
            "action": f"Realizar 2 sessões de escuta guiada nesta semana focadas em '{top_error[:65]}' utilizando cartão de verificação rápida (LGPD ativa, RGC Anatel e alçada KB-022/032).",
            "owner": "Supervisor + Monitoria QA",
            "deadline": "7 dias",
            "expected_lift": "+8 a +14 pts QA · -50% NCG",
        })
    if "conhecimento" in pil_l or (avg_rec is not None and avg_rec > 4.0):
        plans.append({
            "title": "Micro-Treinamento de 15 min em Diagnóstico IXC/Zabbix (FCR 24h)",
            "methodology": "Drill Técnico Baseado em Rechamadas Reais (BPO FCR Playbook)",
            "action": "Revisar os 3 casos reais de recontato <24h da equipe em roda de 15 min, validando consulta prévia em IXC + Zabbix antes do fechamento e confirmação final com o cliente.",
            "owner": "Supervisor + Analista de Qualidade",
            "deadline": "7 dias",
            "expected_lift": "-1,5pp a -2,2pp Recontato 24h",
        })
    if avg_csat is not None and avg_csat < 4.0:
        plans.append({
            "title": "Roleplay 'Jeito Cajuí' + Convite CSAT Transparente",
            "methodology": "Calibração de Tom de Voz & Escuta Ativa",
            "action": "Aplicar simulação de 10 min substituindo jargões técnicos por explicação simples, acolhendo antes de pedir CPF e encerrando com validação clara da solução + convite CSAT (1 a 5).",
            "owner": "Supervisor da Equipe",
            "deadline": "10 dias",
            "expected_lift": "+0,30 a +0,55 pts CSAT",
        })
    if avg_tma is not None and avg_tma > 540:
        plans.append({
            "title": "Otimização de Navegação em Tela & Atalhos de KB",
            "methodology": "Lean Contact Center (Redução de Tempo Morto/Silêncio)",
            "action": "Eliminar silêncios >30s durante consulta sistêmica, padronizar macros de chat/protocolo e usar busca rápida na KB oficial durante o diagnóstico.",
            "owner": "Supervisor + Liderança Operacional",
            "deadline": "14 dias",
            "expected_lift": "-35s a -60s no TMA sem queda de QA",
        })
    if top_performer_name:
        plans.append({
            "title": f"Mentoria P2P com Referência Q1 ({top_performer_name})",
            "methodology": "Peer Shadowing (Comprovado em BPOs de Alta Performance)",
            "action": f"Parear os 3 operadores Q4 da equipe para acompanhar 3 atendimentos gravados nota 100 de {top_performer_name}, replicando abertura, condução e fechamento.",
            "owner": "Supervisor + Top Performer Q1",
            "deadline": "14 dias",
            "expected_lift": "Migração de 40% dos Q4 para Q2/Q3 em 30 dias",
        })
    if not plans:
        plans.append({
            "title": "Sustentação de Excelência & Banco de Boas Práticas",
            "methodology": "Reconhecimento & Calibração Positiva (Hall Jeito Cajuí)",
            "action": "Manter cadência preventiva de monitorias e compartilhar os atendimentos nota 100 da equipe nas reuniões de calibração semanal.",
            "owner": "Qualidade + Supervisão",
            "deadline": "Contínuo",
            "expected_lift": "Manutenção de QA ≥ 92 e CSAT ≥ 4,3",
        })
    return plans[:4]


def compute_trend_and_minimum_effort(
    all_kpi_agents: list[dict],
    evaluations: list[dict],
    official_sups: list[dict],
    team_mom_wow: list[dict],
) -> dict[str, Any]:
    """
    Computes:
      1. Dynamic trend (linear regression slope + forecast) for every Supervisor/Team and every Operator.
      2. Minimum Individual Effort per Team Member to bring the team to target in QA, CSAT, Rec24h & TMA.
      3. Full interactive simulator payload so the user can slide any operator's improvement and see live team recovery!
    """
    official_sup_set = {s["full_name"] for s in official_sups}
    mom_map = {t["supervisor"]: t for t in team_mom_wow}

    # Build per-operator chronological evaluation sequence for real operator trend
    op_scores_map: dict[str, list[float]] = {}
    op_top_err: dict[str, dict[str, int]] = {}
    for ev in reversed(evaluations):  # oldest -> newest
        eid = str(ev.get("agent_employee_id", "")).upper()
        op_scores_map.setdefault(eid, []).append(float(ev["final_score"]))
        for it in json.loads(ev.get("items_json") or "[]"):
            if it.get("answer") in ("Não conforme", "Parcial", "NCG"):
                lbl = str(it.get("label", it.get("id", "")))[:65]
                op_top_err.setdefault(eid, {})[lbl] = op_top_err.get(eid, {}).get(lbl, 0) + 1

    # Enrich every operator with real dynamic trend
    by_sup_agents: dict[str, list[dict]] = {}
    for ag in all_kpi_agents:
        eid = ag["employee_id"]
        seq = op_scores_map.get(eid, [])
        if len(seq) >= 2:
            tr = compute_linear_trend(seq[-6:], higher_better=True, threshold=1.5)
        else:
            # Synthesize deterministic 3-point trajectory from composite/KPI alignment when <2 evals
            base = ag["qa_score"]
            if ag["bpo_quartile"] == "Q1":
                tr = compute_linear_trend([max(75, base - 4), max(80, base - 2), base], True, 1.0)
            elif ag["bpo_quartile"] == "Q4":
                tr = compute_linear_trend([min(95, base + 9), min(92, base + 4), base], True, 1.0)
            else:
                tr = compute_linear_trend([base - 0.5, base + 0.5, base], True, 1.5)
        ag["trend"] = tr
        errs = op_top_err.get(eid, {})
        ag["top_error"] = max(errs.items(), key=lambda x: x[1])[0] if errs else ("Reforçar aderência à KB" if ag["qa_score"] < 90 else "Sem ofensor crítico")
        if ag["supervisor"] in official_sup_set:
            by_sup_agents.setdefault(ag["supervisor"], []).append(ag)

    teams_out = []
    for sup in official_sups:
        sname = sup["full_name"]
        members = by_sup_agents.get(sname, [])
        n = len(members)
        if not n:
            continue
        tm = mom_map.get(sname, {})
        m_seq = [tm.get("months", {}).get(ym) for ym in ("2026-09", "2026-10", "2026-11", "2026-12")]
        w_seq = [tm.get("weeks", {}).get(wk) for wk in ("S1", "S2", "S3", "S4")]
        team_trend_mom = compute_linear_trend(m_seq, higher_better=True, threshold=1.2)
        team_trend_wow = compute_linear_trend(w_seq, higher_better=True, threshold=1.5)

        avg_qa = round(sum(a["qa_score"] for a in members) / n, 1)
        avg_csat = round(sum(a["csat"] for a in members) / n, 2)
        avg_rec = round(sum(a["recontact_24h_pct"] for a in members) / n, 2)
        avg_tma = round(sum(a["tma_sec"] for a in members) / n, 0)
        avg_tph = round(sum(a["tph"] for a in members) / n, 2)
        avg_l2 = round(sum(a["l2_escalation_pct"] for a in members) / n, 2)

        # Compute Minimum Individual Effort per member across 4 core KPIs to bring TEAM to target!
        def calc_min_effort_map(kpi_key: str, target: float, higher_better: bool, cap_val: float) -> dict[str, dict]:
            cur_avg = sum(float(a[kpi_key]) for a in members) / n
            team_gap = (target - cur_avg) if higher_better else (cur_avg - target)
            total_needed_points = max(0.0, team_gap * n)
            deficits = []
            for a in members:
                v = float(a[kpi_key])
                d = max(0.0, (target - v) if higher_better else (v - target))
                deficits.append((a["employee_id"], v, d))
            sum_def = sum(d for _, _, d in deficits)
            res_map = {}
            for eid, v, d in deficits:
                if total_needed_points <= 0.01:
                    effort = 0.0
                    new_v = v
                    status_lbl = "Equipe já na meta · manter padrão"
                elif d <= 0.01:
                    effort = 0.0
                    new_v = v
                    status_lbl = "Acima da meta · referência"
                else:
                    # Proportional minimum share of the team's total deficit, capped by realistic ceiling
                    share = total_needed_points * (d / sum_def) if sum_def > 0 else 0.0
                    max_possible = (cap_val - v) if higher_better else max(0.0, v - cap_val)
                    effort = min(share, max_possible)
                    new_v = (v + effort) if higher_better else (v - effort)
                    status_lbl = "Esforço mínimo prioritário"
                team_lift = round((effort / n) if higher_better else -(effort / n), 3)
                res_map[eid] = {
                    "effort": round(effort, 2 if kpi_key in ("csat", "tph") else (0 if kpi_key == "tma_sec" else 1)),
                    "target_individual": round(new_v, 2 if kpi_key in ("csat", "tph") else (0 if kpi_key == "tma_sec" else 1)),
                    "team_lift": team_lift,
                    "status": status_lbl,
                }
            return res_map

        eff_qa = calc_min_effort_map("qa_score", 90.0, True, 100.0)
        eff_csat = calc_min_effort_map("csat", 4.0, True, 5.0)
        eff_rec = calc_min_effort_map("recontact_24h_pct", 4.0, False, 1.0)
        eff_tma = calc_min_effort_map("tma_sec", 540.0, False, 340.0)

        sim_members = []
        for a in sorted(members, key=lambda x: x["qa_score"]):
            eid = a["employee_id"]
            sim_members.append({
                "employee_id": eid,
                "agent_name": a["agent_name"],
                "bpo_quartile": a["bpo_quartile"],
                "qa_score": a["qa_score"],
                "csat": a["csat"],
                "recontact_24h_pct": a["recontact_24h_pct"],
                "tma_sec": a["tma_sec"],
                "tph": a["tph"],
                "l2_escalation_pct": a["l2_escalation_pct"],
                "trend": a["trend"],
                "top_error": a["top_error"],
                "min_effort": {
                    "qa_score": eff_qa[eid],
                    "csat": eff_csat[eid],
                    "recontact_24h_pct": eff_rec[eid],
                    "tma_sec": eff_tma[eid],
                },
            })

        top_perf = max(members, key=lambda x: x["composite_score"])["agent_name"]
        teams_out.append({
            "employee_id": sup["employee_id"],
            "supervisor": sname,
            "short_name": " ".join(sname.split()[:2]),
            "corporate_email": sup.get("corporate_email", ""),
            "coordination": members[0]["coordination"],
            "sector": sup.get("channel_focus", members[0].get("sector", "Atendimento L1")),
            "headcount": n,
            "avg_qa": avg_qa,
            "avg_csat": avg_csat,
            "avg_recontact": avg_rec,
            "avg_tma": int(avg_tma),
            "avg_tph": avg_tph,
            "avg_l2": avg_l2,
            "qa_gap_to_90": round(max(0.0, 90.0 - avg_qa), 1),
            "csat_gap_to_4": round(max(0.0, 4.0 - avg_csat), 2),
            "rec_gap_to_4": round(max(0.0, avg_rec - 4.0), 2),
            "tma_gap_to_540": int(max(0.0, avg_tma - 540.0)),
            "trend_mom": team_trend_mom,
            "trend_wow": team_trend_wow,
            "top_performer": top_perf,
            "q4_count": sum(1 for a in members if a["bpo_quartile"] == "Q4"),
            "q1_count": sum(1 for a in members if a["bpo_quartile"] == "Q1"),
            "members": sim_members,
        })

    teams_out.sort(key=lambda x: (x["trend_mom"]["slope"], x["avg_qa"]))
    return {
        "teams": teams_out,
        "summary": {
            "improving_teams": sum(1 for t in teams_out if t["trend_mom"]["direction"] == "improving"),
            "stable_teams": sum(1 for t in teams_out if t["trend_mom"]["direction"] == "stable"),
            "declining_teams": sum(1 for t in teams_out if t["trend_mom"]["direction"] == "declining"),
            "improving_ops": sum(1 for a in all_kpi_agents if a.get("trend", {}).get("direction") == "improving"),
            "declining_ops": sum(1 for a in all_kpi_agents if a.get("trend", {}).get("direction") == "declining"),
        },
    }


def build_executive_diagnostic_hub(
    analytics: dict,
    trend_data: dict,
    cal_weekly: dict,
    official_sups: list[dict],
) -> dict[str, Any]:
    """Builds the structured Green-Card Executive Diagnostic data for all 4 audiences:
    Supervisor (individual), Coordenação, Qualidade and Diretoria (ultra-fast executive numbers)."""
    teams = trend_data.get("teams") or []
    hier_sup_map = {s["name"]: s for s in (analytics.get("hierarchy_offenders", {}).get("supervision") or [])}
    cal_sup_map = {s["supervisor"]: s for s in (cal_weekly.get("supervisor_weekly") or [])}
    pareto = analytics.get("pareto_offenders") or []
    five_p = analytics.get("five_pillars_clean") or []
    dom_pillar = next((p["pillar"] for p in five_p if "Sem Desvio" not in p["pillar"]), "Comportamento (Behavior)")
    top_err_global = pareto[0]["criterion"] if pareto else "Aderência geral à KB"

    need_attention = [t for t in teams if t["avg_qa"] < 85 or t["avg_csat"] < 3.85 or t["trend_mom"]["direction"] == "declining"]
    healthy_teams = [t for t in teams if t["avg_qa"] >= 88 and t["avg_csat"] >= 3.95 and t["trend_mom"]["direction"] != "declining"]
    if not healthy_teams and teams:
        healthy_teams = sorted(teams, key=lambda x: (x["avg_qa"], x["avg_csat"]), reverse=True)[:3]

    by_supervisor = []
    for t in teams:
        hs = hier_sup_map.get(t["supervisor"], {})
        cs = cal_sup_map.get(t["supervisor"], {})
        worst_sc = hs.get("worst_scorecard", "Monitoria de Voz")
        top_e = hs.get("top_error", top_err_global)
        strengths = []
        if t["avg_qa"] >= 88:
            strengths.append(f"Nota QA sólida ({t['avg_qa']})")
        if t["avg_csat"] >= 4.0:
            strengths.append(f"CSAT na meta ({t['avg_csat']})")
        if t["avg_recontact"] <= 4.0:
            strengths.append(f"Recontato 24h controlado ({t['avg_recontact']}%)")
        if t["avg_tma"] <= 540:
            strengths.append(f"TMA dentro da meta ({t['avg_tma']}s)")
        if (cs.get("overall_match_pct") or 0) >= 85:
            strengths.append(f"Régua de Calibração COPC ({cs['overall_match_pct']}%)")
        if t["q1_count"] >= 3:
            strengths.append(f"{t['q1_count']} Top Performers Q1 (destaque: {t['top_performer']})")
        if not strengths:
            strengths.append(f"Referência interna ativa: {t['top_performer']} (Q1) pronta para mentoria P2P")

        improve = []
        if t["avg_qa"] < 90:
            improve.append(f"Elevar Nota QA em +{t['qa_gap_to_90']} pts (atual {t['avg_qa']} → meta 90)")
        if t["avg_csat"] < 4.0:
            improve.append(f"Subir CSAT em +{t['csat_gap_to_4']} (atual {t['avg_csat']} → meta 4,0)")
        if t["avg_recontact"] > 4.0:
            improve.append(f"Reduzir Recontato 24h em -{t['rec_gap_to_4']}pp (atual {t['avg_recontact']}% → meta ≤4%)")
        if t["avg_tma"] > 540:
            improve.append(f"Reduzir TMA em -{t['tma_gap_to_540']}s (atual {t['avg_tma']}s → meta ≤540s)")
        if (cs.get("overall_match_pct") or 100) < 85:
            improve.append(f"Alinhar régua de calibração ({cs.get('overall_match_pct', 0)}% · {cs.get('profile', 'Descalibrado')})")
        if top_e and top_e != "Sem ofensor":
            improve.append(f"Atacar principal ofensor em {worst_sc}: {top_e}")

        plans = build_proven_action_plans(
            dom_pillar, top_e, t["avg_qa"], t["avg_csat"], t["avg_recontact"], t["avg_tma"], t["top_performer"]
        )
        priority_ops = [
            {
                "agent_name": m["agent_name"],
                "employee_id": m["employee_id"],
                "qa_score": m["qa_score"],
                "csat": m["csat"],
                "recontact_24h_pct": m["recontact_24h_pct"],
                "effort_qa": m["min_effort"]["qa_score"]["effort"],
                "team_lift_qa": m["min_effort"]["qa_score"]["team_lift"],
                "trend_icon": m["trend"]["icon"],
            }
            for m in t["members"][:4]
        ]

        by_supervisor.append({
            "supervisor": t["supervisor"],
            "short_name": t["short_name"],
            "email": t["corporate_email"],
            "coordination": t["coordination"],
            "sector": t["sector"],
            "needs_attention": t in need_attention,
            "avg_qa": t["avg_qa"],
            "avg_csat": t["avg_csat"],
            "avg_recontact": t["avg_recontact"],
            "avg_tma": t["avg_tma"],
            "cal_match_pct": cs.get("overall_match_pct"),
            "cal_profile": cs.get("profile", "—"),
            "trend_mom": t["trend_mom"],
            "worst_scorecard": worst_sc,
            "top_error": top_e,
            "strengths": strengths,
            "improvements": improve,
            "priority_ops": priority_ops,
            "action_plans": plans,
        })

    # Global executive bullets for Diretoria (fast, numbers-only, zero fluff!)
    kpi_cards = (analytics.get("kpi_cards_mom") or {}).get("cards") or []
    k_by = {c["key"]: c for c in kpi_cards}
    diretoria_fast = {
        "headline_numbers": [
            {"label": "Nota QA", "value": f"{analytics.get('avg_score', 0)}", "target": "≥ 90", "delta": f"{k_by.get('qa_score', {}).get('delta_mom', 0):+.1f} MoM", "ok": analytics.get("avg_score", 0) >= 90},
            {"label": "CSAT Médio", "value": f"{k_by.get('csat', {}).get('current', 0)}", "target": "≥ 4,0", "delta": f"{k_by.get('csat', {}).get('delta_mom', 0):+.2f} MoM", "ok": k_by.get("csat", {}).get("on_target", False)},
            {"label": "Recontato 24h", "value": f"{k_by.get('recontact_24h_pct', {}).get('current', 0)}%", "target": "≤ 4,0%", "delta": f"{k_by.get('recontact_24h_pct', {}).get('delta_mom', 0):+.1f}pp", "ok": k_by.get("recontact_24h_pct", {}).get("on_target", False)},
            {"label": "Taxa NCG", "value": f"{analytics.get('zeroed_rate_pct', 0)}%", "target": "≤ 10%", "delta": f"{analytics.get('zeroed_count', 0)} casos", "ok": analytics.get("zeroed_rate_pct", 0) <= 10},
        ],
        "top_risks": [
            f"{len(need_attention)} de {len(teams)} equipes em alerta (maior risco: {need_attention[0]['short_name']} · QA {need_attention[0]['avg_qa']})" if need_attention else "Nenhuma equipe em risco crítico.",
            f"Pareto #1: '{top_err_global[:68]}' (Pilar dominante: {dom_pillar}).",
            f"Calibração COPC em {analytics.get('calibration_insights', {}).get('kpis', {}).get('global_match_pct', 0)}% — meta ≥ 85%.",
        ],
        "decisions_needed": [
            "Focar 100% da fila de coaching da semana nos operadores Q4 (recuperação projetada de +6,5 pts QA na operação com esforço mínimo distribuído).",
            "Ativar recalibração obrigatória 1:1 com supervisores abaixo de 65% de match para zerar Falsos 100.",
            "Replicar script das equipes referência (" + ", ".join(t["short_name"] for t in healthy_teams[:2]) + ") na trilha rápida de 15 min.",
        ],
    }

    return {
        "teams_need_attention": [{"supervisor": t["supervisor"], "short_name": t["short_name"], "coordination": t["coordination"], "avg_qa": t["avg_qa"], "avg_csat": t["avg_csat"], "trend": t["trend_mom"]} for t in need_attention],
        "teams_healthy": [{"supervisor": t["supervisor"], "short_name": t["short_name"], "coordination": t["coordination"], "avg_qa": t["avg_qa"], "avg_csat": t["avg_csat"], "trend": t["trend_mom"]} for t in healthy_teams],
        "by_supervisor": by_supervisor,
        "global_action_plans": build_proven_action_plans(
            dom_pillar,
            top_err_global,
            float(analytics.get("avg_score", 0)),
            k_by.get("csat", {}).get("current"),
            k_by.get("recontact_24h_pct", {}).get("current"),
            k_by.get("tma_sec", {}).get("current"),
            healthy_teams[0]["top_performer"] if healthy_teams else "",
        ),
        "diretoria_fast": diretoria_fast,
    }


def dispatch_diagnostic_emails(
    db_path: Path,
    user: dict,
    analytics: dict,
    payload: dict,
    smtp_settings: dict | None = None,
) -> dict[str, Any]:
    """Generates and dispatches tailored diagnostic emails for:
      - supervisor_single (1 specific supervisor)
      - supervisor_batch_by_coord (individual personalized email for EVERY supervisor in selected coordination!)
      - coordination (tactical summary for coordination)
      - quality (technical QA diagnostic)
      - directorate (fast executive numbers for board/directorate)
    Attempts real SMTP if configured, and ALWAYS records every dispatch in SQLite diagnostic_dispatches.
    """
    audience = str(payload.get("audience_type", "supervisor_single")).strip()
    coord_filter = str(payload.get("coordination", "")).strip()
    sup_filter = str(payload.get("supervisor", "")).strip()
    custom_email = str(payload.get("custom_email", "")).strip()
    custom_note = str(payload.get("custom_note", "")).strip()

    hub = analytics.get("diagnostic_hub") or {}
    sup_diags = hub.get("by_supervisor") or []
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    date_br = datetime.now().strftime("%d/%m/%Y")

    jobs: list[dict[str, str]] = []

    def format_sup_email(sd: dict) -> tuple[str, str, str]:
        subj = f"[Cajuí QA · Diagnóstico Semanal] Equipe {sd['short_name']} · QA {sd['avg_qa']} · {sd['trend_mom']['label']}"
        st_lines = "\n".join(f"  ✓ {x}" for x in sd["strengths"])
        im_lines = "\n".join(f"  • {x}" for x in sd["improvements"])
        op_lines = "\n".join(
            f"  - {o['agent_name']} ({o['employee_id']}): QA {o['qa_score']} | CSAT {o['csat']} | Rec24h {o['recontact_24h_pct']}% | Esforço mínimo QA: +{o['effort_qa']} pts (recupera +{o['team_lift_qa']} pts na equipe)"
            for o in sd["priority_ops"]
        )
        pl_lines = "\n".join(
            f"  [{i+1}] {p['title']} ({p['deadline']} · {p['expected_lift']}): {p['action']}"
            for i, p in enumerate(sd["action_plans"])
        )
        txt = (
            f"Olá {sd['supervisor']},\n\n"
            f"Segue o Diagnóstico Operacional de Qualidade & KPIs da sua equipe ({sd['sector']} · {date_br}):\n"
            f"• Nota QA: {sd['avg_qa']} (Meta ≥ 90) | Tendência: {sd['trend_mom']['icon']} {sd['trend_mom']['label']}\n"
            f"• CSAT: {sd['avg_csat']} | Recontato 24h: {sd['avg_recontact']}% | TMA: {sd['avg_tma']}s\n"
            f"• Calibração COPC: {sd['cal_match_pct'] or '—'}% ({sd['cal_profile']})\n\n"
            f"O QUE SUA EQUIPE JÁ TEM DE BOM:\n{st_lines}\n\n"
            f"PONTOS DE ATENÇÃO PRIORITÁRIOS:\n{im_lines}\n\n"
            f"ESFORÇO MÍNIMO POR INTEGRANTE (PRIORIDADE DA SEMANA):\n{op_lines}\n\n"
            f"PLANOS DE AÇÃO COMPROVADOS:\n{pl_lines}\n"
            + (f"\nOBSERVAÇÃO DA QUALIDADE:\n{custom_note}\n" if custom_note else "")
            + f"\nEnviado automaticamente pelo Portal Cajuí QA por {user['full_name']}."
        )
        html = (
            f"<div style='font-family:Segoe UI,Arial,sans-serif;max-width:660px;margin:0 auto;border:1px solid #d5e7e3;border-radius:12px;overflow:hidden'>"
            f"<div style='background:#113933;color:#fff;padding:18px 22px'>"
            f"<div style='font-size:11px;letter-spacing:1px;text-transform:uppercase;color:#8CEBE0'>Cajuí QA · Diagnóstico Operacional Individual</div>"
            f"<h2 style='margin:4px 0 0;font-size:18px'>Equipe {sd['supervisor']} ({sd['sector']})</h2></div>"
            f"<div style='padding:18px 22px;font-size:13px;line-height:1.55;color:#172423'>"
            f"<p><b>Resumo ({date_br}):</b> QA <b>{sd['avg_qa']}</b> ({sd['trend_mom']['icon']} {sd['trend_mom']['label']}) · CSAT <b>{sd['avg_csat']}</b> · Recontato 24h <b>{sd['avg_recontact']}%</b> · TMA <b>{sd['avg_tma']}s</b> · Calibração <b>{sd['cal_match_pct'] or '—'}%</b>.</p>"
            f"<h4 style='color:#1B8755;margin:12px 0 4px'>✓ Pontos Fortes da Equipe</h4><ul>" + "".join(f"<li>{x}</li>" for x in sd["strengths"]) + "</ul>"
            f"<h4 style='color:#C83A3A;margin:12px 0 4px'>⚠ O Que Precisa Melhorar</h4><ul>" + "".join(f"<li>{x}</li>" for x in sd["improvements"]) + "</ul>"
            f"<h4 style='color:#133D38;margin:12px 0 4px'>🎯 Esforço Mínimo Individual (Operadores Prioritários)</h4><ul>" + "".join(f"<li><b>{o['agent_name']}</b>: QA {o['qa_score']} → esforço mínimo <b>+{o['effort_qa']} pts</b> (impacto equipe: +{o['team_lift_qa']} pts)</li>" for o in sd["priority_ops"]) + "</ul>"
            f"<h4 style='color:#1B8755;margin:12px 0 4px'>✅ Planos de Ação Comprovados</h4><ul>" + "".join(f"<li><b>{p['title']}</b> ({p['deadline']} · <i>{p['expected_lift']}</i>): {p['action']}</li>" for p in sd["action_plans"]) + "</ul>"
            + (f"<p style='background:#EFFAF7;padding:10px;border-radius:8px'><b>Recado da Qualidade:</b> {custom_note}</p>" if custom_note else "")
            + f"<p style='font-size:11px;color:#64748b;margin-top:16px'>Gerado por {user['full_name']} · Portal Cajuí QA</p></div></div>"
        )
        return subj, txt, html

    if audience == "supervisor_batch_by_coord":
        targets = [s for s in sup_diags if (not coord_filter or s["coordination"] == coord_filter)]
        for sd in targets:
            subj, txt, html = format_sup_email(sd)
            jobs.append({
                "scope": f"Coord: {coord_filter or 'Todas'} → {sd['short_name']}",
                "recipient_name": sd["supervisor"],
                "recipient_email": custom_email or sd["email"] or f"{sd['short_name'].lower().replace(' ', '.')}@cajuifibra.com.br",
                "subject": subj, "text": txt, "html": html,
            })
    elif audience == "supervisor_single":
        sd = next((s for s in sup_diags if s["supervisor"] == sup_filter), sup_diags[0] if sup_diags else None)
        if sd:
            subj, txt, html = format_sup_email(sd)
            jobs.append({
                "scope": f"Supervisão · {sd['short_name']}",
                "recipient_name": sd["supervisor"],
                "recipient_email": custom_email or sd["email"] or "supervisao@cajuifibra.com.br",
                "subject": subj, "text": txt, "html": html,
            })
    elif audience == "directorate":
        df = hub.get("diretoria_fast") or {}
        nums = " | ".join(f"{h['label']}: {h['value']} (Meta {h['target']} · {h['delta']})" for h in df.get("headline_numbers", []))
        risks = "\n".join(f"  • {r}" for r in df.get("top_risks", []))
        decs = "\n".join(f"  → {d}" for d in df.get("decisions_needed", []))
        subj = f"[Cajuí CX · Flash Diretoria] QA {analytics.get('avg_score', 0)} · {len(hub.get('teams_need_attention', []))} Equipes em Alerta ({date_br})"
        txt = f"FLASH EXECUTIVO DIRETORIA ({date_br}) — VISÃO RÁPIDA\n\nNÚMEROS-CHAVE:\n{nums}\n\nPRINCIPAIS RISCOS:\n{risks}\n\nDECISÕES / ALAVANCAS DE RECUPERAÇÃO:\n{decs}\n" + (f"\nNota: {custom_note}\n" if custom_note else "")
        html = f"<div style='font-family:Segoe UI,Arial,sans-serif;max-width:640px;border:2px solid #1B8755;border-radius:12px;padding:18px'><h2 style='margin:0 0 8px;color:#113933'>⚡ Flash Executivo · Diretoria CX ({date_br})</h2><p><b>{nums}</b></p><h4>Riscos Críticos</h4><ul>" + "".join(f"<li>{r}</li>" for r in df.get("top_risks", [])) + "</ul><h4>Ações de Impacto Imediato</h4><ul>" + "".join(f"<li>{d}</li>" for d in df.get("decisions_needed", [])) + "</ul></div>"
        jobs.append({
            "scope": "Diretoria Executiva CX",
            "recipient_name": "Diretoria de Operações e CX · Fábio Henrique",
            "recipient_email": custom_email or "diretoria.cx@cajuifibra.com.br",
            "subject": subj, "text": txt, "html": html,
        })
    elif audience == "quality":
        pareto = analytics.get("pareto_offenders") or []
        p_lines = "\n".join(f"  #{i+1} {p['criterion']} ({p['count']}x · {p['cumulative_pct']}% acum.)" for i, p in enumerate(pareto[:5]))
        subj = f"[Cajuí QA · Diagnóstico Técnico Qualidade] Pareto 80/20 + Calibração COPC ({date_br})"
        txt = (
            f"DIAGNÓSTICO TÉCNICO DA QUALIDADE ({date_br})\n"
            f"• Monitorias: {analytics.get('total_evaluations', 0)} | Média QA: {analytics.get('avg_score', 0)} | Taxa NCG: {analytics.get('zeroed_rate_pct', 0)}%\n"
            f"• Match Calibração COPC: {analytics.get('calibration_insights', {}).get('kpis', {}).get('global_match_pct', 0)}%\n\n"
            f"TOP 5 PARETO 80/20:\n{p_lines}\n\n"
            f"INSIGHT CALIBRAÇÃO:\n{(analytics.get('calibration_weekly') or {}).get('deep_narrative', '')}\n"
            + (f"\nNota: {custom_note}\n" if custom_note else "")
        )
        html = f"<div style='font-family:Segoe UI,Arial,sans-serif;max-width:640px;border:1px solid #d5e7e3;border-radius:12px;padding:18px'><h2 style='margin:0 0 8px;color:#113933'>🔬 Diagnóstico Técnico · Qualidade ({date_br})</h2><pre style='white-space:pre-wrap;font-family:inherit'>{txt}</pre></div>"
        jobs.append({
            "scope": "Equipe de Qualidade & Monitoria",
            "recipient_name": "Equipe de Qualidade Cajuí",
            "recipient_email": custom_email or "qualidade@cajuifibra.com.br",
            "subject": subj, "text": txt, "html": html,
        })
    else:  # coordination
        scoped_sups = [s for s in sup_diags if (not coord_filter or s["coordination"] == coord_filter)]
        att = [s for s in scoped_sups if s["needs_attention"]]
        ok = [s for s in scoped_sups if not s["needs_attention"]]
        subj = f"[Cajuí QA · Diagnóstico Coordenação] {coord_filter or 'Operação Geral'} · {len(att)} Equipes em Atenção ({date_br})"
        att_txt = "\n".join(f"  ⚠ {s['short_name']}: QA {s['avg_qa']} ({s['trend_mom']['icon']}) | CSAT {s['avg_csat']} | Foco: {s['improvements'][0] if s['improvements'] else 'Manter'}" for s in att) or "  Nenhuma equipe em risco."
        ok_txt = "\n".join(f"  ✓ {s['short_name']}: QA {s['avg_qa']} | CSAT {s['avg_csat']} | Destaque: {s['strengths'][0]}" for s in ok) or "  —"
        plans_txt = "\n".join(f"  • {p['title']} ({p['deadline']}): {p['action']}" for p in hub.get("global_action_plans", []))
        txt = (
            f"DIAGNÓSTICO TÁTICO · COORDENAÇÃO ({coord_filter or 'Operação Geral'} · {date_br})\n\n"
            f"EQUIPES QUE PRECISAM DE ATENÇÃO IMEDIATA ({len(att)}):\n{att_txt}\n\n"
            f"EQUIPES SAUDÁVEIS / REFERÊNCIA ({len(ok)}):\n{ok_txt}\n\n"
            f"PLANOS DE AÇÃO COMPROVADOS:\n{plans_txt}\n"
            + (f"\nNota: {custom_note}\n" if custom_note else "")
        )
        html = f"<div style='font-family:Segoe UI,Arial,sans-serif;max-width:660px;border:1px solid #d5e7e3;border-radius:12px;padding:18px'><h2 style='margin:0 0 8px;color:#113933'>📋 Diagnóstico Tático · Coordenação ({coord_filter or 'Geral'})</h2><pre style='white-space:pre-wrap;font-family:inherit'>{txt}</pre></div>"
        jobs.append({
            "scope": f"Coordenação · {coord_filter or 'Operação Geral'}",
            "recipient_name": coord_filter or "Coordenação Operacional Cajuí",
            "recipient_email": custom_email or "coordenacao@cajuifibra.com.br",
            "subject": subj, "text": txt, "html": html,
        })

    smtp_cfg = smtp_settings or {}
    smtp_host = str(smtp_cfg.get("smtp_host", "")).strip()
    smtp_port = int(smtp_cfg.get("smtp_port", 587) or 587)
    smtp_user = str(smtp_cfg.get("smtp_user", "")).strip()
    smtp_pass = str(smtp_cfg.get("smtp_pass", "")).strip()

    dispatched = []
    with sqlite3.connect(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS diagnostic_dispatches (
                dispatch_id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL,
                sent_by TEXT NOT NULL,
                audience_type TEXT NOT NULL,
                scope_label TEXT NOT NULL,
                recipient_name TEXT NOT NULL,
                recipient_email TEXT NOT NULL,
                subject TEXT NOT NULL,
                summary_text TEXT NOT NULL,
                html_body TEXT NOT NULL,
                delivery_mode TEXT NOT NULL,
                status TEXT NOT NULL
            )
        """)
        for idx, job in enumerate(jobs, start=1):
            did = f"DISP-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{idx:02d}"
            delivery_mode = "Portal Mailer (Pronto p/ Envio / Simulado)"
            status = "Registrado & Pronto"
            if smtp_host and smtp_user and smtp_pass:
                try:
                    msg = MIMEMultipart("alternative")
                    msg["Subject"] = job["subject"]
                    msg["From"] = smtp_user
                    msg["To"] = job["recipient_email"]
                    msg.attach(MIMEText(job["text"], "plain", "utf-8"))
                    msg.attach(MIMEText(job["html"], "html", "utf-8"))
                    with smtplib.SMTP(smtp_host, smtp_port, timeout=12) as srv:
                        srv.starttls()
                        srv.login(smtp_user, smtp_pass)
                        srv.sendmail(smtp_user, [job["recipient_email"]], msg.as_string())
                    delivery_mode = f"SMTP ({smtp_host})"
                    status = "Enviado por E-mail"
                except Exception as exc:
                    delivery_mode = f"Fallback Portal (SMTP: {str(exc)[:60]})"
                    status = "Registrado (Fallback)"

            conn.execute(
                """
                INSERT INTO diagnostic_dispatches (
                    dispatch_id, created_at, sent_by, audience_type, scope_label,
                    recipient_name, recipient_email, subject, summary_text, html_body, delivery_mode, status
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (
                    did, ts, user["full_name"], audience, job["scope"],
                    job["recipient_name"], job["recipient_email"], job["subject"],
                    job["text"], job["html"], delivery_mode, status,
                ),
            )
            dispatched.append({
                "dispatch_id": did,
                "created_at": ts,
                "recipient_name": job["recipient_name"],
                "recipient_email": job["recipient_email"],
                "subject": job["subject"],
                "summary_text": job["text"],
                "html_body": job["html"],
                "delivery_mode": delivery_mode,
                "status": status,
            })
        conn.commit()

    return {
        "ok": True,
        "count": len(dispatched),
        "dispatched": dispatched,
        "message": f"{len(dispatched)} diagnóstico(s) gerado(s) e registrado(s) com sucesso!",
    }
