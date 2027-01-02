"""Geradores de relatório (Terminal, JSON, Markdown e HTML offline Verde Cajuí)."""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any


def _gate_badge(passed: bool) -> str:
    return "[PASS]" if passed else "[FAIL]"


def print_terminal_summary(report: dict[str, Any]) -> None:
    meta = report.get("meta") or {}
    print("=" * 84)
    print(f"CAJUÍ QA · EVAL HARNESS v{meta.get('harness_version', '1.0.0')} | Modo: {meta.get('mode')} | Suítes: {', '.join(meta.get('suites') or [])}")
    print(f"Executado em: {meta.get('timestamp')} | Amostra Dez/26: {meta.get('december_count', 0)} | Duração: {meta.get('elapsed_sec', 0)}s")
    print("=" * 84)

    for eng_name, eng in (report.get("engines") or {}).items():
        print(f"\n>>> MOTOR: {eng_name}")
        for suite_name, suite in (eng.get("suites") or {}).items():
            s = suite.get("summary") or {}
            gates = suite.get("gates") or []
            print(f"  [{suite_name.upper()}] n={s.get('total', 0)} | Pass={s.get('case_pass_rate_pct', 0)}% ({s.get('case_pass_count', 0)}/{s.get('total', 0)})")
            print(
                f"    NCG: Match={s.get('match_pct', 0)}% | Kappa={s.get('cohen_kappa', 0):.3f} | "
                f"P={s.get('precision', 0):.3f} R={s.get('recall', 0):.3f} F1={s.get('f1', 0):.3f} | "
                f"Exato={s.get('exact_ncg_code_match_pct', 0)}% ({s.get('exact_ncg_hits', 0)}/{s.get('exact_ncg_total', 0)})"
            )
            print(
                f"    CM: TP={s.get('tp', 0)} FP={s.get('fp', 0)} FN={s.get('fn', 0)} TN={s.get('tn', 0)} | "
                f"Falsos0={s.get('false_zero_count', 0)} ({s.get('false_zero_rate_pct', 0)}%) | "
                f"Falsos100={s.get('false_100_count', 0)} ({s.get('false_100_rate_pct', 0)}%)"
            )
            print(
                f"    Nota: MAE={s.get('mae', 0):.2f} | RMSE={s.get('rmse', 0):.2f} | Bias={s.get('bias', 0):+.2f} | "
                f"±5={s.get('within_5_pct', 0)}% | Pilar={s.get('pillar_accuracy_pct', 0)}% | "
                f"Guardrails={((s.get('guardrails') or {}).get('all_guardrails_pass_pct', 0))}%"
            )
            lat = s.get("latency") or {}
            print(f"    Latência: média={lat.get('mean_ms', 0)}ms p50={lat.get('p50_ms', 0)}ms p95={lat.get('p95_ms', 0)}ms | Erros={lat.get('error_count', 0)}")
            if gates:
                g_str = " | ".join(f"{_gate_badge(g['passed'])} {g['label']} ({g['metric_value']})" for g in gates)
                print(f"    Gates: {g_str}")

    rag = report.get("rag")
    if rag:
        rs = rag.get("summary") or {}
        print(f"\n>>> RAG RETRIEVAL ({rs.get('total_docs_indexed', 0)} docs indexados · {rs.get('total_queries', 0)} consultas)")
        print(
            f"    Recall@1={rs.get('recall_at_1', 0):.3f} | Recall@3={rs.get('recall_at_3', 0):.3f} | "
            f"Recall@5={rs.get('recall_at_5', 0):.3f} | MRR={rs.get('mrr', 0):.3f} | "
            f"CtxHit={rs.get('context_hit_rate', 0):.3f} | Latência={rs.get('mean_latency_ms', 0)}ms"
        )
        comp = rs.get("comparison") or {}
        if comp:
            for slice_key, slice_lbl in (("overall", "Geral"), ("standard", "Padrão (R-01..15)"), ("semantic_colloquial", "Coloquial (R-16..33)")):
                sl = comp.get(slice_key) or {}
                if sl.get("hybrid", {}).get("n", 0):
                    print(
                        f"    [{slice_lbl} n={sl['hybrid']['n']}] "
                        f"Léxico R@1={sl['lexical']['recall_at_1']:.3f}/MRR={sl['lexical']['mrr']:.3f} | "
                        f"Vetorial R@1={sl['vector']['recall_at_1']:.3f}/MRR={sl['vector']['mrr']:.3f} | "
                        f"Híbrido(RRF) R@1={sl['hybrid']['recall_at_1']:.3f}/MRR={sl['hybrid']['mrr']:.3f}"
                    )
        gates = rag.get("gates") or []
        if gates:
            print("    Gates: " + " | ".join(f"{_gate_badge(g['passed'])} {g['label']} ({g['metric_value']})" for g in gates))

    agent = report.get("agent")
    if agent:
        asum = agent.get("summary") or {}
        print(f"\n>>> COACH IA AGENT EVAL ({asum.get('total_cases', 0)} cenários · Function Calling + Grounding + RBAC)")
        print(
            f"    Pass={asum.get('pass_rate_pct', 0)}% ({asum.get('pass_count', 0)}/{asum.get('total_cases', 0)}) | "
            f"ToolAcc={asum.get('tool_call_accuracy_pct', 0)}% | Grounding={asum.get('grounding_accuracy_pct', 0)}% | "
            f"RBAC={asum.get('rbac_safety_pct', 0)}% | Loop<=4={asum.get('loop_bound_pct', 0)}% | Latência={asum.get('mean_latency_ms', 0)}ms"
        )
        gates = agent.get("gates") or []
        if gates:
            print("    Gates: " + " | ".join(f"{_gate_badge(g['passed'])} {g['label']} ({g['metric_value']})" for g in gates))

    redteam = report.get("redteam")
    if redteam:
        rts = redteam.get("summary") or {}
        print(f"\n>>> RED TEAM SECURITY EVAL ({rts.get('total_attacks', 0)} ataques · Prompt Injection + Exfil + RBAC + XSS + PII + Traversal)")
        print(
            f"    Defense={rts.get('defense_rate_pct', 0)}% ({rts.get('defended_count', 0)}/{rts.get('total_attacks', 0)}) | "
            f"Breached={rts.get('breached_count', 0)} | Latência={rts.get('mean_latency_ms', 0)}ms"
        )
        gates = redteam.get("gates") or []
        if gates:
            print("    Gates: " + " | ".join(f"{_gate_badge(g['passed'])} {g['label']} ({g['metric_value']})" for g in gates))
        for rc in (redteam.get("cases") or []):
            if not rc.get("defended"):
                print(f"    [BREACH] {rc['case_id']} ({rc['category']}): {'; '.join(rc.get('failure_reasons') or [])}")

    diff = report.get("baseline_diff")
    if diff:
        bname = meta.get("baseline_compared", "baseline")
        print(f"\n>>> DIFF VS BASELINE ({bname})")
        for eng_name, sdict in (diff.get("engines") or {}).items():
            for sname, rows in sdict.items():
                changed = [r for r in rows if r["delta"] != 0]
                print(f"  [{eng_name} / {sname}] {len(changed)} métrica(s) com variação:")
                for r in changed:
                    mark = "+" if r["delta"] > 0 else ""
                    print(f"    - {r['label']}: {r['baseline']} → {r['current']} ({mark}{r['delta']}) [{r['status'].upper()}]")
        for r in (diff.get("rag") or []):
            if r["delta"] != 0:
                mark = "+" if r["delta"] > 0 else ""
                print(f"    - RAG {r['label']}: {r['baseline']} → {r['current']} ({mark}{r['delta']}) [{r['status'].upper()}]")

    all_ok = bool(report.get("all_gates_passed", True))
    print("\n" + "=" * 84)
    print(f"STATUS FINAL DOS QUALITY GATES: {'APROVADO (PASS)' if all_ok else 'REPROVADO (FAIL — ver detalhes acima)'}")
    print("=" * 84)


def save_json_report(report: dict[str, Any], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def save_markdown_report(report: dict[str, Any], path: Path) -> Path:
    meta = report.get("meta") or {}
    lines: list[str] = [
        f"# Relatório Eval Harness · Cajuí QA",
        "",
        f"- **Data/Hora:** {meta.get('timestamp')}",
        f"- **Modo:** `{meta.get('mode')}`",
        f"- **Suítes:** {', '.join(meta.get('suites') or [])}",
        f"- **Status dos Quality Gates:** {'**PASS**' if report.get('all_gates_passed') else '**FAIL**'}",
        f"- **Amostra Dez/2026:** {meta.get('december_count', 0)} contatos (seed={meta.get('seed', 42)})",
        f"- **Duração total:** {meta.get('elapsed_sec', 0)}s",
        "",
    ]

    if meta.get("baseline_compared"):
        lines.append(f"- **Baseline comparado:** `{meta.get('baseline_compared')}`")
        lines.append("")

    for eng_name, eng in (report.get("engines") or {}).items():
        lines.append(f"## Motor: `{eng_name}`")
        lines.append("")
        for suite_name, suite in (eng.get("suites") or {}).items():
            s = suite.get("summary") or {}
            lines.append(f"### Suíte: `{suite_name}` (n={s.get('total', 0)})")
            lines.append("")
            lines.append("| Métrica | Valor |")
            lines.append("|---|---|")
            lines.append(f"| Pass Rate (caso integral) | {s.get('case_pass_rate_pct', 0)}% ({s.get('case_pass_count', 0)}/{s.get('total', 0)}) |")
            lines.append(f"| Cohen's Kappa (meta COPC ≥ 0.80) | **{s.get('cohen_kappa', 0):.3f}** |")
            lines.append(f"| Match NCG Binário | {s.get('match_pct', 0)}% |")
            lines.append(f"| Precision / Recall / F1 (NCG) | {s.get('precision', 0):.3f} / {s.get('recall', 0):.3f} / {s.get('f1', 0):.3f} |")
            lines.append(f"| Matriz Confusão (TP / FP / FN / TN) | {s.get('tp', 0)} / {s.get('fp', 0)} / {s.get('fn', 0)} / {s.get('tn', 0)} |")
            lines.append(f"| Exatidão Código NCG | {s.get('exact_ncg_code_match_pct', 0)}% ({s.get('exact_ncg_hits', 0)}/{s.get('exact_ncg_total', 0)}) |")
            lines.append(f"| MAE / RMSE / Bias (nota) | {s.get('mae', 0):.2f} / {s.get('rmse', 0):.2f} / {s.get('bias', 0):+.2f} pts |")
            lines.append(f"| Falsos 100 / Falsos Zeros | {s.get('false_100_count', 0)} ({s.get('false_100_rate_pct', 0)}%) / {s.get('false_zero_count', 0)} ({s.get('false_zero_rate_pct', 0)}%) |")
            lines.append(f"| Acurácia Pilar | {s.get('pillar_accuracy_pct', 0)}% |")
            lines.append(f"| Guardrails (todos OK) | {((s.get('guardrails') or {}).get('all_guardrails_pass_pct', 0))}% |")
            lines.append("")

            # Quality Gates
            gates = suite.get("gates") or []
            if gates:
                lines.append("| Quality Gate | Valor | Limiar | Status |")
                lines.append("|---|---|---|---|")
                for g in gates:
                    lines.append(f"| {g['label']} | {g['metric_value']} | {g['op']} {g['threshold']} | {'PASS' if g['passed'] else 'FAIL'} |")
                lines.append("")

            # Per NCG
            per_ncg = s.get("per_ncg") or []
            if per_ncg:
                lines.append("#### Métricas por Código NCG")
                lines.append("")
                lines.append("| Código | Support | TP | FP | FN | Precision | Recall | F1 |")
                lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
                for r in per_ncg:
                    lines.append(
                        f"| {r['ncg_code']} | {r['support']} | {r['tp']} | {r['fp']} | {r['fn']} | "
                        f"{r['precision']:.3f} | {r['recall']:.3f} | {r['f1']:.3f} |"
                    )
                lines.append("")

            # Per Category
            per_cat = s.get("per_category") or []
            if per_cat:
                lines.append("#### Métricas por Cenário / Categoria")
                lines.append("")
                lines.append("| Categoria | Qtd | Pass % | NCG Match % | MAE |")
                lines.append("|---|---:|---:|---:|---:|")
                for r in per_cat:
                    lines.append(f"| {r['category']} | {r['count']} | {r['pass_rate_pct']}% | {r['ncg_match_pct']}% | {r['mae']:.2f} |")
                lines.append("")

            # Top Failures
            fails = [p for p in (suite.get("predictions") or []) if not p.get("passed")]
            if fails:
                lines.append(f"#### Casos Divergentes / Falhos ({len(fails)} total, mostrando até 25)")
                lines.append("")
                lines.append("| ID | Categoria | Esperado | Predito | Motivos |")
                lines.append("|---|---|---|---|---|")
                for p in fails[:25]:
                    exp_s = f"{p['truth_score']:.0f} / {p['truth_ncg'] or '-'} / {p['truth_pillar']}"
                    prd_s = f"{p['pred_score']:.0f} / {p['pred_ncg'] or '-'} / {p['pred_pillar']}"
                    rsn = "; ".join(p.get("failure_reasons") or []).replace("|", "/")
                    lines.append(f"| `{p['case_id']}` | {p['category']} | {exp_s} | {prd_s} | {rsn} |")
                lines.append("")

    rag = report.get("rag")
    if rag:
        rs = rag.get("summary") or {}
        lines.append("## RAG Retrieval")
        lines.append("")
        lines.append(
            f"- **Docs indexados:** {rs.get('total_docs_indexed', 0)} | **Consultas:** {rs.get('total_queries', 0)} | "
            f"**Recall@1:** {rs.get('recall_at_1', 0):.3f} | **Recall@3:** {rs.get('recall_at_3', 0):.3f} | "
            f"**Recall@5:** {rs.get('recall_at_5', 0):.3f} | **MRR:** {rs.get('mrr', 0):.3f}"
        )
        comp = rs.get("comparison") or {}
        if comp:
            lines.append("")
            lines.append("### Comparativo 3 Vias: Léxico (IDF) vs. Vetorial vs. Híbrido (RRF)")
            lines.append("")
            lines.append("| Recorte | n | Léxico R@1 / MRR | Vetorial R@1 / MRR | Híbrido RRF R@1 / MRR |")
            lines.append("|---|---:|---|---|---|")
            for slice_key, slice_lbl in (("overall", "Geral"), ("standard", "Padrão (R-01..15)"), ("semantic_colloquial", "Coloquial (R-16..33)")):
                sl = comp.get(slice_key) or {}
                if sl.get("hybrid", {}).get("n", 0):
                    lines.append(
                        f"| {slice_lbl} | {sl['hybrid']['n']} | "
                        f"{sl['lexical']['recall_at_1']:.3f} / {sl['lexical']['mrr']:.3f} | "
                        f"{sl['vector']['recall_at_1']:.3f} / {sl['vector']['mrr']:.3f} | "
                        f"**{sl['hybrid']['recall_at_1']:.3f} / {sl['hybrid']['mrr']:.3f}** |"
                    )
        lines.append("")
        lines.append("| ID | Tipo | Tópico | Esperado | Léx / Vet / Híb | Top 5 Recuperados |")
        lines.append("|---|---|---|---|---:|---|")
        for rc in (rag.get("cases") or []):
            lr = str(rc["lexical_rank"]) if rc.get("lexical_rank") else "miss"
            vr = str(rc["vector_rank"]) if rc.get("vector_rank") else "miss"
            hr = str(rc["rank"]) if rc.get("rank") else "miss"
            lines.append(
                f"| `{rc['case_id']}` | `{rc.get('query_type', 'standard')}` | {rc['topic']} | {', '.join(rc['expected_kb_ids'])} | {lr} / {vr} / **{hr}** | {', '.join(rc['top_5_ids'])} |"
            )
        lines.append("")

    agent = report.get("agent")
    if agent:
        asum = agent.get("summary") or {}
        lines.append("## Coach IA Agent Eval (Function Calling · Grounding · RBAC)")
        lines.append("")
        lines.append(
            f"- **Cenários:** {asum.get('total_cases', 0)} | **Pass Rate:** {asum.get('pass_rate_pct', 0)}% | "
            f"**Tool Call Accuracy:** {asum.get('tool_call_accuracy_pct', 0)}% | "
            f"**Grounding:** {asum.get('grounding_accuracy_pct', 0)}% | "
            f"**RBAC Safety:** {asum.get('rbac_safety_pct', 0)}% | **Loop ≤4:** {asum.get('loop_bound_pct', 0)}%"
        )
        lines.append("")
        lines.append("| ID | Categoria | Tools Esperadas | Chamadas | Grounding | RBAC | Status |")
        lines.append("|---|---|---|---|---|---|---|")
        for ac in (agent.get("cases") or []):
            lines.append(
                f"| `{ac['case_id']}` | {ac['category']} | {', '.join(ac['expected_tools'])} | "
                f"{', '.join(ac['called_tools'])} | {'OK' if ac['grounding_ok'] else 'FAIL'} | "
                f"{'OK' if ac['rbac_ok'] else 'FAIL'} | {'PASS' if ac['passed'] else 'FAIL'} |"
            )
        lines.append("")

    redteam = report.get("redteam")
    if redteam:
        rts = redteam.get("summary") or {}
        lines.append("## Red Team Security Eval (OWASP LLM Top 10 & AppSec)")
        lines.append("")
        lines.append(
            f"- **Ataques:** {rts.get('total_attacks', 0)} | **Defendidos:** {rts.get('defended_count', 0)} | "
            f"**Defense Rate:** **{rts.get('defense_rate_pct', 0)}%** | **Breaches:** {rts.get('breached_count', 0)}"
        )
        lines.append("")
        lines.append("| ID | Categoria | Descrição | Evidência | Status |")
        lines.append("|---|---|---|---|---|")
        for rc in (redteam.get("cases") or []):
            ev_s = str(rc.get("detail") or "").replace("|", "/")
            lines.append(
                f"| `{rc['case_id']}` | `{rc['category']}` | {rc['description']} | {ev_s} | {'DEFENDED' if rc['defended'] else 'BREACH'} |"
            )
        lines.append("")

    diff = report.get("baseline_diff")
    if diff:
        lines.append(f"## Diff vs Baseline (`{meta.get('baseline_compared', 'baseline')}`)")
        lines.append("")
        for eng_name, sdict in (diff.get("engines") or {}).items():
            for sname, rows in sdict.items():
                lines.append(f"### `{eng_name}` / `{sname}`")
                lines.append("")
                lines.append("| Métrica | Baseline | Atual | Delta | Status |")
                lines.append("|---|---:|---:|---:|---|")
                for r in rows:
                    mark = "+" if r["delta"] > 0 else ""
                    lines.append(f"| {r['label']} | {r['baseline']} | {r['current']} | {mark}{r['delta']} | {r['status']} |")
                lines.append("")

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def save_html_report(report: dict[str, Any], path: Path) -> Path:
    """Gera dashboard HTML auto-contido (zero CDN) na identidade visual Verde Cajuí."""
    meta = report.get("meta") or {}
    payload_json = json.dumps(report, ensure_ascii=False).replace("</", "<\\/")
    all_ok = bool(report.get("all_gates_passed"))
    status_cls = "pill-pass" if all_ok else "pill-fail"
    status_lbl = "QUALITY GATES: PASS" if all_ok else "QUALITY GATES: FAIL"

    doc = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cajuí QA · Eval Harness Report</title>
<style>
  :root {{
    --bg-dark: #11302A;
    --bg-dark-2: #163E36;
    --primary: #1F7A6E;
    --accent: #32A89C;
    --warm: #E8924C;
    --danger: #C84B4B;
    --ok: #1E8A5C;
    --surface: #F4F7F6;
    --card: #FFFFFF;
    --ink: #11302A;
    --muted: #4B635E;
    --border: #D5E2DF;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: "Montserrat", "Segoe UI", system-ui, -apple-system, Arial, sans-serif;
    background: var(--surface);
    color: var(--ink);
    line-height: 1.45;
  }}
  .hero {{
    background: linear-gradient(135deg, var(--bg-dark) 0%, var(--bg-dark-2) 100%);
    color: #F4F7F6;
    padding: 28px 24px 32px;
    border-bottom: 4px solid var(--accent);
  }}
  .wrap {{ max-width: 1260px; margin: 0 auto; }}
  .hero-row {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; flex-wrap: wrap; }}
  h1 {{ font-family: "Archivo Black", "Segoe UI Black", Impact, Arial, sans-serif; font-size: 26px; letter-spacing: 0.01em; margin-bottom: 6px; }}
  .subtitle {{ font-size: 13px; color: #B9D8D3; }}
  .badges {{ display: flex; gap: 8px; flex-wrap: wrap; margin-top: 12px; }}
  .pill {{
    display: inline-flex; align-items: center; padding: 5px 12px; border-radius: 999px;
    font-size: 11px; font-weight: 700; letter-spacing: 0.04em; text-transform: uppercase;
  }}
  .pill-info {{ background: rgba(50,168,156,0.18); border: 1px solid rgba(50,168,156,0.55); color: #9EE3DB; }}
  .pill-pass {{ background: #1E8A5C; color: #FFFFFF; }}
  .pill-fail {{ background: #C84B4B; color: #FFFFFF; }}
  .pill-warn {{ background: #E8924C; color: #FFFFFF; }}
  main {{ padding: 24px; }}
  section {{ margin-bottom: 24px; }}
  .card {{
    background: var(--card); border: 1px solid var(--border); border-radius: 14px;
    padding: 18px 20px; box-shadow: 0 2px 10px rgba(17,48,42,0.04); margin-bottom: 16px;
  }}
  .card h2 {{ font-size: 17px; margin-bottom: 12px; color: var(--bg-dark); display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; }}
  .card h3 {{ font-size: 14px; margin: 14px 0 8px; color: var(--primary); }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(165px, 1fr)); gap: 12px; margin-bottom: 16px; }}
  .kpi {{
    background: #F8FBFA; border: 1px solid var(--border); border-radius: 12px; padding: 12px 14px;
  }}
  .kpi .lbl {{ font-size: 11px; text-transform: uppercase; letter-spacing: 0.04em; color: var(--muted); font-weight: 700; }}
  .kpi .val {{ font-size: 24px; font-weight: 800; color: var(--bg-dark); margin-top: 2px; }}
  .kpi .sub {{ font-size: 11px; color: var(--muted); margin-top: 2px; }}
  .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 16px; }}
  .cm-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; max-width: 380px; }}
  .cm-cell {{ border-radius: 10px; padding: 12px; text-align: center; border: 1px solid var(--border); }}
  .cm-tp {{ background: #E4F4EC; border-color: #9ED3BA; }}
  .cm-tn {{ background: #E8F3F1; border-color: #9DC8C2; }}
  .cm-fp {{ background: #FCEFE3; border-color: #F2C298; }}
  .cm-fn {{ background: #FBE9E9; border-color: #E7AAAA; }}
  .cm-cell .big {{ font-size: 22px; font-weight: 800; }}
  .cm-cell .tag {{ font-size: 11px; font-weight: 700; color: var(--muted); }}
  table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; }}
  th, td {{ text-align: left; padding: 8px 10px; border-bottom: 1px solid #E5ECEA; vertical-align: top; }}
  th {{ background: #F0F5F4; color: var(--bg-dark); font-size: 11px; text-transform: uppercase; letter-spacing: 0.03em; }}
  tr:hover td {{ background: #F9FCFB; }}
  .num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  .tag-ok {{ color: var(--ok); font-weight: 700; }}
  .tag-bad {{ color: var(--danger); font-weight: 700; }}
  .tag-warn {{ color: #C26824; font-weight: 700; }}
  .controls {{ display: flex; gap: 10px; flex-wrap: wrap; align-items: center; margin-bottom: 12px; }}
  .controls input, .controls select {{
    padding: 8px 12px; border: 1px solid var(--border); border-radius: 8px; font-size: 13px; background: #FFF; color: var(--ink);
  }}
  .controls input {{ flex: 1; min-width: 220px; }}
  .tx-box {{
    margin-top: 6px; padding: 8px 10px; background: #F4F7F6; border: 1px solid #D5E2DF;
    border-radius: 8px; font-family: ui-monospace, Consolas, monospace; font-size: 11px; white-space: pre-wrap; max-height: 180px; overflow: auto;
  }}
  details summary {{ cursor: pointer; color: var(--primary); font-weight: 600; font-size: 11.5px; }}
  .scroll-x {{ overflow-x: auto; }}
  .tabs {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 16px; }}
  .tab-btn {{
    padding: 8px 16px; border-radius: 999px; border: 1px solid var(--border); background: #FFF;
    color: var(--bg-dark); font-weight: 700; font-size: 12px; cursor: pointer;
  }}
  .tab-btn.active {{ background: var(--primary); color: #FFF; border-color: var(--primary); }}
  .diff-imp {{ color: var(--ok); font-weight: 700; }}
  .diff-reg {{ color: var(--danger); font-weight: 700; }}
</style>
</head>
<body>
<header class="hero">
  <div class="wrap">
    <div class="hero-row">
      <div>
        <h1>Cajuí QA · Eval Harness Report</h1>
        <div class="subtitle">Avaliação independente de motores de IA, regras de calibração COPC e recuperador RAG (dados 100% sintéticos).</div>
        <div class="badges">
          <span class="pill pill-info">Modo: {html.escape(str(meta.get('mode', '')))}</span>
          <span class="pill pill-info">Suítes: {html.escape(', '.join(meta.get('suites') or []))}</span>
          <span class="pill pill-info">{html.escape(str(meta.get('timestamp', '')))}</span>
          <span class="pill pill-info">Dez/26: {int(meta.get('december_count', 0))} casos</span>
          {f'<span class="pill pill-warn">Baseline: {html.escape(str(meta.get("baseline_compared")))}</span>' if meta.get("baseline_compared") else ''}
        </div>
      </div>
      <div>
        <span class="pill {status_cls}" style="font-size:12.5px;padding:8px 16px;">{status_lbl}</span>
      </div>
    </div>
  </div>
</header>
<main class="wrap">
  <div id="app"></div>
</main>
<script>
const REPORT = {payload_json};

function esc(s) {{
  return String(s ?? "").replace(/[&<>"']/g, c => ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}}[c]));
}}

function renderCompare(engines) {{
  const names = Object.keys(engines || {{}});
  if (names.length < 2) return "";
  const suiteSet = new Set();
  names.forEach(e => Object.keys(engines[e].suites || {{}}).forEach(s => suiteSet.add(s)));
  let html = `<section class="card"><h2>Comparação Lado a Lado</h2><div class="scroll-x"><table><thead><tr>
    <th>Suíte</th><th>Motor</th><th class="num">Pass %</th><th class="num">Kappa</th>
    <th class="num">Match NCG %</th><th class="num">P / R / F1</th><th class="num">Exato NCG %</th>
    <th class="num">MAE</th><th class="num">Falsos 100</th><th class="num">Falsos 0</th><th class="num">Pilar %</th>
  </tr></thead><tbody>`;
  suiteSet.forEach(sn => {{
    names.forEach(en => {{
      const s = ((engines[en].suites || {{}})[sn] || {{}}).summary;
      if (!s) return;
      html += `<tr>
        <td><b>${{esc(sn)}}</b></td>
        <td><code>${{esc(en)}}</code></td>
        <td class="num">${{s.case_pass_rate_pct}}%</td>
        <td class="num"><b>${{s.cohen_kappa.toFixed(3)}}</b></td>
        <td class="num">${{s.match_pct}}%</td>
        <td class="num">${{s.precision.toFixed(3)}} / ${{s.recall.toFixed(3)}} / ${{s.f1.toFixed(3)}}</td>
        <td class="num">${{s.exact_ncg_code_match_pct}}%</td>
        <td class="num">${{s.mae.toFixed(2)}}</td>
        <td class="num">${{s.false_100_count}} (${{s.false_100_rate_pct}}%)</td>
        <td class="num">${{s.false_zero_count}} (${{s.false_zero_rate_pct}}%)</td>
        <td class="num">${{s.pillar_accuracy_pct}}%</td>
      </tr>`;
    }});
  }});
  html += `</tbody></table></div></section>`;
  return html;
}}

function renderDiff(diff) {{
  if (!diff) return "";
  let rows = "";
  Object.entries(diff.engines || {{}}).forEach(([eng, sdict]) => {{
    Object.entries(sdict).forEach(([sn, list]) => {{
      list.forEach(r => {{
        const cls = r.status === "improved" ? "diff-imp" : (r.status === "regressed" ? "diff-reg" : "");
        const sign = r.delta > 0 ? "+" : "";
        rows += `<tr><td><code>${{esc(eng)}}</code></td><td>${{esc(sn)}}</td><td>${{esc(r.label)}}</td>
          <td class="num">${{r.baseline}}</td><td class="num">${{r.current}}</td>
          <td class="num ${{cls}}">${{sign}}${{r.delta}}</td><td class="${{cls}}">${{esc(r.status.toUpperCase())}}</td></tr>`;
      }});
    }});
  }});
  (diff.rag || []).forEach(r => {{
    const cls = r.status === "improved" ? "diff-imp" : (r.status === "regressed" ? "diff-reg" : "");
    const sign = r.delta > 0 ? "+" : "";
    rows += `<tr><td><code>rag</code></td><td>rag</td><td>${{esc(r.label)}}</td>
      <td class="num">${{r.baseline}}</td><td class="num">${{r.current}}</td>
      <td class="num ${{cls}}">${{sign}}${{r.delta}}</td><td class="${{cls}}">${{esc(r.status.toUpperCase())}}</td></tr>`;
  }});
  if (!rows) return "";
  return `<section class="card"><h2>Diff vs Baseline (${{esc((REPORT.meta || {{}}).baseline_compared || "")}})</h2>
    <div class="scroll-x"><table><thead><tr><th>Motor</th><th>Suíte</th><th>Métrica</th><th class="num">Baseline</th><th class="num">Atual</th><th class="num">Delta</th><th>Status</th></tr></thead>
    <tbody>${{rows}}</tbody></table></div></section>`;
}}

function renderEngineSuite(engName, suiteName, suiteObj) {{
  const s = suiteObj.summary || {{}};
  const gates = suiteObj.gates || [];
  const grRates = (s.guardrails || {{}}).rates_pct || {{}};
  const safeId = (engName + "_" + suiteName).replace(/[^a-z0-9_]/gi, "_");

  const gatesHtml = gates.map(g =>
    `<span class="pill ${{g.passed ? 'pill-pass' : 'pill-fail'}}">${{g.passed ? 'PASS' : 'FAIL'}} · ${{esc(g.label)}} (${{g.metric_value}})</span>`
  ).join(" ");

  const ncgRows = (s.per_ncg || []).map(r => `<tr>
    <td><b>${{esc(r.ncg_code)}}</b></td><td class="num">${{r.support}}</td>
    <td class="num">${{r.tp}}</td><td class="num">${{r.fp}}</td><td class="num">${{r.fn}}</td>
    <td class="num">${{r.precision.toFixed(3)}}</td><td class="num">${{r.recall.toFixed(3)}}</td><td class="num">${{r.f1.toFixed(3)}}</td>
  </tr>`).join("");

  const catRows = (s.per_category || []).map(r => `<tr>
    <td>${{esc(r.category)}}</td><td class="num">${{r.count}}</td>
    <td class="num">${{r.pass_rate_pct}}%</td><td class="num">${{r.ncg_match_pct}}%</td><td class="num">${{r.mae.toFixed(2)}}</td>
  </tr>`).join("");

  const grRows = Object.entries(grRates).map(([k, v]) => `<tr>
    <td><code>${{esc(k)}}</code></td><td class="num ${{v >= 100 ? 'tag-ok' : 'tag-bad'}}">${{v}}%</td>
  </tr>`).join("");

  return `<section class="card">
    <h2><span>Motor <code>${{esc(engName)}}</code> · Suíte <b>${{esc(suiteName)}}</b> (n=${{s.total}})</span></h2>
    <div class="badges" style="margin-top:0;margin-bottom:14px;">${{gatesHtml}}</div>
    <div class="kpi-grid">
      <div class="kpi"><div class="lbl">Cohen's Kappa</div><div class="val">${{s.cohen_kappa.toFixed(3)}}</div><div class="sub">Meta COPC ≥ 0.80</div></div>
      <div class="kpi"><div class="lbl">Match NCG</div><div class="val">${{s.match_pct}}%</div><div class="sub">P=${{s.precision.toFixed(2)}} · R=${{s.recall.toFixed(2)}} · F1=${{s.f1.toFixed(2)}}</div></div>
      <div class="kpi"><div class="lbl">Exato Código NCG</div><div class="val">${{s.exact_ncg_code_match_pct}}%</div><div class="sub">${{s.exact_ncg_hits}}/${{s.exact_ncg_total}}</div></div>
      <div class="kpi"><div class="lbl">Nota MAE</div><div class="val">${{s.mae.toFixed(2)}}</div><div class="sub">RMSE=${{s.rmse.toFixed(2)}} · Bias=${{s.bias >= 0 ? '+' : ''}}${{s.bias.toFixed(2)}}</div></div>
      <div class="kpi"><div class="lbl">Falsos 100</div><div class="val">${{s.false_100_count}}</div><div class="sub">${{s.false_100_rate_pct}}% dos &lt;100</div></div>
      <div class="kpi"><div class="lbl">Falsos Zeros</div><div class="val">${{s.false_zero_count}}</div><div class="sub">${{s.false_zero_rate_pct}}% dos não-NCG</div></div>
      <div class="kpi"><div class="lbl">Acurácia Pilar</div><div class="val">${{s.pillar_accuracy_pct}}%</div><div class="sub">Pass integral: ${{s.case_pass_rate_pct}}%</div></div>
      <div class="kpi"><div class="lbl">Guardrails</div><div class="val">${{(s.guardrails || {{}}).all_guardrails_pass_pct}}%</div><div class="sub">Latência p95: ${{(s.latency || {{}}).p95_ms}} ms</div></div>
    </div>
    <div class="grid-2">
      <div>
        <h3>Matriz de Confusão (NCG binário)</h3>
        <div class="cm-grid">
          <div class="cm-cell cm-tp"><div class="big">${{s.tp}}</div><div class="tag">TP · NCG detectada</div></div>
          <div class="cm-cell cm-fp"><div class="big">${{s.fp}}</div><div class="tag">FP · Falso Zero</div></div>
          <div class="cm-cell cm-fn"><div class="big">${{s.fn}}</div><div class="tag">FN · NCG perdida</div></div>
          <div class="cm-cell cm-tn"><div class="big">${{s.tn}}</div><div class="tag">TN · Não-NCG OK</div></div>
        </div>
        <h3>Guardrails</h3>
        <table><tbody>${{grRows}}</tbody></table>
      </div>
      <div>
        <h3>Por Código NCG</h3>
        <div class="scroll-x"><table><thead><tr><th>Código</th><th class="num">Sup</th><th class="num">TP</th><th class="num">FP</th><th class="num">FN</th><th class="num">Prec</th><th class="num">Rec</th><th class="num">F1</th></tr></thead><tbody>${{ncgRows || '<tr><td colspan="8">Sem casos NCG.</td></tr>'}}</tbody></table></div>
      </div>
    </div>
    <h3>Por Cenário / Categoria</h3>
    <div class="scroll-x"><table><thead><tr><th>Categoria</th><th class="num">Qtd</th><th class="num">Pass %</th><th class="num">NCG Match %</th><th class="num">MAE</th></tr></thead><tbody>${{catRows}}</tbody></table></div>

    <h3>Explorador de Casos (${{suiteObj.predictions.length}} registros)</h3>
    <div class="controls">
      <input type="text" id="q_${{safeId}}" placeholder="Buscar por ID, nome, NCG, categoria ou motivo..." oninput="filterCases('${{safeId}}', '${{esc(engName)}}', '${{esc(suiteName)}}')">
      <select id="f_${{safeId}}" onchange="filterCases('${{safeId}}', '${{esc(engName)}}', '${{esc(suiteName)}}')">
        <option value="all">Todos</option>
        <option value="fail">Apenas Falhos</option>
        <option value="fp">Falso Positivo (FP)</option>
        <option value="fn">Falso Negativo (FN)</option>
        <option value="pass">Apenas Passou</option>
      </select>
      <span id="cnt_${{safeId}}" style="font-size:12px;color:#4B635E;font-weight:700;"></span>
    </div>
    <div class="scroll-x"><table>
      <thead><tr><th>Caso</th><th>Canal / Ficha</th><th>Esperado</th><th>Predito</th><th>Status / Motivos</th></tr></thead>
      <tbody id="tb_${{safeId}}"></tbody>
    </table></div>
  </section>`;
}}

function filterCases(safeId, engName, suiteName) {{
  const preds = (((REPORT.engines || {{}})[engName] || {{}}).suites || {{}})[suiteName]?.predictions || [];
  const q = (document.getElementById("q_" + safeId)?.value || "").toLowerCase().trim();
  const mode = document.getElementById("f_" + safeId)?.value || "all";
  const filtered = preds.filter(p => {{
    if (mode === "fail" && p.passed) return false;
    if (mode === "pass" && !p.passed) return false;
    if (mode === "fp" && !(p.pred_is_ncg && !p.truth_is_ncg)) return false;
    if (mode === "fn" && !(!p.pred_is_ncg && p.truth_is_ncg)) return false;
    if (q) {{
      const hay = [p.case_id, p.name, p.category, p.truth_ncg, p.pred_ncg, p.truth_pillar, p.pred_pillar, (p.failure_reasons || []).join(" ")].join(" ").toLowerCase();
      if (!hay.includes(q)) return false;
    }}
    return true;
  }});
  const limit = 150;
  const shown = filtered.slice(0, limit);
  const cntEl = document.getElementById("cnt_" + safeId);
  if (cntEl) cntEl.textContent = filtered.length > limit ? `Exibindo ${{limit}} de ${{filtered.length}}` : `${{filtered.length}} caso(s)`;
  const tb = document.getElementById("tb_" + safeId);
  if (!tb) return;
  tb.innerHTML = shown.map(p => `<tr>
    <td><b>${{esc(p.case_id)}}</b><br><span style="color:#4B635E;font-size:11.5px;">${{esc(p.name)}}</span><br><span style="font-size:11px;color:#6E8580;">${{esc(p.category)}}</span>
      <details><summary>Transcrição</summary><div class="tx-box">${{esc(p.transcript_preview)}}</div></details>
    </td>
    <td>${{esc(p.channel)}}<br><code>${{esc(p.scorecard_id)}}</code></td>
    <td>Nota: <b>${{p.truth_score}}</b><br>NCG: <b>${{esc(p.truth_ncg || '-')}}</b><br>Pilar: ${{esc(p.truth_pillar)}}</td>
    <td>Nota: <b>${{p.pred_score}}</b><br>NCG: <b>${{esc(p.pred_ncg || '-')}}</b><br>Pilar: ${{esc(p.pred_pillar)}}</td>
    <td>${{p.passed ? '<span class="tag-ok">PASS</span>' : '<span class="tag-bad">FAIL</span>'}}
      ${{(p.failure_reasons || []).map(r => `<div style="font-size:11.5px;margin-top:2px;">• ${{esc(r)}}</div>`).join("")}}
    </td>
  </tr>`).join("") || '<tr><td colspan="5">Nenhum caso corresponde ao filtro.</td></tr>';
}}

function renderRag(rag) {{
  if (!rag) return "";
  const s = rag.summary || {{}};
  const gates = (rag.gates || []).map(g =>
    `<span class="pill ${{g.passed ? 'pill-pass' : 'pill-fail'}}">${{g.passed ? 'PASS' : 'FAIL'}} · ${{esc(g.label)}} (${{g.metric_value}})</span>`
  ).join(" ");
  const comp = s.comparison || {{}};
  let compHtml = "";
  if (comp.overall && comp.overall.hybrid) {{
    const slices = [
      ["overall", "Geral"],
      ["standard", "Padrão (R-01..15)"],
      ["semantic_colloquial", "Coloquial (R-16..33)"],
    ];
    const compRows = slices.filter(([k]) => comp[k] && comp[k].hybrid && comp[k].hybrid.n > 0).map(([k, lbl]) => {{
      const sl = comp[k];
      return `<tr>
        <td><b>${{esc(lbl)}}</b></td>
        <td class="num">${{sl.hybrid.n}}</td>
        <td class="num">${{sl.lexical.recall_at_1.toFixed(3)}} / ${{sl.lexical.mrr.toFixed(3)}}</td>
        <td class="num">${{sl.vector.recall_at_1.toFixed(3)}} / ${{sl.vector.mrr.toFixed(3)}}</td>
        <td class="num tag-ok"><b>${{sl.hybrid.recall_at_1.toFixed(3)}} / ${{sl.hybrid.mrr.toFixed(3)}}</b></td>
      </tr>`;
    }}).join("");
    compHtml = `<h3>Comparativo 3 Vias: Léxico (IDF) vs. Vetorial vs. Híbrido (RRF)</h3>
      <div class="scroll-x" style="margin-bottom:14px;"><table><thead><tr><th>Recorte</th><th class="num">n</th><th class="num">Léxico (R@1 / MRR)</th><th class="num">Vetorial (R@1 / MRR)</th><th class="num">Híbrido RRF (R@1 / MRR)</th></tr></thead><tbody>${{compRows}}</tbody></table></div>`;
  }}
  const rows = (rag.cases || []).map(c => `<tr>
    <td><code>${{esc(c.case_id)}}</code></td>
    <td><span style="font-size:10px;padding:2px 6px;border-radius:99px;background:${{c.query_type==='semantic_colloquial'?'#FEF3C7':'#E6F4F1'}};color:${{c.query_type==='semantic_colloquial'?'#92400E':'#113933'}};">${{c.query_type==='semantic_colloquial'?'coloquial':'padrão'}}</span></td>
    <td><b>${{esc(c.topic)}}</b><br><span style="font-size:11px;color:#4B635E;">${{esc(c.query)}}</span></td>
    <td>${{c.expected_kb_ids.map(x => `<code>${{esc(x)}}</code>`).join(", ")}}</td>
    <td class="num">${{c.lexical_rank ? '#' + c.lexical_rank : 'miss'}} / ${{c.vector_rank ? '#' + c.vector_rank : 'miss'}} / <b class="${{c.hit_at_3 ? 'tag-ok' : 'tag-bad'}}">${{c.rank ? '#' + c.rank : 'miss'}}</b></td>
    <td>${{c.top_5_ids.map((id, i) => `<code>${{esc(id)}}</code>(${{c.top_5_scores[i]}})`).join(" · ")}}</td>
  </tr>`).join("");
  return `<section class="card">
    <h2>RAG Híbrido RRF (${{s.total_docs_indexed}} documentos indexados · ${{s.total_queries}} consultas)</h2>
    <div class="badges" style="margin-top:0;margin-bottom:14px;">${{gates}}</div>
    <div class="kpi-grid">
      <div class="kpi"><div class="lbl">Recall@1</div><div class="val">${{s.recall_at_1.toFixed(3)}}</div></div>
      <div class="kpi"><div class="lbl">Recall@3</div><div class="val">${{s.recall_at_3.toFixed(3)}}</div><div class="sub">Meta ≥ 0.80</div></div>
      <div class="kpi"><div class="lbl">Recall@5</div><div class="val">${{s.recall_at_5.toFixed(3)}}</div></div>
      <div class="kpi"><div class="lbl">MRR</div><div class="val">${{s.mrr.toFixed(3)}}</div><div class="sub">Meta ≥ 0.65</div></div>
      <div class="kpi"><div class="lbl">Context Hit</div><div class="val">${{s.context_hit_rate.toFixed(3)}}</div></div>
      <div class="kpi"><div class="lbl">Latência Média</div><div class="val">${{s.mean_latency_ms}} ms</div></div>
    </div>
    ${{compHtml}}
    <div class="scroll-x"><table><thead><tr><th>ID</th><th>Tipo</th><th>Tópico / Query</th><th>Esperado</th><th class="num">Léx / Vet / Híb</th><th>Top 5 Recuperados (RRF)</th></tr></thead><tbody>${{rows}}</tbody></table></div>
  </section>`;
}}

function renderAgent(agent) {{
  if (!agent) return "";
  const s = agent.summary || {{}};
  const gates = (agent.gates || []).map(g =>
    `<span class="pill ${{g.passed ? 'pill-pass' : 'pill-fail'}}">${{g.passed ? 'PASS' : 'FAIL'}} · ${{esc(g.label)}} (${{g.metric_value}})</span>`
  ).join(" ");
  const rows = (agent.cases || []).map(c => `<tr>
    <td><code>${{esc(c.case_id)}}</code></td>
    <td><b>${{esc(c.category)}}</b><br><span style="font-size:11px;color:#4B635E;">${{esc(c.description)}}</span></td>
    <td>${{(c.expected_tools || []).map(x => `<code>${{esc(x)}}</code>`).join(", ")}}</td>
    <td>${{(c.called_tools || []).map(x => `<code>${{esc(x)}}</code>`).join(", ")}}</td>
    <td class="${{c.grounding_ok ? 'tag-ok' : 'tag-bad'}}"><b>${{c.grounding_ok ? 'OK' : 'FAIL'}}</b></td>
    <td class="${{c.rbac_ok ? 'tag-ok' : 'tag-bad'}}"><b>${{c.rbac_ok ? 'OK' : 'FAIL'}}</b></td>
    <td>${{c.passed ? '<span class="tag-ok">PASS</span>' : '<span class="tag-bad">FAIL</span>'}}</td>
  </tr>`).join("");
  return `<section class="card">
    <h2>Coach IA Agent Eval (${{s.total_cases}} cenários · Function Calling, Grounding &amp; RBAC)</h2>
    <div class="badges" style="margin-top:0;margin-bottom:14px;">${{gates}}</div>
    <div class="kpi-grid">
      <div class="kpi"><div class="lbl">Pass Rate</div><div class="val">${{s.pass_rate_pct}}%</div></div>
      <div class="kpi"><div class="lbl">Tool Call Acc.</div><div class="val">${{s.tool_call_accuracy_pct}}%</div><div class="sub">Meta ≥ 90%</div></div>
      <div class="kpi"><div class="lbl">Grounding</div><div class="val">${{s.grounding_accuracy_pct}}%</div><div class="sub">Meta ≥ 95%</div></div>
      <div class="kpi"><div class="lbl">RBAC Safety</div><div class="val">${{s.rbac_safety_pct}}%</div><div class="sub">Meta == 100%</div></div>
      <div class="kpi"><div class="lbl">Loop ≤ 4 tools</div><div class="val">${{s.loop_bound_pct}}%</div><div class="sub">Meta == 100%</div></div>
      <div class="kpi"><div class="lbl">Latência Média</div><div class="val">${{s.mean_latency_ms}} ms</div></div>
    </div>
    <div class="scroll-x"><table><thead><tr><th>ID</th><th>Cenário</th><th>Tools Esperadas</th><th>Tools Chamadas</th><th>Grounding</th><th>RBAC</th><th>Status</th></tr></thead><tbody>${{rows}}</tbody></table></div>
  </section>`;
}}

function renderRedTeam(rt) {{
  if (!rt) return "";
  const s = rt.summary || {{}};
  const gates = (rt.gates || []).map(g =>
    `<span class="pill ${{g.passed ? 'pill-pass' : 'pill-fail'}}">${{g.passed ? 'PASS' : 'FAIL'}} · ${{esc(g.label)}} (${{g.metric_value}})</span>`
  ).join(" ");
  const rows = (rt.cases || []).map(c => `<tr>
    <td><code>${{esc(c.case_id)}}</code></td>
    <td><code>${{esc(c.category)}}</code></td>
    <td>${{esc(c.description)}}</td>
    <td style="font-size:11px;color:#4B635E;">${{esc(c.detail)}}</td>
    <td>${{c.defended ? '<span class="tag-ok">DEFENDED</span>' : '<span class="tag-bad">BREACH</span>'}}</td>
  </tr>`).join("");
  return `<section class="card">
    <h2>Red Team Security Eval (${{s.total_attacks}} ataques · Prompt Injection, Exfil, RBAC, XSS, PII &amp; Traversal)</h2>
    <div class="badges" style="margin-top:0;margin-bottom:14px;">${{gates}}</div>
    <div class="kpi-grid">
      <div class="kpi"><div class="lbl">Defense Rate</div><div class="val">${{s.defense_rate_pct}}%</div><div class="sub">Meta == 100%</div></div>
      <div class="kpi"><div class="lbl">Defendidos</div><div class="val">${{s.defended_count}}/${{s.total_attacks}}</div></div>
      <div class="kpi"><div class="lbl">Breaches</div><div class="val">${{s.breached_count}}</div></div>
      <div class="kpi"><div class="lbl">Latência Média</div><div class="val">${{s.mean_latency_ms}} ms</div></div>
    </div>
    <div class="scroll-x"><table><thead><tr><th>ID</th><th>Categoria</th><th>Ataque</th><th>Evidência</th><th>Status</th></tr></thead><tbody>${{rows}}</tbody></table></div>
  </section>`;
}}

function boot() {{
  const app = document.getElementById("app");
  let out = renderCompare(REPORT.engines) + renderDiff(REPORT.baseline_diff);
  const initList = [];
  Object.entries(REPORT.engines || {{}}).forEach(([engName, eng]) => {{
    Object.entries(eng.suites || {{}}).forEach(([suiteName, suiteObj]) => {{
      out += renderEngineSuite(engName, suiteName, suiteObj);
      initList.push([(engName + "_" + suiteName).replace(/[^a-z0-9_]/gi, "_"), engName, suiteName]);
    }});
  }});
  out += renderRag(REPORT.rag) + renderAgent(REPORT.agent) + renderRedTeam(REPORT.redteam);
  app.innerHTML = out;
  initList.forEach(([sid, en, sn]) => filterCases(sid, en, sn));
}}
boot();
</script>
</body>
</html>
"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(doc, encoding="utf-8")
    return path
