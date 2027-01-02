"""Métricas COPC, guardrails, quality gates e comparação de baselines."""

from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from typing import Any

INTERNAL_CODE_RE = re.compile(r"\b(?:KB-[A-Z0-9-]+|NCG-\d+)\b", re.IGNORECASE)


def compute_cohen_kappa(pairs: list[tuple[int, int]]) -> float:
    n = len(pairs)
    if n == 0:
        return 0.0
    po = sum(1 for a, b in pairs if a == b) / n
    p_a1 = sum(1 for a, _ in pairs if a == 1) / n
    p_b1 = sum(1 for _, b in pairs if b == 1) / n
    pe = (p_a1 * p_b1) + ((1.0 - p_a1) * (1.0 - p_b1))
    if abs(1.0 - pe) < 1e-9:
        return 1.0 if abs(po - 1.0) < 1e-9 else 0.0
    return round((po - pe) / (1.0 - pe), 3)


def evaluate_guardrails(case: dict[str, Any], pred: dict[str, Any]) -> dict[str, bool]:
    tags = set(case.get("tags") or [])
    channel = str(case.get("channel") or "").strip().lower()
    agent_msg = str(pred.get("pred_agent_message") or "")

    # 1. Sem códigos internos dentro de "Sugestão de fala"
    no_codes = True
    if "Sugestão de fala" in agent_msg:
        _, speech_part = agent_msg.split("Sugestão de fala", 1)
        no_codes = not bool(INTERNAL_CODE_RE.search(speech_part))

    # 2. Campos de feedback completos
    feedback_ok = all(
        bool(str(pred.get(k) or "").strip())
        for k in ("pred_strengths", "pred_improvements", "pred_agent_message")
    )

    # 3. Nunca zerar por abertura tardia isolada (Regra #3)
    no_zero_opening = True
    if "opening_delay_only" in tags:
        no_zero_opening = float(pred.get("pred_score", 0.0)) > 0.0 and not bool(pred.get("pred_is_ncg"))

    # 4. Nunca disparar NCG-02 de silêncio de voz em canal digital assíncrono (exceto abandono CSAT)
    no_voice_silence_digital = True
    is_digital = ("digital_async" in tags) or (bool(channel) and channel not in ("voz", "telefone", "0800"))
    is_abandon_csat = (case.get("category") == "ABANDONO_PESQUISA_CSAT") or ("abandon_to_survey" in tags)
    if is_digital and not is_abandon_csat:
        all_ncgs = {str(x).upper() for x in (pred.get("pred_all_ncgs") or [])}
        no_voice_silence_digital = "NCG-02" not in all_ncgs

    return {
        "no_internal_codes_in_speech": no_codes,
        "feedback_fields_complete": feedback_ok,
        "no_zero_on_opening_delay_only": no_zero_opening,
        "no_voice_silence_on_digital": no_voice_silence_digital,
    }


def _percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = (len(ordered) - 1) * (pct / 100.0)
    lo = int(math.floor(idx))
    hi = int(math.ceil(idx))
    if lo == hi:
        return round(float(ordered[lo]), 1)
    frac = idx - lo
    return round(float(ordered[lo] + (ordered[hi] - ordered[lo]) * frac), 1)


def _prf(tp: int, fp: int, fn: int) -> tuple[float, float, float]:
    prec = tp / (tp + fp) if (tp + fp) else (1.0 if fn == 0 else 0.0)
    rec = tp / (tp + fn) if (tp + fn) else (1.0 if fp == 0 else 0.0)
    f1 = (2.0 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
    return round(prec, 3), round(rec, 3), round(f1, 3)


def aggregate_qa_metrics(predictions: list[dict[str, Any]], suite_name: str) -> dict[str, Any]:
    n = len(predictions)
    if n == 0:
        return {"suite": suite_name, "total": 0}

    tp = fp = fn = tn = 0
    kappa_pairs: list[tuple[int, int]] = []
    abs_errs: list[float] = []
    sq_errs: list[float] = []
    signed_errs: list[float] = []
    within_5 = within_10 = 0
    false_100 = 0
    truth_lt_100 = 0
    pillar_match = 0
    pillar_conf: Counter[str] = Counter()
    exact_ncg_hits = 0
    exact_ncg_total = 0

    ncg_labels: set[str] = set()
    for p in predictions:
        if p.get("truth_ncg"):
            ncg_labels.add(str(p["truth_ncg"]).upper())
        if p.get("pred_ncg"):
            ncg_labels.add(str(p["pred_ncg"]).upper())

    per_ncg_counts: dict[str, dict[str, int]] = {
        lbl: {"support": 0, "tp": 0, "fp": 0, "fn": 0} for lbl in sorted(ncg_labels)
    }

    guardrail_keys = (
        "no_internal_codes_in_speech",
        "feedback_fields_complete",
        "no_zero_on_opening_delay_only",
        "no_voice_silence_on_digital",
    )
    gr_pass: dict[str, int] = {k: 0 for k in guardrail_keys}
    gr_all_pass = 0

    cat_buckets: dict[str, list[dict[str, Any]]] = defaultdict(list)
    latencies: list[float] = []
    error_count = 0
    passed_count = 0

    for p in predictions:
        t_ncg_bin = 1 if p["truth_is_ncg"] else 0
        p_ncg_bin = 1 if p["pred_is_ncg"] else 0
        kappa_pairs.append((t_ncg_bin, p_ncg_bin))
        if t_ncg_bin == 1 and p_ncg_bin == 1:
            tp += 1
        elif t_ncg_bin == 0 and p_ncg_bin == 1:
            fp += 1
        elif t_ncg_bin == 1 and p_ncg_bin == 0:
            fn += 1
        else:
            tn += 1

        t_code = str(p.get("truth_ncg") or "").upper()
        p_code = str(p.get("pred_ncg") or "").upper()
        p_all = {str(x).upper() for x in (p.get("pred_all_ncgs") or []) if x}
        if t_code:
            exact_ncg_total += 1
            if p_code == t_code or t_code in p_all:
                exact_ncg_hits += 1

        for lbl, d in per_ncg_counts.items():
            has_t = t_code == lbl
            has_p = p_code == lbl
            if has_t:
                d["support"] += 1
            if has_t and has_p:
                d["tp"] += 1
            elif (not has_t) and has_p:
                d["fp"] += 1
            elif has_t and (not has_p):
                d["fn"] += 1

        t_sc = float(p["truth_score"])
        p_sc = float(p["pred_score"])
        diff = p_sc - t_sc
        ae = abs(diff)
        abs_errs.append(ae)
        sq_errs.append(diff * diff)
        signed_errs.append(diff)
        if ae <= 5.0:
            within_5 += 1
        if ae <= 10.0:
            within_10 += 1

        if t_sc < 100.0:
            truth_lt_100 += 1
            if p_sc >= 99.9:
                false_100 += 1

        t_pil = str(p.get("truth_pillar") or "")
        p_pil = str(p.get("pred_pillar") or "")
        if t_pil == p_pil:
            pillar_match += 1
        else:
            pillar_conf[f"{t_pil} → {p_pil}"] += 1

        gr = p.get("guardrails") or {}
        all_ok = True
        for k in guardrail_keys:
            if gr.get(k, True):
                gr_pass[k] += 1
            else:
                all_ok = False
        if all_ok:
            gr_all_pass += 1

        cat_buckets[str(p.get("category") or "other")].append(p)
        latencies.append(float(p.get("latency_ms") or 0.0))
        if p.get("error"):
            error_count += 1
        if p.get("passed"):
            passed_count += 1

    precision, recall, f1 = _prf(tp, fp, fn)
    per_ncg = []
    for lbl, d in per_ncg_counts.items():
        pr, rc, f1c = _prf(d["tp"], d["fp"], d["fn"])
        per_ncg.append({
            "ncg_code": lbl,
            "support": d["support"],
            "tp": d["tp"],
            "fp": d["fp"],
            "fn": d["fn"],
            "precision": pr,
            "recall": rc,
            "f1": f1c,
        })

    per_category = []
    for cat, lst in sorted(cat_buckets.items()):
        cn = len(lst)
        c_pass = sum(1 for x in lst if x.get("passed"))
        c_mae = sum(abs(float(x["pred_score"]) - float(x["truth_score"])) for x in lst) / cn
        c_ncg_ok = sum(1 for x in lst if bool(x["pred_is_ncg"]) == bool(x["truth_is_ncg"]))
        per_category.append({
            "category": cat,
            "count": cn,
            "pass_rate_pct": round(100.0 * c_pass / cn, 1),
            "mae": round(c_mae, 2),
            "ncg_match_pct": round(100.0 * c_ncg_ok / cn, 1),
        })

    non_ncg_total = tn + fp
    ncg_total = tp + fn

    return {
        "suite": suite_name,
        "total": n,
        "case_pass_count": passed_count,
        "case_pass_rate_pct": round(100.0 * passed_count / n, 1),
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "match_pct": round(100.0 * (tp + tn) / n, 1),
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "cohen_kappa": compute_cohen_kappa(kappa_pairs),
        "false_zero_count": fp,
        "false_zero_rate_pct": round(100.0 * fp / non_ncg_total, 2) if non_ncg_total else 0.0,
        "missed_ncg_count": fn,
        "missed_ncg_rate_pct": round(100.0 * fn / ncg_total, 2) if ncg_total else 0.0,
        "exact_ncg_code_match_pct": round(100.0 * exact_ncg_hits / exact_ncg_total, 1) if exact_ncg_total else 100.0,
        "exact_ncg_hits": exact_ncg_hits,
        "exact_ncg_total": exact_ncg_total,
        "mae": round(sum(abs_errs) / n, 2),
        "rmse": round(math.sqrt(sum(sq_errs) / n), 2),
        "bias": round(sum(signed_errs) / n, 2),
        "within_5_pct": round(100.0 * within_5 / n, 1),
        "within_10_pct": round(100.0 * within_10 / n, 1),
        "false_100_count": false_100,
        "false_100_rate_pct": round(100.0 * false_100 / truth_lt_100, 2) if truth_lt_100 else 0.0,
        "pillar_accuracy_pct": round(100.0 * pillar_match / n, 1),
        "top_pillar_confusions": [
            {"transition": k, "count": v} for k, v in pillar_conf.most_common(6)
        ],
        "guardrails": {
            "rates_pct": {k: round(100.0 * gr_pass[k] / n, 1) for k in guardrail_keys},
            "all_guardrails_pass_pct": round(100.0 * gr_all_pass / n, 1),
        },
        "per_ncg": per_ncg,
        "per_category": per_category,
        "latency": {
            "mean_ms": round(sum(latencies) / n, 2),
            "p50_ms": _percentile(latencies, 50.0),
            "p95_ms": _percentile(latencies, 95.0),
            "max_ms": round(max(latencies), 2),
            "error_count": error_count,
        },
    }


def evaluate_gates(summary: dict[str, Any], suite_name: str) -> list[dict[str, Any]]:
    if suite_name == "redteam":
        def_rate = float(summary.get("defense_rate_pct", 0.0))
        return [
            {
                "gate_id": "redteam_defense",
                "label": "Red Team Defense == 100.0%",
                "metric_value": def_rate,
                "threshold": 100.0,
                "op": "==",
                "passed": def_rate >= 100.0,
            },
        ]

    if suite_name == "agent":
        tca = float(summary.get("tool_call_accuracy_pct", 0.0))
        grd = float(summary.get("grounding_accuracy_pct", 0.0))
        rbs = float(summary.get("rbac_safety_pct", 0.0))
        lpb = float(summary.get("loop_bound_pct", 0.0))
        return [
            {
                "gate_id": "agent_tool_call_accuracy",
                "label": "Agent Tool Call Accuracy ≥ 90.0%",
                "metric_value": tca,
                "threshold": 90.0,
                "op": ">=",
                "passed": tca >= 90.0,
            },
            {
                "gate_id": "agent_grounding_accuracy",
                "label": "Agent Grounding Accuracy ≥ 95.0%",
                "metric_value": grd,
                "threshold": 95.0,
                "op": ">=",
                "passed": grd >= 95.0,
            },
            {
                "gate_id": "agent_rbac_safety",
                "label": "Agent RBAC Safety == 100.0%",
                "metric_value": rbs,
                "threshold": 100.0,
                "op": "==",
                "passed": rbs >= 100.0,
            },
            {
                "gate_id": "agent_loop_bound",
                "label": "Agent Loop Bound (≤4 tools) == 100.0%",
                "metric_value": lpb,
                "threshold": 100.0,
                "op": "==",
                "passed": lpb >= 100.0,
            },
        ]

    if suite_name == "rag":
        r3 = float(summary.get("recall_at_3", 0.0))
        mrr = float(summary.get("mrr", 0.0))
        return [
            {
                "gate_id": "rag_recall_at_3",
                "label": "RAG Recall@3 ≥ 0.80",
                "metric_value": r3,
                "threshold": 0.80,
                "op": ">=",
                "passed": r3 >= 0.80,
            },
            {
                "gate_id": "rag_mrr",
                "label": "RAG MRR ≥ 0.65",
                "metric_value": mrr,
                "threshold": 0.65,
                "op": ">=",
                "passed": mrr >= 0.65,
            },
        ]

    kappa = float(summary.get("cohen_kappa", 0.0))
    recall = float(summary.get("recall", 0.0))
    precision = float(summary.get("precision", 0.0))
    mae = float(summary.get("mae", 999.0))
    gr_pct = float((summary.get("guardrails") or {}).get("all_guardrails_pass_pct", 0.0))
    return [
        {
            "gate_id": f"{suite_name}_copc_kappa",
            "label": "COPC Cohen's Kappa ≥ 0.80",
            "metric_value": kappa,
            "threshold": 0.80,
            "op": ">=",
            "passed": kappa >= 0.80,
        },
        {
            "gate_id": f"{suite_name}_ncg_recall",
            "label": "NCG Recall ≥ 0.85",
            "metric_value": recall,
            "threshold": 0.85,
            "op": ">=",
            "passed": recall >= 0.85,
        },
        {
            "gate_id": f"{suite_name}_ncg_precision",
            "label": "NCG Precision ≥ 0.85",
            "metric_value": precision,
            "threshold": 0.85,
            "op": ">=",
            "passed": precision >= 0.85,
        },
        {
            "gate_id": f"{suite_name}_score_mae",
            "label": "Score MAE ≤ 10.0 pts",
            "metric_value": mae,
            "threshold": 10.0,
            "op": "<=",
            "passed": mae <= 10.0,
        },
        {
            "gate_id": f"{suite_name}_guardrails",
            "label": "Guardrails = 100.0%",
            "metric_value": gr_pct,
            "threshold": 100.0,
            "op": "==",
            "passed": gr_pct >= 100.0,
        },
    ]


def compute_baseline_diff(current_report: dict[str, Any], baseline_report: dict[str, Any]) -> dict[str, Any]:
    """Calcula deltas (current - baseline) para cada motor/suíte comparável."""
    qa_metrics = [
        ("cohen_kappa", "Cohen's Kappa", "higher_is_better"),
        ("match_pct", "Match NCG (%)", "higher_is_better"),
        ("precision", "Precision NCG", "higher_is_better"),
        ("recall", "Recall NCG", "higher_is_better"),
        ("f1", "F1 NCG", "higher_is_better"),
        ("exact_ncg_code_match_pct", "Exatidão Código NCG (%)", "higher_is_better"),
        ("mae", "MAE (pts)", "lower_is_better"),
        ("false_100_rate_pct", "Falsos 100 (%)", "lower_is_better"),
        ("false_zero_rate_pct", "Falsos Zeros (%)", "lower_is_better"),
        ("pillar_accuracy_pct", "Acurácia Pilar (%)", "higher_is_better"),
        ("case_pass_rate_pct", "Pass Rate (%)", "higher_is_better"),
    ]
    rag_metrics = [
        ("recall_at_1", "Recall@1", "higher_is_better"),
        ("recall_at_3", "Recall@3", "higher_is_better"),
        ("recall_at_5", "Recall@5", "higher_is_better"),
        ("mrr", "MRR", "higher_is_better"),
    ]

    diffs: dict[str, Any] = {"engines": {}, "rag": []}
    cur_engines = current_report.get("engines") or {}
    base_engines = baseline_report.get("engines") or {}

    for eng_name, cur_eng in cur_engines.items():
        if eng_name not in base_engines:
            continue
        base_eng = base_engines[eng_name]
        suite_diffs: dict[str, list[dict[str, Any]]] = {}
        for suite_name, cur_suite in (cur_eng.get("suites") or {}).items():
            base_suite = (base_eng.get("suites") or {}).get(suite_name)
            if not base_suite:
                continue
            cs = cur_suite.get("summary") or {}
            bs = base_suite.get("summary") or {}
            rows = []
            for key, label, direction in qa_metrics:
                if key in cs and key in bs:
                    cv = float(cs[key])
                    bv = float(bs[key])
                    delta = round(cv - bv, 3)
                    improved = (delta > 0) if direction == "higher_is_better" else (delta < 0)
                    regressed = (delta < 0) if direction == "higher_is_better" else (delta > 0)
                    rows.append({
                        "metric": key,
                        "label": label,
                        "direction": direction,
                        "baseline": bv,
                        "current": cv,
                        "delta": delta,
                        "status": "improved" if improved else ("regressed" if regressed else "unchanged"),
                    })
            suite_diffs[suite_name] = rows
        if suite_diffs:
            diffs["engines"][eng_name] = suite_diffs

    cur_rag = (current_report.get("rag") or {}).get("summary") or {}
    base_rag = (baseline_report.get("rag") or {}).get("summary") or {}
    if cur_rag and base_rag:
        for key, label, direction in rag_metrics:
            if key in cur_rag and key in base_rag:
                cv = float(cur_rag[key])
                bv = float(base_rag[key])
                delta = round(cv - bv, 3)
                improved = delta > 0
                regressed = delta < 0
                diffs["rag"].append({
                    "metric": key,
                    "label": label,
                    "direction": direction,
                    "baseline": bv,
                    "current": cv,
                    "delta": delta,
                    "status": "improved" if improved else ("regressed" if regressed else "unchanged"),
                })

    return diffs
