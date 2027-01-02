#!/usr/bin/env python3
"""
Automated Monthly Closing Batch Pipeline for Cajuí QA (Etapa 6 · V15.5-CloudScale).

Discovers audio recordings (.wav, .mp3, .ogg, .m4a, .webm), pairs sidecar metadata/transcripts
(.txt, .md, .json, .meta.json) by normalized filename stem, ingests unpaired docs/spreadsheets
(.docx, .pdf, .xlsx, .csv, .txt, .md), persists audits in SQLite (+ Supabase when configured),
and exports the Power BI Star Schema CSV, executive Excel workbook, and JSON summary.

Usage:
  python monthly_closing_pipeline.py --input-dir ./lote_jan2027 --month 2027-01 --skip-existing
  python monthly_closing_pipeline.py --input-dir ./lote_jan2027 --month 2027-01 --dry-run
"""

from __future__ import annotations

import argparse
import base64
import csv
import json
import sqlite3
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import ai_qa_batch  # noqa: E402

AUDIO_EXTS = {".wav", ".mp3", ".ogg", ".m4a", ".webm"}
SIDECAR_EXTS = {".txt", ".md", ".json"}
DOC_SHEET_EXTS = {".docx", ".pdf", ".xlsx", ".csv"}

CSV_COLS = [
    "audit_id", "contact_id", "protocol", "contact_date", "contact_time", "week_code",
    "agent_employee_id", "agent_name", "supervisor_name", "coordinator_name", "site_name",
    "sector", "channel", "exclusive_channel", "customer_id", "customer_name", "product",
    "kb_process", "motif", "submotif", "sf_classification_status", "sf_tabulation",
    "disconnect_reason", "csat_score", "nps_score", "fcr_chain_id", "fcr_order", "fcr_total",
    "has_wav", "duration_sec", "silence_sec", "silence_pct", "opening_sec",
    "tone_label", "tone_score", "smile_in_voice_pct", "calmness_score", "sarcasm_risk_pct", "rudeness_risk_pct",
    "resolution_status", "resolution_score", "routing_lane",
    "routed_scorecard_id", "ai_engine_mode", "ai_score", "ai_is_zeroed_ncg",
    "ai_ncg_code", "ai_pillar", "ai_confidence_pct", "semaphore_bucket", "nr17_shift_ok",
    "review_status", "human_final_score", "human_ncg_code", "human_delta_score",
]


def _stem_norm(path: Path) -> str:
    name = path.name.lower()
    if name.endswith(".meta.json"):
        return name[: -len(".meta.json")].strip()
    return path.stem.strip()


def discover_batch_items(input_dir: Path) -> list[dict[str, Any]]:
    """Pairs audio recordings with matching sidecar metadata and collects standalone docs/sheets."""
    if not input_dir.exists() or not input_dir.is_dir():
        raise FileNotFoundError(f"Diretório de entrada não encontrado: {input_dir}")

    all_files = sorted(p for p in input_dir.iterdir() if p.is_file())
    audios = [p for p in all_files if p.suffix.lower() in AUDIO_EXTS]
    sidecars = [p for p in all_files if p.suffix.lower() in SIDECAR_EXTS or p.name.lower().endswith(".meta.json")]
    docs_sheets = [p for p in all_files if p.suffix.lower() in DOC_SHEET_EXTS]

    used_sidecars: set[Path] = set()
    items: list[dict[str, Any]] = []

    for af in audios:
        astem = _stem_norm(af)
        paired: Path | None = None
        for sf in sidecars:
            if sf in used_sidecars:
                continue
            if _stem_norm(sf) == astem:
                paired = sf
                used_sidecars.add(sf)
                break
        items.append({"kind": "audio", "path": af, "sidecar": paired})

    for sf in sidecars:
        if sf not in used_sidecars:
            items.append({"kind": "doc", "path": sf, "sidecar": None})

    for df in docs_sheets:
        items.append({"kind": "sheet" if df.suffix.lower() in {".xlsx", ".csv"} else "doc", "path": df, "sidecar": None})

    return items


def _load_existing_filenames(db_path: Path) -> set[str]:
    names: set[str] = set()
    if not db_path.exists():
        return names
    with sqlite3.connect(db_path, timeout=10.0) as conn:
        ai_qa_batch.ensure_ai_qa_tables(conn)
        for (sub,) in conn.execute("SELECT submotif FROM ai_qa_audits WHERE submotif IS NOT NULL").fetchall():
            raw = str(sub or "").strip()
            if not raw:
                continue
            base = raw.split(" · ")[0].split("#")[0].strip().lower()
            names.add(base)
    return names


def _export_month_csv(db_path: Path, out_csv: Path) -> int:
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path, timeout=10.0) as conn:
        conn.row_factory = sqlite3.Row
        ai_qa_batch.ensure_ai_qa_tables(conn)
        # Static CSV_COLS constant
        rows = conn.execute(
            f"SELECT {','.join(CSV_COLS)} FROM ai_qa_audits ORDER BY contact_date DESC, contact_time DESC"  # nosec B608
        ).fetchall()
    with out_csv.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(CSV_COLS)
        for r in rows:
            writer.writerow([r[c] for c in CSV_COLS])
    return len(rows)


def run_monthly_closing(
    input_dir: Path,
    month: str,
    db_path: Path | None = None,
    out_dir: Path | None = None,
    skip_existing: bool = False,
    use_llm: bool = False,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Executes automated monthly QA batch closing and writes CSV, XLSX, and JSON summary."""
    t0 = time.perf_counter()
    target_db = Path(db_path) if db_path else (ai_qa_batch.DATA_DIR / "cajui_qa_portal.db")
    target_db.parent.mkdir(parents=True, exist_ok=True)
    target_out = Path(out_dir) if out_dir else (ai_qa_batch.DATA_DIR / "fechamentos" / month)

    items = discover_batch_items(Path(input_dir))
    existing = _load_existing_filenames(target_db) if skip_existing else set()

    if dry_run:
        to_process = [it for it in items if it["path"].name.lower() not in existing]
        return {
            "ok": True,
            "dry_run": True,
            "month": month,
            "input_dir": str(input_dir),
            "discovered": len(items),
            "would_process": len(to_process),
            "would_skip": len(items) - len(to_process),
            "items": [
                {
                    "kind": it["kind"],
                    "file": it["path"].name,
                    "sidecar": it["sidecar"].name if it["sidecar"] else "",
                    "skip": it["path"].name.lower() in existing,
                }
                for it in items
            ],
        }

    with sqlite3.connect(target_db, timeout=15.0) as conn:
        ai_qa_batch.ensure_ai_qa_tables(conn)

    processed = 0
    skipped = 0
    errors: list[dict[str, str]] = []
    audits: list[dict[str, Any]] = []

    for it in items:
        fp: Path = it["path"]
        sc_fp: Path | None = it["sidecar"]
        if skip_existing and fp.name.lower() in existing:
            skipped += 1
            continue
        try:
            if it["kind"] == "audio":
                meta: dict[str, Any] = {}
                if sc_fp is not None and sc_fp.exists():
                    meta["sidecar_filename"] = sc_fp.name
                    meta["sidecar_text"] = sc_fp.read_text(encoding="utf-8", errors="replace")
                aud = ai_qa_batch.audit_uploaded_file_path(
                    target_db, fp, fp.name, meta=meta, use_llm=use_llm
                )
                audits.append(aud)
                processed += 1
            else:
                raw_b = fp.read_bytes()
                res_b = ai_qa_batch.audit_batch_submission(
                    target_db,
                    [{"filename": fp.name, "content_base64": base64.b64encode(raw_b).decode("ascii")}],
                    defaults={},
                )
                for a in res_b.get("audits") or []:
                    audits.append(a)
                    processed += 1
                for e in res_b.get("errors") or []:
                    errors.append({"file": str(e.get("filename") or fp.name), "error": str(e.get("error") or "")})
        except Exception as exc:
            errors.append({"file": fp.name, "error": str(exc)})

    target_out.mkdir(parents=True, exist_ok=True)
    csv_path = target_out / f"fMonitoria_IA_{month}.csv"
    xlsx_path = target_out / f"Fechamento_Monitoria_IA_{month}.xlsx"
    json_path = target_out / f"resumo_fechamento_{month}.json"

    csv_rows = _export_month_csv(target_db, csv_path)
    xlsx_bytes = ai_qa_batch.export_ai_qa_excel(target_db)
    xlsx_path.write_bytes(xlsx_bytes)

    sem_counts = Counter(a.get("semaphore_bucket") or "green_auto" for a in audits)
    ncg_counts = Counter(str(a.get("ai_ncg_code")) for a in audits if a.get("ai_ncg_code"))
    fcr_count = sum(1 for a in audits if str(a.get("fcr_chain_id") or "").strip())
    kbgap_count = sum(1 for a in audits if "SEM-KB" in str(a.get("kb_process") or ""))
    avg_score = round(sum(float(a.get("ai_score") or 0.0) for a in audits) / len(audits), 1) if audits else 0.0
    elapsed_ms = int((time.perf_counter() - t0) * 1000)

    summary: dict[str, Any] = {
        "ok": len(errors) == 0 and (processed + skipped) > 0,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "month": month,
        "input_dir": str(input_dir),
        "db_path": str(target_db),
        "discovered_files": len(items),
        "processed_audits": processed,
        "skipped_files": skipped,
        "errors_count": len(errors),
        "errors": errors,
        "batch_metrics": {
            "avg_ai_score": avg_score,
            "semaphore": {
                "green_auto": sem_counts.get("green_auto", 0),
                "yellow_review": sem_counts.get("yellow_review", 0),
                "red_critical": sem_counts.get("red_critical", 0),
            },
            "ncg_breakdown": dict(ncg_counts.most_common()),
            "fcr_24h_detected": fcr_count,
            "kb_gap_detected": kbgap_count,
        },
        "exports": {
            "csv_path": str(csv_path),
            "csv_rows": csv_rows,
            "xlsx_path": str(xlsx_path),
            "xlsx_bytes": len(xlsx_bytes),
            "summary_json_path": str(json_path),
        },
        "elapsed_ms": elapsed_ms,
    }
    json_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Pipeline automatizado de fechamento mensal de monitoria por IA")
    parser.add_argument("--input-dir", required=True, help="Pasta com áudios, sidecars (.txt/.md/.json), docs e planilhas")
    parser.add_argument("--month", required=True, help="Competência no formato YYYY-MM (ex.: 2027-01)")
    parser.add_argument("--db-path", default="", help="Caminho SQLite opcional (padrão: data/cajui_qa_portal.db)")
    parser.add_argument("--out-dir", default="", help="Pasta de saída opcional (padrão: data/fechamentos/<month>)")
    parser.add_argument("--skip-existing", action="store_true", help="Ignora arquivos já presentes em ai_qa_audits")
    parser.add_argument("--use-llm", action="store_true", help="Ativa refinamento com IA configurada (Gemini/Groq/Ollama)")
    parser.add_argument("--dry-run", action="store_true", help="Apenas lista arquivos descobertos e pareamentos")
    args = parser.parse_args()

    res = run_monthly_closing(
        input_dir=Path(args.input_dir),
        month=args.month,
        db_path=Path(args.db_path) if args.db_path else None,
        out_dir=Path(args.out_dir) if args.out_dir else None,
        skip_existing=bool(args.skip_existing),
        use_llm=bool(args.use_llm),
        dry_run=bool(args.dry_run),
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
