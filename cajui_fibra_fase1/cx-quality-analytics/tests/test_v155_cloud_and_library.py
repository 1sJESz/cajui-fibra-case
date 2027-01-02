#!/usr/bin/env python3
"""
V15.5-CloudScale Verification Suite (CI-safe — works with zero pre-existing SQLite DB).

Tests:
  1. LIB-001: Upload streaming WAV + DOCX + CSV increments Biblioteca counters & puts new items first
  2. CLOUD-002: db_adapter formats cajui_ai_qa_audits & hydrates AQA-UP-* without blocking Dez/26 seed
  3. PIPE-003: monthly_closing_pipeline processes WAV+sidecar+CSV, writes CSV/XLSX/JSON, and skips idempotently
  4. SQL-004: supabase/migrations/002_cajui_ai_qa_audits_persistence.sql enforces RLS, service_role & zero NDA
"""
from __future__ import annotations

import base64
import io
import json
import math
import os
import re
import shutil
import socket
import sqlite3
import struct
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import wave
import zipfile
from pathlib import Path
from unittest import mock

THIS_DIR = Path(__file__).resolve().parent
CX_ROOT = THIS_DIR.parent
REPO_ROOT = CX_ROOT.parent.parent
SRC_DIR = CX_ROOT / "src"
DB_PATH = CX_ROOT / "data" / "cajui_qa_portal.db"
PYTHON_EXE = sys.executable

sys.path.insert(0, str(SRC_DIR))
import ai_qa_batch  # noqa: E402
import db_adapter  # noqa: E402
import monthly_closing_pipeline  # noqa: E402

PASSED = 0
FAILED = 0


def check(name: str, ok: bool, detail: str = "") -> None:
    global PASSED, FAILED
    if ok:
        PASSED += 1
        print(f"[PASS] {name} -> {detail}", flush=True)
    else:
        FAILED += 1
        print(f"[FAIL] {name} -> {detail}", flush=True)


def make_wav_bytes(duration_sec: float = 1.0, sample_rate: int = 16000) -> bytes:
    buf = io.BytesIO()
    n_frames = int(duration_sec * sample_rate)
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for i in range(n_frames):
            frames.extend(struct.pack("<h", int(8000 * math.sin(2.0 * math.pi * 440.0 * (i / sample_rate)))))
        wf.writeframes(bytes(frames))
    return buf.getvalue()


def make_docx_bytes(text: str) -> bytes:
    buf = io.BytesIO()
    paras = "".join(
        f'<w:p><w:r><w:t>{line.replace("&","&amp;").replace("<","&lt;")}</w:t></w:r></w:p>'
        for line in text.splitlines()
    )
    doc_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f'<w:body>{paras}</w:body></w:document>'
    )
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>')
        zf.writestr("word/document.xml", doc_xml.encode("utf-8"))
    return buf.getvalue()


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def req(opener, url, method="GET", headers=None, data=None, timeout=45):
    r = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with opener.open(r, timeout=timeout) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def main() -> int:
    print("=== VERIFICAÇÃO V15.5-CLOUDSCALE ===", flush=True)
    tmp_dir = Path(tempfile.mkdtemp(prefix="cajui_v155_"))
    try:
        # 1. SQL-004: Migration security & NDA audit
        sql_path = REPO_ROOT / "supabase" / "migrations" / "002_cajui_ai_qa_audits_persistence.sql"
        sql_txt = sql_path.read_text(encoding="utf-8") if sql_path.exists() else ""
        sql_low = sql_txt.lower()
        nda_hits = re.findall(r"(?<!ao\s)\b(?:vivo|telef[oô]nica|telefonica|aec)\b", sql_txt, re.I)
        check(
            "SQL-004 Migration 002 com RLS, service_role, search_path e zero NDA",
            sql_path.exists()
            and "cajui_ai_qa_audits" in sql_low
            and "enable row level security" in sql_low
            and "service_role" in sql_low
            and "search_path" in sql_low
            and len(nda_hits) == 0,
            f"exists={sql_path.exists()}, nda_hits={len(nda_hits)}",
        )

        # 2. CLOUD-002: db_adapter formatting + hydration preserves non-blocking Dez/26 seed count
        cloud_db = tmp_dir / "cloud_hydrate.db"
        with sqlite3.connect(cloud_db) as conn:
            ai_qa_batch.ensure_ai_qa_tables(conn)
        sample_rec = {
            "audit_id": "AQA-UP-20270102120000-TEST",
            "contact_id": "UP-20270102120000-TEST",
            "protocol": "20270102120000",
            "agent_employee_id": "AG001",
            "agent_name": "Maria Eduarda Silva Santos",
            "channel": "Voz",
            "has_wav": 1,
            "ground_truth_scenario": "UPLOAD_REAL",
            "ai_score": 95.0,
            "ai_ncg_code": "",
            "semaphore_bucket": "green_auto",
            "review_status": "auto_approved",
            "submotif": "teste_cloud.wav",
        }
        fmt = db_adapter._format_row_for_cloud("cajui_ai_qa_audits", "audit_id", sample_rec["audit_id"], sample_rec)
        fake_status = {"mode": "supabase_rest", "cloud_enabled": True, "pgvector_enabled": True}

        def fake_fetch(tbl: str, order_col: str, limit: int = 500):
            if tbl == "cajui_ai_qa_audits":
                return [{"payload": sample_rec}]
            return []

        with mock.patch.object(db_adapter, "get_storage_status", return_value=fake_status), \
             mock.patch.object(db_adapter, "_fetch_cloud_rows", side_effect=fake_fetch):
            hyd = db_adapter.hydrate_sqlite_from_cloud(cloud_db)

        with sqlite3.connect(cloud_db) as conn:
            up_cnt = conn.execute("SELECT COUNT(*) FROM ai_qa_audits WHERE audit_id LIKE 'AQA-UP-%'").fetchone()[0]
            seed_cnt = conn.execute("SELECT COUNT(*) FROM ai_qa_audits WHERE audit_id NOT LIKE 'AQA-UP-%'").fetchone()[0]

        check(
            "CLOUD-002 db_adapter hidrata AQA-UP-* sem bloquear seed Dez/26",
            fmt.get("is_uploaded") is True
            and fmt.get("has_wav") is True
            and hyd["tables"].get("ai_qa_audits") == 1
            and up_cnt == 1
            and seed_cnt == 0,
            f"is_uploaded={fmt.get('is_uploaded')}, hydrated={hyd['tables']}, up={up_cnt}, seed={seed_cnt}",
        )

        # 3. PIPE-003: Automated monthly closing pipeline + idempotency
        pipe_in = tmp_dir / "lote_jan2027"
        pipe_out = tmp_dir / "out_jan2027"
        pipe_db = tmp_dir / "pipe_jan2027.db"
        pipe_in.mkdir(parents=True, exist_ok=True)
        (pipe_in / "2027-01-02_10h00_AG001_202701021000_REC01.wav").write_bytes(make_wav_bytes())
        (pipe_in / "2027-01-02_10h00_AG001_202701021000_REC01.txt").write_text(
            "[00:02] Atendente: Atendimento Cajuí, bom dia! Em que posso ajudar?\n"
            "[00:07] Cliente: Minha internet caiu e preciso de ajuda.\n"
            "[00:14] Atendente: Sinto muito pelo transtorno, já normalizei seu sinal! Protocolo 202701021000.",
            encoding="utf-8",
        )
        (pipe_in / "lote_digital.csv").write_text(
            "protocolo;matricula;operador;canal;produto;motivo;transcricao\n"
            "202701021001;AG002;João Pedro;WhatsApp;Cajuí Fibra;Fatura;[00:02] Atendente: Olá! Enviei a segunda via da sua fatura e confirmei tudo!\n",
            encoding="utf-8-sig",
        )
        res1 = monthly_closing_pipeline.run_monthly_closing(
            input_dir=pipe_in, month="2027-01", db_path=pipe_db, out_dir=pipe_out, skip_existing=True
        )
        res2 = monthly_closing_pipeline.run_monthly_closing(
            input_dir=pipe_in, month="2027-01", db_path=pipe_db, out_dir=pipe_out, skip_existing=True
        )
        csv_ok = Path(res1["exports"]["csv_path"]).exists()
        xlsx_ok = Path(res1["exports"]["xlsx_path"]).exists() and Path(res1["exports"]["xlsx_path"]).stat().st_size > 3000
        json_ok = Path(res1["exports"]["summary_json_path"]).exists()
        check(
            "PIPE-003 Pipeline mensal gera CSV/XLSX/JSON e é idempotente (--skip-existing)",
            res1["ok"] is True
            and res1["processed_audits"] == 2
            and csv_ok and xlsx_ok and json_ok
            and res2["processed_audits"] == 0
            and res2["skipped_files"] == 2,
            f"run1_proc={res1['processed_audits']}, run2_skip={res2['skipped_files']}, csv={csv_ok}, xlsx={xlsx_ok}, json={json_ok}",
        )

        # 4. LIB-001: Live server Biblioteca counters & ordering across .wav + .docx + .csv
        srv_db = tmp_dir / "srv_v155.db"
        if DB_PATH.exists():
            shutil.copy2(DB_PATH, srv_db)
        port = find_free_port()
        base = f"http://127.0.0.1:{port}"
        env = os.environ.copy()
        env["CAJUI_DB_PATH"] = str(srv_db)
        env["PYTHONUTF8"] = "1"
        proc = subprocess.Popen(
            [PYTHON_EXE, str(SRC_DIR / "portal_monitoria_app.py"), "--host", "127.0.0.1", "--port", str(port)],
            env=env, cwd=str(SRC_DIR), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        try:
            ready = False
            for _ in range(60):
                try:
                    st, hb = req(opener, f"{base}/api/health", timeout=3)
                    if st == 200:
                        info = json.loads(hb.decode("utf-8"))
                        if info.get("version") == "V16.0-SecHardened":
                            ready = True
                            break
                except Exception:
                    time.sleep(0.25)
            # Wait for full background hydration (1,200 seed rows) on fresh CI DB before snapshotting s0
            for _ in range(120):
                st, hb = req(opener, f"{base}/api/health", timeout=3)
                info = json.loads(hb.decode("utf-8"))
                if not info.get("hydrating") and info.get("ai_qa_count", 0) >= 1200:
                    break
                time.sleep(0.5)

            _, lb = req(
                opener,
                f"{base}/api/auth/login",
                "POST",
                headers={"Content-Type": "application/json"},
                data=json.dumps({"identifier": "jesica.sousa@cajuifibra.com.br", "password": "cajui2026", "portal_type": "admin"}).encode("utf-8"),
            )
            tok = json.loads(lb.decode("utf-8"))["token"]
            hdr_auth = {"X-Session-Token": tok}

            _, d0_b = req(opener, f"{base}/api/ai-qa/dashboard", headers=hdr_auth)
            s0 = json.loads(d0_b.decode("utf-8"))["summary"]

            # Upload 1 WAV via streaming endpoint
            wav_raw = make_wav_bytes()
            meta_json = json.dumps({"agent_employee_id": "AG001", "motif": "Teste Biblioteca WAV"})
            st_w, _ = req(
                opener,
                f"{base}/api/ai-qa/upload-stream",
                "POST",
                headers={
                    "X-Session-Token": tok,
                    "Content-Type": "application/octet-stream",
                    "X-File-Name": urllib.parse.quote("2027-01-02_11h10_AG001_202701021110_LIB.wav"),
                    "X-Meta-Json": urllib.parse.quote(meta_json),
                },
                data=wav_raw,
            )

            # Upload 1 DOCX + 1 CSV (2 rows) via submit-batch
            docx_b = make_docx_bytes("[00:02] Atendente: Olá! Claro, já te ajudei com a fatura e seu protocolo é 202701021111.")
            csv_b = (
                "protocolo;matricula;operador;canal;produto;motivo;transcricao\n"
                "202701021112;AG001;Maria Eduarda;Voz;Cajuí Fibra;Suporte;[00:02] Atendente: Olá! Sinal normalizado!\n"
                "202701021113;AG002;João Pedro;WhatsApp;Cajuí Móvel;Fatura;[00:02] Atendente: Olá! Segunda via enviada!\n"
            ).encode("utf-8-sig")
            st_b, _ = req(
                opener,
                f"{base}/api/ai-qa/submit-batch",
                "POST",
                headers={"X-Session-Token": tok, "Content-Type": "application/json"},
                data=json.dumps({
                    "files": [
                        {"filename": "atendimento_lib.docx", "content_base64": base64.b64encode(docx_b).decode("ascii")},
                        {"filename": "lote_lib.csv", "content_base64": base64.b64encode(csv_b).decode("ascii")},
                    ]
                }).encode("utf-8"),
            )

            _, d1_b = req(opener, f"{base}/api/ai-qa/dashboard", headers=hdr_auth)
            d1 = json.loads(d1_b.decode("utf-8"))
            s1 = d1["summary"]
            lib_items = d1.get("library_items") or []
            top4_up = len(lib_items) >= 4 and all(bool(x.get("is_uploaded")) for x in lib_items[:4])
            ok_deltas = (
                ready
                and st_w == 200 and st_b == 200
                and s1["wav_count"] == s0["wav_count"] + 1
                and s1["uploaded_audio_count"] == s0.get("uploaded_audio_count", 0) + 1
                and s1["uploaded_other_count"] == s0.get("uploaded_other_count", 0) + 3
                and s1["uploaded_count"] == s0.get("uploaded_count", 0) + 4
                and s1["library_total_count"] == s0.get("library_total_count", s0["wav_count"]) + 4
                and top4_up
            )
            check(
                "LIB-001 Biblioteca contabiliza .wav/.docx/.csv e exibe novas submissões no topo",
                ok_deltas,
                f"wav {s0['wav_count']}->{s1['wav_count']}, up {s0.get('uploaded_count',0)}->{s1['uploaded_count']} (aud={s1['uploaded_audio_count']}, other={s1['uploaded_other_count']}), lib={s0.get('library_total_count',0)}->{s1['library_total_count']}, top4_up={top4_up}",
            )
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except Exception:
                proc.kill()
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    print(f"\n=== RESUMO V15.5-CLOUDSCALE: {PASSED}/{PASSED + FAILED} PASS | {FAILED} FAIL ===", flush=True)
    return 0 if FAILED == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
