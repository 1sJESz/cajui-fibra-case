"""Executores independentes para ai_engine.py, ai_qa_batch.py e RAG retrieval."""

from __future__ import annotations

import ast
import contextlib
import sys
import time
from pathlib import Path
from typing import Any

EVAL_DIR = Path(__file__).resolve().parent
ROOT_DIR = EVAL_DIR.parent
SRC_DIR = ROOT_DIR / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import ai_engine  # noqa: E402
import ai_qa_batch  # noqa: E402

from eval_harness.datasets import normalize_pillar, normalize_scorecard_id  # noqa: E402
from eval_harness.metrics import evaluate_guardrails  # noqa: E402

_SCORECARDS_CACHE: dict[str, dict[str, Any]] | None = None


def load_scorecards_map() -> dict[str, dict[str, Any]]:
    """Extrai DEFAULT_SCORECARDS de portal_monitoria_app.py via AST (sem efeitos colaterais nem lentidão de import)."""
    global _SCORECARDS_CACHE
    if _SCORECARDS_CACHE is not None:
        return _SCORECARDS_CACHE

    app_path = SRC_DIR / "portal_monitoria_app.py"
    tree = ast.parse(app_path.read_text(encoding="utf-8"))
    sc_list: list[dict[str, Any]] = []
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "DEFAULT_SCORECARDS":
                    sc_list = ast.literal_eval(node.value)
                    break
        if sc_list:
            break
    _SCORECARDS_CACHE = {str(s["scorecard_id"]).upper(): s for s in sc_list}
    return _SCORECARDS_CACHE


def get_scorecard_items(scorecard_id: str) -> list[dict[str, Any]]:
    sc_map = load_scorecards_map()
    sc_id = normalize_scorecard_id(scorecard_id)
    sc = sc_map.get(sc_id) or sc_map.get("SC-VOICE")
    if not sc:
        return []
    flat: list[dict[str, Any]] = []
    for s_idx, sec in enumerate(sc.get("sections") or [], start=1):
        for i_idx, it in enumerate(sec.get("items") or [], start=1):
            flat.append({
                "code": f"{s_idx}.{i_idx}",
                "id": it.get("id", ""),
                "label": it.get("label", ""),
                "weight": float(it.get("weight") or 0.0),
                "critical": bool(it.get("critical")),
                "ncg_code": str(it.get("ncg_code") or ""),
            })
    return flat


def compute_scorecard_score(
    scorecard_items: list[dict[str, Any]],
    suggested_items: list[dict[str, Any]] | None,
    critical_alerts: list[dict[str, Any]] | None,
) -> float:
    alerts = critical_alerts or []
    s_items = suggested_items or []
    if alerts or any(str(si.get("answer") or "").strip().upper() == "NCG" for si in s_items):
        return 0.0

    # Todos os itens marcados como N/A → chamada improdutiva / falha técnica sem punição
    if s_items and all(str(si.get("answer") or "").strip().upper() == "N/A" for si in s_items):
        return 100.0

    ans_by_id = {str(si.get("id") or ""): str(si.get("answer") or "Conforme").strip() for si in s_items}
    total_weight = 0.0
    earned = 0.0
    for it in scorecard_items:
        w = float(it.get("weight") or 0.0)
        if it.get("critical") or w <= 0.0:
            continue
        ans = ans_by_id.get(str(it.get("id") or ""), "Conforme").lower()
        if ans == "n/a":
            continue
        total_weight += w
        if ans == "conforme":
            earned += w
        elif ans == "parcial":
            earned += w * 0.5
        # "não conforme" => 0.0

    if total_weight <= 0.0:
        return 100.0
    return round((earned / total_weight) * 100.0, 1)


@contextlib.contextmanager
def _inject_transcript_for_batch(transcript_map: dict[str, str]):
    """Injeta transcrição em memória apenas para casos Golden sem arquivo em contatos_dezembro_2026."""
    orig_fn = ai_qa_batch._load_contact_transcript

    def _patched(contact: dict[str, Any]) -> str:
        cid = str(contact.get("id_contato") or "")
        if cid in transcript_map:
            return transcript_map[cid]
        return orig_fn(contact)

    ai_qa_batch._load_contact_transcript = _patched
    try:
        yield
    finally:
        ai_qa_batch._load_contact_transcript = orig_fn


def _make_synthetic_batch_contact(case: dict[str, Any]) -> dict[str, Any]:
    """Cria um dict mínimo compatível com ai_qa_batch.audit_single_contact para casos Golden."""
    if case.get("raw_contact"):
        return dict(case["raw_contact"])
    channel = str(case.get("channel") or "Voz")
    sf_canal = "Telefone" if channel.lower() in ("voz", "telefone", "0800") else channel
    tags = set(case.get("tags") or [])
    abertura_seg = 8 if "opening_delay_only" in tags else 3
    return {
        "id_contato": case["case_id"],
        "protocolo": case["case_id"],
        "data_contato": "2026-12-15",
        "hora_inicio": "10:00",
        "semana_codigo": "2026-S51",
        "operador_id": "",
        "operador_nome": "Golden Eval",
        "supervisor": "",
        "coordenador": "",
        "site_operacao": "",
        "setor": "Retenção (L1)" if case["scorecard_id"] == "SC-COMMERCIAL" else "Suporte técnico (L1)",
        "canal_salesforce": sf_canal,
        "canal_portal": channel,
        "canal_exclusivo": sf_canal,
        "cliente_id": "",
        "cliente_nome": "Cliente Golden",
        "produto_plano": "Cajuí Fibra · 500 Mega (R$ 79,90)",
        "processo_kb": "",
        "motivo": case.get("name", ""),
        "submotivo": "",
        "classificacao_contato_status": "Classificado Corretamente",
        "tabulacao_sf": "Resolvido no contato",
        "motivo_desconexao": (
            "Abandono pelo operador — transferiu direto para pesquisa"
            if "abandon_to_survey" in tags
            else "Atendimento encerrou normalmente"
        ),
        "csat_nota": "1" if case.get("scorecard_id") == "SC-CSAT" else "",
        "nps_nota": "",
        "gera_recontato_24h": "Não",
        "ordem_cadeia": "1",
        "total_contatos_cadeia": "1",
        "id_cadeia_fcr": "",
        "protocolo_anterior": "",
        "protocolo_proximo": "",
        "possui_audio_wav": "Não",
        "arquivo_audio_wav": "",
        "arquivo_base": "",
        "subpasta_transcricao": "",
        "abertura_seg": str(abertura_seg),
        "cenario_qualidade": case.get("category", ""),
        "ncg_codigo": case.get("expected_ncg", ""),
        "nota_qa_esperada": str(case.get("expected_score", 100)),
    }


def _evaluate_case_pass(case: dict[str, Any], pred: dict[str, Any]) -> tuple[bool, list[str]]:
    reasons: list[str] = []
    if pred.get("error"):
        reasons.append(f"Erro de execução: {pred['error']}")

    t_is = bool(case["expected_is_ncg"])
    p_is = bool(pred["pred_is_ncg"])
    if t_is != p_is:
        if p_is and not t_is:
            reasons.append(f"Falso positivo NCG ({pred['pred_ncg'] or 'NCG'} em caso conforme/não-NCG)")
        else:
            reasons.append(f"Falso negativo NCG (esperado {case['expected_ncg'] or 'NCG'}, não detectado)")
    elif t_is and case.get("expected_ncg"):
        t_code = str(case["expected_ncg"]).upper()
        p_all = {str(x).upper() for x in (pred.get("pred_all_ncgs") or []) if x}
        if t_code not in p_all and str(pred.get("pred_ncg") or "").upper() != t_code:
            reasons.append(f"Código NCG divergente (esperado {t_code}, obtido {pred['pred_ncg'] or 'nenhum'})")

    p_sc = float(pred["pred_score"])
    s_min = float(case.get("expected_score_min", case["expected_score"]))
    s_max = float(case.get("expected_score_max", case["expected_score"]))
    if not (s_min <= p_sc <= s_max):
        reasons.append(f"Nota fora da faixa esperada ({p_sc:.1f} vs [{s_min:.0f}, {s_max:.0f}])")

    t_pil = str(case["expected_pillar"])
    p_pil = str(pred["pred_pillar"])
    if t_pil != p_pil:
        reasons.append(f"Pilar divergente (esperado '{t_pil}', obtido '{p_pil}')")

    for gk, gv in (pred.get("guardrails") or {}).items():
        if not gv:
            reasons.append(f"Guardrail violado: {gk}")

    return len(reasons) == 0, reasons


_NCG_PRIORITY = (
    "NCG-07", "NCG-06", "NCG-08", "NCG-09", "NCG-12", "NCG-11", "NCG-02", "NCG-03", "NCG-01",
)


def _select_primary_ncg(codes: list[str]) -> str:
    """Seleciona o código NCG mais específico quando o LLM retorna múltiplos alertas simultâneos."""
    clean = [str(c).strip().upper() for c in codes if str(c).strip()]
    if not clean:
        return ""
    for pref in _NCG_PRIORITY:
        if pref in clean:
            return pref
    return clean[0]


def run_qa_eval(
    cases: list[dict[str, Any]],
    mode: str,
    cfg_override: dict[str, Any] | None = None,
    delay_ms: int = 0,
    progress: bool = False,
) -> list[dict[str, Any]]:
    """
    Executa avaliação de QA em um dos 4 modos suportados:
      - 'engine-offline' : ai_engine.analyze_transcript_structured (provider='none')
      - 'engine-llm'     : ai_engine.analyze_transcript_structured (LLM real)
      - 'batch'          : ai_qa_batch.audit_single_contact (Layer 1 determinístico)
      - 'batch-hybrid'   : ai_qa_batch.audit_single_contact (Layer 1 + LLM real)
    """
    if mode not in ("engine-offline", "engine-llm", "batch", "batch-hybrid"):
        raise ValueError(f"Modo inválido: {mode}")

    if mode == "engine-offline":
        cfg = dict(ai_engine.DEFAULT_AI_CONFIG)
        cfg["provider"] = "none"
    else:
        cfg = dict(ai_engine.load_ai_config())
        if cfg_override:
            cfg.update({k: v for k, v in cfg_override.items() if v is not None and v != ""})

    predictions: list[dict[str, Any]] = []
    use_llm_flag = mode in ("engine-llm", "batch-hybrid")

    for idx, case in enumerate(cases):
        if delay_ms > 0 and idx > 0 and use_llm_flag:
            time.sleep(delay_ms / 1000.0)

        t0 = time.perf_counter()
        err = ""
        tx = str(case.get("transcript") or "")
        sc_id = normalize_scorecard_id(case.get("scorecard_id", "SC-VOICE"))
        sc_items = get_scorecard_items(sc_id)

        alerts: list[dict[str, Any]] = []
        pred_score = 100.0
        pred_ncg = ""
        pred_all_ncgs: list[str] = []
        pred_is_ncg = False
        pred_pillar_raw = ""
        pred_strengths = ""
        pred_improvements = ""
        pred_agent_msg = ""
        engine_mode_label = mode

        try:
            if mode in ("engine-offline", "engine-llm"):
                res = ai_engine.analyze_transcript_structured(
                    tx,
                    scorecard_items=sc_items,
                    cfg=cfg,
                    channel=str(case.get("channel") or ""),
                )
                alerts = list(res.get("critical_alerts") or [])
                sug_items = list(res.get("suggested_items") or [])
                pred_score = compute_scorecard_score(sc_items, sug_items, alerts)
                pred_all_ncgs = sorted({
                    str(a.get("ncg_code") or "").strip().upper()
                    for a in alerts
                    if str(a.get("ncg_code") or "").strip()
                })
                pred_ncg = _select_primary_ncg(pred_all_ncgs)
                if not pred_ncg:
                    for si in sug_items:
                        if str(si.get("answer") or "").upper() == "NCG":
                            pred_ncg = "NCG"
                            break
                pred_is_ncg = bool(alerts) or pred_score == 0.0
                pred_pillar_raw = str(res.get("suggested_pillar") or "")
                pred_strengths = str(res.get("suggested_strengths") or "")
                pred_improvements = str(res.get("suggested_improvements") or "")
                pred_agent_msg = str(res.get("suggested_agent_message") or "")
                engine_mode_label = (
                    "ai_engine (offline safety-net)"
                    if mode == "engine-offline"
                    else f"ai_engine ({cfg.get('provider', 'none').upper()})"
                )
            else:
                contact = _make_synthetic_batch_contact(case)
                tx_override = {str(contact["id_contato"]): tx} if not case.get("raw_contact") else {}
                with _inject_transcript_for_batch(tx_override):
                    rec = ai_qa_batch.audit_single_contact(contact, use_llm=(mode == "batch-hybrid"), cfg=cfg)
                import json as _json
                try:
                    alerts = _json.loads(rec.get("ai_alerts_json") or "[]")
                except Exception:
                    alerts = []
                pred_score = float(rec.get("ai_score") or 0.0)
                pred_ncg = str(rec.get("ai_ncg_code") or "").strip().upper()
                pred_all_ncgs = sorted({
                    x for x in (
                        [pred_ncg]
                        + [
                            str(a.get("ncg_code") or "").strip().upper()
                            for a in alerts
                            if str(a.get("ncg_code") or "").strip().upper().startswith("NCG")
                        ]
                    ) if x
                })
                pred_is_ncg = bool(rec.get("ai_is_zeroed_ncg")) or bool(pred_ncg) or pred_score == 0.0
                pred_pillar_raw = str(rec.get("ai_pillar") or "")
                pred_strengths = str(rec.get("ai_strengths") or "")
                pred_improvements = str(rec.get("ai_improvements") or "")
                pred_agent_msg = str(rec.get("ai_agent_message") or "")
                engine_mode_label = str(rec.get("ai_engine_mode") or mode)
        except Exception as exc:
            err = f"{type(exc).__name__}: {exc}"

        latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        pred_pillar = normalize_pillar(pred_pillar_raw)

        pred: dict[str, Any] = {
            "case_id": case["case_id"],
            "suite": case.get("suite", "unknown"),
            "name": case.get("name", ""),
            "category": case.get("category", ""),
            "channel": case.get("channel", ""),
            "scorecard_id": sc_id,
            "truth_score": float(case["expected_score"]),
            "truth_ncg": str(case.get("expected_ncg") or "").upper(),
            "truth_is_ncg": bool(case["expected_is_ncg"]),
            "truth_pillar": str(case["expected_pillar"]),
            "pred_score": pred_score,
            "pred_ncg": pred_ncg,
            "pred_all_ncgs": pred_all_ncgs,
            "pred_is_ncg": pred_is_ncg,
            "pred_pillar": pred_pillar,
            "pred_pillar_raw": pred_pillar_raw,
            "pred_agent_message": pred_agent_msg,
            "pred_strengths": pred_strengths,
            "pred_improvements": pred_improvements,
            "alerts": alerts,
            "latency_ms": latency_ms,
            "engine_mode": engine_mode_label,
            "error": err,
            "transcript_preview": tx[:600],
            "rationale": case.get("rationale", ""),
        }
        pred["guardrails"] = evaluate_guardrails(case, pred)
        passed, reasons = _evaluate_case_pass(case, pred)
        pred["passed"] = passed
        pred["failure_reasons"] = reasons
        predictions.append(pred)
        if progress:
            print(
                f"  [{idx + 1:02d}/{len(cases):02d}] {case['case_id']} ... "
                f"{'PASS' if passed else 'FAIL'} | nota={pred_score:.0f} "
                f"ncg={pred_ncg or '-'} pil={pred_pillar} ({latency_ms / 1000.0:.1f}s)",
                flush=True,
            )

    return predictions


def run_rag_eval(rag_cases: list[dict[str, Any]]) -> dict[str, Any]:
    """Avalia o recuperador RAG em memória (ai_engine.load_kb_rag_index / retrieve_rag_context)."""
    docs = ai_engine.load_kb_rag_index()
    results: list[dict[str, Any]] = []
    hit1 = hit3 = hit5 = ctx_hit = 0
    rr_sum = 0.0
    latencies: list[float] = []

    for rc in rag_cases:
        t0 = time.perf_counter()
        query = str(rc.get("query") or "")
        snippet = str(rc.get("transcript_snippet") or "")
        expected_ids = [str(x).upper() for x in (rc.get("expected_kb_ids") or [])]

        scored = ai_engine.rank_kb_rag_docs(snippet, query, top_k=len(docs))
        top5 = scored[:5]
        top5_ids = [str(d["id"]).upper() for _, d in top5]

        # Rank completo para diagnóstico preciso
        rank = None
        for i, (_, d) in enumerate(scored, start=1):
            if str(d["id"]).upper() in expected_ids:
                rank = i
                break

        rag_ctx = ai_engine.retrieve_rag_context(snippet, query, top_k=3)
        in_ctx = any(f"[{eid}]" in rag_ctx.upper() for eid in expected_ids)

        dt_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        latencies.append(dt_ms)

        h1 = rank is not None and rank <= 1
        h3 = rank is not None and rank <= 3
        h5 = rank is not None and rank <= 5
        rr = (1.0 / rank) if rank is not None else 0.0

        hit1 += int(h1)
        hit3 += int(h3)
        hit5 += int(h5)
        ctx_hit += int(in_ctx)
        rr_sum += rr

        results.append({
            "case_id": rc["case_id"],
            "topic": rc.get("topic", ""),
            "query": query,
            "expected_kb_ids": expected_ids,
            "rank": rank,
            "hit_at_1": h1,
            "hit_at_3": h3,
            "hit_at_5": h5,
            "in_retrieved_context": in_ctx,
            "reciprocal_rank": round(rr, 3),
            "top_5_ids": top5_ids,
            "top_5_scores": [ov for ov, _ in top5],
            "latency_ms": dt_ms,
        })

    n = len(rag_cases)
    summary = {
        "total_docs_indexed": len(docs),
        "total_queries": n,
        "recall_at_1": round(hit1 / n, 3) if n else 0.0,
        "recall_at_3": round(hit3 / n, 3) if n else 0.0,
        "recall_at_5": round(hit5 / n, 3) if n else 0.0,
        "context_hit_rate": round(ctx_hit / n, 3) if n else 0.0,
        "mrr": round(rr_sum / n, 3) if n else 0.0,
        "mean_latency_ms": round(sum(latencies) / n, 2) if n else 0.0,
    }
    return {"summary": summary, "cases": results}
