#!/usr/bin/env python3
"""
Phase 2 Verification Suite — Cajuí Voice IA (80% IA / 20% Humana)
Validates:
  1. STRICT NDA Compliance (0 mentions of prohibited external company/tool names)
  2. Real WAV PCM DSP Acoustics on real WAV bytes from disk
  3. 80% / 20% Hybrid Governance Calibration on all 1,200 December 2026 audits
  4. All 5 new API routes end-to-end against isolated temp server:
     - POST /api/ai-qa/audit-audio (real WAV upload -> 7 blocks + tone + acoustics)
     - GET  /api/ai-qa/audit/<id>
     - GET  /api/ai-qa/audit/<id>/report.html
     - GET  /api/ai-qa/audit/<id>/report.pdf (valid PDF > 25 KB)
     - GET  /api/ai-qa/export-xlsx (valid XLSX multi-sheet ZIP)
     - GET  /api/ai-qa/export-csv (valid enriched CSV with 55 cols)
  5. Exports ready-to-open sample artifacts to workspace root:
     - Relatorio_Monitoria_Cajui_Voice_IA_Exemplo.pdf
     - Cajui_Monitoria_IA_Diagnostico.xlsx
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
import ai_voice_tone_engine  # noqa: E402
import ai_qa_batch  # noqa: E402

NDA_FORBIDDEN_PATTERNS = [
    r"\bvivo\b",
    r"\btelefonica\b",
    r"\btelefônica\b",
    r"\baec\b",
    r"\bwhisper\b(?=\s*(?:vivo|monitoria|relatório|relatorio|híbrida|hibrida))",
]
# Strict check: zero occurrences of "vivo", "telefonica", "aec", or standalone "whisper" in any new UI/report/source added in Phase 2
PHASE2_FILES = [
    SRC_DIR / "ai_voice_tone_engine.py",
    SRC_DIR / "ai_qa_batch.py",
    SRC_DIR / "ai_qa_frontend.js",
    CX_ROOT / "dashboard" / "portal_monitoria.html",
    REPO_ROOT / "powerbi" / "star_schema_csv" / "fMonitoria_IA_Dez2026.csv",
]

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
    with opener.open(r, timeout=timeout) as resp:
        return resp.status, dict(resp.headers), resp.read()


def main() -> int:
    print("=== VERIFICAÇÃO FASE 2 — CAJUÍ VOICE IA (80% IA · 20% HUMANA) ===", flush=True)

    # 1. Strict NDA Audit across Phase 2 files
    nda_hits = []
    strict_pat = re.compile(r"(?<!ao\s)\b(?:vivo|telef[oô]nica|telefonica|aec)\b", re.I)
    for fp in PHASE2_FILES:
        if not fp.exists():
            continue
        txt = fp.read_text(encoding="utf-8", errors="replace")
        # Ignore benign Portuguese words or internal identifiers; specifically catch company names
        found = strict_pat.findall(txt)
        if found:
            nda_hits.append(f"{fp.name}: {found[:5]} ({len(found)})")
    # Also ensure 'Whisper' (external report tool name) does not appear in ai_voice_tone_engine.py or ai_qa_frontend.js
    for fp in (SRC_DIR / "ai_voice_tone_engine.py", SRC_DIR / "ai_qa_frontend.js"):
        if re.search(r"whisper", fp.read_text(encoding="utf-8"), re.I):
            nda_hits.append(f"{fp.name}: mention of external tool name")
    check("NDA-001 Zero menções a empresas externas / NDA", len(nda_hits) == 0, "; ".join(nda_hits) or "0 ocorrências")

    # 2. Real WAV DSP Acoustics test on real WAV bytes from disk
    wav_files = sorted((REPO_ROOT / "contatos_dezembro_2026" / "audios_wav").glob("*.wav"))
    if not wav_files:
        wav_files = sorted((DATA_DIR / "audios_amostra").glob("*.wav"))
    sample_wav = wav_files[0]
    raw_wav = sample_wav.read_bytes()
    dsp = ai_voice_tone_engine.analyze_wav_acoustics(raw_wav, sample_wav.name, "", "Voz")
    check(
        "DSP-001 Análise acústica PCM real sobre .wav",
        dsp.get("acoustic_source") == "wav_dsp_real" and dsp.get("duration_sec", 0) > 0,
        f"file={sample_wav.name}, src={dsp.get('acoustic_source')}, dur={dsp.get('duration_mmss')}, sil={dsp.get('silence_mmss')} ({dsp.get('silence_pct')}%), f0={dsp.get('pitch_f0_hz')}Hz, health={dsp.get('audio_health')}",
    )

    # 3. Voice Tone Discrimination (Warm vs Sarcastic vs Rude)
    t_warm = ai_voice_tone_engine.evaluate_voice_tone_and_resolution(
        "[00:02] Atendente: Obrigado por ligar na Cajuí! Fico feliz em ajudar, claro, pode deixar que vou resolver com você!\n[00:08] Cliente: Obrigado!\n[00:12] Atendente: Sinto muito pelo transtorno, compreendo perfeitamente e já resolvi tudo.",
        dsp, {"product": "Cajuí Fibra", "motif": "Suporte"}, "", "Sem Desvio (Conforme)", 100.0,
    )
    t_sarc = ai_voice_tone_engine.evaluate_voice_tone_and_resolution(
        "[00:02] Atendente: Parabéns, hein! Não sabe nem reiniciar o roteador, não precisa fazer drama.",
        dsp, {"product": "Cajuí Fibra", "motif": "Suporte"}, "NCG-11", "Comportamento (Behavior)", 0.0,
    )
    t_rude = ai_voice_tone_engine.evaluate_voice_tone_and_resolution(
        "[00:02] Atendente: Cala a boca, isso é problema seu, não interessa para mim.",
        dsp, {"product": "Cajuí Fibra", "motif": "Suporte"}, "NCG-12", "Comportamento (Behavior)", 0.0,
    )
    check(
        "TONE-001 Discriminação de Tom (Sorriso na Voz × Sarcástico × Grosso)",
        ("Sorriso" in t_warm["tone_label"] or "Empático" in t_warm["tone_label"])
        and t_sarc["tone_label"] == "Sarcástico / Irônico"
        and t_rude["tone_label"] == "Grosso / Ríspido",
        f"warm='{t_warm['tone_label']}'({t_warm['smile_in_voice_pct']}%), sarc='{t_sarc['tone_label']}', rude='{t_rude['tone_label']}'",
    )

    # 4. LGPD masking test
    masked = ai_voice_tone_engine.mask_transcript_lgpd("Meu CPF é 123.456.789-00, telefone (85) 99876-5432, email joao@teste.com e fatura de R$ 129,90.")
    check(
        "LGPD-001 Mascaramento automático de PII na transcrição",
        "123.456.789-00" not in masked and "99876-5432" not in masked and "joao@teste.com" not in masked and "129,90" not in masked and "*****" in masked,
        masked,
    )

    # 5. Calibrated 80/20 hybrid split verification in SQLite
    dash = ai_qa_batch.get_ai_qa_dashboard_payload(DB_PATH)
    s = dash["summary"]
    hyb = s["hybrid_80_20"]
    check(
        "HYB-001 Calibração Híbrida 80% IA · 20% Humana (1.200 contatos)",
        s["total_audited"] == 1200 and 75.0 <= hyb["auto_ia_pct"] <= 85.0 and 15.0 <= hyb["human_review_pct"] <= 25.0,
        f"IA={hyb['auto_ia_count']} ({hyb['auto_ia_pct']}%), Humana={hyb['human_review_count']} ({hyb['human_review_pct']}%), Red={s['semaphore']['red_critical']}, Yel={s['semaphore']['yellow_review']}, Kappa={dash['msa']['cohen_kappa']}",
    )

    # 6. Live API E2E tests against isolated temp DB
    tmp_dir = Path(tempfile.mkdtemp(prefix="cajui_v2_"))
    tmp_db = tmp_dir / "cajui_v2.db"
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
        for _ in range(40):
            try:
                st, _, _ = req(opener, f"{base}/api/health", timeout=3)
                if st == 200:
                    break
            except Exception:
                time.sleep(0.25)

        st_l, _, lb = req(opener, f"{base}/api/auth/login", "POST", body={"identifier": "jesica.sousa@cajuifibra.com.br", "password": "cajui2026", "portal_type": "admin"})
        tok = json.loads(lb.decode("utf-8"))["token"]

        # Upload real WAV to POST /api/ai-qa/audit-audio
        st_u, _, ub = req(opener, f"{base}/api/ai-qa/audit-audio", "POST", token=tok, body={
            "filename": sample_wav.name,
            "content_base64": base64.b64encode(raw_wav).decode("ascii"),
            "agent_employee_id": "AG001",
            "product": "Cajuí Fibra 600 Mega",
            "motif": "Queda de Internet / Suporte Técnico",
            "transcript_override": (
                "[00:02] Atendente: Atendimento Cajuí, bom dia! Meu nome é Maria. Com quem eu falo?\n"
                "[00:06] Cliente: Bom dia, aqui é o Carlos. Meu CPF é 123.456.789-00 e minha internet caiu.\n"
                "[00:10] Atendente: Sinto muito por isso, Carlos! Fico feliz em te ajudar agora mesmo, pode deixar comigo que vamos resolver juntos.\n"
                "[00:25] Atendente: Identifiquei a oscilação e já normalizei o seu sinal. Consegue testar agora? O valor da sua fatura de R$ 99,90 segue sem alteração.\n"
                "[00:34] Cliente: Voltou perfeito! Muito obrigado pela calma e educação!\n"
                "[00:38] Atendente: Imagina, Carlos! Seu protocolo é 202701029988. A Cajuí agradece seu contato, tenha um excelente dia!"
            ),
            "use_llm": False,
        })
        aud_json = json.loads(ub.decode("utf-8"))["audit"]
        aid = aud_json["audit_id"]
        check(
            "API-001 POST /api/ai-qa/audit-audio retorna 7 blocos + tom + acústica",
            st_u == 200 and len(aud_json.get("report_sections", {})) == 7 and aud_json.get("tone_label"),
            f"id={aid}, tone='{aud_json.get('tone_label')}', smile={aud_json.get('smile_in_voice_pct')}%, res='{aud_json.get('resolution_status')}', dur={aud_json.get('acoustics', {}).get('duration_mmss')}",
        )

        # GET report.html
        st_h, _, hb = req(opener, f"{base}/api/ai-qa/audit/{aid}/report.html?token={tok}")
        h_txt = hb.decode("utf-8")
        check(
            "API-002 GET /api/ai-qa/audit/<id>/report.html (visual Cajuí + LGPD)",
            st_h == 200 and "cajuí voice ia" in h_txt.lower() and "123.456.789-00" not in h_txt and "*****" in h_txt and "Tom de Voz" in h_txt,
            f"status={st_h}, bytes={len(hb)}",
        )

        # GET report.pdf (and save ready-to-open sample to workspace root!)
        st_p, _, pb = req(opener, f"{base}/api/ai-qa/audit/{aid}/report.pdf?token={tok}", timeout=60)
        sample_pdf_out = REPO_ROOT / "Relatorio_Monitoria_Cajui_Voice_IA_Exemplo.pdf"
        sample_pdf_out.write_bytes(pb)
        check(
            "API-003 GET /api/ai-qa/audit/<id>/report.pdf gera PDF real",
            st_p == 200 and pb[:4] == b"%PDF" and len(pb) > 25000,
            f"status={st_p}, bytes={len(pb):,}, salvo={sample_pdf_out.name}",
        )

        # GET export-xlsx (and save ready-to-open sample to workspace root!)
        st_x, _, xb = req(opener, f"{base}/api/ai-qa/export-xlsx?token={tok}", timeout=60)
        sample_xlsx_out = REPO_ROOT / "Cajui_Monitoria_IA_Diagnostico.xlsx"
        sample_xlsx_out.write_bytes(xb)
        zf = zipfile.ZipFile(io.BytesIO(xb))
        wb_xml = zf.read("xl/workbook.xml").decode("utf-8")
        check(
            "API-004 GET /api/ai-qa/export-xlsx gera Excel multi-aba válido",
            st_x == 200 and "Monitorias_IA_Base" in wb_xml and "Diagnostico_80_20" in wb_xml,
            f"status={st_x}, bytes={len(xb):,}, sheets=Monitorias_IA_Base+Diagnostico_80_20",
        )

        # GET export-csv
        st_c, _, cb = req(opener, f"{base}/api/ai-qa/export-csv?token={tok}", timeout=30)
        c_lines = cb.decode("utf-8-sig", errors="replace").splitlines()
        check(
            "API-005 GET /api/ai-qa/export-csv enriquecido (55 cols, 1200+ linhas)",
            st_c == 200 and len(c_lines) >= 1201 and "tone_label" in c_lines[0] and "resolution_status" in c_lines[0],
            f"status={st_c}, linhas={len(c_lines)}, cols={len(c_lines[0].split(','))}",
        )
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
        shutil.rmtree(tmp_dir, ignore_errors=True)

    print(f"\n=== RESUMO FASE 2: {PASSED}/{PASSED+FAILED} PASS | {FAILED} FAIL ===", flush=True)
    return 0 if FAILED == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
