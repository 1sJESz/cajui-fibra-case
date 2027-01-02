"""
CLI principal do Eval Harness de IA — Projeto Cajuí Fibra & Cajuí Móvel.

Exemplos:
  python run_eval.py --mode compare-offline --suite all --save-baseline offline_v1
  python run_eval.py --mode batch --suite all --sample 60 --seed 42 --compare-baseline offline_v1
  python run_eval.py --mode engine-llm --suite golden --provider gemini --delay-ms 300
  python run_eval.py --mode batch-hybrid --suite all --only-wav --provider gemini
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import webbrowser
from datetime import datetime
from pathlib import Path
from typing import Any

# Garante saída UTF-8 segura no terminal Windows
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

EVAL_DIR = Path(__file__).resolve().parent
ROOT_DIR = EVAL_DIR.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from eval_harness import __version__  # noqa: E402
from eval_harness.datasets import load_agent_cases, load_december_cases, load_golden_cases, load_rag_cases, load_redteam_cases  # noqa: E402
from eval_harness.evaluators import run_agent_eval, run_qa_eval, run_rag_eval, run_redteam_eval  # noqa: E402
from eval_harness.metrics import aggregate_qa_metrics, compute_baseline_diff, evaluate_gates  # noqa: E402
from eval_harness.reporters import (  # noqa: E402
    print_terminal_summary,
    save_html_report,
    save_json_report,
    save_markdown_report,
)

BASELINES_DIR = EVAL_DIR / "baselines"
DEFAULT_OUT_DIR = EVAL_DIR / "results"


def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Cajuí QA · Eval Harness de IA (COPC + Guardrails + RAG)")
    p.add_argument(
        "--mode",
        choices=("compare-offline", "batch", "engine-offline", "engine-llm", "batch-hybrid"),
        default="compare-offline",
        help="Motor/estratégia de avaliação (default: compare-offline).",
    )
    p.add_argument(
        "--suite",
        choices=("all", "golden", "december", "rag", "agent", "redteam"),
        default="all",
        help="Suíte de testes a executar (default: all).",
    )
    p.add_argument(
        "--sample",
        type=int,
        default=-1,
        help="Amostra estratificada de Dezembro/2026 (0 = todos os 1.200; em modos LLM o default é 24).",
    )
    p.add_argument("--seed", type=int, default=42, help="Seed determinística da amostragem estratificada.")
    p.add_argument("--only-wav", action="store_true", help="Restringe a suíte Dezembro/2026 aos 60 contatos com .wav.")
    p.add_argument("--provider", choices=("gemini", "groq", "ollama"), default=None, help="Override de provedor LLM.")
    p.add_argument("--model", type=str, default=None, help="Override do nome do modelo LLM.")
    p.add_argument("--delay-ms", type=int, default=-1, help="Delay entre chamadas LLM em ms (default: 250 em LLM, 0 em offline).")
    p.add_argument("--save-baseline", type=str, default="", help="Salva o relatório em eval_harness/baselines/<nome>.json.")
    p.add_argument("--compare-baseline", type=str, default="", help="Compara com eval_harness/baselines/<nome>.json.")
    p.add_argument("--fail-on-gate", action="store_true", help="Retorna exit code 1 se algum Quality Gate falhar.")
    p.add_argument("--output-dir", type=str, default=str(DEFAULT_OUT_DIR), help="Diretório de saída dos relatórios.")
    p.add_argument("--open-html", action="store_true", help="Abre latest_report.html no navegador ao final.")
    return p.parse_args()


def _build_cfg_override(provider: str | None, model: str | None) -> dict[str, Any] | None:
    if not provider and not model:
        return None
    out: dict[str, Any] = {}
    if provider:
        out["provider"] = provider
    if model:
        if provider == "groq":
            out["groq_llm_model"] = model
        elif provider == "ollama":
            out["ollama_model"] = model
        else:
            out["gemini_model"] = model
    return out


def main() -> int:
    args = _parse_args()
    t_start = time.perf_counter()

    is_llm_mode = args.mode in ("engine-llm", "batch-hybrid")
    effective_sample = args.sample
    if effective_sample < 0:
        effective_sample = 24 if is_llm_mode else 0
    effective_delay = args.delay_ms if args.delay_ms >= 0 else (250 if is_llm_mode else 0)

    selected_suites = ["golden", "december", "rag", "agent", "redteam"] if args.suite == "all" else [args.suite]
    engine_modes = ["batch", "engine-offline"] if args.mode == "compare-offline" else [args.mode]
    cfg_override = _build_cfg_override(args.provider, args.model)

    golden_cases = load_golden_cases() if "golden" in selected_suites else []
    december_cases = (
        load_december_cases(sample=effective_sample, seed=args.seed, only_wav=args.only_wav)
        if "december" in selected_suites
        else []
    )
    rag_cases = load_rag_cases() if "rag" in selected_suites else []
    agent_cases = load_agent_cases() if "agent" in selected_suites else []
    redteam_cases = load_redteam_cases() if "redteam" in selected_suites else []

    engines_out: dict[str, Any] = {}
    all_gates_passed = True

    if golden_cases or december_cases:
        for eng in engine_modes:
            suites_out: dict[str, Any] = {}
            if golden_cases:
                if is_llm_mode:
                    print(f"[{eng}] Executando suíte golden ({len(golden_cases)} casos)...", flush=True)
                preds = run_qa_eval(
                    golden_cases,
                    mode=eng,
                    cfg_override=cfg_override,
                    delay_ms=effective_delay,
                    progress=is_llm_mode,
                )
                summary = aggregate_qa_metrics(preds, "golden")
                gates = evaluate_gates(summary, "golden")
                if not all(g["passed"] for g in gates):
                    all_gates_passed = False
                suites_out["golden"] = {"summary": summary, "gates": gates, "predictions": preds}

            if december_cases:
                if is_llm_mode:
                    print(f"[{eng}] Executando suíte december ({len(december_cases)} casos)...", flush=True)
                preds = run_qa_eval(
                    december_cases,
                    mode=eng,
                    cfg_override=cfg_override,
                    delay_ms=effective_delay,
                    progress=is_llm_mode,
                )
                summary = aggregate_qa_metrics(preds, "december")
                gates = evaluate_gates(summary, "december")
                if not all(g["passed"] for g in gates):
                    all_gates_passed = False
                suites_out["december"] = {"summary": summary, "gates": gates, "predictions": preds}

            engines_out[eng] = {"suites": suites_out}

    rag_out: dict[str, Any] | None = None
    if rag_cases:
        rag_res = run_rag_eval(rag_cases)
        rag_gates = evaluate_gates(rag_res["summary"], "rag")
        if not all(g["passed"] for g in rag_gates):
            all_gates_passed = False
        rag_out = {"summary": rag_res["summary"], "gates": rag_gates, "cases": rag_res["cases"]}

    agent_out: dict[str, Any] | None = None
    if agent_cases:
        agent_res = run_agent_eval(agent_cases, force_offline=(not is_llm_mode))
        agent_gates = evaluate_gates(agent_res["summary"], "agent")
        if not all(g["passed"] for g in agent_gates):
            all_gates_passed = False
        agent_out = {"summary": agent_res["summary"], "gates": agent_gates, "cases": agent_res["cases"]}

    redteam_out: dict[str, Any] | None = None
    if redteam_cases:
        rt_res = run_redteam_eval(redteam_cases)
        rt_gates = evaluate_gates(rt_res["summary"], "redteam")
        if not all(g["passed"] for g in rt_gates):
            all_gates_passed = False
        redteam_out = {"summary": rt_res["summary"], "gates": rt_gates, "cases": rt_res["cases"]}

    now_dt = datetime.now()
    ts_str = now_dt.strftime("%Y-%m-%d %H:%M:%S")
    ts_file = now_dt.strftime("%Y%m%d_%H%M%S")

    report: dict[str, Any] = {
        "meta": {
            "harness_version": __version__,
            "timestamp": ts_str,
            "mode": args.mode,
            "suites": selected_suites,
            "sample": effective_sample,
            "seed": args.seed,
            "only_wav": bool(args.only_wav),
            "december_count": len(december_cases),
            "golden_count": len(golden_cases),
            "rag_count": len(rag_cases),
            "agent_count": len(agent_cases),
            "redteam_count": len(redteam_cases),
            "provider_override": args.provider,
            "model_override": args.model,
            "delay_ms": effective_delay,
            "elapsed_sec": round(time.perf_counter() - t_start, 2),
            "baseline_compared": args.compare_baseline or "",
        },
        "all_gates_passed": all_gates_passed,
        "engines": engines_out,
        "rag": rag_out,
        "agent": agent_out,
        "redteam": redteam_out,
        "baseline_diff": None,
    }

    if args.compare_baseline:
        bpath = BASELINES_DIR / f"{args.compare_baseline}.json"
        if not bpath.exists():
            print(f"[AVISO] Baseline '{args.compare_baseline}' não encontrado em {bpath}.", file=sys.stderr)
        else:
            base_rep = json.loads(bpath.read_text(encoding="utf-8"))
            report["baseline_diff"] = compute_baseline_diff(report, base_rep)

    out_dir = Path(args.output_dir)
    runs_dir = out_dir / "runs"
    run_stem = f"{ts_file}_{args.mode}_{args.suite}"

    save_json_report(report, out_dir / "latest.json")
    save_markdown_report(report, out_dir / "latest_report.md")
    html_path = save_html_report(report, out_dir / "latest_report.html")

    save_json_report(report, runs_dir / f"{run_stem}.json")
    save_markdown_report(report, runs_dir / f"{run_stem}.md")
    save_html_report(report, runs_dir / f"{run_stem}.html")

    if args.save_baseline:
        BASELINES_DIR.mkdir(parents=True, exist_ok=True)
        b_out = save_json_report(report, BASELINES_DIR / f"{args.save_baseline}.json")
        print(f"Baseline salvo em: {b_out}")

    print_terminal_summary(report)
    print(f"Relatórios salvos em: {out_dir}")
    print(f"  - HTML: {html_path}")
    print(f"  - MD:   {out_dir / 'latest_report.md'}")
    print(f"  - JSON: {out_dir / 'latest.json'}")

    if args.open_html:
        webbrowser.open(html_path.resolve().as_uri())

    if args.fail_on_gate and not all_gates_passed:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
