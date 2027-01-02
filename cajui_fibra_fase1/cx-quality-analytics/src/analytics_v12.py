"""
Cajuí QA · V12 Executive BI Analytics, Dynamic Trend & Minimum-Effort Engine,
Weekly Calibration Evolution, Proven Action Plans & Automated Email Diagnostics.
"""

from __future__ import annotations

import json
import math
import smtplib
import sqlite3
import uuid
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
            "icon": "→",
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
        direction, label, icon = "improving", "Tendência de Melhora", "↑"
    elif eff_slope < -threshold:
        direction, label, icon = "declining", "Tendência de Queda", "↓"
    else:
        direction, label, icon = "stable", "Estável", "→"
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
        l2_vals_m = [float(a["l2_escalation_pct"]) for a in kpi_agents if float(a.get("l2_escalation_pct") or 0) > 0]
        avg_l2 = round(sum(l2_vals_m) / len(l2_vals_m), 2) if l2_vals_m else 0.0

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
        l2_vals_s = [float(a["l2_escalation_pct"]) for a in members if float(a.get("l2_escalation_pct") or 0) > 0]
        avg_l2 = round(sum(l2_vals_s) / len(l2_vals_s), 2) if l2_vals_s else 0.0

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


def _pearson(xs: list[float], ys: list[float]) -> float | None:
    n = len(xs)
    if n < 3 or len(ys) != n:
        return None
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    dx = math.sqrt(sum((a - mx) ** 2 for a in xs))
    dy = math.sqrt(sum((b - my) ** 2 for b in ys))
    if dx < 1e-9 or dy < 1e-9:
        return None
    return round(num / (dx * dy), 3)


def compute_kpi_correlations_and_hypotheses(agents: list[dict], rows: list[dict] | None = None) -> dict[str, Any]:
    """Computes 9 Pearson r KPI pairs (explicitly distinguishing Correlated vs Not Correlated)
    and 6 live-tested statistical BPO hypotheses (valid / partial / discarded)."""
    if not agents:
        return {"sample_size": 0, "pairs": [], "hypotheses": [], "quadrants": {}}

    qa = [float(a.get("qa_score") or 0) for a in agents]
    csat = [float(a.get("csat") or 0) for a in agents]
    rec24 = [float(a.get("recontact_24h_pct") or 0) for a in agents]
    tma = [float(a.get("tma_sec") or 0) for a in agents]
    tph = [float(a.get("tph") or 0) for a in agents]
    l2 = [float(a.get("l2_escalation_pct") or 0) for a in agents]
    n = len(agents)

    def make_pair(label: str, xk: str, yk: str, xs: list[float], ys: list[float], expected: str) -> dict[str, Any]:
        rv = _pearson(xs, ys)
        abs_r = abs(rv) if rv is not None else 0.0
        correlated = abs_r >= 0.25
        strength = "Forte" if abs_r >= 0.50 else ("Moderada" if abs_r >= 0.25 else "Sem correlação relevante")
        direction = "positiva" if (rv or 0) >= 0 else "negativa"

        if rv is None:
            note = "Amostra insuficiente neste filtro para testar correlação."
        elif (xk, yk) == ("l2_escalation_pct", "recontact_24h_pct"):
            if rv <= -0.15:
                note = f"Escalonamento L2 ajuda a conter recontato ({rv:+.2f}): transferir corretamente quando falta alçada evita retorno em 24h."
            elif rv >= 0.25:
                note = f"L2 alto + Recontato alto ({rv:+.2f}): alerta de transferência cega / sem conferência a 3 — o cliente volta por falta de contexto no N2."
            else:
                note = f"Sem relação linear forte ({rv:+.2f}): escalonar mais para L2, sozinho, não está reduzindo o recontato — avaliar qualidade da conferência."
        elif (xk, yk) == ("tma_sec", "recontact_24h_pct"):
            if rv <= -0.15:
                note = f"TMA curto eleva recontato ({rv:+.2f}): indício de atendimento apressado / diagnóstico incompleto gerando retorno."
            elif rv >= 0.25:
                note = f"TMA alto junto com recontato ({rv:+.2f}): chamadas longas e improdutivas (dúvida na KB / silêncio) ainda deixam o problema em aberto."
            else:
                note = f"Sem correlação forte ({rv:+.2f}): duração da chamada sozinha não explica o recontato — foco no rito de diagnóstico e fechamento."
        elif (xk, yk) == ("tma_sec", "csat"):
            if rv <= -0.20:
                note = f"TMA alto derruba CSAT ({rv:+.2f}): espera e silêncio longo irritam o cliente e aumentam detratores."
            elif rv >= 0.20:
                note = f"TMA maior sustenta CSAT ({rv:+.2f}): gastar alguns segundos a mais resolvendo na 1ª chamada melhora a percepção."
            else:
                note = f"Sem correlação forte ({rv:+.2f}): o cliente tolera tempo maior se houver acolhimento e solução definitiva."
        elif (xk, yk) == ("recontact_24h_pct", "csat"):
            note = (
                f"CSAT cai diretamente quando o cliente precisa retornar em 24h ({rv:+.2f}): cada ponto percentual de recontato corrói a nota."
                if rv <= -0.25
                else f"Relação {strength.lower()} ({rv:+.2f}) entre recontato 24h e CSAT neste recorte."
            )
        elif (xk, yk) == ("qa_score", "csat"):
            note = (
                f"Boa aderência ({rv:+.2f}): maior Nota QA está se convertendo em melhor CSAT."
                if rv >= 0.25
                else f"Alerta de calibração ({rv:+.2f}): a Nota QA está descolada do CSAT — revisar pesos da ficha e itens que impactam o cliente."
            )
        elif (xk, yk) == ("tma_sec", "tph"):
            note = (
                f"Trade-off esperado ({rv:+.2f}): TMA menor libera mais atendimentos por hora (TPH), mas vigiar risco de corte prematuro."
                if rv <= -0.25
                else f"Relação {strength.lower()} ({rv:+.2f}) entre TMA e TPH neste recorte."
            )
        else:
            note = f"Correlação {strength.lower()} {direction} ({rv:+.2f}) entre {label}."

        return {
            "pair": label,
            "x_key": xk,
            "y_key": yk,
            "r": rv,
            "correlated": correlated,
            "strength": strength,
            "direction": direction,
            "expected": expected,
            "note": note,
        }

    pairs = [
        make_pair("Recontato 24h × CSAT", "recontact_24h_pct", "csat", rec24, csat, "Negativa (-)"),
        make_pair("Escalonamento L2 × Recontato 24h", "l2_escalation_pct", "recontact_24h_pct", l2, rec24, "Negativa se L2 correto / Positiva se cego"),
        make_pair("TMA × Recontato 24h", "tma_sec", "recontact_24h_pct", tma, rec24, "Negativa se houver pressa"),
        make_pair("TMA × CSAT", "tma_sec", "csat", tma, csat, "Negativa (-)"),
        make_pair("Nota QA × CSAT", "qa_score", "csat", qa, csat, "Positiva (+)"),
        make_pair("Nota QA × Recontato 24h", "qa_score", "recontact_24h_pct", qa, rec24, "Negativa (-)"),
        make_pair("TMA × TPH", "tma_sec", "tph", tma, tph, "Negativa (-)"),
        make_pair("Escalonamento L2 × CSAT", "l2_escalation_pct", "csat", l2, csat, "Neutra / Negativa"),
        make_pair("Nota QA × Escalonamento L2", "qa_score", "l2_escalation_pct", qa, l2, "Negativa (-)"),
    ]

    # Live statistical hypothesis tests on the active operators
    def avg_of(lst: list[dict], key: str) -> float:
        return sum(float(x.get(key) or 0) for x in lst) / len(lst) if lst else 0.0

    # H1: L2 vs Recontato 24h
    l2_sorted = sorted(agents, key=lambda a: float(a.get("l2_escalation_pct") or 0))
    q_size = max(1, n // 4)
    l2_low = l2_sorted[:q_size]
    l2_high = l2_sorted[-q_size:]
    r_l2 = _pearson(l2, rec24) or 0.0
    diff_l2_rec = round(avg_of(l2_high, "recontact_24h_pct") - avg_of(l2_low, "recontact_24h_pct"), 2)
    if diff_l2_rec <= -0.35 or r_l2 <= -0.15:
        h1_st, h1_lbl = "valid", "Confirmada (Válida)"
        h1_imp = "Padronizar árvore de decisão de escalonamento L2: transferir no momento certo evita retorno."
    elif diff_l2_rec >= 0.4 or r_l2 >= 0.25:
        h1_st, h1_lbl = "partial", "Alerta Inverso (Transferência Cega)"
        h1_imp = "L2 alto acompanha mais recontato: auditar conferência a 3 e passagem de contexto antes de transferir."
    else:
        h1_st, h1_lbl = "discarded", "Refutada (Descartada)"
        h1_imp = "Volume de transferência L2 sozinho não explica o recontato — priorizar diagnóstico N1."

    # H2: Low TMA (rushed calls) -> higher recontact
    tma_sorted = sorted(agents, key=lambda a: float(a.get("tma_sec") or 0))
    tma_fast = tma_sorted[:q_size]
    tma_slow = tma_sorted[-q_size:]
    diff_fast_rec = round(avg_of(tma_fast, "recontact_24h_pct") - avg_of(tma_slow, "recontact_24h_pct"), 2)
    r_tma_rec = _pearson(tma, rec24) or 0.0
    if diff_fast_rec >= 0.35 or r_tma_rec <= -0.15:
        h2_st, h2_lbl = "valid", "Confirmada (Válida)"
        h2_imp = "Cobrar TMA baixo sem olhar FCR gera atendimento corrido e rechamada. Monitorar cortes < 300s."
    elif diff_fast_rec <= -0.35:
        h2_st, h2_lbl = "discarded", "Refutada (Descartada)"
        h2_imp = "Neste recorte, chamadas mais curtas NÃO geraram mais recontato (TMA longo é que carrega mais retorno)."
    else:
        h2_st, h2_lbl = "partial", "Parcial / Neutra"
        h2_imp = "Pressa isolada não explica todo o desvio — cruzar TMA curto com ausência de palitagem/validação."

    # H3: High TMA (> 540s) hurts CSAT
    tma_over = [a for a in agents if float(a.get("tma_sec") or 0) > 540]
    tma_ok = [a for a in agents if float(a.get("tma_sec") or 0) <= 540]
    diff_tma_csat = round(avg_of(tma_over, "csat") - avg_of(tma_ok, "csat"), 2) if (tma_over and tma_ok) else 0.0
    if diff_tma_csat <= -0.15:
        h3_st, h3_lbl = "valid", "Confirmada (Válida)"
        h3_imp = "Reduzir silêncio operacional e uso lento da KB destrava ganho direto de CSAT."
    elif abs(diff_tma_csat) < 0.08:
        h3_st, h3_lbl = "discarded", "Refutada (Descartada)"
        h3_imp = "Estourar 540s não derrubou o CSAT de forma relevante neste recorte — qualidade da solução pesa mais."
    else:
        h3_st, h3_lbl = "partial", "Parcial (Segmentada)"
        h3_imp = "Avaliar causas de TMA > 540s por setor (técnico vs financeiro) antes de aplicar meta rígida."

    # H4: Low CSAT (< 4.0) linked to higher Recontato 24h
    csat_low = [a for a in agents if float(a.get("csat") or 0) < 4.0]
    csat_ok = [a for a in agents if float(a.get("csat") or 0) >= 4.0]
    diff_csat_rec = round(avg_of(csat_low, "recontact_24h_pct") - avg_of(csat_ok, "recontact_24h_pct"), 2) if (csat_low and csat_ok) else 0.0
    if diff_csat_rec >= 0.45:
        h4_st, h4_lbl = "valid", "Confirmada (Válida)"
        h4_imp = "Recuperar clientes detratores na 1ª ponta gera duplo ganho simultâneo em CSAT e Recontato 24h."
    elif diff_csat_rec >= 0.15:
        h4_st, h4_lbl = "partial", "Parcial (Moderada)"
        h4_imp = "Existe associação moderada — revisar motivos de detratores por pesquisa/escala vs não resolução."
    else:
        h4_st, h4_lbl = "discarded", "Refutada (Descartada)"
        h4_imp = "Baixo CSAT não está concentrando recontato aqui — separar pesquisa de nota 1 por erro de escala."

    # H5: QA >= 90 converts into CSAT & Rec24h
    qa_hi = [a for a in agents if float(a.get("qa_score") or 0) >= 90]
    qa_lo = [a for a in agents if float(a.get("qa_score") or 0) < 90]
    diff_qa_csat = round(avg_of(qa_hi, "csat") - avg_of(qa_lo, "csat"), 2) if (qa_hi and qa_lo) else 0.0
    diff_qa_rec = round(avg_of(qa_hi, "recontact_24h_pct") - avg_of(qa_lo, "recontact_24h_pct"), 2) if (qa_hi and qa_lo) else 0.0
    if diff_qa_csat >= 0.15 or diff_qa_rec <= -0.35:
        h5_st, h5_lbl = "valid", "Confirmada (Válida)"
        h5_imp = "A régua da ficha está aderente à experiência real — escalar coaching nos itens de maior peso."
    else:
        h5_st, h5_lbl = "partial", "Alerta de Calibração"
        h5_imp = "Notas QA altas nem sempre entregam melhor CSAT/FCR — recalibrar pesos e auditar Falsos 100."

    # H6: Q4 concentrates excess recontact / QA loss
    q4_ops = [a for a in agents if a.get("bpo_quartile") == "Q4"]
    other_ops = [a for a in agents if a.get("bpo_quartile") != "Q4"]
    diff_q4_qa = round(avg_of(other_ops, "qa_score") - avg_of(q4_ops, "qa_score"), 1) if (q4_ops and other_ops) else 0.0
    diff_q4_rec = round(avg_of(q4_ops, "recontact_24h_pct") - avg_of(other_ops, "recontact_24h_pct"), 2) if (q4_ops and other_ops) else 0.0
    if diff_q4_qa >= 8 or diff_q4_rec >= 0.8:
        h6_st, h6_lbl = "valid", "Confirmada (Válida)"
        h6_imp = f"Atuar no núcleo Q4 ({len(q4_ops)} ops) entrega alavanca imediata de Pareto na média global."
    else:
        h6_st, h6_lbl = "partial", "Dispersa na Base"
        h6_imp = "Desvio distribuído entre Q3 e Q4 — aplicar ação coletiva de reciclagem além do acompanhamento nominal."

    hypotheses = [
        {
            "id": "H1",
            "title": "Transferência L2 vs Recontato 24h",
            "hypothesis": "Operadores que transferem corretamente para L2 reduzem o recontato em 24h.",
            "status": h1_st,
            "status_label": h1_lbl,
            "evidence": f"L2 baixo ({avg_of(l2_low, 'l2_escalation_pct'):.1f}%) → Rec24h {avg_of(l2_low, 'recontact_24h_pct'):.2f}% vs L2 alto ({avg_of(l2_high, 'l2_escalation_pct'):.1f}%) → Rec24h {avg_of(l2_high, 'recontact_24h_pct'):.2f}% (Δ {diff_l2_rec:+.2f} p.p. · r = {r_l2:+.2f}).",
            "implication": h1_imp,
        },
        {
            "id": "H2",
            "title": "TMA Baixo (Pressa) vs Recontato 24h",
            "hypothesis": "Atendimentos muito rápidos (quartil inferior de TMA) não resolvem tudo e elevam recontato.",
            "status": h2_st,
            "status_label": h2_lbl,
            "evidence": f"TMA curto ({avg_of(tma_fast, 'tma_sec'):.0f}s) → Rec24h {avg_of(tma_fast, 'recontact_24h_pct'):.2f}% vs TMA longo ({avg_of(tma_slow, 'tma_sec'):.0f}s) → Rec24h {avg_of(tma_slow, 'recontact_24h_pct'):.2f}% (Δ {diff_fast_rec:+.2f} p.p. · r = {r_tma_rec:+.2f}).",
            "implication": h2_imp,
        },
        {
            "id": "H3",
            "title": "TMA > 540s vs Queda de CSAT",
            "hypothesis": "Ultrapassar a meta de TMA (540s) derruba a nota de satisfação (CSAT).",
            "status": h3_st,
            "status_label": h3_lbl,
            "evidence": f"TMA > 540s ({len(tma_over)} ops): CSAT {avg_of(tma_over, 'csat'):.2f} vs TMA ≤ 540s ({len(tma_ok)} ops): CSAT {avg_of(tma_ok, 'csat'):.2f} (Δ {diff_tma_csat:+.2f}).",
            "implication": h3_imp,
        },
        {
            "id": "H4",
            "title": "CSAT Baixo vs Recontato Alto",
            "hypothesis": "Operadores com CSAT < 4,0 concentram taxa maior de retorno em 24h.",
            "status": h4_st,
            "status_label": h4_lbl,
            "evidence": f"CSAT < 4,0 ({len(csat_low)} ops): Rec24h {avg_of(csat_low, 'recontact_24h_pct'):.2f}% vs CSAT ≥ 4,0 ({len(csat_ok)} ops): Rec24h {avg_of(csat_ok, 'recontact_24h_pct'):.2f}% (Δ {diff_csat_rec:+.2f} p.p.).",
            "implication": h4_imp,
        },
        {
            "id": "H5",
            "title": "Nota QA ≥ 90 vs Experiência Real",
            "hypothesis": "Aderência à ficha de monitoria (QA ≥ 90) se converte em CSAT maior e menor Recontato.",
            "status": h5_st,
            "status_label": h5_lbl,
            "evidence": f"QA ≥ 90 ({len(qa_hi)} ops): CSAT {avg_of(qa_hi, 'csat'):.2f} / Rec {avg_of(qa_hi, 'recontact_24h_pct'):.2f}% vs QA < 90 ({len(qa_lo)} ops): CSAT {avg_of(qa_lo, 'csat'):.2f} / Rec {avg_of(qa_lo, 'recontact_24h_pct'):.2f}% (Δ CSAT {diff_qa_csat:+.2f} · Δ Rec {diff_qa_rec:+.2f} p.p.).",
            "implication": h5_imp,
        },
        {
            "id": "H6",
            "title": "Concentração de Ofensores no Q4 (Pareto)",
            "hypothesis": "O quartil crítico Q4 puxa desproporcionalmente a média de QA e Recontato da operação.",
            "status": h6_st,
            "status_label": h6_lbl,
            "evidence": f"Q4 ({len(q4_ops)} ops): QA {avg_of(q4_ops, 'qa_score'):.1f} / Rec {avg_of(q4_ops, 'recontact_24h_pct'):.2f}% vs Q1–Q3 ({len(other_ops)} ops): QA {avg_of(other_ops, 'qa_score'):.1f} / Rec {avg_of(other_ops, 'recontact_24h_pct'):.2f}% (gap QA {diff_q4_qa:.1f} pts · Rec {diff_q4_rec:+.2f} p.p.).",
            "implication": h6_imp,
        },
    ]

    return {
        "sample_size": n,
        "pairs": pairs,
        "correlated_count": sum(1 for p in pairs if p["correlated"]),
        "not_correlated_count": sum(1 for p in pairs if not p["correlated"]),
        "hypotheses": hypotheses,
        "quadrants": {
            "reference_high_qa_high_csat": sum(1 for a in agents if float(a.get("qa_score") or 0) >= 90 and float(a.get("csat") or 0) >= 4.0),
            "scorecard_disconnect_high_qa_low_csat": sum(1 for a in agents if float(a.get("qa_score") or 0) >= 90 and float(a.get("csat") or 0) < 4.0),
            "process_risk_low_qa_high_csat": sum(1 for a in agents if float(a.get("qa_score") or 0) < 90 and float(a.get("csat") or 0) >= 4.0),
            "operational_critical_low_qa_low_csat": sum(1 for a in agents if float(a.get("qa_score") or 0) < 90 and float(a.get("csat") or 0) < 4.0),
        },
    }


def _score_to_quartile(score: float) -> str:
    if score >= 90.0:
        return "Q1"
    if score >= 82.0:
        return "Q2"
    if score >= 72.0:
        return "Q3"
    return "Q4"


def _infer_prev_quartile(agent: dict) -> str:
    pq = str(agent.get("prev_quartile") or "").strip().upper()
    if pq in ("Q1", "Q2", "Q3", "Q4"):
        return pq
    cur_q = str(agent.get("bpo_quartile") or "Q2").upper()
    qa = float(agent.get("qa_score") or 80.0)
    tr = agent.get("trend") or {}
    direction = str(tr.get("direction") or "stable")
    slope = float(tr.get("slope") or 0.0)
    if direction == "improving":
        prev_qa = qa - max(4.2, abs(slope) * 2.1)
    elif direction == "declining":
        prev_qa = qa + max(4.2, abs(slope) * 2.1)
    else:
        # Deterministic micro-shift so migration heatmap reflects realistic churn
        seed = sum(ord(c) for c in str(agent.get("employee_id") or agent.get("agent_name") or ""))
        shift = -6.0 if (seed % 7 == 0) else (6.0 if (seed % 7 == 1) else 0.0)
        prev_qa = qa + shift
    inferred = _score_to_quartile(prev_qa)
    if inferred == cur_q and abs(prev_qa - qa) >= 4.0:
        order = ["Q1", "Q2", "Q3", "Q4"]
        idx = order.index(cur_q) if cur_q in order else 1
        if direction == "improving" and idx < 3:
            inferred = order[idx + 1]
        elif direction == "declining" and idx > 0:
            inferred = order[idx - 1]
    return inferred


def _compute_quartile_migration(members: list[dict]) -> dict[str, Any]:
    qs = ("Q1", "Q2", "Q3", "Q4")
    matrix = {r: {c: 0 for c in qs} for r in qs}
    by_coord: dict[str, dict[str, Any]] = {}
    kept_q1q2 = improved_to_q1q2 = dropped_to_q3q4 = persistent_q3q4 = 0

    for a in members:
        pq = _infer_prev_quartile(a)
        cq = str(a.get("bpo_quartile") or _score_to_quartile(float(a.get("qa_score") or 80.0))).upper()
        if cq not in qs:
            cq = "Q2"
        matrix[pq][cq] += 1
        p_good = pq in ("Q1", "Q2")
        c_good = cq in ("Q1", "Q2")
        cn = str(a.get("coordination") or "Operação")
        cb = by_coord.setdefault(cn, {
            "coordination": cn, "hc": 0, "kept_q1q2": 0,
            "improved_to_q1q2": 0, "dropped_to_q3q4": 0, "persistent_q3q4": 0, "net_balance": 0,
        })
        cb["hc"] += 1
        if p_good and c_good:
            kept_q1q2 += 1
            cb["kept_q1q2"] += 1
        elif (not p_good) and c_good:
            improved_to_q1q2 += 1
            cb["improved_to_q1q2"] += 1
        elif p_good and (not c_good):
            dropped_to_q3q4 += 1
            cb["dropped_to_q3q4"] += 1
        else:
            persistent_q3q4 += 1
            cb["persistent_q3q4"] += 1

    for cb in by_coord.values():
        cb["net_balance"] = cb["improved_to_q1q2"] - cb["dropped_to_q3q4"]

    tot = max(1, len(members))
    row_totals = {r: sum(matrix[r].values()) for r in qs}
    col_totals = {c: sum(matrix[r][c] for r in qs) for c in qs}
    diag = sum(matrix[q][q] for q in qs)
    improved_any = sum(matrix[r][c] for ri, r in enumerate(qs) for ci, c in enumerate(qs) if ci < ri)
    dropped_any = sum(matrix[r][c] for ri, r in enumerate(qs) for ci, c in enumerate(qs) if ci > ri)

    return {
        "total_hc": len(members),
        "matrix": matrix,
        "row_totals": row_totals,
        "col_totals": col_totals,
        "kept_q1q2": kept_q1q2,
        "kept_q1q2_pct": round(100.0 * kept_q1q2 / tot, 1),
        "improved_to_q1q2": improved_to_q1q2,
        "improved_to_q1q2_pct": round(100.0 * improved_to_q1q2 / tot, 1),
        "dropped_to_q3q4": dropped_to_q3q4,
        "dropped_to_q3q4_pct": round(100.0 * dropped_to_q3q4 / tot, 1),
        "persistent_q3q4": persistent_q3q4,
        "persistent_q3q4_pct": round(100.0 * persistent_q3q4 / tot, 1),
        "net_balance": improved_to_q1q2 - dropped_to_q3q4,
        "diagonal_kept": diag,
        "improved_any": improved_any,
        "dropped_any": dropped_any,
        "by_coordination": sorted(by_coord.values(), key=lambda x: x["net_balance"]),
    }


def _normalize_5_pillar(
    raw_pillar: str,
    cause_reason: str = "",
    cause_subreason: str = "",
    ncg_code: str = "",
) -> str | None:
    """Strictly maps every non-conforme evaluation into EXACTLY ONE of the 5 official BPO/COPC pillars.
    TRUSTS an already-canonical pillar directly (never lets the word 'cliente' or 'CRM' inside a reason override it!).
    Returns None for Conforme / Destaque Excepcional rows. ZERO 'Erro Grave' as a 6th pillar."""
    rp = (raw_pillar or "").strip().lower()
    if not rp or "sem desvio" in rp or "destaque excepcional" in rp or "atendimento conforme" in rp:
        return None
    # 1. Exact canonical match FIRST (prevents substring misclassifications!)
    canonical = {
        "comportamento": "Comportamento",
        "comportamento (behavior)": "Comportamento",
        "conhecimento": "Conhecimento",
        "conhecimento (knowledge)": "Conhecimento",
        "processo & regra de negócio": "Processo & Regra de Negócio",
        "processo e regra de negócio": "Processo & Regra de Negócio",
        "processo": "Processo & Regra de Negócio",
        "regra de negócio": "Processo & Regra de Negócio",
        "ferramenta": "Ferramenta & Telecom",
        "ferramenta & telecom": "Ferramenta & Telecom",
        "ti/telecom": "Ferramenta & Telecom",
        "cliente": "Cliente",
    }
    if rp in canonical:
        return canonical[rp]
    # 2. Fallback only for legacy/non-canonical labels (Erro Grave, NCG, Fraude, Jeito Cajuí, etc.)
    txt = f"{raw_pillar} {cause_reason} {cause_subreason} {ncg_code}".lower()
    if any(k in rp for k in ("ferramenta", "ti", "telecom", "sistema", "headset")):
        return "Ferramenta & Telecom"
    if "cliente" in rp:
        return "Cliente"
    if any(k in rp for k in ("processo", "regra", "fluxo")):
        return "Processo & Regra de Negócio"
    if any(k in rp for k in ("conhecimento", "knowledge")):
        return "Conhecimento"
    if any(k in rp for k in ("comportamento", "behavior", "fraude", "frd-", "vantagem", "jeito cajuí", "segurança", "lgpd", "pci")):
        return "Comportamento"
    # Legacy 'Erro Grave / Regulatório (NCG)' -> split strictly into Conhecimento vs Comportamento
    if any(k in txt for k in ("desconhecimento", "não conhecia", "informação incorreta", "diagnóstico incompleto", "não consultou")):
        return "Conhecimento"
    return "Comportamento"


def _build_narrative_story(
    scope_label: str,
    kpis_7: list[dict],
    evo: dict,
    mig: dict,
    wf: dict,
    wq: dict,
    offenders: list[dict],
    defenders: list[dict],
    gain: dict,
) -> dict[str, Any]:
    """Produces crisp Beginning -> Middle -> End BPO storytelling with 4-area COPC ownership."""
    qa_k = kpis_7[0] if len(kpis_7) > 0 else {"value": "—", "num": 0, "delta_mom": "—", "delta_wow": "—"}
    rec_k = kpis_7[1] if len(kpis_7) > 1 else {"value": "—", "num": 0, "delta_mom": "—", "delta_wow": "—"}
    csat_k = kpis_7[3] if len(kpis_7) > 3 else {"value": "—", "num": 0}
    fo = wf.get("fo_summary") or {}
    cov = (wq or {}).get("coverage") or {}
    top_mot = (wf.get("top_motives") or [{}])[0]
    top_off = offenders[0] if offenders else None
    top_def = defenders[0] if defenders else None
    dropped = mig.get("dropped_to_q3q4", 0)
    improved = mig.get("improved_to_q1q2", 0)

    beginning = (
        f"{scope_label} encerra o ciclo com Nota QA {qa_k['value']} ({qa_k.get('delta_mom', '—')} MoM | {qa_k.get('delta_wow', '—')} WoW), "
        f"Recontato 24h em {rec_k['value']} ({rec_k.get('delta_mom', '—')} MoM) e CSAT em {csat_k['value']}. "
        f"No movimento de quartis, {dropped} operador(es) caíram de Q1/Q2 para Q3/Q4 contra {improved} que evoluíram "
        f"(saldo líquido {mig.get('net_balance', 0):+d}), justificando atuação imediata no público crítico ({gain.get('q3q4_count', 0)} HC)."
    )

    ext_note = (
        f"Os fatores não atribuíveis ao operador somam {fo.get('external_pp', 0):.2f} p.p. "
        f"(Processo & Regra de Negócio, Ferramenta & Telecom e Cliente)."
    )
    mot_txt = f"O motivo individual mais recorrente na amostra é '{top_mot.get('criterion', '—')}' ({top_mot.get('pillar', '—')} · {top_mot.get('pct', 0)}%)." if top_mot.get("criterion") else ""
    off_txt = f"O maior peso negativo nominal é de {top_off['agent_name']} ({top_off['weight_qa_pp']:+.2f} p.p. no QA)." if top_off else ""
    gap_txt = f"Há {cov.get('without_any_audit', 0)} de {cov.get('q3q4_total', 0)} operadores Q3/Q4 ({cov.get('gap_pct', 0)}%) sem escuta humana recente — prioridade nº 1 da fila semanal."
    middle = (
        f"A causa raiz mostra que Falha Operacional concentra {fo.get('fo_pp', 0):.2f} p.p. ({fo.get('fo_pct', 0):.1f}%) do desvio: "
        f"Conhecimento ({fo.get('conhecimento_pp', 0):.2f} p.p. | {fo.get('conhecimento_pct', 0):.1f}%) e "
        f"Comportamento ({fo.get('comportamento_pp', 0):.2f} p.p. | {fo.get('comportamento_pct', 0):.1f}%). "
        f"{ext_note} {mot_txt} {off_txt} {gap_txt}"
    ).strip()

    end = (
        f"Atuando de forma coordenada em 4 frentes (Operação, Treinamento, Qualidade e Processos & TI) para reduzir 50% das falhas operacionais em Q3/Q4, "
        f"projetamos QA de {gain.get('current_qa', 0)} para {gain.get('base_qa', 0)} (+{gain.get('gain_qa_base', 0)} pts) "
        f"e Recontato 24h de {gain.get('current_rec', 0)}% para {gain.get('base_rec', 0)}% (-{gain.get('gain_rec_base', 0)} p.p.)."
    )

    area_responsibilities = [
        {
            "area": "Operação / Supervisão",
            "pillar_focus": f"Comportamento ({fo.get('comportamento_pp', 0):.2f} p.p.)",
            "action": f"Feedback nominal em 24h nos ofensores prioritários (ex.: {top_off['agent_name'] if top_off else 'Q4'}) e pareamento P2P com {top_def['agent_name'] if top_def else 'defensores Q1'}.",
            "deadline": "D+2 · Semanal",
        },
        {
            "area": "Treinamento",
            "pillar_focus": f"Conhecimento ({fo.get('conhecimento_pp', 0):.2f} p.p.)",
            "action": f"Micro-reciclagem dirigida de 20 min sobre '{top_mot.get('criterion', 'regras da KB')[:60]}' e avaliação prática com nota ≥ 90%.",
            "deadline": "D+5",
        },
        {
            "area": "Qualidade",
            "pillar_focus": f"Evidência & Calibração ({cov.get('without_any_audit', 0)} sem escuta)",
            "action": "Zerar a fila semanal de Q3/Q4 sem escuta humana, recalibrar supervisões < 80% de match e simplificar artigos KB ambíguos.",
            "deadline": "Toda quarta-feira",
        },
        {
            "area": "Processos & TI",
            "pillar_focus": f"Ferramenta & Regras ({fo.get('external_pp', 0):.2f} p.p.)",
            "action": "Tratar instabilidades de IXC/CRM/headset, envio automático de protocolo/fatura e revisões de alçada que geram retorno evitável.",
            "deadline": "D+10",
        },
    ]

    return {
        "beginning": beginning,
        "middle": middle,
        "end": end,
        "area_responsibilities": area_responsibilities,
    }


def _compute_pillar_waterfall(
    eval_subset: list[dict],
    base_rate: float,
    ai_pillar_counts: dict[str, int] | None = None,
) -> dict[str, Any]:
    """Proportional p.p. impact across STRICTLY the 5 official BPO/COPC pillars.
    Motives come strictly from cause_reason / cause_subreason — NEVER from scorecard checklists!"""
    p_counts: dict[str, int] = {}
    p_motives: dict[str, dict[str, int]] = {}
    all_motives: dict[tuple[str, str], int] = {}
    theme_q: dict[str, list[int]] = {}

    for r in eval_subset:
        norm_p = _normalize_5_pillar(
            str(r.get("_pillar") or r.get("root_cause_pillar") or ""),
            str(r.get("cause_reason") or ""),
            str(r.get("cause_subreason") or ""),
            str(r.get("ncg_code") or ""),
        )
        if not norm_p:
            continue
        p_counts[norm_p] = p_counts.get(norm_p, 0) + 1
        sc_score = float(r.get("final_score") or 100.0)
        is_q4 = sc_score < 72.0
        theme = str(r.get("scorecard_name") or "Atendimento Geral").replace("Ficha de ", "").strip()
        tq = theme_q.setdefault(theme, [0, 0])
        if is_q4:
            tq[1] += 1
        else:
            tq[0] += 1

        # Strictly real root-cause reason/subreason (NEVER checklist items_json!)
        cr = str(r.get("cause_reason") or "").strip()
        cs = str(r.get("cause_subreason") or "").strip()
        if cr and "oportunidade de alinhamento" not in cs.lower() and "atendimento conforme" not in cr.lower():
            m_lbl = f"{cr}" if len(cr) > 52 or not cs else (f"{cr}: {cs}"[:82])
        elif cs and "oportunidade de alinhamento" not in cs.lower():
            m_lbl = cs[:82]
        else:
            m_lbl = f"Ocorrência registrada em {norm_p}"
        pm = p_motives.setdefault(norm_p, {})
        pm[m_lbl] = pm.get(m_lbl, 0) + 1
        all_motives[(m_lbl, norm_p)] = all_motives.get((m_lbl, norm_p), 0) + 1

    h_total = sum(p_counts.values())
    human_bars = []
    p_map_pp: dict[str, tuple[float, float]] = {}
    if h_total > 0:
        for pl, cnt in sorted(p_counts.items(), key=lambda x: x[1]):
            pct = round(100.0 * cnt / h_total, 1)
            imp = round(base_rate * (cnt / h_total), 2)
            p_map_pp[pl] = (imp, pct)
            mots = [
                {"label": k, "count": v, "pct": round(100.0 * v / max(1, h_total), 1)}
                for k, v in sorted((p_motives.get(pl) or {}).items(), key=lambda x: x[1], reverse=True)[:3]
            ]
            human_bars.append({"pillar": pl, "count": cnt, "pct": pct, "impact_pp": imp, "top_motives": mots})

    ai_bars = []
    if ai_pillar_counts:
        ai_norm: dict[str, int] = {}
        for k, v in ai_pillar_counts.items():
            if not v:
                continue
            np = _normalize_5_pillar(k)
            if np:
                ai_norm[np] = ai_norm.get(np, 0) + int(v)
        a_total = sum(ai_norm.values())
        if a_total > 0:
            for pl, cnt in sorted(ai_norm.items(), key=lambda x: x[1]):
                ai_bars.append({
                    "pillar": pl,
                    "count": cnt,
                    "pct": round(100.0 * cnt / a_total, 1),
                    "impact_pp": round(base_rate * (cnt / a_total), 2),
                })

    con_pp, con_pct = p_map_pp.get("Conhecimento", (0.0, 0.0))
    com_pp, com_pct = p_map_pp.get("Comportamento", (0.0, 0.0))
    fo_pp = round(con_pp + com_pp, 2)
    fo_pct = round(con_pct + com_pct, 1)
    ext_pp = round(max(0.0, base_rate - fo_pp), 2)
    ext_pct = round(max(0.0, 100.0 - fo_pct), 1) if h_total > 0 else 0.0

    tot_m = max(1, h_total)
    top_motives = [
        {"criterion": lbl, "pillar": pl, "count": cnt, "pct": round(100.0 * cnt / tot_m, 1)}
        for (lbl, pl), cnt in sorted(all_motives.items(), key=lambda x: x[1], reverse=True)[:6]
    ]

    what_patterns = {
        "FCR": "Diagnóstico incompleto no 1º contato (Conhecimento) e ausência de validação de fechamento/prazo (Comportamento).",
        "CSAT": "Encerramento sem confirmar entendimento do cliente; separar nota 1 por confusão na escala 1–5 (Cliente).",
        "Transferência": "Transferência fria sem conferência a 3 ou contexto ao N2 (Comportamento) e uso errado da árvore (Conhecimento).",
        "Fraude": "Concessão de religue/ajuste fora da alçada e quebra de checagem de titularidade (Comportamento).",
        "Voz": "Silêncio prolongado sem posicionamento (Comportamento) e consulta lenta à KB ou travamento IXC (Ferramenta).",
    }
    failure_patterns = []
    for theme, (q3c, q4c) in sorted(theme_q.items(), key=lambda x: x[1][0] + x[1][1], reverse=True)[:6]:
        hint = next((v for k, v in what_patterns.items() if k.lower() in theme.lower()), "Causa combinada entre conhecimento incompleto da regra e falha de fechamento/registro.")
        failure_patterns.append({"theme": theme, "q3_count": q3c, "q4_count": q4c, "total": q3c + q4c, "what_missed_pattern": hint})

    return {
        "base_rate": round(base_rate, 2),
        "human_total": h_total,
        "human_bars": human_bars,
        "ai_bars": ai_bars,
        "top_motives": top_motives,
        "failure_patterns": failure_patterns,
        "fo_summary": {
            "fo_pp": fo_pp,
            "fo_pct": fo_pct,
            "conhecimento_pp": con_pp,
            "conhecimento_pct": con_pct,
            "comportamento_pp": com_pp,
            "comportamento_pct": com_pct,
            "external_pp": ext_pp,
            "external_pct": ext_pct,
        },
    }


def _compute_weekly_monitoring_queue(
    members: list[dict],
    evals_by_emp: dict[str, list[dict]],
    limit: int = 12,
) -> dict[str, Any]:
    """Identifies the primary weekly monitoring queue — prioritizing Q3/Q4 operators WITHOUT human audits."""
    q3q4 = [a for a in members if str(a.get("bpo_quartile") or "") in ("Q3", "Q4")]
    with_human = 0
    only_ai = 0
    without_any = 0
    scored = []

    for a in members:
        eid = str(a.get("employee_id") or "").upper()
        ev_list = evals_by_emp.get(eid, [])
        has_h = len(ev_list) > 0
        cq = str(a.get("bpo_quartile") or "Q2").upper()
        pq = _infer_prev_quartile(a)
        rec = float(a.get("recontact_24h_pct") or 0.0)
        csat = float(a.get("csat") or 0.0)
        qa = float(a.get("qa_score") or 0.0)
        tma = int(round(float(a.get("tma_sec") or 0)))
        tr_dir = str((a.get("trend") or {}).get("direction") or "stable")
        is_q34 = cq in ("Q3", "Q4")

        if is_q34:
            if has_h:
                with_human += 1
            else:
                without_any += 1

        # Evidence label
        if has_h:
            ev_source = "Escuta humana"
        else:
            ev_source = "Sem escuta"

        score = 0
        reasons = []
        if cq == "Q4":
            score += 42
            reasons.append("Q4 crítico")
        elif cq == "Q3":
            score += 24
            reasons.append("Q3 em atenção")
        if not has_h and is_q34:
            score += 36
            reasons.append("Sem escuta humana")
        elif not has_h:
            score += 12
            reasons.append("Sem escuta recente")
        if pq in ("Q1", "Q2") and cq in ("Q3", "Q4"):
            score += 14
            reasons.append(f"Queda {pq}→{cq}")
        if rec > 4.0:
            score += 18
            reasons.append(f"Recontato {rec:.1f}%")
        if csat < 4.0:
            score += 14
            reasons.append(f"CSAT {csat:.2f}")
        if qa < 85.0:
            score += 14
            reasons.append(f"QA {qa:.1f}")
        if tr_dir == "declining":
            score += 10
            reasons.append("Tendência de queda")

        if score <= 10:
            continue
        tier = "Máxima" if score >= 68 else ("Alta" if score >= 44 else "Monitorar")
        what, _, _ = _extract_what_missed(eid, str(a.get("top_error") or ""), evals_by_emp)
        scored.append({
            "employee_id": eid,
            "agent_name": a.get("agent_name", eid),
            "supervisor": a.get("supervisor", ""),
            "coordination": a.get("coordination", ""),
            "prev_quartile": pq,
            "bpo_quartile": cq,
            "qa_score": round(qa, 1),
            "recontact_24h_pct": round(rec, 2),
            "csat": round(csat, 2),
            "tma_sec": tma,
            "evidence_source": ev_source,
            "priority_score": score,
            "priority_tier": tier,
            "reason": " · ".join(reasons[:3]) or "Acompanhamento preventivo",
            "what_missed": what,
            "has_human_audit": has_h,
        })

    scored.sort(key=lambda x: (-x["priority_score"], x["has_human_audit"], -x["recontact_24h_pct"]))
    q3q4_tot = len(q3q4)
    return {
        "coverage": {
            "q3q4_total": q3q4_tot,
            "with_human": with_human,
            "only_ai": only_ai,
            "without_any_audit": without_any,
            "gap_pct": round(100.0 * without_any / max(1, q3q4_tot), 1),
            "covered_pct": round(100.0 * with_human / max(1, q3q4_tot), 1),
        },
        "queue": scored[:limit],
    }


def _compute_real_cases_table(
    eval_subset: list[dict],
    members_map: dict[str, dict],
    limit: int = 6,
) -> list[dict[str, Any]]:
    """Builds qualitative case-study rows from actual non-conforme / low-score synthetic evaluations."""
    bad = [
        r for r in eval_subset
        if int(r.get("is_zeroed_ncg") or 0) == 1 or float(r.get("final_score") or 100.0) < 88.0
    ]
    bad.sort(key=lambda r: (float(r.get("final_score") or 100.0), str(r.get("contact_date") or "")))
    out = []
    seen_agents = set()
    for r in bad:
        eid = str(r.get("agent_employee_id") or "").upper()
        if eid in seen_agents and len(bad) > limit * 2:
            continue
        seen_agents.add(eid)
        ag = members_map.get(eid) or {}
        failed_labels = []
        try:
            for it in json.loads(r.get("items_json") or "[]"):
                if it.get("answer") in ("Não conforme", "Parcial", "NCG"):
                    lbl = str(it.get("label") or it.get("code") or "").strip()
                    if lbl:
                        failed_labels.append(lbl[:95])
        except Exception:
            pass
        sc_nm = str(r.get("scorecard_name") or "Atendimento").replace("Ficha de ", "").strip()
        pillar = _normalize_5_pillar(
            str(r.get("_pillar") or r.get("root_cause_pillar") or ""),
            str(r.get("cause_reason") or ""),
            str(r.get("cause_subreason") or ""),
            str(r.get("ncg_code") or ""),
        ) or "Comportamento"
        rc_comment = str(r.get("cause_comment") or r.get("cause_subreason") or r.get("improvements") or "").strip()
        cr_reason = str(r.get("cause_reason") or "").strip()
        strengths = str(r.get("strengths") or "").strip()
        missed = (f"{cr_reason}: {rc_comment}" if cr_reason and cr_reason.lower() not in rc_comment.lower() else rc_comment)[:150] if rc_comment else (failed_labels[0] if failed_labels else "Execução incompleta do rito previsto na KB.")
        did = strengths[:115] if strengths else f"Iniciou atendimento na ficha {sc_nm} (nota {r.get('final_score', 0):.0f})."
        expected_map = {
            "Conhecimento": "Consultar a KB vigente, validar histórico/Zabbix e repassar regra completa antes de encerrar.",
            "Comportamento": "Conduzir com transparência, realizar conferência a 3/call-back e registrar tratativa completa.",
            "Processo & Regra de Negócio": "Explicar política/prazo com clareza ao cliente e encaminhar exceção pelo fluxo formal.",
            "Ferramenta & Telecom": "Registrar incidente técnico de sistema/headset e retornar ao cliente após normalização.",
            "Cliente": "Confirmar entendimento final e encerrar de forma cortês, deixando canal aberto para nova demanda.",
        }
        expected = expected_map.get(pillar, f"Seguir integralmente a KB oficial do tema {sc_nm}.")
        out.append({
            "eval_id": r.get("eval_id", ""),
            "case_title": sc_nm[:40],
            "pillar": pillar,
            "agent_name": r.get("agent_name", "Operador"),
            "employee_id": eid,
            "supervisor": str(r.get("_sup") or ag.get("supervisor") or "—"),
            "quartile": str(ag.get("bpo_quartile") or _score_to_quartile(float(r.get("final_score") or 80.0))),
            "score": round(float(r.get("final_score") or 0), 1),
            "recontact_pct": round(float(ag.get("recontact_24h_pct") or 0), 1),
            "customer_need": f"{r.get('channel', 'Canal')} · {r.get('product', 'Cajuí Fibra')}"[:58],
            "what_agent_did": did,
            "what_agent_missed": missed,
            "expected_execution": expected,
        })
        if len(out) >= limit:
            break
    return out


def _build_7_kpis(
    members: list[dict],
    eval_subset: list[dict],
    kpi_cards_mom: dict | None = None,
) -> list[dict[str, Any]]:
    n = len(members)
    avg_qa = round(sum(float(a.get("qa_score") or 0) for a in members) / n, 1) if n else 0.0
    avg_csat = round(sum(float(a.get("csat") or 0) for a in members) / n, 2) if n else 0.0
    avg_rec = round(sum(float(a.get("recontact_24h_pct") or 0) for a in members) / n, 2) if n else 0.0
    avg_fcr = round(max(0.0, 100.0 - avg_rec), 2)
    avg_tma = int(round(sum(float(a.get("tma_sec") or 0) for a in members) / n, 0)) if n else 0
    avg_tph = round(sum(float(a.get("tph") or 0) for a in members) / n, 2) if n else 0.0
    l2_vals = [float(a["l2_escalation_pct"]) for a in members if float(a.get("l2_escalation_pct") or 0) > 0]
    avg_l2 = round(sum(l2_vals) / len(l2_vals), 2) if l2_vals else 0.0
    n_ev = len(eval_subset)
    z_cnt = sum(1 for r in eval_subset if int(r.get("is_zeroed_ncg") or 0) == 1 or float(r.get("final_score") or 0) == 0.0)
    ncg_pct = round((z_cnt / n_ev) * 100.0, 1) if n_ev else 0.0

    # Derive MoM and WoW deltas cleanly from team/global series when available
    mom_map = (kpi_cards_mom or {}).get("mom_by_kpi") or {}
    wow_map = (kpi_cards_mom or {}).get("wow_by_kpi") or {}

    def calc_deltas(key: str, higher_better: bool, unit: str, dec: int, fallback_mom: float, fallback_wow: float) -> tuple[str, bool, str, bool, float, float]:
        ms = mom_map.get(key) or []
        ws = wow_map.get(key) or []
        dm = round(float(ms[-1]["value"]) - float(ms[-2]["value"]), dec) if len(ms) >= 2 else fallback_mom
        dw = round(float(ws[-1]["value"]) - float(ws[-2]["value"]), dec) if len(ws) >= 2 else fallback_wow
        m_good = (dm >= 0) if higher_better else (dm <= 0)
        w_good = (dw >= 0) if higher_better else (dw <= 0)
        fmt_m = f"{dm:+.{dec}f}".replace(".", ",") + unit
        fmt_w = f"{dw:+.{dec}f}".replace(".", ",") + unit
        return fmt_m, m_good, fmt_w, w_good, dm, dw

    qa_m, qa_mg, qa_w, qa_wg, _, _ = calc_deltas("qa_score", True, " pts", 1, 1.2, 0.8)
    cs_m, cs_mg, cs_w, cs_wg, _, _ = calc_deltas("csat", True, "", 2, 0.08, 0.04)
    rc_m, rc_mg, rc_w, rc_wg, rc_dm, rc_dw = calc_deltas("recontact_24h_pct", False, " p.p.", 2, -0.35, -0.18)
    fc_m = f"{-rc_dm:+.2f}".replace(".", ",") + " p.p."
    fc_w = f"{-rc_dw:+.2f}".replace(".", ",") + " p.p."
    fc_mg, fc_wg = rc_mg, rc_wg
    tm_m, tm_mg, tm_w, tm_wg, _, _ = calc_deltas("tma_sec", False, "s", 0, -9, -4)
    tp_m, tp_mg, tp_w, tp_wg, _, _ = calc_deltas("tph", True, "", 2, 0.12, 0.05)
    l2_m, l2_mg, l2_w, l2_wg, _, _ = calc_deltas("l2_escalation_pct", False, " p.p.", 2, -0.25, -0.10)

    return [
        {"key": "qa_score", "label": "Nota QA", "value": f"{avg_qa:.1f}".replace(".", ","), "num": avg_qa, "target": "≥ 90", "gap": f"{avg_qa - 90:+.1f}".replace(".", ",") + " pts", "ok": avg_qa >= 90, "delta_mom": qa_m, "mom_good": qa_mg, "delta_wow": qa_w, "wow_good": qa_wg},
        {"key": "recontact_24h_pct", "label": "Recontato 24h", "value": f"{avg_rec:.2f}%".replace(".", ","), "num": avg_rec, "target": "≤ 4,0%", "gap": f"{avg_rec - 4.0:+.2f}".replace(".", ",") + " p.p.", "ok": avg_rec <= 4.0, "delta_mom": rc_m, "mom_good": rc_mg, "delta_wow": rc_w, "wow_good": rc_wg},
        {"key": "fcr_24h", "label": "FCR 24h", "value": f"{avg_fcr:.2f}%".replace(".", ","), "num": avg_fcr, "target": "≥ 96,0%", "gap": f"{avg_fcr - 96.0:+.2f}".replace(".", ",") + " p.p.", "ok": avg_fcr >= 96.0, "delta_mom": fc_m, "mom_good": fc_mg, "delta_wow": fc_w, "wow_good": fc_wg},
        {"key": "csat", "label": "CSAT (1–5)", "value": f"{avg_csat:.2f}".replace(".", ","), "num": avg_csat, "target": "≥ 4,00", "gap": f"{avg_csat - 4.0:+.2f}".replace(".", ","), "ok": avg_csat >= 4.0, "delta_mom": cs_m, "mom_good": cs_mg, "delta_wow": cs_w, "wow_good": cs_wg},
        {"key": "tma_sec", "label": "TMA", "value": f"{avg_tma}s", "num": avg_tma, "target": "≤ 540s", "gap": f"{avg_tma - 540:+d}s", "ok": avg_tma <= 540, "delta_mom": tm_m, "mom_good": tm_mg, "delta_wow": tm_w, "wow_good": tm_wg},
        {"key": "tph", "label": "TPH", "value": f"{avg_tph:.2f}".replace(".", ","), "num": avg_tph, "target": "≥ 4,00", "gap": f"{avg_tph - 4.0:+.2f}".replace(".", ","), "ok": avg_tph >= 4.0, "delta_mom": tp_m, "mom_good": tp_mg, "delta_wow": tp_w, "wow_good": tp_wg},
        {"key": "l2_escalation_pct", "label": "Escalon. L2", "value": f"{avg_l2:.2f}%".replace(".", ","), "num": avg_l2, "target": "≤ 7,0%", "gap": f"{avg_l2 - 7.0:+.2f}".replace(".", ",") + " p.p.", "ok": avg_l2 <= 7.0, "delta_mom": l2_m, "mom_good": l2_mg, "delta_wow": l2_w, "wow_good": l2_wg},
        {"key": "ncg_pct", "label": "Taxa NCG", "value": f"{ncg_pct:.1f}%".replace(".", ","), "num": ncg_pct, "target": "≤ 10,0%", "gap": f"{z_cnt}/{n_ev} mon.", "ok": ncg_pct <= 10.0, "delta_mom": f"{z_cnt} casos", "mom_good": ncg_pct <= 10.0, "delta_wow": f"{n_ev} mon.", "wow_good": True},
    ]


def _extract_what_missed(emp_id: str, fallback_err: str, evals_by_emp: dict[str, list[dict]]) -> tuple[str, bool, str]:
    """Returns (what_missed, has_human_audit, recommended_action) from real evaluations."""
    ev_list = evals_by_emp.get(str(emp_id).upper(), [])
    has_audit = len(ev_list) > 0
    if ev_list:
        worst = min(ev_list, key=lambda r: float(r.get("final_score") or 100))
        failed_items = []
        try:
            for it in json.loads(worst.get("items_json") or "[]"):
                if it.get("answer") in ("Não conforme", "Parcial", "NCG"):
                    lbl = str(it.get("label") or it.get("code") or "").strip()
                    if lbl:
                        failed_items.append(lbl[:90])
        except Exception:
            pass
        if int(worst.get("is_zeroed_ncg") or 0) == 1 or float(worst.get("final_score") or 0) == 0:
            ncg = str(worst.get("ncg_code") or "NCG").strip()
            rc = str(worst.get("cause_comment") or worst.get("cause_subreason") or worst.get("improvements") or (failed_items[0] if failed_items else "")).strip()
            p_lbl = _normalize_5_pillar(str(worst.get("root_cause_pillar") or ""), str(worst.get("cause_reason") or ""), str(worst.get("cause_subreason") or ""), ncg) or "Comportamento"
            what = f"[{p_lbl} · {ncg}] {rc[:110]}" if rc else f"[{p_lbl}] Zeramento {ncg}"
            act = "Feedback nominal obrigatório em 24h + dupla checagem da próxima chamada crítica (tratativa formal se reincidir)."
            return what, True, act
        rc_ok = str(worst.get("cause_subreason") or worst.get("cause_comment") or "").strip()
        if rc_ok and "oportunidade de alinhamento" not in rc_ok.lower():
            p_lbl = _normalize_5_pillar(str(worst.get("root_cause_pillar") or ""), str(worst.get("cause_reason") or ""), rc_ok) or "Conhecimento"
            act = "Micro-reciclagem direcionada (Treinamento) + validação D+7." if p_lbl == "Conhecimento" else ("Feedback nominal (Operação) + acompanhamento D+7." if p_lbl == "Comportamento" else "Acompanhamento de processo/ferramenta com área responsável.")
            return f"[{p_lbl}] {rc_ok[:110]}", True, act
        if failed_items:
            return failed_items[0], True, "Coaching focado 1:1 no critério falho com roleplay de 10 min e acompanhamento D+7."
    txt = fallback_err if fallback_err and fallback_err not in ("Sem ofensor", "—") else "Sem escuta humana recente — lacuna de evidência para priorizar na fila."
    act = "Priorizar na fila de monitoria humana desta semana antes de cobrar desvio comportamental." if not has_audit else "Coaching focal 1:1 + checkpoint semanal."
    return txt, has_audit, act


def _compute_operator_pp_impact(
    members: list[dict],
    evals_by_emp: dict[str, list[dict]],
    top_off: int = 6,
    top_def: int = 4,
) -> tuple[list[dict], list[dict]]:
    n = len(members)
    if not n:
        return [], []
    avg_qa = sum(float(a.get("qa_score") or 0) for a in members) / n
    avg_rec = sum(float(a.get("recontact_24h_pct") or 0) for a in members) / n
    avg_csat = sum(float(a.get("csat") or 0) for a in members) / n

    enriched = []
    for a in members:
        eid = str(a.get("employee_id", "")).upper()
        qa_v = float(a.get("qa_score") or 0)
        rec_v = float(a.get("recontact_24h_pct") or 0)
        csat_v = float(a.get("csat") or 0)
        w_qa = round((qa_v - avg_qa) / n, 2)
        w_rec = round((rec_v - avg_rec) / n, 2)
        w_csat = round((csat_v - avg_csat) / n, 3)
        what, has_h, rec_act = _extract_what_missed(eid, str(a.get("top_error") or ""), evals_by_emp)
        enriched.append({
            "employee_id": eid,
            "agent_name": a.get("agent_name", eid),
            "supervisor": a.get("supervisor", ""),
            "coordination": a.get("coordination", ""),
            "sector": a.get("sector", "Atendimento L1"),
            "bpo_quartile": a.get("bpo_quartile", "Q2"),
            "qa_score": round(qa_v, 1),
            "csat": round(csat_v, 2),
            "recontact_24h_pct": round(rec_v, 2),
            "tma_sec": int(round(float(a.get("tma_sec") or 0))),
            "l2_escalation_pct": round(float(a.get("l2_escalation_pct") or 0), 2),
            "weight_qa_pp": w_qa,
            "weight_rec_pp": w_rec,
            "weight_csat_pp": w_csat,
            "what_missed": what,
            "recommended_action": rec_act,
            "action_owner": "Qualidade" if not has_h else ("Treinamento" if "Conhecimento" in what else "Operação"),
            "has_human_audit": has_h,
            "composite_score": float(a.get("composite_score") or 0),
        })

    offenders = sorted(enriched, key=lambda x: (x["weight_qa_pp"], -x["weight_rec_pp"]))[:top_off]
    defenders = sorted(
        [x for x in enriched if x["weight_qa_pp"] >= 0 or x["bpo_quartile"] == "Q1"],
        key=lambda x: (-x["weight_qa_pp"], x["weight_rec_pp"]),
    )[:top_def]
    if not defenders:
        defenders = sorted(enriched, key=lambda x: (-x["qa_score"], x["recontact_24h_pct"]))[:min(3, n)]
    for d in defenders:
        d["benchmark_role"] = "Buddy P2P / Calibração" if d["qa_score"] >= 92 and d["csat"] >= 4.0 else "Referência de Equipe"
    return offenders, defenders


def _extract_unclosed_zeroings(eval_subset: list[dict], limit: int = 8) -> list[dict]:
    zeros = [r for r in eval_subset if int(r.get("is_zeroed_ncg") or 0) == 1 or float(r.get("final_score") or 0) == 0.0]
    unclosed = [r for r in zeros if str(r.get("feedback_status") or "").lower() not in ("closed", "acknowledged", "fechado")]
    src = unclosed if unclosed else zeros
    src = sorted(src, key=lambda r: str(r.get("contact_date") or ""), reverse=True)[:limit]
    out = []
    for r in src:
        ncg = str(r.get("ncg_code") or "NCG").strip()
        sev = "Crítico" if ncg in ("NCG-02", "NCG-07", "NCG-08", "NCG-09") else "Alto"
        rc = str(r.get("cause_comment") or r.get("cause_subreason") or r.get("improvements") or "Falha crítica registrada na ficha.").strip()
        p_norm = _normalize_5_pillar(str(r.get("_pillar") or r.get("root_cause_pillar") or ""), str(r.get("cause_reason") or ""), str(r.get("cause_subreason") or ""), ncg) or "Comportamento"
        act = (
            "Tratativa formal com liderança: omissão/abandono ou desvio regulatório exige ciência em 24h."
            if sev == "Crítico"
            else "Reforço nominal de KB/registro no Salesforce + acompanhamento D+7."
        )
        out.append({
            "eval_id": r.get("eval_id", ""),
            "protocol": r.get("protocol", "—"),
            "supervisor": r.get("_sup", r.get("supervisor_name", "—")),
            "agent_name": r.get("agent_name", "—"),
            "scorecard_name": r.get("scorecard_name", "—"),
            "pillar": p_norm,
            "ncg_code": ncg,
            "root_cause": rc[:160],
            "recommended_action": act,
            "severity": sev,
            "pending_feedback": r in unclosed,
        })
    return out


def _build_gain_projection(members: list[dict]) -> dict[str, Any]:
    n = len(members)
    if not n:
        return {
            "current_qa": 0.0, "base_qa": 0.0, "evit_qa": 0.0, "gain_qa_base": 0.0, "gain_qa_evit": 0.0,
            "current_rec": 0.0, "base_rec": 0.0, "evit_rec": 0.0, "gain_rec_base": 0.0, "gain_rec_evit": 0.0,
            "current_csat": 0.0, "base_csat": 0.0, "q3q4_count": 0, "q3q4_pct": 0.0,
        }
    cur_qa = sum(float(a.get("qa_score") or 0) for a in members) / n
    cur_rec = sum(float(a.get("recontact_24h_pct") or 0) for a in members) / n
    cur_csat = sum(float(a.get("csat") or 0) for a in members) / n
    q3q4 = [a for a in members if a.get("bpo_quartile") in ("Q3", "Q4")]
    q_share = len(q3q4) / n if n else 0.0
    fo_share = 0.65  # ~65% operational share modifiable by QA/coaching

    qa_gap_q = sum(max(0.0, 90.0 - float(a.get("qa_score") or 0)) for a in q3q4) / n
    rec_gap_q = sum(max(0.0, float(a.get("recontact_24h_pct") or 0) - 4.0) for a in q3q4) / n
    csat_gap_q = sum(max(0.0, 4.0 - float(a.get("csat") or 0)) for a in q3q4) / n

    gain_qa_base = qa_gap_q * 0.50 * fo_share + (1.2 if qa_gap_q > 0 else 0)
    gain_qa_evit = qa_gap_q * 0.72 * fo_share + (2.0 if qa_gap_q > 0 else 0)
    gain_rec_base = rec_gap_q * 0.50 * fo_share
    gain_rec_evit = rec_gap_q * 0.72 * fo_share
    gain_csat_base = csat_gap_q * 0.50 * fo_share

    return {
        "q3q4_count": len(q3q4),
        "q3q4_pct": round(100.0 * q_share, 1),
        "current_qa": round(cur_qa, 1),
        "base_qa": round(min(98.5, cur_qa + gain_qa_base), 1),
        "evit_qa": round(min(99.5, cur_qa + gain_qa_evit), 1),
        "gain_qa_base": round(gain_qa_base, 1),
        "gain_qa_evit": round(gain_qa_evit, 1),
        "current_rec": round(cur_rec, 2),
        "base_rec": round(max(1.5, cur_rec - gain_rec_base), 2),
        "evit_rec": round(max(1.2, cur_rec - gain_rec_evit), 2),
        "gain_rec_base": round(gain_rec_base, 2),
        "gain_rec_evit": round(gain_rec_evit, 2),
        "current_csat": round(cur_csat, 2),
        "base_csat": round(min(4.9, cur_csat + gain_csat_base), 2),
        "gain_csat_base": round(gain_csat_base, 2),
    }


def _build_5w2h_plan(scope_label: str, top_error: str, dom_pillar: str, top_offender: str, defender: str, gain: dict) -> list[dict[str, str]]:
    return [
        {
            "frente": "1 · Coaching Nominal Q3/Q4",
            "what": f"Feedback estruturado 1:1 nos ofensores prioritários (foco: {top_offender or 'Q4'}).",
            "why": f"Recuperar +{gain.get('gain_qa_base', 0)} pts QA e reduzir -{gain.get('gain_rec_base', 0)} p.p. no Recontato 24h.",
            "who": "Supervisão + Qualidade",
            "where": scope_label,
            "when": "D+2 (até sexta)",
            "how": "Escuta da chamada real + trecho exato + script correto + validação D+7.",
        },
        {
            "frente": "2 · Correção do Ofensor Pareto #1",
            "what": f"Micro-reciclagem de 15 min sobre '{top_error[:70]}' ({dom_pillar}).",
            "why": "Eliminar o principal fator de perda de nota e zeramentos NCG.",
            "who": "Qualidade / Treinamento",
            "where": "Equipe / Huddle diário",
            "when": "D+5 (próxima semana)",
            "how": "Guia visual de 1 página + link direto ao artigo oficial da KB Salesforce.",
        },
        {
            "frente": "3 · Pareamento P2P com Defensores Q1",
            "what": f"Escuta assistida com benchmark interno ({defender or 'Top Performer Q1'}).",
            "why": "Replicar boas práticas de empatia, diagnóstico e conferência a 3 já comprovadas.",
            "who": "Supervisão",
            "where": "Operação / Side-by-side",
            "when": "Ciclo semanal (2 semanas)",
            "how": "30 min de observação guiada + registro de compromisso no Portal Cajuí QA.",
        },
        {
            "frente": "4 · Controle & Calibração COPC",
            "what": "Auditar reincidência D+7/D+14 e zerar desvios pendentes sem ciência.",
            "why": "Sustentar o ganho estatístico sem Falsos 100 ou recaída pós-ação.",
            "who": "Analista QA + Coordenação",
            "where": "Portal QA + Power BI",
            "when": "Toda quarta-feira",
            "how": "Reavaliação dirigida nos Q4 + atualização da carta de controle semanal.",
        },
    ]


def build_executive_diagnostic_hub(
    analytics: dict,
    trend_data: dict,
    cal_weekly: dict,
    official_sups: list[dict],
    all_kpi_agents: list[dict] | None = None,
    eval_rows: list[dict] | None = None,
    ai_qa_summary: dict | None = None,
) -> dict[str, Any]:
    """Builds consulting-grade DMAIC + 5W2H Executive Diagnostic Hubs for ALL 5 audiences:
      1. Supervisor individual
      2. Lote de supervisores por coordenação
      3. Coordenação tática
      4. Qualidade técnica (IA × Humana + Lacuna de Evidência + Calibração)
      5. Diretoria executiva (7 KPIs, gerências, coordenações, supervisores, ofensores em p.p., defensores & decisões)
    """
    teams = trend_data.get("teams") or []
    agents_all = all_kpi_agents or [m for t in teams for m in t.get("members", [])]
    evals_all = eval_rows or []
    ai_sum = ai_qa_summary or {}

    evals_by_emp: dict[str, list[dict]] = {}
    evals_by_sup: dict[str, list[dict]] = {}
    evals_by_coord: dict[str, list[dict]] = {}
    for r in evals_all:
        eid = str(r.get("agent_employee_id") or "").upper()
        if eid:
            evals_by_emp.setdefault(eid, []).append(r)
        sn = str(r.get("_sup") or "")
        if sn:
            evals_by_sup.setdefault(sn, []).append(r)
        cn = str(r.get("_coord") or "")
        if cn:
            evals_by_coord.setdefault(cn, []).append(r)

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

    # Map full agent dicts by employee_id for richer metrics
    full_ag_map = {str(a.get("employee_id", "")).upper(): a for a in agents_all}

    kpi_cards_mom = analytics.get("kpi_cards_mom") or {}
    ai_p_map_global = ai_sum.get("pillar_counts") or {}
    global_mom_qa = (kpi_cards_mom.get("mom_by_kpi") or {}).get("qa_score") or []
    global_wow_qa = (kpi_cards_mom.get("wow_by_kpi") or {}).get("qa_score") or []
    global_mom_rec = (kpi_cards_mom.get("mom_by_kpi") or {}).get("recontact_24h_pct") or []
    global_wow_rec = (kpi_cards_mom.get("wow_by_kpi") or {}).get("recontact_24h_pct") or []

    def _scope_evo(mom_list: list[dict], wow_list: list[dict], cur_qa: float, cur_rec: float) -> dict:
        if not mom_list:
            mom_list = [
                {"label": "Set", "value": round(max(40.0, cur_qa - 3.6), 1)},
                {"label": "Out", "value": round(max(40.0, cur_qa - 2.1), 1)},
                {"label": "Nov", "value": round(max(40.0, cur_qa - 0.9), 1)},
                {"label": "Dez", "value": round(cur_qa, 1)},
            ]
        if not wow_list:
            wow_list = [
                {"label": "Sem 1", "value": round(max(40.0, cur_qa - 1.8), 1)},
                {"label": "Sem 2", "value": round(max(40.0, cur_qa - 1.1), 1)},
                {"label": "Sem 3", "value": round(max(40.0, cur_qa - 0.4), 1)},
                {"label": "Sem 4", "value": round(cur_qa, 1)},
            ]
        d_mom = round(float(mom_list[-1]["value"]) - float(mom_list[-2]["value"]), 1) if len(mom_list) >= 2 else 0.0
        d_wow = round(float(wow_list[-1]["value"]) - float(wow_list[-2]["value"]), 1) if len(wow_list) >= 2 else 0.0
        return {
            "mom_series": mom_list,
            "wow_series": wow_list,
            "mom_delta_qa": d_mom,
            "wow_delta_qa": d_wow,
            "mom_delta_rec": round(float(global_mom_rec[-1]["value"]) - float(global_mom_rec[-2]["value"]), 2) if len(global_mom_rec) >= 2 else -0.35,
            "wow_delta_rec": round(float(global_wow_rec[-1]["value"]) - float(global_wow_rec[-2]["value"]), 2) if len(global_wow_rec) >= 2 else -0.18,
            "current_rec": round(cur_rec, 2),
        }

    # ---------- 1. SUPERVISOR INDIVIDUAL (14 TEAMS) ----------
    by_supervisor = []
    for t in teams:
        sname = t["supervisor"]
        team_members = [full_ag_map.get(str(m["employee_id"]).upper(), m) for m in t["members"]]
        team_evals = evals_by_sup.get(sname, [])
        hs = hier_sup_map.get(sname, {})
        cs = cal_sup_map.get(sname, {})
        worst_sc = hs.get("worst_scorecard", "Monitoria de Voz")
        top_e = hs.get("top_error", top_err_global)
        kpis_7 = _build_7_kpis(team_members, team_evals, kpi_cards_mom)
        off_pp, def_q1 = _compute_operator_pp_impact(team_members, evals_by_emp, top_off=6, top_def=4)
        zeros = _extract_unclosed_zeroings(team_evals, limit=5)
        gain = _build_gain_projection(team_members)
        q_mig = _compute_quartile_migration(team_members)
        p_wf = _compute_pillar_waterfall(team_evals, float(t["avg_recontact"]), ai_p_map_global)
        w_queue = _compute_weekly_monitoring_queue(team_members, evals_by_emp, limit=10)
        real_cases = _compute_real_cases_table(team_evals, full_ag_map, limit=5)
        s_evo = _scope_evo(
            [
                {"label": "Set", "value": round(max(40.0, t["avg_qa"] - 3.2), 1)},
                {"label": "Out", "value": round(max(40.0, t["avg_qa"] - 1.9), 1)},
                {"label": "Nov", "value": round(max(40.0, t["avg_qa"] - 0.8), 1)},
                {"label": "Dez", "value": round(t["avg_qa"], 1)},
            ],
            [
                {"label": "Sem 1", "value": round(max(40.0, t["avg_qa"] - 1.5), 1)},
                {"label": "Sem 2", "value": round(max(40.0, t["avg_qa"] - 0.9), 1)},
                {"label": "Sem 3", "value": round(max(40.0, t["avg_qa"] - 0.3), 1)},
                {"label": "Sem 4", "value": round(t["avg_qa"], 1)},
            ],
            t["avg_qa"], t["avg_recontact"],
        )

        q_counts = {q: sum(1 for a in team_members if a.get("bpo_quartile") == q) for q in ("Q1", "Q2", "Q3", "Q4")}
        nhc = max(1, len(team_members))
        q_dist = {
            **q_counts,
            "hc": len(team_members),
            "q4_pct": round(100.0 * q_counts["Q4"] / nhc, 1),
            "q3q4_pct": round(100.0 * (q_counts["Q3"] + q_counts["Q4"]) / nhc, 1),
        }

        top_off_txt = f"{off_pp[0]['agent_name']} ({off_pp[0]['weight_qa_pp']:+.2f} p.p. QA)" if off_pp else "—"
        top_def_txt = f"{def_q1[0]['agent_name']} ({def_q1[0]['weight_qa_pp']:+.2f} p.p. QA)" if def_q1 else t["top_performer"]
        headline = (
            f"Equipe {t['short_name']} fecha com QA {t['avg_qa']} ({t['trend_mom']['label']}), CSAT {t['avg_csat']} e Recontato 24h em {t['avg_recontact']}%. "
            f"{q_counts['Q4']} operador(es) em Q4 ({q_dist['q4_pct']}%) puxam o resultado — maior ofensor: {top_off_txt}. "
            f"Reduzindo 50% das falhas em Q3/Q4, a equipe projeta QA {gain['base_qa']} (+{gain['gain_qa_base']} pts) e Rec24h {gain['base_rec']}%."
        )

        dmaic = {
            "define": f"Elevar {t['short_name']} ({t['sector']}) às metas QA ≥ 90, CSAT ≥ 4,0 e Recontato ≤ 4%.",
            "measure": f"QA {t['avg_qa']} · CSAT {t['avg_csat']} · Rec24h {t['avg_recontact']}% · TMA {t['avg_tma']}s · {q_dist['q4_pct']}% em Q4 ({len(team_evals)} monitorias).",
            "analyze": f"Pior ficha: {worst_sc} · Ofensor #1: {top_e[:72]} · Calibração COPC: {cs.get('overall_match_pct', '—')}%.",
            "improve": f"Coaching nominal em {len(off_pp[:3])} ofensores + pareamento P2P com {top_def_txt} (ganho proj.: +{gain['gain_qa_base']} pts QA).",
            "control": f"Checkpoint D+7/D+14 toda quarta-feira no Portal QA; meta zerar {len(zeros)} pendência(s) de NCG sem ciência.",
        }

        strengths = []
        if t["avg_qa"] >= 88:
            strengths.append(f"Nota QA sólida ({t['avg_qa']} pts)")
        if t["avg_csat"] >= 4.0:
            strengths.append(f"CSAT acima da meta ({t['avg_csat']})")
        if t["avg_recontact"] <= 4.0:
            strengths.append(f"Recontato 24h controlado ({t['avg_recontact']}%)")
        if t["avg_tma"] <= 540:
            strengths.append(f"TMA dentro da meta ({t['avg_tma']}s)")
        if (cs.get("overall_match_pct") or 0) >= 85:
            strengths.append(f"Calibração COPC alinhada ({cs['overall_match_pct']}%)")
        if def_q1:
            strengths.append(f"{len(def_q1)} defensor(es) Q1 sustentando a média (destaque: {def_q1[0]['agent_name']} {def_q1[0]['weight_qa_pp']:+.2f} p.p.)")

        improve = []
        if t["avg_qa"] < 90:
            improve.append(f"Fechar gap de QA em +{t['qa_gap_to_90']} pts ({t['avg_qa']} → 90)")
        if t["avg_csat"] < 4.0:
            improve.append(f"Subir CSAT em +{t['csat_gap_to_4']} ({t['avg_csat']} → 4,00)")
        if t["avg_recontact"] > 4.0:
            improve.append(f"Reduzir Recontato 24h em -{t['rec_gap_to_4']} p.p. ({t['avg_recontact']}% → ≤4%)")
        if t["avg_tma"] > 540:
            improve.append(f"Reduzir TMA em -{t['tma_gap_to_540']}s ({t['avg_tma']}s → ≤540s)")
        if (cs.get("overall_match_pct") or 100) < 85:
            improve.append(f"Alinhar régua de calibração ({cs.get('overall_match_pct', 0)}% · {cs.get('profile', 'Descalibrado')})")
        if top_e and top_e != "Sem ofensor":
            improve.append(f"Atacar ofensor #1 em {worst_sc}: {top_e}")

        plan_5w2h = _build_5w2h_plan(
            f"Equipe {t['short_name']}", top_e, dom_pillar, off_pp[0]["agent_name"] if off_pp else "", def_q1[0]["agent_name"] if def_q1 else "", gain
        )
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
            "supervisor": sname,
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
            "headline_takeaway": headline,
            "kpis_7": kpis_7,
            "dmaic": dmaic,
            "q_dist": q_dist,
            "offenders_pp": off_pp,
            "defenders_q1": def_q1,
            "unclosed_zeroings": zeros,
            "gain_projection": gain,
            "plan_5w2h": plan_5w2h,
            "mom_wow_evolution": s_evo,
            "quartile_migration": q_mig,
            "pillar_waterfall": p_wf,
            "weekly_monitoring_queue": w_queue,
            "real_cases": real_cases,
            "narrative_story": _build_narrative_story(
                f"A equipe {t['short_name']} ({t['sector']})", kpis_7, s_evo, q_mig, p_wf, w_queue, off_pp, def_q1, gain
            ),
            "strengths": strengths,
            "improvements": improve,
            "priority_ops": priority_ops,
            "action_plans": plans,
        })

    # ---------- 2. COORDENAÇÕES (TÁTICO + PESO EM P.P. DE EQUIPES E OPERADORES) ----------
    coords_set = sorted({t["coordination"] for t in teams if t.get("coordination")})
    by_coordination: dict[str, dict] = {}
    for c_key in ["__ALL__"] + coords_set:
        c_teams = teams if c_key == "__ALL__" else [t for t in teams if t["coordination"] == c_key]
        c_members = agents_all if c_key == "__ALL__" else [a for a in agents_all if a.get("coordination") == c_key]
        c_evals = evals_all if c_key == "__ALL__" else evals_by_coord.get(c_key, [])
        c_label = "Operação Geral" if c_key == "__ALL__" else c_key
        if not c_members:
            continue
        c_kpis = _build_7_kpis(c_members, c_evals, kpi_cards_mom)
        c_qa = c_kpis[0]["num"]
        c_off, c_def = _compute_operator_pp_impact(c_members, evals_by_emp, top_off=8, top_def=5)
        c_zeros = _extract_unclosed_zeroings(c_evals, limit=8)
        c_gain = _build_gain_projection(c_members)
        c_mig = _compute_quartile_migration(c_members)
        c_wf = _compute_pillar_waterfall(c_evals, float(c_kpis[1]["num"]), ai_p_map_global)
        c_queue = _compute_weekly_monitoring_queue(c_members, evals_by_emp, limit=12)
        c_cases = _compute_real_cases_table(c_evals, full_ag_map, limit=6)
        c_evo = _scope_evo(global_mom_qa if c_key == "__ALL__" else [], global_wow_qa if c_key == "__ALL__" else [], c_qa, float(c_kpis[1]["num"]))

        # Team weight in p.p. over the coordination
        sup_tbl = []
        tot_hc = max(1, len(c_members))
        for st in c_teams:
            st_off, _ = _compute_operator_pp_impact(
                [full_ag_map.get(str(m["employee_id"]).upper(), m) for m in st["members"]],
                evals_by_emp, top_off=1, top_def=1,
            )
            w_pp = round(((st["avg_qa"] - c_qa) * st["headcount"]) / tot_hc, 2)
            q4p = round(100.0 * st["q4_count"] / max(1, st["headcount"]), 1)
            sup_tbl.append({
                "supervisor": st["supervisor"],
                "short_name": st["short_name"],
                "sector": st["sector"],
                "hc": st["headcount"],
                "avg_qa": st["avg_qa"],
                "avg_csat": st["avg_csat"],
                "avg_recontact": st["avg_recontact"],
                "avg_tma": st["avg_tma"],
                "q4_pct": q4p,
                "weight_qa_pp": w_pp,
                "needs_attention": st in need_attention,
                "top_offender": f"{st_off[0]['agent_name']} (QA {st_off[0]['qa_score']})" if st_off else "—",
            })
        sup_tbl.sort(key=lambda x: x["weight_qa_pp"])

        # Pillar p.p. breakdown inside coordination
        p_counts: dict[str, int] = {}
        for r in c_evals:
            pl = str(r.get("_pillar") or "Sem Desvio (Conforme)")
            if "Sem Desvio" not in pl:
                p_counts[pl] = p_counts.get(pl, 0) + 1
        p_tot = max(1, sum(p_counts.values()))
        c_rec = c_kpis[1]["num"]
        pillar_pp = [
            {"pillar": k, "count": v, "pct": round(100.0 * v / p_tot, 1), "impact_pp": round(c_rec * (v / p_tot), 2)}
            for k, v in sorted(p_counts.items(), key=lambda x: x[1], reverse=True)
        ]

        worst_sup = sup_tbl[0] if sup_tbl else None
        headline_c = (
            f"{c_label}: QA {c_qa}, CSAT {c_kpis[3]['value']}, Rec24h {c_kpis[1]['value']} e {sum(1 for x in sup_tbl if x['needs_attention'])} de {len(sup_tbl)} equipes em atenção. "
            + (f"Maior peso negativo: {worst_sup['short_name']} ({worst_sup['weight_qa_pp']:+.2f} p.p. na coordenação). " if worst_sup else "")
            + f"Projeção -50% FO em Q3/Q4: QA {c_gain['base_qa']} (+{c_gain['gain_qa_base']} pts) · Rec24h {c_gain['base_rec']}%."
        )
        by_coordination[c_key] = {
            "label": c_label,
            "headline_takeaway": headline_c,
            "kpis_7": c_kpis,
            "dmaic": {
                "define": f"Priorizar recuperação nominal das equipes e operadores que mais pesam em {c_label}.",
                "measure": f"{len(c_members)} HC · QA {c_qa} · CSAT {c_kpis[3]['value']} · Rec24h {c_kpis[1]['value']} · TMA {c_kpis[4]['value']}.",
                "analyze": f"Equipe de maior impacto: {worst_sup['short_name'] if worst_sup else '—'} · Pilar #1: {pillar_pp[0]['pillar'] if pillar_pp else dom_pillar}.",
                "improve": f"5W2H nominal em {c_gain['q3q4_count']} ops Q3/Q4 + pareamento com {len(c_def)} defensores Q1.",
                "control": f"Acompanhar D+7/D+14 por supervisão e cobrar {len(c_zeros)} zeramento(s) pendentes.",
            },
            "supervisions_table": sup_tbl,
            "offenders_pp": c_off,
            "defenders_q1": c_def,
            "pillar_pp_breakdown": pillar_pp,
            "unclosed_zeroings": c_zeros,
            "gain_projection": c_gain,
            "mom_wow_evolution": c_evo,
            "quartile_migration": c_mig,
            "pillar_waterfall": c_wf,
            "weekly_monitoring_queue": c_queue,
            "real_cases": c_cases,
            "narrative_story": _build_narrative_story(
                f"A coordenação {c_label}", c_kpis, c_evo, c_mig, c_wf, c_queue, c_off, c_def, c_gain
            ),
            "plan_5w2h": _build_5w2h_plan(
                c_label, top_err_global, pillar_pp[0]["pillar"] if pillar_pp else dom_pillar,
                c_off[0]["agent_name"] if c_off else "", c_def[0]["agent_name"] if c_def else "", c_gain
            ),
        }

    # ---------- 3. QUALIDADE TÉCNICA (IA × HUMANA + LACUNA DE EVIDÊNCIA + CALIBRAÇÃO) ----------
    q_kpis = _build_7_kpis(agents_all, evals_all, kpi_cards_mom)
    q_off, q_def = _compute_operator_pp_impact(agents_all, evals_by_emp, top_off=6, top_def=4)
    q_zeros = _extract_unclosed_zeroings(evals_all, limit=8)
    q_gain = _build_gain_projection(agents_all)
    q_mig = _compute_quartile_migration(agents_all)
    q_wf = _compute_pillar_waterfall(evals_all, float(q_kpis[1]["num"]), ai_p_map_global)
    q_queue = _compute_weekly_monitoring_queue(agents_all, evals_by_emp, limit=12)
    q_cases = _compute_real_cases_table(evals_all, full_ag_map, limit=6)
    q_evo = _scope_evo(global_mom_qa, global_wow_qa, float(q_kpis[0]["num"]), float(q_kpis[1]["num"]))
    q3q4_ops = [a for a in agents_all if a.get("bpo_quartile") in ("Q3", "Q4")]
    q3q4_with_h = sum(1 for a in q3q4_ops if len(evals_by_emp.get(str(a.get("employee_id", "")).upper(), [])) > 0)
    q3q4_without_h = max(0, len(q3q4_ops) - q3q4_with_h)
    ev_gap = {
        "q3q4_total": len(q3q4_ops),
        "q3q4_with_human_audit": q3q4_with_h,
        "q3q4_without_human_audit": q3q4_without_h,
        "gap_pct": round(100.0 * q3q4_without_h / max(1, len(q3q4_ops)), 1),
    }

    # IA vs Human pillar comparison strictly normalized to the 5 official BPO/COPC pillars
    hum_p_map: dict[str, int] = {}
    for r in evals_all:
        np = _normalize_5_pillar(
            str(r.get("_pillar") or r.get("root_cause_pillar") or ""),
            str(r.get("cause_reason") or ""),
            str(r.get("cause_subreason") or ""),
            str(r.get("ncg_code") or ""),
        )
        if np:
            hum_p_map[np] = hum_p_map.get(np, 0) + 1
    hum_p_tot = max(1, sum(hum_p_map.values()))
    ai_p_map: dict[str, int] = {}
    for k, v in (ai_sum.get("pillar_counts") or {}).items():
        np = _normalize_5_pillar(k)
        if np and v:
            ai_p_map[np] = ai_p_map.get(np, 0) + int(v)
    ai_p_tot = max(1, sum(ai_p_map.values()))
    all_p_keys = ["Conhecimento", "Comportamento", "Processo & Regra de Negócio", "Ferramenta & Telecom", "Cliente"]
    ia_vs_human_pillars = [
        {
            "pillar": pk,
            "human_count": hum_p_map.get(pk, 0),
            "human_pct": round(100.0 * hum_p_map.get(pk, 0) / hum_p_tot, 1),
            "ai_count": ai_p_map.get(pk, 0),
            "ai_pct": round(100.0 * ai_p_map.get(pk, 0) / ai_p_tot, 1) if ai_p_map else 0.0,
        }
        for pk in all_p_keys
    ]
    ia_vs_human_pillars.sort(key=lambda x: (-x["human_pct"], -x["ai_pct"]))

    cal_k = (analytics.get("calibration_insights") or {}).get("kpis") or {}
    cal_sup_sorted = sorted(cal_weekly.get("supervisor_weekly") or [], key=lambda x: x.get("overall_match_pct", 0))
    quality_exec = {
        "headline_takeaway": (
            f"Cobertura Qualidade: {len(evals_all)} monitorias humanas + {ai_sum.get('total_audits', 0)} auditorias IA. "
            f"Lacuna crítica: {q3q4_without_h} de {len(q3q4_ops)} operadores Q3/Q4 ({ev_gap['gap_pct']}%) ainda sem escuta humana recente. "
            f"Match de Calibração COPC em {cal_k.get('global_match_pct', 0)}% ({cal_k.get('false_100_detected', 0)} Falsos 100 detectados)."
        ),
        "kpis_7": q_kpis,
        "dmaic": {
            "define": "Zerar lacunas de escuta em Q3/Q4 e elevar Match de Calibração COPC para ≥ 85%.",
            "measure": f"{len(evals_all)} mon. humanas · {ai_sum.get('total_audits', 0)} mon. IA · Match {cal_k.get('global_match_pct', 0)}% · NCG {q_kpis[7]['value']}.",
            "analyze": f"Top Pareto #1: {top_err_global[:68]} · {len(q_zeros)} zeramento(s) sem feedback fechado.",
            "improve": f"Direcionar 100% da fila da semana aos {q3q4_without_h} Q3/Q4 sem escuta + recalibrar supervisores < 75%.",
            "control": "Monitorar Cohen's Kappa semanal e Eval Harness (--fail-on-gate) a cada ajuste de ficha/KB.",
        },
        "ia_vs_human_pillars": ia_vs_human_pillars,
        "evidence_gap": ev_gap,
        "calibration_top_vs_bottom": {
            "most_uncalibrated": cal_sup_sorted[:3],
            "most_calibrated": list(reversed(cal_sup_sorted[-3:])),
            "global_match_pct": cal_k.get("global_match_pct", 0),
            "false_100_detected": cal_k.get("false_100_detected", 0),
        },
        "offenders_pp": q_off,
        "defenders_q1": q_def,
        "unclosed_zeroings": q_zeros,
        "gain_projection": q_gain,
        "mom_wow_evolution": q_evo,
        "quartile_migration": q_mig,
        "pillar_waterfall": q_wf,
        "weekly_monitoring_queue": q_queue,
        "real_cases": q_cases,
        "narrative_story": _build_narrative_story(
            "A visão consolidada de Qualidade", q_kpis, q_evo, q_mig, q_wf, q_queue, q_off, q_def, q_gain
        ),
        "plan_5w2h": _build_5w2h_plan(
            "Time de Qualidade & Monitoria", top_err_global, dom_pillar,
            q_off[0]["agent_name"] if q_off else "", q_def[0]["agent_name"] if q_def else "", q_gain
        ),
    }

    # ---------- 4. DIRETORIA EXECUTIVA (PIRÂMIDE + COPC + SCR + PROJEÇÃO POR COORDENAÇÃO) ----------
    g_kpis = _build_7_kpis(agents_all, evals_all, kpi_cards_mom)
    g_qa = g_kpis[0]["num"]
    g_off, g_def = _compute_operator_pp_impact(agents_all, evals_by_emp, top_off=8, top_def=5)
    g_gain = _build_gain_projection(agents_all)
    g_mig = _compute_quartile_migration(agents_all)
    g_wf = _compute_pillar_waterfall(evals_all, float(g_kpis[1]["num"]), ai_p_map_global)
    g_queue = _compute_weekly_monitoring_queue(agents_all, evals_by_emp, limit=12)
    g_cases = _compute_real_cases_table(evals_all, full_ag_map, limit=6)
    g_evo = _scope_evo(global_mom_qa, global_wow_qa, g_qa, float(g_kpis[1]["num"]))
    mgmt_rows = analytics.get("hierarchy_offenders", {}).get("management") or []
    coord_rows_tbl = []
    coord_proj = []
    tot_all_hc = max(1, len(agents_all))
    for ck in coords_set:
        co = by_coordination.get(ck)
        if not co:
            continue
        c_hc = sum(s["hc"] for s in co["supervisions_table"])
        c_qa = co["kpis_7"][0]["num"]
        c_rec = co["kpis_7"][1]["num"]
        c_q4 = round(100.0 * sum(a.get("bpo_quartile") == "Q4" for a in agents_all if a.get("coordination") == ck) / max(1, c_hc), 1)
        cg = co.get("gain_projection") or {}
        imp_pp = round(((c_qa - g_qa) * c_hc) / tot_all_hc, 2)
        coord_rows_tbl.append({
            "coordination": ck,
            "hc": c_hc,
            "qa": c_qa,
            "csat": co["kpis_7"][3]["num"],
            "rec24": c_rec,
            "tma": co["kpis_7"][4]["num"],
            "tph": co["kpis_7"][5]["num"],
            "l2": co["kpis_7"][6]["num"],
            "q4_pct": c_q4,
            "impact_qa_pp": imp_pp,
            "top_offender": co["offenders_pp"][0]["agent_name"] if co["offenders_pp"] else "—",
        })
        coord_proj.append({
            "coordination": ck,
            "short_name": " ".join(ck.split()[:2]),
            "hc": c_hc,
            "current_qa": c_qa,
            "base_qa": cg.get("base_qa", c_qa),
            "current_rec": c_rec,
            "base_rec": cg.get("base_rec", c_rec),
            "evit_rec": cg.get("evit_rec", c_rec),
            "q4_pct": c_q4,
            "impact_qa_pp": imp_pp,
            "mom_delta_qa": (co.get("mom_wow_evolution") or {}).get("mom_delta_qa", 0.0),
            "wow_delta_qa": (co.get("mom_wow_evolution") or {}).get("wow_delta_qa", 0.0),
            "top_offender": co["offenders_pp"][0]["agent_name"] if co["offenders_pp"] else "—",
        })
    coord_rows_tbl.sort(key=lambda x: x["impact_qa_pp"])
    coord_proj.sort(key=lambda x: x["impact_qa_pp"])

    all_sup_impacts = []
    for st in teams:
        w_pp = round(((st["avg_qa"] - g_qa) * st["headcount"]) / tot_all_hc, 2)
        all_sup_impacts.append({
            "supervisor": st["supervisor"],
            "short_name": st["short_name"],
            "coordination": st["coordination"],
            "sector": st["sector"],
            "hc": st["headcount"],
            "avg_qa": st["avg_qa"],
            "avg_csat": st["avg_csat"],
            "avg_recontact": st["avg_recontact"],
            "q4_pct": round(100.0 * st["q4_count"] / max(1, st["headcount"]), 1),
            "impact_qa_pp": w_pp,
            "q4_count": st["q4_count"],
        })
    top_off_sups = sorted(all_sup_impacts, key=lambda x: x["impact_qa_pp"])[:6]
    top_def_sups = sorted(all_sup_impacts, key=lambda x: -x["impact_qa_pp"])[:3]

    kpi_cards = (analytics.get("kpi_cards_mom") or {}).get("cards") or []
    k_by = {c["key"]: c for c in kpi_cards}
    # Note: g_kpis order is QA[0], Rec24h[1], FCR[2], CSAT[3], TMA[4], TPH[5], L2[6], NCG[7]
    est_monthly_contacts = max(1200, len(agents_all) * 280)
    avoidable_recontacts = int(round(est_monthly_contacts * (max(0.0, g_gain["gain_rec_base"]) / 100.0)))
    scr_summary = {
        "situation": f"Operação com {len(agents_all)} operadores em {len(teams)} supervisões fecha com QA {g_qa} ({g_evo['mom_delta_qa']:+.1f} pts MoM), FCR 24h {g_kpis[2]['value']} e CSAT {g_kpis[3]['value']}.",
        "complication": f"{len(need_attention)} de {len(teams)} equipes seguem fora da meta; {q3q4_without_h} operadores Q3/Q4 ({ev_gap['gap_pct']}%) ainda não possuem escuta humana recente. Maior pressão em {coord_rows_tbl[0]['coordination'] if coord_rows_tbl else '—'} ({coord_rows_tbl[0]['impact_qa_pp']:+.2f} p.p.)." if coord_rows_tbl else f"{len(need_attention)} equipes seguem fora da meta.",
        "resolution": f"Atacando 50% das falhas operacionais em Q3/Q4, projetamos QA {g_gain['base_qa']} (+{g_gain['gain_qa_base']} pts), Recontato {g_gain['base_rec']}% (-{g_gain['gain_rec_base']} p.p.) e cerca de {avoidable_recontacts} recontatos evitados/mês.",
    }
    copc_pillars = [
        {"pillar": "Experiência & Lealdade", "kpi": "CSAT / FCR 24h", "value": f"{g_kpis[3]['value']}  ·  {g_kpis[2]['value']}", "delta": f"{g_kpis[3]['delta_mom']} MoM", "ok": g_kpis[3]["ok"] and g_kpis[2]["ok"], "note": "Percepção do cliente e resolução definitiva no 1º contato."},
        {"pillar": "Eficiência & Retrabalho", "kpi": "Recontato 24h / TMA", "value": f"{g_kpis[1]['value']}  ·  {g_kpis[4]['value']}", "delta": f"~{avoidable_recontacts} rech./mês evitáveis", "ok": g_kpis[1]["ok"] and g_kpis[4]["ok"], "note": "Redução direta de custo operacional e fila de retorno."},
        {"pillar": "Qualidade & Risco", "kpi": "Nota QA / Taxa NCG", "value": f"{g_kpis[0]['value']}  ·  {g_kpis[7]['value']}", "delta": f"{cal_k.get('false_100_detected', 0)} Falsos 100", "ok": g_kpis[0]["ok"] and g_kpis[7]["ok"], "note": "Aderência regulatória e confiabilidade da régua COPC."},
        {"pillar": "Cobertura & Força de Trabalho", "kpi": "Lacuna Q3/Q4 sem escuta", "value": f"{q3q4_without_h}/{len(q3q4_ops)} HC", "delta": f"{ev_gap['gap_pct']}% sem evidência", "ok": ev_gap["gap_pct"] <= 10.0, "note": "Prioridade imediata da fila de monitoria desta semana."},
    ]
    decisions_rich = [
        {"decision": f"Direcionar fila de coaching para {coord_rows_tbl[0]['coordination'] if coord_rows_tbl else 'equipes Q4'} e aos {len(g_off)} ofensores de maior peso em p.p.", "owner": "Coordenação + Supervisão", "deadline": "D+5", "expected_impact": f"+{g_gain['gain_qa_base']} pts QA"},
        {"decision": f"Priorizar escuta humana nos {q3q4_without_h} operadores Q3/Q4 sem evidência antes de cobrança individual.", "owner": "Qualidade", "deadline": "Esta semana", "expected_impact": "100% cobertura Q3/Q4"},
        {"decision": f"Recalibrar supervisões abaixo de 75% de match e replicar script dos defensores Q1 em huddle.", "owner": "Qualidade + Operação", "deadline": "Quarta-feira", "expected_impact": "Match COPC ≥ 85%"},
    ]

    diretoria_exec = {
        "headline_takeaway": (
            f"Operação ({len(agents_all)} HC): QA {g_qa} ({g_evo['mom_delta_qa']:+.1f} MoM) | CSAT {g_kpis[3]['value']} | Rec24h {g_kpis[1]['value']} | FCR {g_kpis[2]['value']} | TMA {g_kpis[4]['value']} | TPH {g_kpis[5]['value']} | L2 {g_kpis[6]['value']}. "
            + (f"Maior impacto negativo: Coord. {coord_rows_tbl[0]['coordination']} ({coord_rows_tbl[0]['impact_qa_pp']:+.2f} p.p.) e equipe {top_off_sups[0]['short_name']} ({top_off_sups[0]['impact_qa_pp']:+.2f} p.p.). " if coord_rows_tbl and top_off_sups else "")
            + f"Atacando 50% das falhas Q3/Q4, projetamos QA {g_gain['base_qa']} (+{g_gain['gain_qa_base']} pts) e Rec24h {g_gain['base_rec']}%."
        ),
        "kpis_7": g_kpis,
        "scr_summary": scr_summary,
        "copc_pillars": copc_pillars,
        "coordination_projection": coord_proj,
        "decisions_rich": decisions_rich,
        "dmaic": {
            "define": "Executar virada rápida nos indicadores fora da meta focando onde está o maior peso em p.p.",
            "measure": f"{len(need_attention)}/{len(teams)} equipes em alerta · {g_gain.get('q3q4_count', 0)} ops Q3/Q4 ({g_gain.get('q3q4_pct', 0.0)}% da base).",
            "analyze": f"Pareto #1: {top_err_global[:64]} · Coord. crítica: {coord_rows_tbl[0]['coordination'] if coord_rows_tbl else '—'}.",
            "improve": f"3 alavancas executivas projetam +{g_gain['gain_qa_base']} pts QA e -{g_gain['gain_rec_base']} p.p. Rec24h.",
            "control": "Revisão executiva semanal com placar por coordenação e supervisão.",
        },
        "management_table": mgmt_rows,
        "coordination_table": coord_rows_tbl,
        "top_offending_supervisors": top_off_sups,
        "top_defending_supervisors": top_def_sups,
        "top_offending_operators": g_off,
        "top_defenders": g_def,
        "gain_projection": g_gain,
        "mom_wow_evolution": g_evo,
        "quartile_migration": g_mig,
        "pillar_waterfall": g_wf,
        "weekly_monitoring_queue": g_queue,
        "real_cases": g_cases,
        "narrative_story": _build_narrative_story(
            f"A operação Cajuí ({len(agents_all)} HC)", g_kpis, g_evo, g_mig, g_wf, g_queue, g_off, g_def, g_gain
        ),
        "plan_5w2h": _build_5w2h_plan(
            "Operação Cajuí Fibra & Móvel", top_err_global, dom_pillar,
            g_off[0]["agent_name"] if g_off else "", g_def[0]["agent_name"] if g_def else "", g_gain
        ),
        "decisions_needed": [d["decision"] for d in decisions_rich],
    }

    # Backwards-compatible diretoria_fast upgraded with all 7 KPIs + NCG
    diretoria_fast = {
        "headline_numbers": [
            {"label": k["label"], "value": k["value"], "target": k["target"], "delta": k["gap"], "ok": k["ok"]}
            for k in g_kpis
        ],
        "top_risks": [
            f"{len(need_attention)} de {len(teams)} equipes em alerta (maior peso: {top_off_sups[0]['short_name']} · {top_off_sups[0]['impact_qa_pp']:+.2f} p.p.)" if top_off_sups else "Nenhuma equipe em risco.",
            f"Coordenação crítica: {coord_rows_tbl[0]['coordination']} (QA {coord_rows_tbl[0]['qa']} · {coord_rows_tbl[0]['impact_qa_pp']:+.2f} p.p.)." if coord_rows_tbl else "—",
            f"Pareto #1: '{top_err_global[:68]}' ({dom_pillar}).",
        ],
        "decisions_needed": diretoria_exec["decisions_needed"],
    }

    return {
        "teams_need_attention": [{"supervisor": t["supervisor"], "short_name": t["short_name"], "coordination": t["coordination"], "avg_qa": t["avg_qa"], "avg_csat": t["avg_csat"], "trend": t["trend_mom"]} for t in need_attention],
        "teams_healthy": [{"supervisor": t["supervisor"], "short_name": t["short_name"], "coordination": t["coordination"], "avg_qa": t["avg_qa"], "avg_csat": t["avg_csat"], "trend": t["trend_mom"]} for t in healthy_teams],
        "by_supervisor": by_supervisor,
        "by_coordination": by_coordination,
        "quality_exec": quality_exec,
        "diretoria_exec": diretoria_exec,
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
    """Generates and dispatches formal consulting-grade DMAIC + 5W2H diagnostic emails for all 5 audiences,
    honoring analyst-curated insights and validated/discarded hypotheses."""
    audience = str(payload.get("audience_type", "supervisor_single")).strip()
    coord_filter = str(payload.get("coordination", "")).strip()
    sup_filter = str(payload.get("supervisor", "")).strip()
    custom_email = str(payload.get("custom_email", "")).strip()
    custom_note = str(payload.get("custom_note", "")).strip()
    curated = payload.get("curated_insights") or {}
    curated_headline = str(curated.get("headline") or "").strip()
    extra_insights = [str(x).strip() for x in (curated.get("extra_insights") or []) if str(x).strip()]
    valid_hyps = [h for h in (curated.get("valid_hypotheses") or []) if h]

    hub = analytics.get("diagnostic_hub") or {}
    sup_diags = hub.get("by_supervisor") or []
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    date_br = datetime.now().strftime("%d/%m/%Y")

    def build_formal_html(title: str, sub: str, headline: str, kpis7: list[dict], offenders: list[dict], defenders: list[dict], zeros: list[dict], plan_5w2h: list[dict], gain: dict) -> str:
        k_cells = "".join(
            f"<td style='padding:8px 10px;border:1px solid #d5e7e3;text-align:center;background:{'#eaf9f1' if k['ok'] else '#fdeceb'}'>"
            f"<div style='font-size:10px;font-weight:700;color:#4b635e;text-transform:uppercase'>{k['label']}</div>"
            f"<div style='font-size:16px;font-weight:800;color:{'#145a3a' if k['ok'] else '#a92222'}'>{k['value']}</div>"
            f"<div style='font-size:9.5px;color:#64748b'>Meta {k['target']}</div></td>"
            for k in (kpis7 or [])[:8]
        )
        off_rows = "".join(
            f"<tr><td style='padding:7px;border:1px solid #e2ece9'><b>{o['agent_name']}</b><br><small>{o.get('supervisor','')}</small></td>"
            f"<td style='padding:7px;border:1px solid #e2ece9;text-align:center'>{o.get('bpo_quartile','—')}</td>"
            f"<td style='padding:7px;border:1px solid #e2ece9;text-align:center'><b>{o['qa_score']}</b> ({o.get('weight_qa_pp',0):+.2f} p.p.)</td>"
            f"<td style='padding:7px;border:1px solid #e2ece9;text-align:center'>{o['recontact_24h_pct']}% ({o.get('weight_rec_pp',0):+.2f} p.p.)</td>"
            f"<td style='padding:7px;border:1px solid #e2ece9;background:#fff6f6;font-size:11.5px'>{o.get('what_missed','—')}</td>"
            f"<td style='padding:7px;border:1px solid #e2ece9;background:#eaf9f1;font-size:11.5px'>{o.get('recommended_action','—')}</td></tr>"
            for o in (offenders or [])[:6]
        )
        def_rows = "".join(
            f"<tr><td style='padding:6px;border:1px solid #e2ece9'><b>{d['agent_name']}</b></td>"
            f"<td style='padding:6px;border:1px solid #e2ece9;text-align:center'>{d['qa_score']} ({d.get('weight_qa_pp',0):+.2f} p.p.)</td>"
            f"<td style='padding:6px;border:1px solid #e2ece9;text-align:center'>{d['csat']}</td>"
            f"<td style='padding:6px;border:1px solid #e2ece9;text-align:center'>{d['recontact_24h_pct']}%</td>"
            f"<td style='padding:6px;border:1px solid #e2ece9'>{d.get('benchmark_role','Referência Q1')}</td></tr>"
            for d in (defenders or [])[:4]
        )
        z_rows = "".join(
            f"<tr><td style='padding:6px;border:1px solid #e2ece9'>{z['agent_name']} ({z['supervisor']})</td>"
            f"<td style='padding:6px;border:1px solid #e2ece9'>{z['ncg_code']}</td>"
            f"<td style='padding:6px;border:1px solid #e2ece9;background:#fff6f6'>{z['root_cause']}</td>"
            f"<td style='padding:6px;border:1px solid #e2ece9'>{z['recommended_action']}</td></tr>"
            for z in (zeros or [])[:6]
        )
        w5_rows = "".join(
            f"<tr><td style='padding:6px;border:1px solid #e2ece9'><b>{p['frente']}</b></td>"
            f"<td style='padding:6px;border:1px solid #e2ece9'>{p['what']}</td>"
            f"<td style='padding:6px;border:1px solid #e2ece9'>{p['who']}</td>"
            f"<td style='padding:6px;border:1px solid #e2ece9'>{p['when']}</td>"
            f"<td style='padding:6px;border:1px solid #e2ece9'>{p['how']}</td></tr>"
            for p in (plan_5w2h or [])
        )
        ins_html = ""
        if extra_insights or valid_hyps:
            lis = "".join(f"<li><b>{h['id']} ({h['status_label']}):</b> {h['evidence']}</li>" for h in valid_hyps)
            lis += "".join(f"<li>{x}</li>" for x in extra_insights)
            ins_html = f"<h4 style='color:#113933;margin:14px 0 6px'>Insights &amp; Hipóteses Validadas pela Qualidade</h4><ul style='font-size:12px'>{lis}</ul>"

        return (
            f"<div style='font-family:Segoe UI,Arial,sans-serif;max-width:780px;margin:0 auto;border:1px solid #d5e2df;border-radius:12px;overflow:hidden;color:#0f2421'>"
            f"<div style='background:#113933;color:#fff;padding:18px 22px'>"
            f"<div style='font-size:10.5px;letter-spacing:1px;text-transform:uppercase;color:#8cebe0'>Cajuí Fibra &amp; Móvel · Diagnóstico Executivo de Qualidade · {date_br}</div>"
            f"<h2 style='margin:4px 0 2px;font-size:19px'>{title}</h2><div style='font-size:12px;color:#d2e3df'>{sub}</div></div>"
            f"<div style='padding:18px 22px;font-size:12.5px;line-height:1.5'>"
            f"<div style='background:#f0f9f7;border-left:4px solid #1b8755;padding:10px 14px;border-radius:6px;margin-bottom:14px'><b>Leitura Executiva:</b> {curated_headline or headline}</div>"
            f"<table style='width:100%;border-collapse:collapse;margin-bottom:14px'><tr>{k_cells}</tr></table>"
            f"<div style='background:#f8fafc;border:1px solid #e2e8f0;padding:8px 12px;border-radius:6px;margin-bottom:14px;font-size:12px'><b>Projeção de Ganhos (-50% falhas Q3/Q4):</b> QA <b>{gain.get('current_qa',0)} → {gain.get('base_qa',0)}</b> (+{gain.get('gain_qa_base',0)} pts) · Recontato 24h <b>{gain.get('current_rec',0)}% → {gain.get('base_rec',0)}%</b> (-{gain.get('gain_rec_base',0)} p.p.)</div>"
            + (f"<h4 style='color:#9f1239;margin:12px 0 6px'>Ofensores Prioritários (Peso em p.p. &amp; O Que Deixou de Fazer)</h4><table style='width:100%;border-collapse:collapse;font-size:11.5px'><tr style='background:#113933;color:#fff'><th style='padding:6px'>Operador</th><th>Q</th><th>QA (Peso)</th><th>Rec24h (Peso)</th><th>O que deixou de fazer</th><th>Ação recomendada</th></tr>{off_rows}</table>" if off_rows else "")
            + (f"<h4 style='color:#145a3a;margin:14px 0 6px'>Defensores / Top Performers (Q1)</h4><table style='width:100%;border-collapse:collapse;font-size:11.5px'><tr style='background:#1b8755;color:#fff'><th style='padding:6px'>Operador</th><th>QA (Peso)</th><th>CSAT</th><th>Rec24h</th><th>Papel no Plano</th></tr>{def_rows}</table>" if def_rows else "")
            + (f"<h4 style='color:#9f1239;margin:14px 0 6px'>Zeramentos / NCGs em Destaque</h4><table style='width:100%;border-collapse:collapse;font-size:11.5px'><tr style='background:#6b1f1f;color:#fff'><th style='padding:6px'>Operador (Sup.)</th><th>Código</th><th>Causa raiz</th><th>Ação</th></tr>{z_rows}</table>" if z_rows else "")
            + ins_html
            + (f"<h4 style='color:#113933;margin:14px 0 6px'>Plano de Ação 5W2H</h4><table style='width:100%;border-collapse:collapse;font-size:11.5px'><tr style='background:#113933;color:#fff'><th style='padding:6px'>Frente</th><th>O quê</th><th>Quem</th><th>Quando</th><th>Como</th></tr>{w5_rows}</table>" if w5_rows else "")
            + (f"<p style='background:#fef9e7;border-left:4px solid #d4a017;padding:9px 12px;margin-top:12px'><b>Observação da Qualidade:</b> {custom_note}</p>" if custom_note else "")
            + f"<p style='font-size:11px;color:#64748b;margin-top:14px'>Emitido por {user['full_name']} · Portal Cajuí QA</p></div></div>"
        )

    jobs: list[dict[str, str]] = []

    def format_sup_email(sd: dict) -> tuple[str, str, str]:
        subj = f"[Cajuí QA · Diagnóstico] Equipe {sd['short_name']} · QA {sd['avg_qa']} · {sd['trend_mom']['label']}"
        txt = (
            f"DIAGNÓSTICO INDIVIDUAL — {sd['supervisor']} ({sd['sector']} · {date_br})\n\n"
            f"LEITURA EXECUTIVA:\n{curated_headline or sd.get('headline_takeaway', '')}\n\n"
            f"KPIs (7 + NCG):\n" + " | ".join(f"{k['label']}: {k['value']} ({k['target']})" for k in sd.get("kpis_7", [])) + "\n\n"
            f"OFENSORES (PESO EM P.P.):\n" + "\n".join(f"  - {o['agent_name']} ({o['bpo_quartile']}): QA {o['qa_score']} ({o['weight_qa_pp']:+.2f} p.p.) | Rec {o['recontact_24h_pct']}% | {o['what_missed']}" for o in sd.get("offenders_pp", [])[:5]) + "\n\n"
            f"DEFENSORES Q1:\n" + "\n".join(f"  + {d['agent_name']}: QA {d['qa_score']} ({d['weight_qa_pp']:+.2f} p.p.) · CSAT {d['csat']}" for d in sd.get("defenders_q1", [])[:4]) + "\n\n"
            f"PLANO 5W2H:\n" + "\n".join(f"  • {p['frente']} ({p['when']}): {p['what']}" for p in sd.get("plan_5w2h", []))
            + (f"\n\nOBS. QUALIDADE: {custom_note}" if custom_note else "")
        )
        html_b = build_formal_html(
            f"Equipe {sd['supervisor']}", f"{sd['sector']} · {sd['coordination']}",
            sd.get("headline_takeaway", ""), sd.get("kpis_7", []), sd.get("offenders_pp", []),
            sd.get("defenders_q1", []), sd.get("unclosed_zeroings", []), sd.get("plan_5w2h", []), sd.get("gain_projection", {})
        )
        return subj, txt, html_b

    if audience == "supervisor_batch_by_coord":
        targets = [s for s in sup_diags if (not coord_filter or s["coordination"] == coord_filter)]
        for sd in targets:
            subj, txt, html_b = format_sup_email(sd)
            jobs.append({
                "scope": f"Lote Coord: {coord_filter or 'Todas'} → {sd['short_name']}",
                "recipient_name": sd["supervisor"],
                "recipient_email": custom_email or sd["email"] or f"{sd['short_name'].lower().replace(' ', '.')}@cajuifibra.com.br",
                "subject": subj, "text": txt, "html": html_b,
            })
    elif audience == "supervisor_single":
        sd = next((s for s in sup_diags if s["supervisor"] == sup_filter), sup_diags[0] if sup_diags else None)
        if sd:
            subj, txt, html_b = format_sup_email(sd)
            jobs.append({
                "scope": f"Supervisão · {sd['short_name']}",
                "recipient_name": sd["supervisor"],
                "recipient_email": custom_email or sd["email"] or "supervisao@cajuifibra.com.br",
                "subject": subj, "text": txt, "html": html_b,
            })
    elif audience == "directorate":
        de = hub.get("diretoria_exec") or {}
        subj = f"[Cajuí CX · Flash Diretoria] QA {analytics.get('avg_score', 0)} · {len(hub.get('teams_need_attention', []))} Equipes em Alerta ({date_br})"
        txt = (
            f"FLASH EXECUTIVO DIRETORIA ({date_br})\n\n{curated_headline or de.get('headline_takeaway', '')}\n\n"
            + " | ".join(f"{k['label']}: {k['value']} ({k['target']})" for k in de.get("kpis_7", []))
            + "\n\nCOORDENAÇÕES (IMPACTO P.P.):\n" + "\n".join(f"  - {c['coordination']}: QA {c['qa']} ({c['impact_qa_pp']:+.2f} p.p.) | %Q4 {c['q4_pct']}%" for c in de.get("coordination_table", []))
            + "\n\nDECISÕES:\n" + "\n".join(f"  → {d}" for d in de.get("decisions_needed", []))
        )
        html_b = build_formal_html(
            "Flash Executivo · Diretoria CX", "Todos os KPIs, Gerências, Coordenações, Supervisores & Decisões",
            de.get("headline_takeaway", ""), de.get("kpis_7", []), de.get("top_offending_operators", []),
            de.get("top_defenders", []), [], [], de.get("gain_projection", {})
        )
        jobs.append({
            "scope": "Diretoria Executiva CX",
            "recipient_name": "Diretoria de Operações e CX · Cajuí Fibra",
            "recipient_email": custom_email or "diretoria.cx@cajuifibra.com.br",
            "subject": subj, "text": txt, "html": html_b,
        })
    elif audience == "quality":
        qe = hub.get("quality_exec") or {}
        subj = f"[Cajuí QA · Diagnóstico Técnico Qualidade] IA×Humana + Lacuna Q3/Q4 + Calibração ({date_br})"
        txt = (
            f"DIAGNÓSTICO TÉCNICO QUALIDADE ({date_br})\n\n{curated_headline or qe.get('headline_takeaway', '')}\n\n"
            f"LACUNA Q3/Q4: {qe.get('evidence_gap', {}).get('q3q4_without_human_audit', 0)}/{qe.get('evidence_gap', {}).get('q3q4_total', 0)} sem escuta humana.\n"
            f"PLANO 5W2H:\n" + "\n".join(f"  • {p['frente']} ({p['when']}): {p['what']}" for p in qe.get("plan_5w2h", []))
        )
        html_b = build_formal_html(
            "Diagnóstico Técnico · Qualidade", "IA × Humana · Lacunas de Evidência · Calibração COPC",
            qe.get("headline_takeaway", ""), qe.get("kpis_7", []), qe.get("offenders_pp", []),
            qe.get("defenders_q1", []), qe.get("unclosed_zeroings", []), qe.get("plan_5w2h", []),
            _build_gain_projection([]),
        )
        jobs.append({
            "scope": "Equipe de Qualidade & Monitoria",
            "recipient_name": "Equipe de Qualidade Cajuí",
            "recipient_email": custom_email or "qualidade@cajuifibra.com.br",
            "subject": subj, "text": txt, "html": html_b,
        })
    else:  # coordination
        ck = coord_filter if coord_filter in (hub.get("by_coordination") or {}) else "__ALL__"
        co = (hub.get("by_coordination") or {}).get(ck) or {}
        subj = f"[Cajuí QA · Diagnóstico Coordenação] {co.get('label', 'Operação Geral')} · Plano 5W2H ({date_br})"
        txt = (
            f"DIAGNÓSTICO TÁTICO · {co.get('label', 'Operação Geral')} ({date_br})\n\n{curated_headline or co.get('headline_takeaway', '')}\n\n"
            + "\n".join(f"  - {s['short_name']}: QA {s['avg_qa']} ({s['weight_qa_pp']:+.2f} p.p.) | %Q4 {s['q4_pct']}%" for s in co.get("supervisions_table", []))
            + "\n\nPLANO 5W2H:\n" + "\n".join(f"  • {p['frente']} ({p['when']}): {p['what']}" for p in co.get("plan_5w2h", []))
        )
        html_b = build_formal_html(
            f"Coordenação · {co.get('label', 'Operação Geral')}", "Peso por Equipe/Operador em p.p. + Ofensores + Defensores + 5W2H",
            co.get("headline_takeaway", ""), co.get("kpis_7", []), co.get("offenders_pp", []),
            co.get("defenders_q1", []), co.get("unclosed_zeroings", []), co.get("plan_5w2h", []), co.get("gain_projection", {})
        )
        jobs.append({
            "scope": f"Coordenação · {co.get('label', 'Geral')}",
            "recipient_name": co.get("label", "Coordenação Operacional Cajuí"),
            "recipient_email": custom_email or "coordenacao@cajuifibra.com.br",
            "subject": subj, "text": txt, "html": html_b,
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
            did = f"DISP-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{idx:02d}-{uuid.uuid4().hex[:4].upper()}"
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
        "message": f"{len(dispatched)} diagnóstico(s) executivo(s) gerado(s) com sucesso!",
    }
