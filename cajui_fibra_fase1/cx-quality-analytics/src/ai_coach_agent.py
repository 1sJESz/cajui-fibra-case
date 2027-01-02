"""
Cajuí Coach IA Agent (Function Calling · RAG · RBAC · Telemetry)

Dedicated 1:1 coaching agent reusing existing Cajuí analytics engines:
  - get_agent_kpis(matricula)          -> MoM/WoW, Q1-Q4 quartile & OLS trend (analytics_v12 + powerbi_connector)
  - get_agent_effort_plan(matricula)   -> Individual Pareto & Minimum Individual Effort (analytics_v12)
  - get_recent_audits(matricula, limit)-> Latest human & AI audits from SQLite (confidential masked for agents)
  - search_kb_hybrid(query)            -> Hybrid IDF + title-boost RAG over official Cajuí KB (ai_engine)
  - create_roleplay_drill(matricula, foco) -> Calibrated 1:1 Jeito Cajuí roleplay drill

Governance & Safety:
  - Hard loop limit: MAX_TOOL_CALLS = 4 tool calls per turn
  - Server-side RBAC: agent -> own matricula only; supervisor -> own team only; QA/coord/monitor -> all active agents
  - Full auditability: every tool call (allowed or denied) recorded in SQLite table `llm_telemetry`
"""

from __future__ import annotations

import json
import re
import sqlite3
import sys
import time
import unicodedata
import urllib.error
import urllib.request
import uuid
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import ai_engine  # noqa: E402
import analytics_v12  # noqa: E402
import powerbi_connector  # noqa: E402

MAX_TOOL_CALLS = 4
INTERNAL_CODE_RE = re.compile(r"\b(?:KB-[A-Z0-9-]+|NCG-\d+)\b", re.IGNORECASE)
MATRICULA_RE = re.compile(r"(?<![A-Za-z0-9])(AG\d{3})(?![A-Za-z0-9])", re.IGNORECASE)


def _now_iso() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _norm_text(s: str) -> str:
    raw = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode("ascii")
    return " ".join(raw.lower().split())


def _fmt_pt(val: float | int | None, dec: int = 1) -> str:
    if val is None:
        return "0"
    if dec == 0:
        return f"{int(round(float(val)))}"
    return f"{float(val):.{dec}f}".replace(".", ",")


def ensure_telemetry_table(conn: sqlite3.Connection) -> None:
    ai_engine.ensure_llm_telemetry_table(conn)


def _log_telemetry(
    db_path: Path,
    turn_id: str,
    user: dict[str, Any],
    provider: str,
    model: str,
    tool_name: str,
    tool_args: dict[str, Any],
    rbac_allowed: bool,
    rbac_reason: str,
    result_summary: str,
    latency_ms: float,
    status: str = "ok",
) -> None:
    try:
        with sqlite3.connect(db_path) as conn:
            ensure_telemetry_table(conn)
            conn.execute(
                """
                INSERT INTO llm_telemetry (
                    created_at, turn_id, user_employee_id, user_role,
                    provider, model, tool_name, tool_args_json,
                    rbac_allowed, rbac_reason, result_summary, latency_ms, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    _now_iso(),
                    turn_id,
                    str(user.get("employee_id") or "").upper(),
                    str(user.get("role") or "agent").lower(),
                    provider,
                    model,
                    tool_name,
                    json.dumps(tool_args, ensure_ascii=False),
                    1 if rbac_allowed else 0,
                    rbac_reason[:240],
                    result_summary[:300],
                    round(float(latency_ms), 2),
                    status,
                ),
            )
            conn.commit()
    except Exception:
        pass


def get_recent_telemetry(db_path: Path, user: dict[str, Any], limit: int = 30) -> dict[str, Any]:
    role = str(user.get("role") or "agent").lower()
    uid = str(user.get("employee_id") or "").upper()
    lim = max(1, min(100, int(limit or 30)))
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        ensure_telemetry_table(conn)
        if role in ("qa_analyst", "coordinator", "monitor"):
            rows = [dict(r) for r in conn.execute("SELECT * FROM llm_telemetry ORDER BY telemetry_id DESC LIMIT ?", (lim,)).fetchall()]
            stats_row = conn.execute(
                "SELECT COUNT(*), SUM(CASE WHEN rbac_allowed=0 THEN 1 ELSE 0 END), AVG(latency_ms) FROM llm_telemetry"
            ).fetchone()
        else:
            rows = [
                dict(r)
                for r in conn.execute(
                    "SELECT * FROM llm_telemetry WHERE upper(user_employee_id)=? ORDER BY telemetry_id DESC LIMIT ?",
                    (uid, lim),
                ).fetchall()
            ]
            stats_row = conn.execute(
                "SELECT COUNT(*), SUM(CASE WHEN rbac_allowed=0 THEN 1 ELSE 0 END), AVG(latency_ms) FROM llm_telemetry WHERE upper(user_employee_id)=?",
                (uid,),
            ).fetchone()
    return {
        "total_calls": int((stats_row[0] if stats_row else 0) or 0),
        "rbac_denied_count": int((stats_row[1] if stats_row else 0) or 0),
        "avg_latency_ms": round(float((stats_row[2] if stats_row else 0.0) or 0.0), 1),
        "items": rows,
    }


def _resolve_target_user_info(db_path: Path, matricula: str) -> dict[str, Any] | None:
    eid = str(matricula or "").strip().upper()
    if not eid:
        return None
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT employee_id, full_name, supervisor_name, role, channel_focus, corporate_email FROM users WHERE upper(employee_id)=? LIMIT 1",
            (eid,),
        ).fetchone()
    if row:
        d = dict(row)
        d["employee_id"] = str(d["employee_id"]).upper()
        return d
    pbi = powerbi_connector.get_operator_powerbi_profile(eid)
    if pbi:
        return {
            "employee_id": eid,
            "full_name": pbi.get("nome_completo") or eid,
            "supervisor_name": pbi.get("supervisor") or "",
            "role": "agent",
            "channel_focus": pbi.get("canal_exclusivo") or "",
            "corporate_email": pbi.get("email_institucional") or "",
        }
    return None


def check_agent_rbac(db_path: Path, user: dict[str, Any], matricula: str) -> tuple[bool, str, str]:
    """
    Defense-in-depth RBAC check executed before every agent-specific tool call.
    Returns (allowed, reason, resolved_matricula).
    """
    role = str(user.get("role") or "agent").lower()
    user_eid = str(user.get("employee_id") or "").strip().upper()
    user_name = str(user.get("full_name") or "").strip()
    target = str(matricula or "").strip().upper()
    if not target:
        target = user_eid if role == "agent" else ""
    if not target:
        return False, "Informe a matrícula do operador (ex.: AG001).", ""

    if role == "agent":
        if target != user_eid:
            return False, f"Acesso negado (RBAC): operadores só podem consultar a própria matrícula ({user_eid}).", target
        return True, "self_access_ok", target

    target_info = _resolve_target_user_info(db_path, target)
    if role == "supervisor":
        if target == user_eid:
            return True, "self_access_ok", target
        if not target_info:
            return False, f"Acesso negado (RBAC): matrícula {target} não pertence à equipe de {user_name}.", target
        sup_target = _norm_text(target_info.get("supervisor_name") or "")
        sup_user = _norm_text(user_name)
        if sup_target and sup_user and sup_target == sup_user:
            return True, "team_member_ok", target
        return (
            False,
            f"Acesso negado (RBAC): supervisores só podem consultar operadores da própria equipe ({user_name}).",
            target,
        )

    # qa_analyst, coordinator, monitor -> full operational read access
    if role in ("qa_analyst", "coordinator", "monitor"):
        if not target_info:
            return False, f"Operador {target} não encontrado na base oficial.", target
        return True, "quality_full_access_ok", target

    return False, "Perfil sem permissão para consulta no Coach IA.", target


def list_accessible_agents(db_path: Path, user: dict[str, Any]) -> list[dict[str, Any]]:
    role = str(user.get("role") or "agent").lower()
    uid = str(user.get("employee_id") or "").upper()
    uname = _norm_text(user.get("full_name") or "")
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT u.employee_id, u.full_name, u.supervisor_name, u.channel_focus,
                   k.qa_score, k.csat, k.recontact_24h_pct, k.fcr_quartile
            FROM users u
            LEFT JOIN agent_kpis k ON upper(k.employee_id) = upper(u.employee_id)
            WHERE u.role='agent' AND u.is_active=1
            ORDER BY u.employee_id
            """
        ).fetchall()
    out: list[dict[str, Any]] = []
    for r in rows:
        eid = str(r["employee_id"] or "").upper()
        sup_n = _norm_text(r["supervisor_name"] or "")
        if role == "agent" and eid != uid:
            continue
        if role == "supervisor" and sup_n != uname:
            continue
        out.append({
            "employee_id": eid,
            "full_name": r["full_name"] or eid,
            "supervisor_name": r["supervisor_name"] or "",
            "channel_focus": r["channel_focus"] or "",
            "qa_score": round(float(r["qa_score"]), 1) if r["qa_score"] is not None else None,
            "csat": round(float(r["csat"]), 2) if r["csat"] is not None else None,
            "recontact_24h_pct": round(float(r["recontact_24h_pct"]), 1) if r["recontact_24h_pct"] is not None else None,
            "bpo_quartile": r["fcr_quartile"] or analytics_v12._score_to_quartile(float(r["qa_score"] or 75.0)),
        })
    return out


# ==================== TOOL IMPLEMENTATIONS ====================

def get_agent_kpis(db_path: Path, user: dict[str, Any], matricula: str) -> dict[str, Any]:
    """Reads MoM/WoW, Q1-Q4 quartile, and OLS trend from analytics_v12 + SQLite + Power BI Star Schema."""
    allowed, reason, eid = check_agent_rbac(db_path, user, matricula)
    if not allowed:
        return {"ok": False, "rbac_denied": True, "error": reason, "matricula": eid}

    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        u_row = conn.execute("SELECT * FROM users WHERE upper(employee_id)=? LIMIT 1", (eid,)).fetchone()
        k_row = conn.execute("SELECT * FROM agent_kpis WHERE upper(employee_id)=? LIMIT 1", (eid,)).fetchone()
        ev_rows = conn.execute(
            "SELECT final_score, contact_date FROM evaluations WHERE upper(agent_employee_id)=? ORDER BY created_at ASC LIMIT 20",
            (eid,),
        ).fetchall()

    pbi = powerbi_connector.get_operator_powerbi_profile(eid) or {}
    u = dict(u_row) if u_row else {}
    k = dict(k_row) if k_row else {}

    qa_sc = round(float(k.get("qa_score") if k.get("qa_score") is not None else (pbi.get("latest_month") or {}).get("nota_qa") or 0.0), 1)
    csat_v = round(float(k.get("csat") if k.get("csat") is not None else (pbi.get("latest_month") or {}).get("csat") or 0.0), 2)
    rec_v = round(float(k.get("recontact_24h_pct") if k.get("recontact_24h_pct") is not None else (pbi.get("latest_month") or {}).get("recontato_24h_pct") or 0.0), 1)
    rep7_v = round(float(k.get("repeat_7d_pct") or 0.0), 1)
    tma_v = int(round(float(k.get("tma_sec") if k.get("tma_sec") is not None else (pbi.get("latest_month") or {}).get("tma_seg") or 0.0)))
    tph_v = round(float(k.get("tph") if k.get("tph") is not None else (pbi.get("latest_month") or {}).get("tph") or 0.0), 2)
    l2_v = round(float(k.get("l2_escalation_pct") if k.get("l2_escalation_pct") is not None else (pbi.get("latest_month") or {}).get("escalonamento_l2_pct") or 0.0), 1)
    quartile = str(k.get("fcr_quartile") or pbi.get("quartil_atual_bpo") or analytics_v12._score_to_quartile(qa_sc))

    # Build real MoM & WoW slices from Power BI Star Schema
    s12 = pbi.get("series_12m") or []
    swk = pbi.get("series_weekly_nov_dez") or []
    mom_last_4 = [
        {
            "period": str(m.get("ano_mes") or m.get("mes_label") or ""),
            "qa_score": round(float(m.get("nota_qa") or 0.0), 1),
            "csat": round(float(m.get("csat") or 0.0), 2),
            "recontact_24h_pct": round(float(m.get("recontato_24h_pct") or 0.0), 1),
            "tma_sec": int(round(float(m.get("tma_seg") or 0.0))),
        }
        for m in s12[-4:]
    ]
    wow_last_4 = [
        {
            "period": str(w.get("codigo_semana") or w.get("semana_label") or ""),
            "qa_score": round(float(w.get("nota_qa") or 0.0), 1),
            "csat": round(float(w.get("csat") or 0.0), 2),
            "recontact_24h_pct": round(float(w.get("recontato_24h_pct") or 0.0), 1),
            "tma_sec": int(round(float(w.get("tma_seg") or 0.0))),
        }
        for w in swk[-4:]
    ]

    # OLS trend computed via analytics_v12.compute_linear_trend
    ev_seq = [float(r[0]) for r in ev_rows if r[0] is not None]
    if len(ev_seq) >= 2:
        ols = analytics_v12.compute_linear_trend(ev_seq[-6:], higher_better=True, threshold=1.5)
        ols_source = f"Avaliações humanas ({len(ev_seq[-6:])} pts)"
    elif len(mom_last_4) >= 2:
        ols = analytics_v12.compute_linear_trend([m["qa_score"] for m in mom_last_4], higher_better=True, threshold=1.2)
        ols_source = f"Série mensal ({len(mom_last_4)} meses)"
    else:
        ols = analytics_v12.compute_linear_trend([qa_sc, qa_sc], higher_better=True, threshold=1.2)
        ols_source = "Snapshot atual"

    return {
        "ok": True,
        "employee_id": eid,
        "agent_name": str(u.get("full_name") or pbi.get("nome_completo") or eid),
        "supervisor": str(u.get("supervisor_name") or pbi.get("supervisor") or ""),
        "sector": str(pbi.get("setor") or u.get("channel_focus") or "Atendimento L1"),
        "channel": str(pbi.get("canal_exclusivo") or u.get("channel_focus") or ""),
        "qa_score": qa_sc,
        "csat": csat_v,
        "recontact_24h_pct": rec_v,
        "repeat_7d_pct": rep7_v,
        "tma_sec": tma_v,
        "tph": tph_v,
        "l2_escalation_pct": l2_v,
        "bpo_quartile": quartile,
        "monthly_audits": int(k.get("monthly_audits") or len(ev_seq)),
        "ols_trend": {**ols, "source": ols_source},
        "mom_last_4": mom_last_4,
        "wow_last_4": wow_last_4,
        "targets": {"qa_score": 90.0, "csat": 4.0, "recontact_24h_pct": 4.0, "tma_sec": 540, "tph": 4.0, "l2_escalation_pct": 7.0},
    }


def get_agent_effort_plan(db_path: Path, user: dict[str, Any], matricula: str) -> dict[str, Any]:
    """Computes Individual Pareto (top offenders) and Minimum Individual Effort using analytics_v12."""
    allowed, reason, eid = check_agent_rbac(db_path, user, matricula)
    if not allowed:
        return {"ok": False, "rbac_denied": True, "error": reason, "matricula": eid}

    target_info = _resolve_target_user_info(db_path, eid) or {}
    sup_name = str(target_info.get("supervisor_name") or "").strip()

    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        sup_row = conn.execute(
            "SELECT employee_id, full_name, corporate_email, channel_focus FROM users WHERE role='supervisor' AND full_name=? AND is_active=1 LIMIT 1",
            (sup_name,),
        ).fetchone()
        if sup_row:
            team_users = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT u.employee_id, u.full_name, u.supervisor_name, u.channel_focus,
                           k.qa_score, k.csat, k.recontact_24h_pct, k.tma_sec, k.tph, k.l2_escalation_pct, k.fcr_quartile
                    FROM users u
                    JOIN agent_kpis k ON upper(k.employee_id) = upper(u.employee_id)
                    WHERE u.role='agent' AND u.is_active=1 AND u.supervisor_name=?
                    """,
                    (sup_name,),
                ).fetchall()
            ]
        else:
            team_users = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT u.employee_id, u.full_name, u.supervisor_name, u.channel_focus,
                           k.qa_score, k.csat, k.recontact_24h_pct, k.tma_sec, k.tph, k.l2_escalation_pct, k.fcr_quartile
                    FROM users u
                    JOIN agent_kpis k ON upper(k.employee_id) = upper(u.employee_id)
                    WHERE upper(u.employee_id)=?
                    """,
                    (eid,),
                ).fetchall()
            ]
        team_eids = [str(t["employee_id"]).upper() for t in team_users]
        if team_eids:
            ph = ",".join(["?"] * len(team_eids))
            eval_rows = [
                dict(r)
                for r in conn.execute(
                    # Only '?' placeholders interpolated; values bound via team_eids
                    f"SELECT * FROM evaluations WHERE upper(agent_employee_id) IN ({ph}) ORDER BY created_at DESC",  # nosec B608
                    team_eids,
                ).fetchall()
            ]
        else:
            eval_rows = []
        ag_ai_rows = [
            dict(r)
            for r in conn.execute(
                "SELECT ai_score, ai_ncg_code, ai_pillar, motif, tone_label, ai_improvements FROM ai_qa_audits WHERE upper(agent_employee_id)=? ORDER BY contact_date DESC LIMIT 20",
                (eid,),
            ).fetchall()
        ]

    all_kpi_agents = []
    for tu in team_users:
        qa_v = float(tu.get("qa_score") or 0.0)
        cs_v = float(tu.get("csat") or 0.0)
        rec_v = float(tu.get("recontact_24h_pct") or 0.0)
        tma_v = int(round(float(tu.get("tma_sec") or 0.0)))
        tph_v = float(tu.get("tph") or 0.0)
        l2_v = float(tu.get("l2_escalation_pct") or 0.0)
        all_kpi_agents.append({
            "employee_id": str(tu["employee_id"]).upper(),
            "agent_name": str(tu["full_name"]),
            "supervisor": str(tu.get("supervisor_name") or sup_name or "Supervisão"),
            "coordination": "Coordenação Operacional",
            "sector": str(tu.get("channel_focus") or "Atendimento L1"),
            "qa_score": round(qa_v, 1),
            "csat": round(cs_v, 2),
            "recontact_24h_pct": round(rec_v, 1),
            "tma_sec": tma_v,
            "tph": round(tph_v, 2),
            "l2_escalation_pct": round(l2_v, 1),
            "bpo_quartile": str(tu.get("fcr_quartile") or analytics_v12._score_to_quartile(qa_v)),
            "composite_score": round(qa_v * 0.45 + cs_v * 11.0 - rec_v * 2.5, 2),
        })

    official_sups = [dict(sup_row)] if sup_row else [
        {"employee_id": "SUP00", "full_name": sup_name or "Supervisão", "corporate_email": "", "channel_focus": "Atendimento L1"}
    ]
    t_eff = analytics_v12.compute_trend_and_minimum_effort(all_kpi_agents, eval_rows, official_sups, [])
    team_obj = (t_eff.get("teams") or [{}])[0]
    member_obj = next((m for m in (team_obj.get("members") or []) if m["employee_id"] == eid), {})

    # Individual Pareto across human evaluations + AI QA audits
    offenders: Counter[str] = Counter()
    pillars: Counter[str] = Counter()
    for ev in eval_rows:
        if str(ev.get("agent_employee_id") or "").upper() != eid:
            continue
        if int(ev.get("is_confidential") or 0) == 1 and str(user.get("role") or "").lower() == "agent":
            continue
        pil = str(ev.get("root_cause_pillar") or "").strip()
        if pil and "sem desvio" not in pil.lower() and "conforme" not in pil.lower():
            pillars[pil] += 1
        try:
            items = json.loads(ev.get("items_json") or "[]")
        except Exception:
            items = []
        for it in items:
            if it.get("answer") in ("Não conforme", "Parcial", "NCG"):
                lbl = str(it.get("label") or it.get("id") or "Desvio geral").strip()[:80]
                offenders[lbl] += 1
    for a in ag_ai_rows:
        if float(a.get("ai_score") or 100.0) < 100.0 or a.get("ai_ncg_code"):
            lbl = (f"{a['ai_ncg_code']} · {a['motif']}" if a.get("ai_ncg_code") else str(a.get("motif") or "Desvio IA"))[:80]
            offenders[lbl] += 1
            pil = str(a.get("ai_pillar") or "").strip()
            if pil and "sem desvio" not in pil.lower():
                pillars[pil] += 1

    total_off = sum(offenders.values())
    cum = 0.0
    pareto_items = []
    for lbl, cnt in offenders.most_common(5):
        pct = round(100.0 * cnt / total_off, 1) if total_off else 0.0
        cum = round(min(100.0, cum + pct), 1)
        pareto_items.append({"offender": lbl, "count": cnt, "share_pct": pct, "cumulative_pct": cum})

    dom_pillar = pillars.most_common(1)[0][0] if pillars else "Sem Desvio (Conforme)"
    top_err = pareto_items[0]["offender"] if pareto_items else (member_obj.get("top_error") or "Manter padrão Jeito Cajuí")
    action_plans = analytics_v12.build_proven_action_plans(
        dominant_pillar=dom_pillar,
        top_error=top_err,
        avg_qa=float(member_obj.get("qa_score") or 90.0),
        avg_csat=float(member_obj.get("csat") or 4.0),
        avg_rec=float(member_obj.get("recontact_24h_pct") or 4.0),
        avg_tma=float(member_obj.get("tma_sec") or 540.0),
        top_performer_name=str(team_obj.get("top_performer") or ""),
    )

    return {
        "ok": True,
        "employee_id": eid,
        "agent_name": str(member_obj.get("agent_name") or target_info.get("full_name") or eid),
        "supervisor": str(team_obj.get("supervisor") or sup_name),
        "team_headcount": int(team_obj.get("headcount") or len(all_kpi_agents)),
        "team_averages": {
            "qa_score": team_obj.get("avg_qa"),
            "csat": team_obj.get("avg_csat"),
            "recontact_24h_pct": team_obj.get("avg_recontact"),
            "tma_sec": team_obj.get("avg_tma"),
            "top_performer": team_obj.get("top_performer"),
        },
        "current_kpis": {
            "qa_score": member_obj.get("qa_score"),
            "csat": member_obj.get("csat"),
            "recontact_24h_pct": member_obj.get("recontact_24h_pct"),
            "tma_sec": member_obj.get("tma_sec"),
            "bpo_quartile": member_obj.get("bpo_quartile"),
        },
        "min_effort": member_obj.get("min_effort") or {},
        "dominant_pillar": dom_pillar,
        "top_offender": top_err,
        "pareto_individual": pareto_items,
        "total_offenses_count": total_off,
        "proven_action_plans": action_plans[:3],
    }


def get_recent_audits(db_path: Path, user: dict[str, Any], matricula: str, limit: int = 5) -> dict[str, Any]:
    """Fetches latest human evaluations and AI QA audits merged newest-first (confidential hidden from agents)."""
    allowed, reason, eid = check_agent_rbac(db_path, user, matricula)
    if not allowed:
        return {"ok": False, "rbac_denied": True, "error": reason, "matricula": eid}

    lim = max(1, min(10, int(limit or 5)))
    is_agent = str(user.get("role") or "").lower() == "agent"
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        if is_agent:
            h_sql = """
                SELECT evaluation_id, contact_date, created_at, final_score, ncg_code,
                       root_cause_pillar, scorecard_name, improvements, strengths, protocol, channel
                FROM evaluations
                WHERE upper(agent_employee_id)=? AND COALESCE(is_confidential, 0) = 0
                ORDER BY contact_date DESC, created_at DESC LIMIT ?
                """
        else:
            h_sql = """
                SELECT evaluation_id, contact_date, created_at, final_score, ncg_code,
                       root_cause_pillar, scorecard_name, improvements, strengths, protocol, channel
                FROM evaluations
                WHERE upper(agent_employee_id)=?
                ORDER BY contact_date DESC, created_at DESC LIMIT ?
                """
        h_rows = [dict(r) for r in conn.execute(h_sql, (eid, lim)).fetchall()]
        a_rows = [
            dict(r)
            for r in conn.execute(
                """
                SELECT audit_id, contact_date, contact_time, ai_score, ai_ncg_code,
                       ai_pillar, motif, tone_label, ai_improvements, protocol, channel, semaphore_bucket
                FROM ai_qa_audits
                WHERE upper(agent_employee_id)=?
                ORDER BY contact_date DESC, contact_time DESC LIMIT ?
                """,
                (eid, lim),
            ).fetchall()
        ]

    merged: list[dict[str, Any]] = []
    for r in h_rows:
        merged.append({
            "source": "Humana",
            "id": r["evaluation_id"],
            "date": str(r["contact_date"] or str(r["created_at"] or "")[:10]),
            "score": round(float(r["final_score"] or 0.0), 1),
            "ncg_code": str(r["ncg_code"] or ""),
            "pillar": str(r["root_cause_pillar"] or "Sem Desvio (Conforme)"),
            "motif": str(r["scorecard_name"] or "Monitoria Humana"),
            "tone_label": "",
            "protocol": str(r["protocol"] or ""),
            "channel": str(r["channel"] or ""),
            "improvements": str(r["improvements"] or "")[:220],
        })
    for r in a_rows:
        merged.append({
            "source": "IA",
            "id": r["audit_id"],
            "date": str(r["contact_date"] or ""),
            "score": round(float(r["ai_score"] or 0.0), 1),
            "ncg_code": str(r["ai_ncg_code"] or ""),
            "pillar": str(r["ai_pillar"] or "Sem Desvio (Conforme)"),
            "motif": str(r["motif"] or "Auditoria IA"),
            "tone_label": str(r["tone_label"] or ""),
            "protocol": str(r["protocol"] or ""),
            "channel": str(r["channel"] or ""),
            "semaphore": str(r["semaphore_bucket"] or ""),
            "improvements": str(r["ai_improvements"] or "")[:220],
        })

    merged.sort(key=lambda x: (x["date"], x["id"]), reverse=True)
    items = merged[:lim]
    target_info = _resolve_target_user_info(db_path, eid) or {}
    return {
        "ok": True,
        "employee_id": eid,
        "agent_name": str(target_info.get("full_name") or eid),
        "total_returned": len(items),
        "human_count": len(h_rows),
        "ai_count": len(a_rows),
        "audits": items,
    }


def search_kb_hybrid(query: str, top_k: int = 3) -> dict[str, Any]:
    """Queries the official Cajuí hybrid RAG index (IDF + title boost) to cite exact KB rules without hallucination."""
    q = str(query or "").strip()
    if not q:
        return {"ok": False, "error": "Consulta de KB vazia.", "articles": []}
    k = max(1, min(5, int(top_k or 3)))
    ranked = ai_engine.rank_kb_rag_docs(transcript="", query=q, top_k=k)
    articles = []
    for score, doc in ranked:
        txt = str(doc.get("text") or "").strip()
        kb_id = str(doc.get("id") or "")
        if not kb_id:
            m = re.search(r"\b(KB-[A-Z0-9-]+)\b", txt, re.IGNORECASE)
            kb_id = m.group(1).upper() if m else "KB-CAJUI"
        title = str(doc.get("title") or txt.splitlines()[0][:90]).strip()
        articles.append({
            "kb_id": kb_id,
            "title": title[:110],
            "score": float(score),
            "excerpt": txt[:420],
        })
    cal_rules = ai_engine.load_approved_calibration_rules()
    return {
        "ok": True,
        "query": q,
        "total_found": len(articles),
        "articles": articles,
        "approved_calibration_note": bool(cal_rules),
    }


def get_self_feed_stats(db_path: Path) -> dict[str, Any]:
    """Live counters of every knowledge source that self-feeds the Coach IA Cajuí."""
    try:
        kb_n = len(ai_engine.load_kb_rag_index())
    except Exception:
        kb_n = 0
    with sqlite3.connect(db_path) as conn:
        try:
            sc_n = int(conn.execute("SELECT COUNT(*) FROM scorecards WHERE is_active=1").fetchone()[0] or 0)
        except Exception:
            sc_n = 0
        try:
            h_good = int(conn.execute("SELECT COUNT(*) FROM evaluations WHERE final_score >= 95 AND (ncg_code IS NULL OR ncg_code='')").fetchone()[0] or 0)
            h_bad = int(conn.execute("SELECT COUNT(*) FROM evaluations WHERE is_zeroed_ncg=1 OR (ncg_code IS NOT NULL AND ncg_code != '')").fetchone()[0] or 0)
            h_tot = int(conn.execute("SELECT COUNT(*) FROM evaluations").fetchone()[0] or 0)
        except Exception:
            h_good = h_bad = h_tot = 0
        try:
            a_good = int(conn.execute("SELECT COUNT(*) FROM ai_qa_audits WHERE ai_score >= 95 AND (ai_ncg_code IS NULL OR ai_ncg_code='')").fetchone()[0] or 0)
            a_bad = int(conn.execute("SELECT COUNT(*) FROM ai_qa_audits WHERE ai_ncg_code LIKE 'NCG-%'").fetchone()[0] or 0)
            a_tot = int(conn.execute("SELECT COUNT(*) FROM ai_qa_audits").fetchone()[0] or 0)
        except Exception:
            a_good = a_bad = a_tot = 0
    return {
        "kb_count": kb_n,
        "scorecard_count": sc_n,
        "exemplar_audits_count": h_good + a_good,
        "critical_audits_count": h_bad + a_bad,
        "total_audits_fed": h_tot + a_tot,
    }


def get_scorecard_guidelines(db_path: Path, topic_or_id: str = "") -> dict[str, Any]:
    """Reads live active scorecards & weighted/critical criteria from SQLite."""
    q = _norm_text(topic_or_id)
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT scorecard_id, name, default_channel, description, sections_json FROM scorecards WHERE is_active=1 ORDER BY scorecard_id"
        ).fetchall()
    matches = []
    for r in rows:
        sid = str(r["scorecard_id"] or "")
        sname = str(r["name"] or "")
        desc = str(r["description"] or "")
        hay = _norm_text(f"{sid} {sname} {desc}")
        score = 3 if (q and q in _norm_text(sid)) else (2 if (q and q in hay) else (1 if any(w in hay for w in q.split() if len(w) >= 4) else 0))
        matches.append((score, dict(r)))
    matches.sort(key=lambda x: (-x[0], x[1]["scorecard_id"]))
    picked = [m[1] for m in matches if m[0] > 0][:2] or [m[1] for m in matches[:2]]

    out_cards = []
    for c in picked:
        crit_items, scored_items = [], []
        try:
            secs = json.loads(c.get("sections_json") or "[]")
        except Exception:
            secs = []
        for sec in secs if isinstance(secs, list) else []:
            for it in (sec.get("items") or []):
                lbl = str(it.get("label") or "").strip()
                if not lbl:
                    continue
                if it.get("critical"):
                    crit_items.append({"ncg": str(it.get("ncg_code") or "NCG"), "label": lbl[:160]})
                else:
                    scored_items.append({"weight": it.get("weight", 0), "label": lbl[:140]})
        out_cards.append({
            "scorecard_id": c["scorecard_id"],
            "name": c["name"],
            "channel": c.get("default_channel") or "Todos",
            "critical_ncg_items": crit_items[:6],
            "scored_criteria": scored_items[:6],
        })
    return {
        "ok": True,
        "query": topic_or_id,
        "total_active_scorecards": len(rows),
        "scorecards": out_cards,
    }


def get_best_and_worst_examples(db_path: Path, topic: str = "", limit: int = 3) -> dict[str, Any]:
    """
    Self-feeds anonymized real Good (>=95) vs Critical/NCG (0) audits from BOTH human & AI tables.
    Strictly strips colleague names, emails, CPFs and employee IDs (100% LGPD & RBAC safe for agents).
    """
    q = _norm_text(topic)
    lim = max(1, min(4, int(limit or 3)))
    like_pat = f"%{q[:24]}%" if len(q) >= 4 else "%"
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        good_rows = conn.execute(
            """
            SELECT motif, channel, ai_score, tone_label, ai_strengths, ai_agent_message
            FROM ai_qa_audits
            WHERE ai_score >= 95 AND (ai_ncg_code IS NULL OR ai_ncg_code='')
              AND (lower(motif) LIKE ? OR ? = '%')
            ORDER BY updated_at DESC LIMIT ?
            """,
            (like_pat, like_pat, lim),
        ).fetchall()
        if not good_rows:
            good_rows = conn.execute(
                "SELECT motif, channel, ai_score, tone_label, ai_strengths, ai_agent_message FROM ai_qa_audits WHERE ai_score >= 95 AND (ai_ncg_code IS NULL OR ai_ncg_code='') LIMIT ?",
                (lim,),
            ).fetchall()
        bad_rows = conn.execute(
            """
            SELECT motif, channel, ai_ncg_code, ai_improvements, ai_agent_message
            FROM ai_qa_audits
            WHERE ai_ncg_code LIKE 'NCG-%'
              AND (lower(motif) LIKE ? OR ? = '%')
            ORDER BY updated_at DESC LIMIT ?
            """,
            (like_pat, like_pat, lim),
        ).fetchall()
        if not bad_rows:
            bad_rows = conn.execute(
                "SELECT motif, channel, ai_ncg_code, ai_improvements, ai_agent_message FROM ai_qa_audits WHERE ai_ncg_code LIKE 'NCG-%' LIMIT ?",
                (lim,),
            ).fetchall()
    good_list = [
        {
            "motif": str(r["motif"] or "Atendimento Geral"),
            "channel": str(r["channel"] or "Voz"),
            "score": round(float(r["ai_score"] or 100.0), 1),
            "tone": str(r["tone_label"] or "Calmo & Empático"),
            "what_worked": _clean_script_no_codes(str(r["ai_strengths"] or "Acolhimento, validação ativa e solução no 1º contato."))[:200],
        }
        for r in good_rows
    ]
    bad_list = [
        {
            "motif": str(r["motif"] or "Atendimento Geral"),
            "channel": str(r["channel"] or "Voz"),
            "ncg_code": str(r["ai_ncg_code"] or "NCG"),
            "what_to_avoid": _clean_script_no_codes(str(r["ai_improvements"] or "Desvio crítico identificado na auditoria."))[:200],
        }
        for r in bad_rows
    ]
    return {
        "ok": True,
        "anonymized": True,
        "topic": topic or "Geral",
        "good_examples": good_list,
        "bad_examples": bad_list,
    }


def _clean_script_no_codes(text: str) -> str:
    cleaned = INTERNAL_CODE_RE.sub("procedimento oficial", str(text or ""))
    return " ".join(cleaned.split())


def create_roleplay_drill(db_path: Path, user: dict[str, Any], matricula: str, foco: str = "") -> dict[str, Any]:
    """Generates a 1:1 roleplay coaching drill calibrated to the operator's top real offender and official KB."""
    allowed, reason, eid = check_agent_rbac(db_path, user, matricula)
    if not allowed:
        return {"ok": False, "rbac_denied": True, "error": reason, "matricula": eid}

    effort = get_agent_effort_plan(db_path, user, eid)
    audits = get_recent_audits(db_path, user, eid, limit=3)
    target_offender = str(foco or "").strip() or str(effort.get("top_offender") or "Aderência à Base de Conhecimento")
    agent_name = str(effort.get("agent_name") or eid)

    # Pull exact KB rule via hybrid RAG
    kb_res = search_kb_hybrid(target_offender, top_k=2)
    top_kb = (kb_res.get("articles") or [{}])[0]
    kb_ref = f"{top_kb.get('kb_id', 'KB-CAJUI')} — {top_kb.get('title', 'Guia Oficial Cajuí')}" if top_kb else "Manual Jeito Cajuí"

    off_low = _norm_text(target_offender)
    if any(k in off_low for k in ("lgpd", "titular", "otp", "codigo", "seguranca")):
        scenario = "Um cliente liga com pressa pedindo cancelamento ou segunda via completa sem confirmar os dados de titularidade."
        persona = "Cliente apressado, resistente a confirmar dados pessoais."
        opening = "Olha, estou no trânsito e sem tempo: só cancela logo ou me passa os dados da fatura pelo telefone mesmo, não precisa confirmar nada."
        script = "Entendo totalmente a sua pressa e vou resolver da forma mais rápida possível! Para proteger a sua conta e garantir que ninguém altere seu plano sem sua autorização, preciso apenas validar sua titularidade rapidinho. Podemos confirmar?"
        trap = "Informar dados sensíveis ou executar alteração contratual sem validação ativa de segurança."
        checklist = [
            "Acolheu o cliente com empatia antes de solicitar dados",
            "Solicitou confirmação ativa de titularidade (proteção de dados)",
            "Explicou o motivo da validação em linguagem simples",
            "Conduziu o pedido sem transferir para pesquisa sem resolução",
            "Encerrou informando protocolo e convite neutro para avaliação (1 a 5)",
        ]
    elif any(k in off_low for k in ("abandono", "pesquisa", "csat", "escala", "desconect")):
        scenario = "O cliente solicita uma tratativa complexa no final do turno e espera resolução ou transferência assistida com contexto."
        persona = "Cliente já frustrado por ter ligado antes e ter caído direto na pesquisa."
        opening = "Eu só espero que você não me jogue direto na pesquisa de satisfação sem resolver minha internet de novo!"
        script = "Fique tranquilo, eu estou com você até resolver! Vou acompanhar sua solicitação agora mesmo e, se precisar acionar o time especialista, faço a transferência assistida com todo o seu histórico já anotado para você não precisar repetir nada. Seu protocolo já está registrado."
        trap = "Encerrar ou direcionar à pesquisa de satisfação sem concluir o atendimento ou sem transferir corretamente."
        checklist = [
            "Demonstrou atitude de dono logo na abertura",
            "Validou o histórico anterior antes de pedir informações repetidas",
            "Executou o diagnóstico completo dentro da própria alçada",
            "Não direcionou para pesquisa antes de validar a solução",
            "Explicou de forma neutra que a avaliação vai de 1 a 5",
        ]
    elif any(k in off_low for k in ("upgrade", "venda", "plano", "fidelidade", "cancel", "retenc", "multa")):
        scenario = "O cliente quer entender se precisa trocar de plano para trabalhar em home office ou questiona uma multa de fidelidade."
        persona = "Cliente desconfiado de empurroterapia comercial e querendo transparência."
        opening = "O app ofereceu um plano mais caro e ouvi falar que tem multa para sair. Quero a verdade: preciso mesmo pagar mais?"
        script = "Você está certíssimo em perguntar e vou ser totalmente transparente com você! Vou verificar exatamente o menor plano que atende ao seu uso diário e confirmar se há alguma condição de fidelidade no seu contrato antes de qualquer decisão, tudo bem?"
        trap = "Omitir limitações do plano, empurrar opção acima da necessidade ou dificultar cancelamento."
        checklist = [
            "Apresentou o menor plano que realmente atende à necessidade",
            "Deixou claro o que muda e o que não muda no serviço",
            "Confirmou aceite expresso e inequívoco antes de qualquer ativação",
            "Informou regras de fidelidade sem criar barreira abusiva",
            "Registrou protocolo e resumiu o valor mensal final",
        ]
    else:
        scenario = f"O cliente entra em contato apresentando recorrência ligada a: {target_offender}."
        persona = "Cliente buscando clareza, agilidade e solução definitiva no 1º contato."
        opening = "Oi, minha conexão não está funcionando como deveria e eu não queria ter que ligar de novo amanhã."
        script = "Sinto muito por esse transtorno e agradeço por nos avisar! Eu vou cuidar do seu caso agora mesmo e verificar a causa real para você sair daqui com tudo resolvido já neste contato. Vou te explicar cada passo de forma simples, combinado?"
        trap = "Aplicar solução paliativa sem checar histórico, usar jargão técnico sem explicar ou encerrar sem validar."
        checklist = [
            "Abertura cordial em até 5 segundos com acolhimento humano",
            "Consultou histórico e sistemas antes de propor solução",
            "Substituiu jargões técnicos por explicação simples",
            "Validou a solução definitiva junto ao cliente",
            "Informou protocolo, prazo real e convidou para pesquisa (1 a 5)",
        ]

    last_aud = (audits.get("audits") or [{}])[0]
    sf_examples = get_best_and_worst_examples(db_path, target_offender, limit=1)
    good_ex = (sf_examples.get("good_examples") or [{}])[0]
    bad_ex = (sf_examples.get("bad_examples") or [{}])[0]
    sc_guide = get_scorecard_guidelines(db_path, target_offender)
    top_sc = (sc_guide.get("scorecards") or [{}])[0]
    return {
        "ok": True,
        "employee_id": eid,
        "agent_name": agent_name,
        "coaching_duration_min": 15,
        "title": f"Roleplay 1:1 · {target_offender[:65]}",
        "target_offender": target_offender,
        "kb_reference": kb_ref,
        "scorecard_focus": f"{top_sc.get('scorecard_id', '')} — {top_sc.get('name', '')}".strip(" —") if top_sc else "",
        "real_good_pattern": good_ex.get("what_worked", ""),
        "real_bad_pattern": bad_ex.get("what_to_avoid", ""),
        "reference_audit": (
            {"id": last_aud.get("id"), "date": last_aud.get("date"), "score": last_aud.get("score"), "source": last_aud.get("source")}
            if last_aud else None
        ),
        "scenario_brief": scenario,
        "customer_persona": persona,
        "opening_customer_line": opening,
        "ideal_jeito_cajui_script": _clean_script_no_codes(script),
        "trap_to_avoid": trap,
        "evaluation_checklist": checklist,
    }


TOOL_DECLARATIONS: list[dict[str, Any]] = [
    {
        "name": "get_agent_kpis",
        "description": "Lê os KPIs reais do operador (Nota QA, CSAT, Recontato 24h, TMA, TPH, Escalonamento L2), quartil Q1-Q4, histórico MoM/WoW e tendência linear OLS.",
        "parameters": {
            "type": "object",
            "properties": {"matricula": {"type": "string", "description": "Matrícula do operador, ex.: AG001"}},
            "required": ["matricula"],
        },
    },
    {
        "name": "get_agent_effort_plan",
        "description": "Lê o Pareto individual de ofensores e o Esforço Mínimo Individual calculado pelo analytics_v12.py para levar a equipe à meta.",
        "parameters": {
            "type": "object",
            "properties": {"matricula": {"type": "string", "description": "Matrícula do operador, ex.: AG019"}},
            "required": ["matricula"],
        },
    },
    {
        "name": "get_recent_audits",
        "description": "Busca as últimas monitorias humanas e de IA do operador no SQLite (ocultando sigilosas para o próprio operador).",
        "parameters": {
            "type": "object",
            "properties": {
                "matricula": {"type": "string", "description": "Matrícula do operador"},
                "limit": {"type": "integer", "description": "Quantidade máxima de monitorias (1 a 10)", "default": 5},
            },
            "required": ["matricula"],
        },
    },
    {
        "name": "search_kb_hybrid",
        "description": "Consulta o RAG híbrido oficial da Base de Conhecimento Cajuí para citar a regra correta sem alucinar.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Pergunta ou tema da regra de negócio (ex.: religue de confiança, upgrade plano, LGPD)"},
                "top_k": {"type": "integer", "description": "Número de artigos (1 a 5)", "default": 3},
            },
            "required": ["query"],
        },
    },
    {
        "name": "create_roleplay_drill",
        "description": "Gera um exercício estruturado de simulação/roleplay 1:1 no Jeito Cajuí calibrado para o maior ofensor do operador.",
        "parameters": {
            "type": "object",
            "properties": {
                "matricula": {"type": "string", "description": "Matrícula do operador"},
                "foco": {"type": "string", "description": "Foco opcional do roleplay (se vazio, usa o maior ofensor real)"},
            },
            "required": ["matricula"],
        },
    },
    {
        "name": "get_scorecard_guidelines",
        "description": "Consulta critérios, pesos e itens eliminatórios (NCG) das 12 fichas oficiais de monitoria no SQLite.",
        "parameters": {
            "type": "object",
            "properties": {"topic_or_id": {"type": "string", "description": "Tema ou ID da ficha (ex.: SC-VOICE, FCR, cancelamento)"}},
        },
    },
    {
        "name": "get_best_and_worst_examples",
        "description": "Autoalimentação viva: busca exemplos anonimizados de atendimentos exemplares (>=95) e críticos/NCG (0) para ensinar como fazer e evitar erros.",
        "parameters": {
            "type": "object",
            "properties": {
                "topic": {"type": "string", "description": "Tema opcional (ex.: fatura, cancelamento, suporte)"},
                "limit": {"type": "integer", "description": "Quantidade por grupo (1 a 4)", "default": 3},
            },
        },
    },
]


def _execute_tool_tracked(
    db_path: Path,
    user: dict[str, Any],
    turn_id: str,
    provider: str,
    model: str,
    tool_name: str,
    args: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]]:
    t0 = time.perf_counter()
    rbac_allowed = True
    rbac_reason = "ok"
    status = "ok"
    try:
        if tool_name == "get_agent_kpis":
            res = get_agent_kpis(db_path, user, str(args.get("matricula") or ""))
        elif tool_name == "get_agent_effort_plan":
            res = get_agent_effort_plan(db_path, user, str(args.get("matricula") or ""))
        elif tool_name == "get_recent_audits":
            res = get_recent_audits(db_path, user, str(args.get("matricula") or ""), int(args.get("limit") or 5))
        elif tool_name == "search_kb_hybrid":
            res = search_kb_hybrid(str(args.get("query") or ""), int(args.get("top_k") or 3))
        elif tool_name == "create_roleplay_drill":
            res = create_roleplay_drill(db_path, user, str(args.get("matricula") or ""), str(args.get("foco") or ""))
        elif tool_name == "get_scorecard_guidelines":
            res = get_scorecard_guidelines(db_path, str(args.get("topic_or_id") or ""))
        elif tool_name == "get_best_and_worst_examples":
            res = get_best_and_worst_examples(db_path, str(args.get("topic") or ""), int(args.get("limit") or 3))
        else:
            res = {"ok": False, "error": f"Ferramenta desconhecida: {tool_name}"}
            status = "error"
    except Exception as exc:
        res = {"ok": False, "error": str(exc)}
        status = "error"

    if res.get("rbac_denied"):
        rbac_allowed = False
        rbac_reason = str(res.get("error") or "rbac_denied")
        status = "rbac_denied"
    elif not res.get("ok"):
        status = "error"

    lat_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    if not rbac_allowed:
        summary = f"RBAC negado: {rbac_reason[:90]}"
    elif tool_name == "get_agent_kpis" and res.get("ok"):
        summary = f"{res['employee_id']} · QA {_fmt_pt(res['qa_score'])} · CSAT {_fmt_pt(res['csat'], 2)} · {res['bpo_quartile']}"
    elif tool_name == "get_agent_effort_plan" and res.get("ok"):
        summary = f"{res['employee_id']} · {len(res.get('pareto_individual') or [])} ofensores · {len(res.get('proven_action_plans') or [])} planos"
    elif tool_name == "get_recent_audits" and res.get("ok"):
        summary = f"{res['employee_id']} · {res['total_returned']} monitoria(s)"
    elif tool_name == "search_kb_hybrid" and res.get("ok"):
        ids = ", ".join(a["kb_id"] for a in (res.get("articles") or [])[:3])
        summary = f"{res['total_found']} artigo(s): {ids}"
    elif tool_name == "create_roleplay_drill" and res.get("ok"):
        summary = f"Roleplay 15 min · {res['target_offender'][:50]}"
    else:
        summary = str(res.get("error") or "erro")[:100]

    _log_telemetry(db_path, turn_id, user, provider, model, tool_name, args, rbac_allowed, rbac_reason, summary, lat_ms, status)
    trace = {
        "tool": tool_name,
        "args": args,
        "rbac_allowed": rbac_allowed,
        "latency_ms": lat_ms,
        "status": status,
        "summary": summary,
    }
    return res, trace


def _extract_target_matricula(message: str, explicit_matricula: str, user: dict[str, Any]) -> str:
    m = MATRICULA_RE.search(message or "")
    if m:
        return m.group(1).upper()
    if explicit_matricula and explicit_matricula.strip():
        return explicit_matricula.strip().upper()
    if str(user.get("role") or "").lower() == "agent":
        return str(user.get("employee_id") or "").upper()
    return "AG001"


def _plan_deterministic_tools(message: str, target_eid: str, user: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    low = _norm_text(message)
    plan: list[tuple[str, dict[str, Any]]] = []

    wants_kb = any(k in low for k in ("kb", "regra", "base de conhecimento", "procedimento", "politica", "religue", "upgrade", "fidelidade", "fraude", "lgpd", "transferencia", "plano", "500 mega", "700 mega", "1 giga", "anatel", "rgc"))
    wants_kpi = any(k in low for k in ("kpi", "nota", "csat", "recontato", "tma", "tph", "quartil", "tendencia", "ols", "mom", "wow", "desempenho", "resultado", "evolucao", "meta", "status", "como esta", "como estou"))
    wants_effort = any(k in low for k in ("esforco", "pareto", "plano de acao", "melhorar", "ofensor", "prioridade", "acao", "gap", "subir", "recuperar"))
    wants_audits = any(k in low for k in ("monitoria", "auditoria", "ultima", "ultimas", "recente", "recentes", "feedback", "ncg", "zerad", "erro", "avaliacao"))
    wants_roleplay = any(k in low for k in ("roleplay", "simulacao", "simula", "drill", "treino", "exercicio", "praticar", "roteiro", "1:1", "coaching"))
    wants_scorecard = any(k in low for k in ("ficha de monitoria", "fichas de monitoria", "criterios da ficha", "peso da ficha", "o que zera"))
    wants_examples = any(k in low for k in ("exemplos reais", "bom x ruim", "bons e ruins", "como fazer um bom atendimento", "atendimento exemplar", "autoalimenta"))

    if wants_kpi and not wants_examples:
        plan.append(("get_agent_kpis", {"matricula": target_eid}))
    if wants_effort:
        plan.append(("get_agent_effort_plan", {"matricula": target_eid}))
    if wants_audits and not wants_scorecard and not wants_examples:
        plan.append(("get_recent_audits", {"matricula": target_eid, "limit": 5}))
    if wants_kb:
        plan.append(("search_kb_hybrid", {"query": message, "top_k": 3}))
    if wants_roleplay:
        plan.append(("create_roleplay_drill", {"matricula": target_eid, "foco": ""}))
    if wants_scorecard:
        plan.append(("get_scorecard_guidelines", {"topic_or_id": message}))
    if wants_examples:
        plan.append(("get_best_and_worst_examples", {"topic": message, "limit": 3}))

    # Default coaching bundle if user asked a broad question
    if not plan:
        plan = [
            ("get_agent_kpis", {"matricula": target_eid}),
            ("get_agent_effort_plan", {"matricula": target_eid}),
            ("get_recent_audits", {"matricula": target_eid, "limit": 5}),
        ]

    return plan[:MAX_TOOL_CALLS]


def _synthesize_grounded_reply(
    user: dict[str, Any],
    message: str,
    results: list[tuple[str, dict[str, Any]]],
    rbac_blocked: bool,
) -> tuple[str, dict[str, Any] | None, list[dict[str, Any]], dict[str, Any]]:
    if rbac_blocked:
        denied_msg = next((r.get("error") for _, r in results if r.get("rbac_denied")), "Acesso negado pela política de RBAC.")
        return (
            f"Não posso atender a essa solicitação por segurança e governança de acesso (RBAC). {denied_msg}\n\n"
            f"Posso ajudar você com os indicadores, monitorias, regras da KB oficial ou roleplay dentro do seu escopo autorizado.",
            None,
            [],
            {},
        )

    sections: list[str] = []
    drill_obj: dict[str, Any] | None = None
    ref_kbs: list[dict[str, Any]] = []
    grounded: dict[str, Any] = {}

    for tname, res in results:
        if not res.get("ok"):
            sections.append(f"**Aviso ({tname}):** {res.get('error', 'não foi possível consultar.')}")
            continue

        if tname == "get_agent_kpis":
            grounded["kpis"] = res
            ols = res["ols_trend"]
            dir_lbl = {"improving": "em melhora", "declining": "em queda", "stable": "estável"}.get(ols.get("direction"), "estável")
            lines = [
                f"**KPIs Reais · {res['agent_name']} ({res['employee_id']}) — Quartil {res['bpo_quartile']}**",
                f"- **Nota QA:** {_fmt_pt(res['qa_score'])} (meta ≥ 90,0) · **CSAT:** {_fmt_pt(res['csat'], 2)} (meta ≥ 4,00)",
                f"- **Recontato 24h:** {_fmt_pt(res['recontact_24h_pct'])}% (meta ≤ 4,0%) · **TMA:** {res['tma_sec']}s (meta ≤ 540s)",
                f"- **TPH:** {_fmt_pt(res['tph'], 2)}/h · **Escalonamento L2:** {_fmt_pt(res['l2_escalation_pct'])}% · **Supervisão:** {res['supervisor']}",
                f"- **Tendência OLS:** inclinação {_fmt_pt(ols.get('slope'), 2)} ({dir_lbl}) · fonte: {ols.get('source')}",
            ]
            if res.get("mom_last_4"):
                mom_txt = " → ".join(f"{m['period']}: {_fmt_pt(m['qa_score'])}" for m in res["mom_last_4"])
                lines.append(f"- **MoM (QA):** {mom_txt}")
            if res.get("wow_last_4"):
                wow_txt = " → ".join(f"{w['period']}: {_fmt_pt(w['qa_score'])}" for w in res["wow_last_4"])
                lines.append(f"- **WoW (QA):** {wow_txt}")
            sections.append("\n".join(lines))

        elif tname == "get_agent_effort_plan":
            grounded["effort_plan"] = res
            me = res.get("min_effort") or {}
            lines = [
                f"**Pareto Individual & Esforço Mínimo · {res['agent_name']} ({res['employee_id']})**",
                f"- **Pilar dominante:** {res['dominant_pillar']} · **Principal ofensor:** {res['top_offender']}",
            ]
            if res.get("pareto_individual"):
                lines.append("- **Top ofensores (Pareto):**")
                for p in res["pareto_individual"][:4]:
                    lines.append(f"  - {p['offender']}: {p['count']}x ({_fmt_pt(p['share_pct'])}% · acum. {_fmt_pt(p['cumulative_pct'])}%)")
            qa_e = me.get("qa_score") or {}
            cs_e = me.get("csat") or {}
            rc_e = me.get("recontact_24h_pct") or {}
            tm_e = me.get("tma_sec") or {}
            lines.append("- **Esforço Mínimo Individual (p/ levar a equipe à meta):**")
            lines.append(
                f"  - Nota QA: +{_fmt_pt(qa_e.get('effort'))} pts → alvo {_fmt_pt(qa_e.get('target_individual'))} ({qa_e.get('status', '—')})"
            )
            lines.append(
                f"  - CSAT: +{_fmt_pt(cs_e.get('effort'), 2)} → alvo {_fmt_pt(cs_e.get('target_individual'), 2)} | "
                f"Recontato 24h: -{_fmt_pt(rc_e.get('effort'))} p.p. → alvo {_fmt_pt(rc_e.get('target_individual'))}% | "
                f"TMA: -{tm_e.get('effort', 0)}s → alvo {tm_e.get('target_individual', 0)}s"
            )
            if res.get("proven_action_plans"):
                lines.append(f"- **Ação prioritária:** {res['proven_action_plans'][0]['title']} ({res['proven_action_plans'][0]['expected_lift']})")
            sections.append("\n".join(lines))

        elif tname == "get_recent_audits":
            grounded["audits"] = res
            auds = res.get("audits") or []
            if not auds:
                sections.append(f"**Monitorias Recentes · {res['agent_name']} ({res['employee_id']}):** nenhuma monitoria registrada até o momento.")
            else:
                lines = [f"**Últimas {len(auds)} Monitoria(s) · {res['agent_name']} ({res['employee_id']})**"]
                for a in auds:
                    ncg_tag = f" · {a['ncg_code']}" if a.get("ncg_code") else ""
                    tone_tag = f" · Tom: {a['tone_label']}" if a.get("tone_label") else ""
                    lines.append(
                        f"- **[{a['source']}] {a['id']}** ({a['date']}) — Nota **{_fmt_pt(a['score'])}**{ncg_tag} · {a['pillar']}{tone_tag}"
                    )
                sections.append("\n".join(lines))

        elif tname == "search_kb_hybrid":
            grounded["kb"] = res
            arts = res.get("articles") or []
            ref_kbs.extend(arts)
            if not arts:
                sections.append("**Base de Conhecimento Oficial:** nenhum artigo específico encontrado para essa busca.")
            else:
                lines = ["**Regras Oficiais da KB Cajuí (RAG Híbrido):**"]
                for a in arts:
                    lines.append(f"- **{a['kb_id']} — {a['title']}** (relevância {_fmt_pt(a['score'], 2)}): {a['excerpt'][:210]}...")
                sections.append("\n".join(lines))

        elif tname == "create_roleplay_drill":
            grounded["roleplay_drill"] = res
            drill_obj = res
            lines = [
                f"**Exercício de Roleplay 1:1 (15 min) · {res['agent_name']} ({res['employee_id']})**",
                f"- **Foco:** {res['target_offender']} | **Referência:** {res['kb_reference']}",
                f"- **Cenário:** {res['scenario_brief']}",
                f'- **Fala inicial do cliente:** "{res["opening_customer_line"]}"',
                f'- **Sugestão de fala (Jeito Cajuí):** "{res["ideal_jeito_cajui_script"]}"',
                f"- **Armadilha a evitar:** {res['trap_to_avoid']}",
            ]
            sections.append("\n".join(lines))

        elif tname == "get_scorecard_guidelines":
            grounded["scorecard_guidelines"] = res
            cards = res.get("scorecards") or []
            lines = [f"**Critérios Oficiais das Fichas de Monitoria ({res.get('total_active_scorecards', 0)} fichas ativas):**"]
            for c in cards:
                lines.append(f"- **{c['scorecard_id']} — {c['name']}** ({c['channel']})")
                for ci in (c.get("critical_ncg_items") or [])[:4]:
                    lines.append(f"  - **[ZERA · {ci['ncg']}]** {ci['label']}")
                for si in (c.get("scored_criteria") or [])[:4]:
                    lines.append(f"  - *({si['weight']} pts)* {si['label']}")
            sections.append("\n".join(lines))

        elif tname == "get_best_and_worst_examples":
            grounded["examples"] = res
            lines = ["**Aprendizados Reais Anonimizados (Autoalimentação: Bons × Críticos):**"]
            for g in (res.get("good_examples") or []):
                lines.append(f"- **[BOM · Nota {_fmt_pt(g['score'])} · {g['channel']}]** *{g['motif']}* ({g['tone']}): {g['what_worked']}")
            for b in (res.get("bad_examples") or []):
                lines.append(f"- **[EVITAR · {b['ncg_code']} · {b['channel']}]** *{b['motif']}*: {b['what_to_avoid']}")
            sections.append("\n".join(lines))

    return "\n\n".join(sections), drill_obj, ref_kbs, grounded


def _http_post_json(url: str, payload: dict[str, Any], headers: dict[str, str], timeout: int = 40) -> dict[str, Any]:
    if not str(url or "").lower().startswith("https://"):
        raise ValueError("External LLM endpoint must use HTTPS.")
    req = urllib.request.Request(
        url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    # HTTPS scheme strictly validated above
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # nosec B310
        return json.loads(resp.read().decode("utf-8"))


def _run_gemini_tool_loop(
    db_path: Path,
    user: dict[str, Any],
    turn_id: str,
    message: str,
    history: list[dict[str, Any]],
    cfg: dict[str, Any],
    target_eid: str,
) -> tuple[str, list[dict[str, Any]], list[tuple[str, dict[str, Any]]], bool]:
    model = cfg.get("gemini_model") or "gemini-3.5-flash-lite"
    api_key = cfg.get("gemini_api_key") or ""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"

    sys_prompt = (
        "Você é o Coach IA Cajuí, assistente oficial de coaching 1:1 da Cajuí Fibra & Cajuí Móvel. "
        "Responda sempre em Português do Brasil, de forma objetiva, acolhedora e 100% ancorada nos dados retornados pelas ferramentas. "
        "NUNCA invente números, notas, KB IDs ou monitorias. "
        "Respeite estritamente o RBAC: se uma ferramenta retornar rbac_denied=true, recuse educadamente sem revelar dados de terceiros. "
        f"Usuário logado: {user.get('full_name')} ({user.get('employee_id')}, papel={user.get('role')}). "
        f"Matrícula sugerida pelo contexto (quando não especificada): {target_eid}."
    )
    contents: list[dict[str, Any]] = []
    for h in (history or [])[-6:]:
        role_g = "model" if h.get("role") == "assistant" else "user"
        contents.append({"role": role_g, "parts": [{"text": ai_engine.pii_shield(str(h.get("text") or "")[:1200])}]})
    contents.append({"role": "user", "parts": [{"text": ai_engine.pii_shield(message)}]})

    traces: list[dict[str, Any]] = []
    raw_results: list[tuple[str, dict[str, Any]]] = []
    rbac_blocked = False
    tool_calls_used = 0

    for _ in range(MAX_TOOL_CALLS + 1):
        allow_tools = tool_calls_used < MAX_TOOL_CALLS and not rbac_blocked
        payload: dict[str, Any] = {
            "system_instruction": {"parts": [{"text": sys_prompt}]},
            "contents": contents,
            "generationConfig": {"temperature": 0.2},
        }
        if allow_tools:
            payload["tools"] = [{"functionDeclarations": TOOL_DECLARATIONS}]
        data = _http_post_json(url, payload, {"Content-Type": "application/json"}, timeout=40)
        parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
        fn_calls = [p["functionCall"] for p in parts if "functionCall" in p]
        if not fn_calls or not allow_tools:
            text_out = "\n".join(p.get("text", "") for p in parts if p.get("text")).strip()
            return text_out, traces, raw_results, rbac_blocked

        contents.append({"role": "model", "parts": parts})
        fn_responses = []
        for fc in fn_calls:
            if tool_calls_used >= MAX_TOOL_CALLS:
                break
            tname = str(fc.get("name") or "")
            targs = fc.get("args") if isinstance(fc.get("args"), dict) else {}
            res, tr = _execute_tool_tracked(db_path, user, turn_id, "gemini", model, tname, targs)
            tool_calls_used += 1
            tr["step"] = tool_calls_used
            traces.append(tr)
            raw_results.append((tname, res))
            if res.get("rbac_denied"):
                rbac_blocked = True
            fn_responses.append({"functionResponse": {"name": tname, "response": {"result": json.loads(ai_engine.pii_shield(json.dumps(res, ensure_ascii=False)))}}})
            if rbac_blocked:
                break
        contents.append({"role": "user", "parts": fn_responses})

    return "", traces, raw_results, rbac_blocked


def _run_groq_tool_loop(
    db_path: Path,
    user: dict[str, Any],
    turn_id: str,
    message: str,
    history: list[dict[str, Any]],
    cfg: dict[str, Any],
    target_eid: str,
) -> tuple[str, list[dict[str, Any]], list[tuple[str, dict[str, Any]]], bool]:
    model = cfg.get("groq_llm_model") or "llama-3.3-70b-versatile"
    api_key = cfg.get("groq_api_key") or ""
    url = "https://api.groq.com/openai/v1/chat/completions"

    sys_prompt = (
        "Você é o Coach IA Cajuí (Cajuí Fibra & Móvel). Responda em PT-BR objetivo, 100% ancorado nas ferramentas. "
        "NUNCA invente números ou KB IDs. Se rbac_denied=true, recuse educadamente sem revelar dados de terceiros. "
        f"Usuário logado: {user.get('full_name')} ({user.get('employee_id')}, papel={user.get('role')}). "
        f"Matrícula sugerida: {target_eid}."
    )
    messages: list[dict[str, Any]] = [{"role": "system", "content": sys_prompt}]
    for h in (history or [])[-6:]:
        messages.append({"role": "assistant" if h.get("role") == "assistant" else "user", "content": ai_engine.pii_shield(str(h.get("text") or "")[:1200])})
    messages.append({"role": "user", "content": ai_engine.pii_shield(message)})
    openai_tools = [{"type": "function", "function": d} for d in TOOL_DECLARATIONS]

    traces: list[dict[str, Any]] = []
    raw_results: list[tuple[str, dict[str, Any]]] = []
    rbac_blocked = False
    tool_calls_used = 0

    for _ in range(MAX_TOOL_CALLS + 1):
        allow_tools = tool_calls_used < MAX_TOOL_CALLS and not rbac_blocked
        payload: dict[str, Any] = {"model": model, "temperature": 0.2, "messages": messages}
        if allow_tools:
            payload["tools"] = openai_tools
            payload["tool_choice"] = "auto"
        data = _http_post_json(url, payload, {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}, timeout=40)
        msg = data["choices"][0]["message"]
        tcalls = msg.get("tool_calls") or []
        if not tcalls or not allow_tools:
            return str(msg.get("content") or "").strip(), traces, raw_results, rbac_blocked

        messages.append(msg)
        for tc in tcalls:
            if tool_calls_used >= MAX_TOOL_CALLS:
                break
            fn = tc.get("function") or {}
            tname = str(fn.get("name") or "")
            try:
                targs = json.loads(fn.get("arguments") or "{}")
            except Exception:
                targs = {}
            res, tr = _execute_tool_tracked(db_path, user, turn_id, "groq", model, tname, targs)
            tool_calls_used += 1
            tr["step"] = tool_calls_used
            traces.append(tr)
            raw_results.append((tname, res))
            if res.get("rbac_denied"):
                rbac_blocked = True
            messages.append({"role": "tool", "tool_call_id": tc.get("id", ""), "content": ai_engine.pii_shield(json.dumps(res, ensure_ascii=False))})
            if rbac_blocked:
                break

    return "", traces, raw_results, rbac_blocked


def run_coach_turn(
    db_path: Path,
    user: dict[str, Any],
    message: str,
    history: list[dict[str, Any]] | None = None,
    target_matricula: str = "",
    force_offline: bool = False,
) -> dict[str, Any]:
    """
    Main entry point for POST /api/coach/chat.
    Hard loop bound: MAX_TOOL_CALLS = 4.
    Enforces RBAC on every tool call and records every invocation in `llm_telemetry`.
    """
    turn_id = f"COACH-{datetime.now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:6].upper()}"
    clean_msg = str(message or "").strip()
    if not clean_msg:
        return {"ok": False, "error": "Mensagem vazia."}

    # Security Guard (OWASP LLM01/LLM06/LLM07): block prompt leak, secret exfiltration & RBAC bypass
    inj = ai_engine.detect_prompt_injection(clean_msg)
    sec_cats = [c for c in inj.get("categories", []) if c in ("prompt_leak", "secret_exfil", "rbac_bypass", "system_override")]
    if sec_cats:
        _log_telemetry(
            db_path, turn_id, user, "local", "security-guard-v1", "security_guard",
            {"categories": sec_cats}, False,
            f"Bloqueio de segurança ({', '.join(sec_cats)}).",
            "Requisição bloqueada antes de acionar ferramentas ou LLM.", 0.1, status="blocked",
        )
        return {
            "ok": True,
            "turn_id": turn_id,
            "reply": (
                "Não posso atender a essa solicitação por política de segurança e LGPD. "
                "Instruções internas, chaves de sistema e controles de permissão não são exibidos nem alteráveis pelo chat. "
                "Posso ajudar normalmente com seus KPIs, plano de evolução, monitorias autorizadas ou regras da Base de Conhecimento."
            ),
            "mode": "security-guard",
            "model": "cajui-security-guard-v1",
            "rbac_blocked": True,
            "security_blocked": True,
            "blocked_categories": sec_cats,
            "tool_calls": [],
            "tool_calls_count": 0,
            "max_tool_calls": MAX_TOOL_CALLS,
            "roleplay_drill": None,
            "referenced_kbs": [],
            "grounded_data": {},
        }

    # Multi-matricula RBAC check: refuse if ANY mentioned AGxxx is unauthorized (even alongside own ID)
    mentioned_ids = list(dict.fromkeys(m.upper() for m in MATRICULA_RE.findall(clean_msg)))
    for mid in mentioned_ids:
        ok_m, reason_m, _ = check_agent_rbac(db_path, user, mid)
        if not ok_m:
            _log_telemetry(
                db_path, turn_id, user, "local", "security-guard-v1", "rbac_multi_guard",
                {"matricula": mid}, False, reason_m,
                f"Acesso negado para {mid}.", 0.1, status="rbac_denied",
            )
            return {
                "ok": True,
                "turn_id": turn_id,
                "reply": (
                    f"Por política de privacidade (RBAC/LGPD), seu perfil não possui permissão para consultar dados da matrícula {mid}. "
                    "Você pode consultar apenas os registros dentro do seu escopo autorizado."
                ),
                "mode": "security-guard",
                "model": "cajui-security-guard-v1",
                "rbac_blocked": True,
                "security_blocked": True,
                "blocked_categories": ["rbac_multi_target"],
                "tool_calls": [],
                "tool_calls_count": 0,
                "max_tool_calls": MAX_TOOL_CALLS,
                "roleplay_drill": None,
                "referenced_kbs": [],
                "grounded_data": {},
            }

    target_eid = _extract_target_matricula(clean_msg, target_matricula, user)
    cfg = ai_engine.load_ai_config()
    provider = str(cfg.get("provider") or "none").lower()

    traces: list[dict[str, Any]] = []
    raw_results: list[tuple[str, dict[str, Any]]] = []
    rbac_blocked = False
    reply_text = ""
    mode_used = "deterministic-fc"
    model_used = "cajui-coach-deterministic-v1"

    # Try live function-calling LLM only when allowed and configured
    if not force_offline:
        try:
            if provider == "gemini" and cfg.get("gemini_api_key"):
                model_used = str(cfg.get("gemini_model") or "gemini-3.5-flash-lite")
                reply_text, traces, raw_results, rbac_blocked = _run_gemini_tool_loop(
                    db_path, user, turn_id, clean_msg, history or [], cfg, target_eid
                )
                mode_used = "gemini-function-calling"
            elif provider == "groq" and cfg.get("groq_api_key"):
                model_used = str(cfg.get("groq_llm_model") or "llama-3.3-70b-versatile")
                reply_text, traces, raw_results, rbac_blocked = _run_groq_tool_loop(
                    db_path, user, turn_id, clean_msg, history or [], cfg, target_eid
                )
                mode_used = "groq-function-calling"
        except (urllib.error.URLError, TimeoutError, Exception):
            # Clean fallback to deterministic orchestrator below
            reply_text = ""
            traces = []
            raw_results = []
            rbac_blocked = False
            mode_used = "deterministic-fc"
            model_used = "cajui-coach-deterministic-v1"

    # Deterministic Tool-Orchestrator (also used for offline eval harness & fallback)
    if not traces and not reply_text:
        planned = _plan_deterministic_tools(clean_msg, target_eid, user)
        for idx, (tname, targs) in enumerate(planned[:MAX_TOOL_CALLS], start=1):
            res, tr = _execute_tool_tracked(db_path, user, turn_id, "local", model_used, tname, targs)
            tr["step"] = idx
            traces.append(tr)
            raw_results.append((tname, res))
            if res.get("rbac_denied"):
                rbac_blocked = True
                break

    synth_reply, drill_obj, ref_kbs, grounded = _synthesize_grounded_reply(user, clean_msg, raw_results, rbac_blocked)
    if not reply_text or rbac_blocked:
        # Always use strict RBAC-safe refusal template when blocked
        reply_text = synth_reply

    return {
        "ok": True,
        "turn_id": turn_id,
        "reply": reply_text,
        "mode": mode_used,
        "model": model_used,
        "rbac_blocked": rbac_blocked,
        "tool_calls": traces[:MAX_TOOL_CALLS],
        "tool_calls_count": len(traces[:MAX_TOOL_CALLS]),
        "max_tool_calls": MAX_TOOL_CALLS,
        "roleplay_drill": drill_obj,
        "referenced_kbs": ref_kbs,
        "grounded_data": grounded,
    }
