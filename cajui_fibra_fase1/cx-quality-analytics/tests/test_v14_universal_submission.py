#!/usr/bin/env python3
"""
V14.0-VoiceIA Full Verification Suite
Tests:
  1. Zero jargon ('LLM Real', 'Refinar Críticos (LLM)', 'Tentar análise multimodal')
  2. Zero NDA mentions
  3. GET /api/ai-qa/template-xlsx (valid XLSX)
  4. POST /api/ai-qa/submit-batch across ALL formats:
     - .wav (URA simulation)
     - .docx (in-memory OOXML document)
     - .md (markdown transcript w/ sarcasm -> 0/100 NCG-11)
     - .pdf (extracted transcript)
     - .xlsx (2-row batch spreadsheet)
     - .csv  (2-row semicolon CSV spreadsheet)
  5. Human evaluation single-monitoring HTML & PDF (/api/evaluations/<id>/report.pdf) + RBAC 403
  6. Pure-Python Render-Linux PDF fallback (force_engine='pure')
  7. Saves ready-to-open sample: Relatorio_Monitoria_Humana_Cajui_Exemplo.pdf
"""
from __future__ import annotations

import base64
import io
import json
import os
import re
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

THIS_DIR = Path(__file__).resolve().parent
CX_ROOT = THIS_DIR.parent
REPO_ROOT = CX_ROOT.parent.parent
SRC_DIR = CX_ROOT / "src"
DATA_DIR = CX_ROOT / "data"
DB_PATH = DATA_DIR / "cajui_qa_portal.db"
PYTHON_EXE = sys.executable

sys.path.insert(0, str(SRC_DIR))
import cajui_pdf_engine  # noqa: E402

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


def make_synthetic_docx(text: str) -> bytes:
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


def make_synthetic_wav_bytes(duration_sec: float = 1.0, sample_rate: int = 16000) -> bytes:
    import math
    import struct
    import wave

    buf = io.BytesIO()
    n_frames = int(duration_sec * sample_rate)
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for i in range(n_frames):
            val = int(9000 * math.sin(2.0 * math.pi * 440.0 * (i / sample_rate)))
            frames.extend(struct.pack("<h", val))
        wf.writeframes(bytes(frames))
    return buf.getvalue()


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def req(opener, url, method="GET", token="", body=None, timeout=60):
    hdrs = {}
    if token:
        hdrs["X-Session-Token"] = token
    data = None
    if body is not None:
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        hdrs["Content-Type"] = "application/json"
    r = urllib.request.Request(url, data=data, headers=hdrs, method=method)
    try:
        with opener.open(r, timeout=timeout) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


def main() -> int:
    print("=== VERIFICAÇÃO V14.0-VOICEIA ===", flush=True)

    # 1. Zero jargon check
    jargon_hits = []
    j_pat = re.compile(r"LLM\s+Real|Refinar\s+Cr[ií]ticos\s*\(LLM\)|Tentar\s+an[aá]lise\s+multimodal", re.I)
    for fp in (SRC_DIR / "ai_qa_frontend.js", CX_ROOT / "dashboard" / "portal_monitoria.html"):
        found = j_pat.findall(fp.read_text(encoding="utf-8"))
        if found:
            jargon_hits.append(f"{fp.name}: {found}")
    check("UX-001 Zero jargão técnico ('LLM Real', 'Refinar Críticos (LLM)')", len(jargon_hits) == 0, "; ".join(jargon_hits) or "0 ocorrências")

    # 2. Zero NDA check on new PDF engine & updated files
    nda_hits = []
    n_pat = re.compile(r"(?<!ao\s)\b(?:vivo|telef[oô]nica|telefonica|aec)\b", re.I)
    for fp in (SRC_DIR / "cajui_pdf_engine.py", SRC_DIR / "ai_voice_tone_engine.py", SRC_DIR / "ai_qa_frontend.js"):
        found = n_pat.findall(fp.read_text(encoding="utf-8"))
        if found:
            nda_hits.append(f"{fp.name}: {found}")
    check("NDA-002 Zero menções externas / NDA nos módulos V14", len(nda_hits) == 0, "; ".join(nda_hits) or "0 ocorrências")

    # 3. Pure-Python PDF fallback test (simulates Render Linux with zero Chrome & zero fpdf2)
    sample_rec = {
        "audit_id": "AQA-RENDER-TEST",
        "protocol": "202701029999",
        "agent_name": "Maria Eduarda Silva Santos",
        "agent_employee_id": "AG001",
        "supervisor_name": "Letícia Pinheiro",
        "product": "Cajuí Fibra 600 Mega",
        "motif": "Suporte Técnico",
        "ai_score": 88.0,
        "tone_label": "Calmo & Empático",
        "smile_in_voice_pct": 82.0,
        "calmness_score": 86.0,
        "resolution_status": "Resolvido no 1º Contato",
        "resolution_score": 92.0,
        "transcript": "[00:02] Atendente: Olá! Como posso ajudar?\n[00:08] Cliente: Meu CPF é 123.456.789-00 e a internet caiu.",
    }
    pure_pdf = cajui_pdf_engine.generate_single_monitoring_pdf(sample_rec, kind="ai", force_engine="pure")
    check(
        "PDF-RENDER Fallback Pure-Python PDF 1.4 (sem Chrome / sem fpdf2)",
        pure_pdf[:5] == b"%PDF-" and len(pure_pdf) > 1500 and b"123.456.789-00" not in pure_pdf,
        f"bytes={len(pure_pdf):,}, header={pure_pdf[:8]!r}, LGPD masked=True",
    )

    # 4. Live isolated server tests (CI-safe when pre-built SQLite DB is absent)
    tmp_dir = Path(tempfile.mkdtemp(prefix="cajui_v14_"))
    tmp_db = tmp_dir / "cajui_v14.db"
    if DB_PATH.exists():
        shutil.copy2(DB_PATH, tmp_db)
    port = find_free_port()
    base = f"http://127.0.0.1:{port}"
    env = os.environ.copy()
    env["CAJUI_DB_PATH"] = str(tmp_db)
    env["PYTHONUTF8"] = "1"
    proc = subprocess.Popen(
        [PYTHON_EXE, str(SRC_DIR / "portal_monitoria_app.py"), "--host", "127.0.0.1", "--port", str(port)],
        env=env, cwd=str(SRC_DIR), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        for _ in range(60):
            try:
                st, _, hb = req(opener, f"{base}/api/health", timeout=3)
                if st == 200:
                    ver = json.loads(hb.decode("utf-8")).get("version")
                    check("SRV-001 Servidor isolado responde V16.0-SecHardened", ver == "V16.0-SecHardened", f"version={ver}")
                    break
            except Exception:
                time.sleep(0.25)

        _, _, lb = req(opener, f"{base}/api/auth/login", "POST", body={"identifier": "jesica.sousa@cajuifibra.com.br", "password": "cajui2026", "portal_type": "admin"})
        tok_qa = json.loads(lb.decode("utf-8"))["token"]
        _, _, lb_ag = req(opener, f"{base}/api/auth/login", "POST", body={"identifier": "maria.santos@cajuifibra.com.br", "password": "cajui2026", "portal_type": "agent"})
        tok_ag = json.loads(lb_ag.decode("utf-8"))["token"]

        # Template XLSX download
        st_t, _, tpl_b = req(opener, f"{base}/api/ai-qa/template-xlsx?token={tok_qa}")
        zf_t = zipfile.ZipFile(io.BytesIO(tpl_b))
        check("TPL-001 GET /api/ai-qa/template-xlsx válido", st_t == 200 and "xl/workbook.xml" in zf_t.namelist(), f"bytes={len(tpl_b):,}")

        # Prepare universal batch payload: .wav + .docx + .md + .pdf + .xlsx + .csv (CI-safe WAV fallback)
        wav_candidates = sorted((REPO_ROOT / "contatos_dezembro_2026" / "audios_wav").glob("*.wav"))
        if wav_candidates:
            wav_name = wav_candidates[0].name
            wav_raw = wav_candidates[0].read_bytes()
        else:
            wav_name = "2027-01-02_09h00_AG001_202701029901_URA.wav"
            wav_raw = make_synthetic_wav_bytes()
        docx_b = make_synthetic_docx(
            "[00:02] Atendente: Atendimento Cajuí, bom dia! Fico feliz em ajudar!\n"
            "[00:07] Cliente: Preciso da segunda via da minha fatura.\n"
            "[00:14] Atendente: Claro, já enviei no seu e-mail. Seu protocolo é 202701025555."
        )
        md_b = (
            "# Simulação URA Sarcasmo\n"
            "[00:02] Atendente: Parabéns, hein! Não sabe nem reiniciar o roteador.\n"
            "[00:08] Cliente: Que falta de respeito!\n"
            "[00:12] Atendente: Não precisa fazer drama."
        ).encode("utf-8")
        csv_b = (
            "protocolo;matricula;operador;canal;produto;motivo;transcricao\n"
            "202701028001;AG001;Maria Eduarda;Voz;Cajuí Fibra;Suporte;[00:02] Atendente: Olá! Claro, sinto muito e já resolvi tudo!\n"
            "202701028002;AG002;João Pedro;WhatsApp;Cajuí Móvel;Fatura;[00:02] Atendente: Cala a boca, problema é seu."
        ).encode("utf-8-sig")

        st_b, _, bb = req(opener, f"{base}/api/ai-qa/submit-batch", "POST", token=tok_qa, body={
            "files": [
                {"filename": wav_name, "content_base64": base64.b64encode(wav_raw).decode("ascii"), "motif": "Simulação URA Áudio"},
                {"filename": "atendimento_fatura.docx", "content_base64": base64.b64encode(docx_b).decode("ascii"), "motif": "DOCX Fatura"},
                {"filename": "simulacao_sarcasmo.md", "content_base64": base64.b64encode(md_b).decode("ascii"), "motif": "MD Sarcasmo"},
                {"filename": "simulacao_pdf.pdf", "content_base64": base64.b64encode(pure_pdf).decode("ascii"), "motif": "PDF Reimportado"},
                {"filename": "modelo_lote.xlsx", "content_base64": base64.b64encode(tpl_b).decode("ascii")},
                {"filename": "lote_csv.csv", "content_base64": base64.b64encode(csv_b).decode("ascii")},
            ]
        }, timeout=90)
        b_res = json.loads(bb.decode("utf-8"))
        auds = b_res.get("audits", [])
        all_have_scores = len(auds) == 16 and all(isinstance(a.get("ai_score"), (int, float)) and 0 <= a["ai_score"] <= 100 for a in auds)
        sarc_zero = any(a.get("tone_label") == "Sarcástico / Irônico" and float(a.get("ai_score", 99)) == 0.0 for a in auds)
        check(
            "BATCH-001 POST /api/ai-qa/submit-batch (.wav + .docx + .md + .pdf + .xlsx(10) + .csv(2) = 16 monitorias)",
            st_b == 200 and all_have_scores and sarc_zero,
            f"status={st_b}, created={b_res.get('total_created')}, errors={b_res.get('errors')}, scores={[a.get('ai_score') for a in auds]}, sarcZero={sarc_zero}",
        )

        # Human evaluation PDF & HTML + RBAC negative check
        with sqlite3.connect(tmp_db) as conn:
            ev_other = conn.execute("SELECT evaluation_id FROM evaluations WHERE agent_employee_id != 'AG001' LIMIT 1").fetchone()[0]
            ev_sample = conn.execute("SELECT evaluation_id FROM evaluations WHERE final_score >= 80 LIMIT 1").fetchone()[0]

        st_eh, _, ehb = req(opener, f"{base}/api/evaluations/{ev_sample}/report.html?token={tok_qa}")
        st_ep, _, epb = req(opener, f"{base}/api/evaluations/{ev_sample}/report.pdf?token={tok_qa}")
        out_human_pdf = REPO_ROOT / "Relatorio_Monitoria_Humana_Cajui_Exemplo.pdf"
        out_human_pdf.write_bytes(epb)
        check(
            "HUMAN-PDF Relatório HTML & PDF individual de monitoria humana",
            st_eh == 200 and "Nota Final:" in ehb.decode("utf-8") and st_ep == 200 and epb[:4] == b"%PDF" and len(epb) > 25000,
            f"eval={ev_sample}, html={st_eh}, pdf={st_ep} ({len(epb):,} bytes), salvo={out_human_pdf.name}",
        )

        st_rbac, _, _ = req(opener, f"{base}/api/evaluations/{ev_other}/report.pdf?token={tok_ag}")
        check("HUMAN-RBAC Agente bloqueado (403) ao tentar baixar PDF de outro operador", st_rbac == 403, f"status={st_rbac}")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
        shutil.rmtree(tmp_dir, ignore_errors=True)

    print(f"\n=== RESUMO V14.0-VOICEIA: {PASSED}/{PASSED+FAILED} PASS | {FAILED} FAIL ===", flush=True)
    return 0 if FAILED == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
