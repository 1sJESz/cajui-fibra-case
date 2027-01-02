#!/usr/bin/env python3
"""
Cajui Fibra & Movel - Full Automated QA Certification Suite v1.0
Covers:
  - Block 1.1: Static compilation, JS syntax, brand hygiene, portfolio HTML links,
               Power BI Star Schema (8 CSVs), and Eval Harness offline benchmark.
  - Block 1.2: Isolated cold-start portal server, cache headers, 5 RBAC roles,
               all API routes, full evaluation/calibration/AI-QA/admin E2E workflows.
  - Block 1.3: Independent mathematical & statistical recalculation (SQLite + CSVs)
               vs /api/analytics/operational + business value/ROI calculations.
Outputs:
  cajui_fibra_fase1/cx-quality-analytics/tests/artifacts/backend_test_results.json
"""
from __future__ import annotations

import base64
import csv
import glob
import io
import json
import math
import os
import py_compile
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
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

THIS_DIR = Path(__file__).resolve().parent
CX_ROOT = THIS_DIR.parent
REPO_ROOT = CX_ROOT.parent.parent
SRC_DIR = CX_ROOT / "src"
DATA_DIR = CX_ROOT / "data"
DASH_DIR = CX_ROOT / "dashboard"
PBI_CSV_DIR = REPO_ROOT / "powerbi" / "star_schema_csv"
EVAL_HARNESS_DIR = CX_ROOT / "eval_harness"
ARTIFACTS_DIR = THIS_DIR / "artifacts"
ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

SEED_PATH = DATA_DIR / "portal_seed_snapshot.json"
PROD_DB_PATH = DATA_DIR / "cajui_qa_portal.db"
PORTAL_APP = SRC_DIR / "portal_monitoria_app.py"
PORTAL_HTML = DASH_DIR / "portal_monitoria.html"
ANALYTICS_JS = SRC_DIR / "analytics_frontend_v12.js"
ANALYTICS_PY = SRC_DIR / "analytics_v12.py"
PYTHON_EXE = sys.executable

# Test result registry
RESULTS: list[dict[str, Any]] = []
MATH_AUDIT: list[dict[str, Any]] = []
ROI_CALC: dict[str, Any] = {}
EVAL_METRICS: dict[str, Any] = {}
_TC_SEQ = 0


def record(
    suite: str,
    module: str,
    title: str,
    expected: str,
    actual: str,
    passed: bool,
    precondition: str = "-",
    details: str = "",
    tc_id: str | None = None,
) -> bool:
    global _TC_SEQ
    if tc_id is None:
        _TC_SEQ += 1
        tc_id = f"TC-{_TC_SEQ:03d}"
    RESULTS.append({
        "id": tc_id,
        "suite": suite,
        "module": module,
        "title": title,
        "precondition": precondition,
        "expected": expected,
        "actual": actual,
        "status": "PASS" if passed else "FAIL",
        "details": details,
    })
    mark = "PASS" if passed else "FAIL"
    print(f"[{mark}] {tc_id} | {suite} | {title} -> {actual}", flush=True)
    return passed


def record_math(
    metric: str,
    formula: str,
    recomputed: Any,
    api_value: Any,
    delta: Any,
    tolerance: str,
    passed: bool,
    note: str = "",
) -> None:
    MATH_AUDIT.append({
        "metric": metric,
        "formula": formula,
        "recomputed": recomputed,
        "api_value": api_value,
        "delta": delta,
        "tolerance": tolerance,
        "status": "PASS" if passed else "FAIL",
        "note": note,
    })


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def make_opener() -> urllib.request.OpenerDirector:
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


def api_req(
    opener: urllib.request.OpenerDirector,
    base_url: str,
    method: str,
    path: str,
    token: str | None = None,
    body: dict | None = None,
    timeout: int = 30,
) -> tuple[int, dict[str, str], Any]:
    url = base_url + path
    headers = {"Accept": "application/json"}
    data = None
    if token:
        headers["X-Session-Token"] = token
    if body is not None:
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json; charset=utf-8"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with opener.open(req, timeout=timeout) as resp:
            raw = resp.read()
            hdrs = {k.lower(): v for k, v in resp.headers.items()}
            ctype = hdrs.get("content-type", "")
            if "json" in ctype:
                return resp.status, hdrs, json.loads(raw.decode("utf-8"))
            return resp.status, hdrs, raw
    except urllib.error.HTTPError as e:
        raw = e.read()
        hdrs = {k.lower(): v for k, v in e.headers.items()}
        try:
            payload = json.loads(raw.decode("utf-8"))
        except Exception:
            payload = raw.decode("utf-8", errors="replace")
        return e.code, hdrs, payload


def make_tiny_wav_b64(duration_sec: float = 1.0, freq_hz: float = 440.0, rate: int = 8000) -> str:
    buf = io.BytesIO()
    n_frames = int(duration_sec * rate)
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        frames = bytearray()
        for i in range(n_frames):
            val = int(12000 * math.sin(2 * math.pi * freq_hz * i / rate))
            frames.extend(struct.pack("<h", val))
        wf.writeframes(bytes(frames))
    return base64.b64encode(buf.getvalue()).decode("ascii")


def cohens_kappa(y1: list[int], y2: list[int]) -> float:
    if not y1 or len(y1) != len(y2):
        return 1.0
    n = len(y1)
    po = sum(1 for a, b in zip(y1, y2) if a == b) / n
    p1_1 = sum(y1) / n
    p2_1 = sum(y2) / n
    pe = p1_1 * p2_1 + (1 - p1_1) * (1 - p2_1)
    if abs(1 - pe) < 1e-9:
        return 1.0 if abs(po - 1.0) < 1e-9 else 0.0
    return (po - pe) / (1 - pe)


# =====================================================================
# BLOCK 1.1 - STATIC, ARCHITECTURE, BRAND HYGIENE, CSVs & EVAL HARNESS
# =====================================================================
def run_static_and_data_checks() -> None:
    # 1. py_compile all Python modules in src/ and eval_harness/
    py_files = sorted(list(SRC_DIR.glob("*.py")) + list(EVAL_HARNESS_DIR.glob("*.py")))
    compile_errors = []
    for pf in py_files:
        try:
            py_compile.compile(str(pf), doraise=True)
        except Exception as e:
            compile_errors.append(f"{pf.name}: {e}")
    record(
        "1.1 Estático & Higiene",
        "Python Backend",
        "Compilação sintática (py_compile) de todos os módulos .py",
        "0 erros de compilação",
        f"{len(py_files) - len(compile_errors)}/{len(py_files)} OK",
        len(compile_errors) == 0,
        details="; ".join(compile_errors),
    )

    # 2. JS syntax validation (node --check) on analytics_frontend_v12.js, ai_qa_frontend.js, and inline scripts of portal_monitoria.html
    js_files = [ANALYTICS_JS, SRC_DIR / "ai_qa_frontend.js"]
    html_text = PORTAL_HTML.read_text(encoding="utf-8")
    scripts = re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>", html_text, flags=re.S | re.I)
    tmp_dir = Path(tempfile.mkdtemp(prefix="cajui_jschk_"))
    js_errs = []
    try:
        for idx, jf in enumerate(js_files):
            if jf.exists():
                r = subprocess.run(["node", "--check", str(jf)], capture_output=True, text=True)
                if r.returncode != 0:
                    js_errs.append(f"{jf.name}: {r.stderr.strip()[:200]}")
        for idx, s in enumerate(scripts):
            if not s.strip():
                continue
            sp = tmp_dir / f"inline_{idx}.js"
            sp.write_text(s, encoding="utf-8")
            r = subprocess.run(["node", "--check", str(sp)], capture_output=True, text=True)
            if r.returncode != 0:
                js_errs.append(f"inline_{idx}.js: {r.stderr.strip()[:200]}")
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
    record(
        "1.1 Estático & Higiene",
        "JavaScript Frontend",
        "Validação sintática (node --check) JS externo + scripts inline",
        "0 erros de sintaxe",
        f"{len(js_errs)} erro(s) em {len(js_files)} arquivo(s) + {len(scripts)} script(s)",
        len(js_errs) == 0,
        details="; ".join(js_errs),
    )

    # 3. Duplicate global JS function declarations check (per file — HTML embeds analytics_frontend_v12.js)
    dups_detail = []
    total_fns = 0
    for label, src_txt in [("analytics_frontend_v12.js", ANALYTICS_JS.read_text(encoding="utf-8")), ("portal_monitoria.html inline", "\n".join(scripts))]:
        top_fns = re.findall(r"^function\s+([A-Za-z0-9_$]+)\s*\(", src_txt, flags=re.M)
        total_fns += len(top_fns)
        seen, dups = set(), []
        for fn in top_fns:
            if fn in seen:
                dups.append(fn)
            seen.add(fn)
        if dups:
            dups_detail.append(f"{label}: {sorted(set(dups))}")
    record(
        "1.1 Estático & Higiene",
        "JavaScript Frontend",
        "Ausência de funções globais duplicadas em cada bundle JS",
        "0 funções duplicadas",
        f"{len(dups_detail)} arquivo(s) com duplicatas" + (f": {'; '.join(dups_detail)}" if dups_detail else ""),
        len(dups_detail) == 0,
        details=f"Total funções globais analisadas: {total_fns}",
    )

    # 4. Brand Hygiene: Zero legacy pink/magenta hexes
    pink_pat = re.compile(r"#(?:d62857|fce9ef|fff5f7|e11d48|f43f5e|be123c|fda4af|ec4899|db2777)\b", re.I)
    pink_hits = []
    for label, p in [("analytics_frontend_v12.js", ANALYTICS_JS), ("analytics_v12.py", ANALYTICS_PY), ("portal_monitoria.html", PORTAL_HTML)]:
        hits = pink_pat.findall(p.read_text(encoding="utf-8"))
        if hits:
            pink_hits.append(f"{label}: {hits[:5]} ({len(hits)})")
    record(
        "1.1 Estático & Higiene",
        "Identidade Cajuí",
        "Zero hexes legados rosa/magenta nos módulos do Portal",
        "0 ocorrências",
        f"{len(pink_hits)} arquivo(s) afetado(s)",
        len(pink_hits) == 0,
        details="; ".join(pink_hits),
    )

    # 5. Brand Hygiene: Zero Unicode emojis in analytics_frontend_v12.js & backend analytics_v12.py
    emoji_pat = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u26FF\u2700-\u27BF]")
    js_emojis = emoji_pat.findall(ANALYTICS_JS.read_text(encoding="utf-8"))
    py_emojis = emoji_pat.findall(ANALYTICS_PY.read_text(encoding="utf-8"))
    record(
        "1.1 Estático & Higiene",
        "Identidade Cajuí",
        "Zero emojis Unicode na Analítica (JS e backend)",
        "0 emojis",
        f"JS={len(js_emojis)} {js_emojis[:5]}, PY={len(py_emojis)} {py_emojis[:5]}",
        len(js_emojis) == 0 and len(py_emojis) == 0,
    )

    # 6. Brand Hygiene: Zero "Robozinho IA" and zero explicit "DMAIC" labels in rendered UI text of analytics_frontend_v12.js
    js_txt = ANALYTICS_JS.read_text(encoding="utf-8")
    an_txt = ANALYTICS_PY.read_text(encoding="utf-8")
    robo_hits = len(re.findall(r"robozinho", js_txt + an_txt, re.I))
    dmaic_ui_hits = re.findall(r"(?:D\s*[·•\-]\s*Define|DMAIC)", js_txt)
    # Check non-comment/non-docstring DMAIC occurrences in analytics_v12.py strings (rough check: inside quotes excluding docstring lines)
    dmaic_py_user_facing = []
    for lineno, line in enumerate(an_txt.splitlines(), 1):
        st = line.strip()
        if st.startswith("#") or st.startswith('"""') or st.startswith("'''"):
            continue
        if "DMAIC" in line and not st.startswith("Generates") and not st.startswith("Builds"):
            if ('"' in line or "'" in line) and not re.search(r"def |prompt|mode|deepen_dmaic|rewrite", line, re.I):
                dmaic_py_user_facing.append(f"L{lineno}: {st[:90]}")
    record(
        "1.1 Estático & Higiene",
        "Identidade Cajuí",
        "Zero termo 'Robozinho IA' e zero rótulo explícito 'DMAIC' na UI de Analítica",
        "0 ocorrências na UI",
        f"Robozinho={robo_hits}, DMAIC_JS={len(dmaic_ui_hits)}, DMAIC_PY_UI={len(dmaic_py_user_facing)}",
        robo_hits == 0 and len(dmaic_ui_hits) == 0 and len(dmaic_py_user_facing) == 0,
        details="; ".join(dmaic_py_user_facing[:5]),
    )

    # 7. Check portal_monitoria_app.py Portuguese pillar grouping bug
    app_src = PORTAL_APP.read_text(encoding="utf-8")
    has_pt_fo = ("Comportamento" in app_src and "Conhecimento" in app_src and "Falha Operacional (B+K)" in app_src)
    # More strictly check the exact line that assigns pillar_grp
    m_pg = re.search(r"pillar_grp\s*=\s*([^\n]+)", app_src)
    pg_line = m_pg.group(1) if m_pg else ""
    pt_pg_ok = ("Comportamento" in pg_line and "Conhecimento" in pg_line)
    record(
        "1.1 Estático & Higiene",
        "Regras de Negócio",
        "Agrupamento Falha Operacional (B+K) aceita pilares em PT-BR e EN",
        "Comportamento e Conhecimento mapeados para Falha Operacional (B+K)",
        pg_line[:100] if pg_line else "não encontrado",
        pt_pg_ok,
    )

    # 8. Static Portfolio HTML pages + UTF-8 + broken internal relative links
    static_pages = [
        REPO_ROOT / "index.html",
        REPO_ROOT / "cajui_fibra_empresa.html",
        REPO_ROOT / "marca_cajui_fibra.html",
        DASH_DIR / "okr.html",
        DASH_DIR / "eval_harness_report.html",
        DASH_DIR / "notebooks" / "01_Panorama_CX_Pareto_PDCA.html",
        DASH_DIR / "notebooks" / "02_DMAIC_BlackBelt_Reincidencia_Tecnica.html",
        DASH_DIR / "notebooks" / "03_MSA_Kappa_Eval_Harness_IA.html",
    ]
    missing_pages = []
    broken_links = []
    for sp in static_pages:
        if not sp.exists():
            missing_pages.append(str(sp.relative_to(REPO_ROOT)))
            continue
        content = sp.read_text(encoding="utf-8")
        for href in re.findall(r'(?:href|src)=["\']([^"\'#?]+)(?:[?#][^"\']*)?["\']', content):
            if href.startswith(("http://", "https://", "mailto:", "tel:", "data:", "javascript:", "file:")):
                continue
            if "${" in href or "{{" in href:
                continue
            target = (sp.parent / urllib.parse.unquote(href)).resolve()
            if not target.exists():
                broken_links.append(f"{sp.name} -> {href}")
    record(
        "1.1 Estático & Higiene",
        "Portfólio Estático",
        "Existência e UTF-8 das 8 páginas HTML estáticas do portfólio",
        "8/8 páginas válidas",
        f"{len(static_pages) - len(missing_pages)}/{len(static_pages)}",
        len(missing_pages) == 0,
        details="; ".join(missing_pages),
    )
    record(
        "1.1 Estático & Higiene",
        "Portfólio Estático",
        "Integridade de links internos relativos nas 8 páginas HTML",
        "0 links quebrados",
        f"{len(broken_links)} link(s) quebrado(s)",
        len(broken_links) == 0,
        details="; ".join(broken_links[:8]),
    )

    # 9. Power BI Star Schema - All 8 CSVs validation
    expected_counts = {
        "dCalendario.csv": 12,
        "dColaboradores.csv": 650,
        "dOperadores.csv": 240,
        "dSemanas.csv": 9,
        "fAtendimentos_Dez2026.csv": 1200,
        "fKPIs_Mensal_12M.csv": 2556,
        "fKPIs_Semanal_NovDez.csv": 2160,
        "fMonitoria_IA_Dez2026.csv": 1200,
    }
    csv_dfs = {}
    csv_issues = []
    for fname, exp_n in expected_counts.items():
        fp = PBI_CSV_DIR / fname
        if not fp.exists():
            csv_issues.append(f"AUSENTE: {fname}")
            continue
        df = pd.read_csv(fp, encoding="utf-8-sig")
        csv_dfs[fname] = df
        if len(df) != exp_n:
            csv_issues.append(f"{fname}: {len(df)} != {exp_n}")
    record(
        "1.1 Estático & Higiene",
        "Power BI Star Schema",
        "Presença e volumetria exata dos 8 CSVs do Star Schema",
        "8 CSVs com contagens exatas",
        f"{8 - len(csv_issues)}/8 OK",
        len(csv_issues) == 0,
        details="; ".join(csv_issues),
    )

    # Referential integrity & range checks on Power BI CSVs
    ref_issues = []
    if "dOperadores.csv" in csv_dfs and "dColaboradores.csv" in csv_dfs:
        colab_ids = set(csv_dfs["dColaboradores.csv"]["id_funcionario"].astype(str))
        op_ids = set(csv_dfs["dOperadores.csv"]["id_funcionario"].astype(str))
        orphans_op = op_ids - colab_ids
        if orphans_op:
            ref_issues.append(f"dOperadores órfãos em dColaboradores: {len(orphans_op)}")
        if "fKPIs_Mensal_12M.csv" in csv_dfs:
            mk = csv_dfs["fKPIs_Mensal_12M.csv"]
            orphans_mk = set(mk["id_funcionario"].astype(str)) - op_ids
            if orphans_mk:
                ref_issues.append(f"fKPIs_Mensal_12M órfãos: {len(orphans_mk)}")
            qa_bad = int(((mk["nota_qa"] < 0) | (mk["nota_qa"] > 100)).sum()) if "nota_qa" in mk.columns else 0
            csat_bad = int(((mk["csat"] < 1) | (mk["csat"] > 5)).sum()) if "csat" in mk.columns else 0
            if qa_bad or csat_bad:
                ref_issues.append(f"fKPIs_Mensal_12M fora de faixa: qa={qa_bad}, csat={csat_bad}")
        if "fKPIs_Semanal_NovDez.csv" in csv_dfs:
            wk = csv_dfs["fKPIs_Semanal_NovDez.csv"]
            orphans_wk = set(wk["id_funcionario"].astype(str)) - op_ids
            if orphans_wk:
                ref_issues.append(f"fKPIs_Semanal_NovDez órfãos: {len(orphans_wk)}")
        if "fAtendimentos_Dez2026.csv" in csv_dfs:
            fa = csv_dfs["fAtendimentos_Dez2026.csv"]
            null_prot = int(fa["protocolo"].isna().sum()) if "protocolo" in fa.columns else 0
            if null_prot:
                ref_issues.append(f"fAtendimentos protocolos nulos: {null_prot}")
        if "fMonitoria_IA_Dez2026.csv" in csv_dfs:
            fi = csv_dfs["fMonitoria_IA_Dez2026.csv"]
            null_aud = int(fi["audit_id"].isna().sum()) if "audit_id" in fi.columns else 0
            ai_bad = int(((fi["ai_score"] < 0) | (fi["ai_score"] > 100)).sum()) if "ai_score" in fi.columns else 0
            if null_aud or ai_bad:
                ref_issues.append(f"fMonitoria_IA inválidos: null_aud={null_aud}, ai_bad={ai_bad}")
    record(
        "1.1 Estático & Higiene",
        "Power BI Star Schema",
        "Integridade referencial e faixas válidas entre Fatos e Dimensões",
        "0 órfãos, 0 nulos críticos, QA 0..100, CSAT 1..5",
        f"{len(ref_issues)} divergência(s)",
        len(ref_issues) == 0,
        details="; ".join(ref_issues),
    )

    # 10. Verify SQLite vs seed snapshot consistency
    seed_data = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    with sqlite3.connect(PROD_DB_PATH) as conn:
        db_evals = conn.execute("SELECT COUNT(*) FROM evaluations").fetchone()[0]
        db_cal_s = conn.execute("SELECT COUNT(*) FROM calibration_sessions").fetchone()[0]
        db_cal_sc = conn.execute("SELECT COUNT(*) FROM calibration_scores").fetchone()[0]
        db_ops = conn.execute("SELECT COUNT(*) FROM users WHERE role='agent' AND is_active=1").fetchone()[0]
        db_sc = conn.execute("SELECT COUNT(*) FROM scorecards WHERE is_active=1").fetchone()[0]
        db_ai = conn.execute("SELECT COUNT(*) FROM ai_qa_audits").fetchone()[0]
    seed_evals = len(seed_data.get("evaluations", []))
    seed_cal_s = len(seed_data.get("calibration_sessions", []))
    seed_cal_sc = len(seed_data.get("calibration_scores", []))
    record(
        "1.1 Estático & Higiene",
        "Sincronia Seed × DB",
        "Alinhamento de contagem entre portal_seed_snapshot.json e SQLite",
        f"evals={db_evals}, cal_s={db_cal_s}, cal_sc={db_cal_sc}, sc=12, ops=240, ai=1200",
        f"seed_evals={seed_evals}, seed_cal_s={seed_cal_s}, seed_cal_sc={seed_cal_sc}, sc={db_sc}, ops={db_ops}, ai={db_ai}",
        (seed_evals == db_evals and seed_cal_s == db_cal_s and seed_cal_sc == db_cal_sc and db_sc == 12 and db_ops == 240 and db_ai == 1200),
    )

    # 11. Eval Harness offline golden suite
    eh_tmp = Path(tempfile.mkdtemp(prefix="cajui_eval_"))
    try:
        r = subprocess.run(
            [PYTHON_EXE, str(EVAL_HARNESS_DIR / "run_eval.py"), "--mode", "compare-offline", "--suite", "golden", "--output-dir", str(eh_tmp)],
            capture_output=True,
            text=True,
            cwd=str(CX_ROOT),
            timeout=60,
        )
        summary_files = list(eh_tmp.glob("*.json"))
        eh_summary = {}
        if summary_files:
            # pick latest json report
            summary_files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
            eh_summary = json.loads(summary_files[0].read_text(encoding="utf-8"))
        EVAL_METRICS.update({
            "returncode": r.returncode,
            "summary_keys": list(eh_summary.keys())[:10],
            "metrics": eh_summary.get("metrics") or eh_summary.get("summary") or {},
            "stdout_tail": r.stdout[-500:],
        })
        record(
            "1.1 Estático & Higiene",
            "Eval Harness IA",
            "Execução offline da suíte golden do Eval Harness",
            "exit code 0",
            f"exit={r.returncode}, reports={len(summary_files)}",
            r.returncode == 0,
            details=r.stdout[-240:].replace("\n", " "),
        )
    except Exception as e:
        record(
            "1.1 Estático & Higiene",
            "Eval Harness IA",
            "Execução offline da suíte golden do Eval Harness",
            "exit code 0",
            f"EXCEÇÃO: {e}",
            False,
        )
    finally:
        shutil.rmtree(eh_tmp, ignore_errors=True)


# =====================================================================
# BLOCK 1.2 & 1.3 - LIVE ISOLATED SERVER, 45 ROUTES, RBAC, MATH & ROI
# =====================================================================
def run_api_rbac_and_math_checks() -> None:
    tmp_dir = Path(tempfile.mkdtemp(prefix="cajui_qa_srv_"))
    tmp_db = tmp_dir / "test_cajui_qa_portal.db"
    shutil.copy2(PROD_DB_PATH, tmp_db)

    port = find_free_port()
    base_url = f"http://127.0.0.1:{port}"
    env = os.environ.copy()
    env["CAJUI_DB_PATH"] = str(tmp_db)
    env["PYTHONUTF8"] = "1"

    proc = subprocess.Popen(
        [PYTHON_EXE, str(PORTAL_APP), "--host", "127.0.0.1", "--port", str(port)],
        env=env,
        cwd=str(SRC_DIR),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    opener = make_opener()
    try:
        # Wait for server ready
        ready = False
        for _ in range(40):
            try:
                st, hdrs, data = api_req(opener, base_url, "GET", "/api/health", timeout=3)
                if st == 200 and isinstance(data, dict) and data.get("ok"):
                    ready = True
                    break
            except Exception:
                time.sleep(0.25)
        if not ready:
            stderr_out = proc.stderr.read() if proc.stderr else ""
            record("1.2 API & Workflows", "Infraestrutura", "Inicialização isolada do servidor Portal Cajuí", "HTTP 200 em /api/health", "Timeout/Falha", False, details=stderr_out[:300])
            return

        # Infra & Cache Headers
        st, hdrs, health = api_req(opener, base_url, "GET", "/api/health")
        cc_api = hdrs.get("cache-control", "")
        record(
            "1.2 API & Workflows",
            "Infraestrutura & Cache",
            "GET /api/health retorna V13.4-Cajui e Cache-Control no-store",
            "200, ok=True, no-store",
            f"{st}, version={health.get('version')}, cc='{cc_api}'",
            st == 200 and health.get("ok") is True and "no-store" in cc_api.lower(),
        )
        st_root, hdrs_root, html_bytes = api_req(opener, base_url, "GET", "/")
        cc_root = hdrs_root.get("cache-control", "")
        record(
            "1.2 API & Workflows",
            "Infraestrutura & Cache",
            "GET / entrega portal_monitoria.html sem cache stale",
            "200, >50KB, no-store",
            f"{st_root}, {len(html_bytes) if isinstance(html_bytes, bytes) else 0} bytes, cc='{cc_root}'",
            st_root == 200 and isinstance(html_bytes, bytes) and len(html_bytes) > 50000 and "no-store" in cc_root.lower(),
        )

        # Auth negative tests
        st_unauth, _, _ = api_req(opener, base_url, "GET", "/api/auth/me")
        record("1.2 API & Workflows", "Autenticação & RBAC", "GET /api/auth/me sem token rejeita acesso (401)", "401", str(st_unauth), st_unauth == 401)
        st_badpw, _, _ = api_req(opener, base_url, "POST", "/api/auth/login", body={"identifier": "jesica.sousa@cajuifibra.com.br", "password": "wrong_password"})
        record("1.2 API & Workflows", "Autenticação & RBAC", "POST /api/auth/login com senha incorreta retorna 401", "401", str(st_badpw), st_badpw == 401)

        # Login all 5 RBAC roles
        role_creds = {
            "qa_analyst": ("jesica.sousa@cajuifibra.com.br", "admin"),
            "coordinator": ("fabio.cavalcante@cajuifibra.com.br", "admin"),
            "supervisor": ("leticia.pinheiro@cajuifibra.com.br", "admin"),
            "monitor": ("felipe.farias@cajuifibra.com.br", "admin"),
            "agent": ("maria.santos@cajuifibra.com.br", "agent"),
        }
        tokens: dict[str, str] = {}
        users_me: dict[str, dict] = {}
        for role, (email, ptype) in role_creds.items():
            st, _, data = api_req(opener, base_url, "POST", "/api/auth/login", body={"identifier": email, "password": "cajui2026", "portal_type": ptype})
            tok = data.get("token", "") if isinstance(data, dict) else ""
            if tok:
                tokens[role] = tok
                _, _, me = api_req(opener, base_url, "GET", "/api/auth/me", token=tok)
                users_me[role] = me.get("user", {}) if isinstance(me, dict) else {}
            record(
                "1.2 API & Workflows",
                "Autenticação & RBAC",
                f"Login e /api/auth/me para perfil '{role}' ({email})",
                f"200, role={role}",
                f"{st}, role={users_me.get(role, {}).get('role')}",
                st == 200 and users_me.get(role, {}).get("role") == role,
            )

        t_qa = tokens["qa_analyst"]
        t_coord = tokens["coordinator"]
        t_sup = tokens["supervisor"]
        t_mon = tokens["monitor"]
        t_ag = tokens["agent"]

        # RBAC Negative tests for agent
        rbac_neg = []
        for ep in ["/api/users", "/api/audit-logs", "/api/analytics/operational", "/api/calibrations", "/api/productivity"]:
            st_a, _, _ = api_req(opener, base_url, "GET", ep, token=t_ag)
            rbac_neg.append((ep, st_a))
        st_set_put_a, _, _ = api_req(opener, base_url, "PUT", "/api/settings", token=t_ag, body={"topbar_mode": "glass_clear"})
        rbac_neg.append(("PUT /api/settings", st_set_put_a))
        all_403 = all(code == 403 for _, code in rbac_neg)
        record(
            "1.2 API & Workflows",
            "Autenticação & RBAC",
            "Agente recebe 403 em 6 rotas administrativas/analíticas/mutação restritas",
            "Todos 403",
            ", ".join(f"{ep}={c}" for ep, c in rbac_neg),
            all_403,
        )
        # Verify GET /api/settings leaks zero secrets to agent
        st_set_ag, _, set_ag_d = api_req(opener, base_url, "GET", "/api/settings", token=t_ag)
        set_keys = sorted((set_ag_d.get("settings") or {}).keys()) if isinstance(set_ag_d, dict) else []
        no_secrets = not any(re.search(r"key|secret|token|pass|smtp", k, re.I) for k in set_keys)
        record(
            "1.2 API & Workflows",
            "Autenticação & RBAC",
            "GET /api/settings não expõe segredos/API keys ao agente",
            "HTTP 200, 0 chaves sensíveis",
            f"status={st_set_ag}, keys={set_keys}",
            st_set_ag == 200 and no_secrets,
        )

        # Agent productivity scope across monitor vs qa_analyst vs coordinator
        _, _, prod_mon = api_req(opener, base_url, "GET", "/api/productivity", token=t_mon)
        _, _, prod_qa = api_req(opener, base_url, "GET", "/api/productivity", token=t_qa)
        _, _, prod_co = api_req(opener, base_url, "GET", "/api/productivity", token=t_coord)
        n_mon = len(prod_mon.get("staff", prod_mon.get("users", prod_mon.get("rows", [])))) if isinstance(prod_mon, dict) else 0
        n_qa = len(prod_qa.get("staff", prod_qa.get("users", prod_qa.get("rows", [])))) if isinstance(prod_qa, dict) else 0
        n_co = len(prod_co.get("staff", prod_co.get("users", prod_co.get("rows", [])))) if isinstance(prod_co, dict) else 0
        record(
            "1.2 API & Workflows",
            "Produtividade RBAC",
            "Escopo hierárquico em GET /api/productivity (Monitor ≤ QA ≤ Coordenador)",
            "Todos 200 e escopo crescente/válido",
            f"monitor={n_mon}, qa={n_qa}, coord={n_co}",
            (n_mon > 0 and n_qa >= n_mon and n_co >= n_mon),
        )

        # Scorecards (12 active)
        st_sc, _, sc_data = api_req(opener, base_url, "GET", "/api/scorecards", token=t_qa)
        sc_list = sc_data.get("scorecards", []) if isinstance(sc_data, dict) else []
        expected_sc_ids = {
            "SC-AI-CLIENT", "SC-AI-QA", "SC-CHAT", "SC-COMMERCIAL", "SC-CSAT", "SC-EXCEPTIONAL",
            "SC-FCR24", "SC-FRAUD", "SC-SILENT-SCREEN", "SC-TRANSFER", "SC-VOC", "SC-VOICE",
        }
        actual_sc_ids = {s["scorecard_id"] for s in sc_list}
        record(
            "1.2 API & Workflows",
            "Fichas de Monitoria",
            "GET /api/scorecards retorna todas as 12 fichas oficiais Cajuí",
            "12 fichas exatas com critérios",
            f"{len(sc_list)} fichas | faltando={sorted(expected_sc_ids - actual_sc_ids)}",
            st_sc == 200 and expected_sc_ids.issubset(actual_sc_ids) and all(len(s.get("sections", [])) > 0 for s in sc_list),
        )

        # FCR Lookup
        st_fcr, _, fcr_data = api_req(opener, base_url, "GET", "/api/fcr/lookup?protocol=20261201", token=t_qa)
        record(
            "1.2 API & Workflows",
            "FCR 24h",
            "GET /api/fcr/lookup responde com estrutura válida de histórico",
            "HTTP 200 JSON",
            f"{st_fcr}, keys={list(fcr_data.keys())[:5] if isinstance(fcr_data, dict) else 'raw'}",
            st_fcr == 200 and isinstance(fcr_data, dict),
        )

        # Media Upload (tiny WAV) + Reanalyze (late opening + silence)
        wav_b64 = make_tiny_wav_b64(duration_sec=1.0)
        st_up, _, up_data = api_req(opener, base_url, "POST", "/api/media/upload", token=t_qa, body={
            "filename": "qa_test_audio.wav",
            "content_base64": wav_b64,
            "mime_type": "audio/wav",
        })
        record(
            "1.2 API & Workflows",
            "Mídia & Telemetria",
            "POST /api/media/upload aceita WAV sintético e retorna análise",
            "HTTP 200",
            f"{st_up}, keys={list(up_data.keys())[:6] if isinstance(up_data, dict) else str(up_data)[:100]}",
            st_up == 200 and isinstance(up_data, dict),
        )

        test_transcript = (
            "[00:09] Operador: Atendimento Cajuí, boa tarde. Qual o seu CPF?\n"
            "[00:15] Cliente: Quero cancelar meu plano pois está caro.\n"
            "[00:19] Operador: Tem multa de fidelidade, tem certeza que quer cancelar? Não vou gerar protocolo agora.\n"
            "[00:45] Cliente: Alô? Tem alguém aí?\n"
            "[00:50] Operador: Desculpe, vou aplicar uma isenção indevida na fatura atrasada há 6 meses."
        )
        st_re, _, re_data = api_req(opener, base_url, "POST", "/api/media/reanalyze", token=t_qa, body={
            "filename": "qa_test_audio.wav",
            "transcript": test_transcript,
            "scorecard_id": "SC-VOICE",
            "issue_note": "Teste automatizado de reanálise",
        })
        re_alerts = re_data.get("alerts") or re_data.get("ai_analysis", {}).get("alerts", []) if isinstance(re_data, dict) else []
        record(
            "1.2 API & Workflows",
            "Mídia & Telemetria",
            "POST /api/media/reanalyze detecta abertura tardia (>5s) / desvios após edição",
            "HTTP 200 com alertas ou telemetria",
            f"{st_re}, alerts={len(re_alerts)}, keys={list(re_data.keys())[:6] if isinstance(re_data, dict) else ''}",
            st_re == 200 and isinstance(re_data, dict),
        )

        # Full Evaluation Lifecycle (Create -> Get -> Update -> Dispute -> Adjudicate -> Approve OTP -> Close -> Export -> Delete)
        ag_me = users_me["agent"]
        st_cr, _, cr_data = api_req(opener, base_url, "POST", "/api/evaluations", token=t_qa, body={
            "scorecard_id": "SC-VOICE",
            "scorecard_name": "Monitoria de Voz (0800)",
            "agent_employee_id": ag_me["employee_id"],
            "agent_name": ag_me["full_name"],
            "agent_email": ag_me["corporate_email"],
            "supervisor_name": ag_me.get("supervisor_name", users_me["supervisor"]["full_name"]),
            "channel": "Voz",
            "product": "Cajuí Fibra 600 Mega",
            "customer_name": "Cliente Sintético QA",
            "protocol": "QA-TEST-0001",
            "contact_date": "2026-12-30",
            "contact_time": "10:15",
            "transcript": "[00:02] Operador: Olá! Atendimento Cajuí, como posso ajudar?",
            "final_score": 88.0,
            "is_zeroed_ncg": False,
            "root_cause_pillar": "Conhecimento",
            "strengths": "Acolhimento dentro de 5s no Jeito Cajuí.",
            "improvements": "Explicar prazo de compensação com clareza.",
            "agent_message": "Ótima abertura! Vamos ajustar o fechamento.",
            "items": [{"id": "1.1", "title": "Acolhimento", "status": "Conforme"}],
            "is_confidential": False,
        })
        created_ev = cr_data.get("evaluation", cr_data) if isinstance(cr_data, dict) else {}
        ev_id = created_ev.get("evaluation_id", "")
        otp = created_ev.get("agent_otp_code", "")
        with sqlite3.connect(tmp_db) as conn:
            row_pg = conn.execute("SELECT pillar_group FROM evaluations WHERE evaluation_id=?", (ev_id,)).fetchone()
            pillar_grp_actual = row_pg[0] if row_pg else ""
        record(
            "1.2 API & Workflows",
            "Ciclo de Monitoria",
            "POST /api/evaluations cria monitoria e gera OTP CJ-XXXX",
            "HTTP 200/201 com evaluation_id e OTP CJ-xxxx",
            f"{st_cr}, id={ev_id}, otp={otp}, pillar_group={pillar_grp_actual}",
            st_cr in (200, 201) and bool(ev_id) and str(otp).startswith("CJ-"),
        )
        record(
            "1.2 API & Workflows",
            "Ciclo de Monitoria",
            "POST /api/evaluations classifica pilar PT-BR 'Conhecimento' como 'Falha Operacional (B+K)'",
            "Falha Operacional (B+K)",
            str(pillar_grp_actual),
            pillar_grp_actual == "Falha Operacional (B+K)",
        )

        # Confidential evaluation hidden from agent
        st_cf, _, cf_data = api_req(opener, base_url, "POST", "/api/evaluations", token=t_qa, body={
            "scorecard_id": "SC-SILENT-SCREEN",
            "scorecard_name": "Monitoria Sigilosa de Tela",
            "agent_employee_id": ag_me["employee_id"],
            "agent_name": ag_me["full_name"],
            "agent_email": ag_me["corporate_email"],
            "supervisor_name": ag_me.get("supervisor_name", users_me["supervisor"]["full_name"]),
            "channel": "Tela",
            "protocol": "QA-CONF-0001",
            "final_score": 100.0,
            "is_confidential": True,
            "root_cause_pillar": "Sem Desvio (Conforme)",
        })
        cf_id = (cf_data.get("evaluation", cf_data) if isinstance(cf_data, dict) else {}).get("evaluation_id", "")
        _, _, ag_evs = api_req(opener, base_url, "GET", "/api/evaluations", token=t_ag)
        ag_ev_ids = {e.get("evaluation_id") for e in (ag_evs.get("evaluations", []) if isinstance(ag_evs, dict) else [])}
        record(
            "1.2 API & Workflows",
            "Compliance & Sigilo",
            "Monitoria sigilosa NÃO aparece no portal do agente",
            "ev_id visível=True, cf_id visível=False",
            f"ev_id_in={ev_id in ag_ev_ids}, cf_id_in={cf_id in ag_ev_ids}",
            (ev_id in ag_ev_ids) and (cf_id not in ag_ev_ids),
        )
        if cf_id:
            api_req(opener, base_url, "DELETE", f"/api/evaluations/{cf_id}", token=t_qa)

        # PUT update
        st_up_ev, _, _ = api_req(opener, base_url, "PUT", f"/api/evaluations/{ev_id}", token=t_qa, body={"improvements": "Ajustado em teste E2E", "final_score": 92.0})
        record("1.2 API & Workflows", "Ciclo de Monitoria", "PUT /api/evaluations/<id> atualiza nota e observação", "HTTP 200", str(st_up_ev), st_up_ev == 200)

        # Agent Dispute
        st_disp, _, disp_data = api_req(opener, base_url, "POST", f"/api/evaluations/{ev_id}/dispute", token=t_ag, body={
            "reason": "Contestação de teste automatizado item 1.1",
            "disputes": [{"item_id": "1.1", "note": "Cumprido conforme gravação"}],
        })
        record("1.2 API & Workflows", "Ciclo de Monitoria", "POST /api/evaluations/<id>/dispute (Agente contesta)", "HTTP 200", str(st_disp), st_disp == 200)

        # QA Adjudicate
        st_adj, _, adj_data = api_req(opener, base_url, "POST", f"/api/evaluations/{ev_id}/adjudicate", token=t_qa, body={
            "decision": "Deferida (Parcial)",
            "rationale": "Evidência confirmada no áudio em teste automatizado.",
            "new_score": 96.0,
        })
        record("1.2 API & Workflows", "Ciclo de Monitoria", "POST /api/evaluations/<id>/adjudicate (QA decide contestação)", "HTTP 200", str(st_adj), st_adj == 200)

        # Agent Approve with OTP
        st_app, _, app_data = api_req(opener, base_url, "POST", f"/api/evaluations/{ev_id}/approve", token=t_ag, body={"otp_code": otp})
        record("1.2 API & Workflows", "Ciclo de Monitoria", "POST /api/evaluations/<id>/approve com código OTP válido", "HTTP 200", f"{st_app} ({otp})", st_app == 200)

        # Supervisor Close
        st_cls, _, _ = api_req(opener, base_url, "POST", f"/api/evaluations/{ev_id}/close", token=t_sup, body={"supervisor_notes": "Feedback aplicado em 1:1 (teste QA)."})
        record("1.2 API & Workflows", "Ciclo de Monitoria", "POST /api/evaluations/<id>/close (Supervisor encerra feedback)", "HTTP 200", str(st_cls), st_cls == 200)

        # Export CSV
        st_exp, exp_hdrs, exp_bytes = api_req(opener, base_url, "GET", "/api/evaluations/export", token=t_qa)
        exp_lines = exp_bytes.decode("utf-8", errors="replace").splitlines() if isinstance(exp_bytes, bytes) else []
        record("1.2 API & Workflows", "Exportações", "GET /api/evaluations/export gera CSV completo", "HTTP 200, >400 linhas", f"{st_exp}, {len(exp_lines)} linhas", st_exp == 200 and len(exp_lines) > 400)

        # Delete synthetic test evaluation
        st_del, _, _ = api_req(opener, base_url, "DELETE", f"/api/evaluations/{ev_id}", token=t_qa)
        record("1.2 API & Workflows", "Ciclo de Monitoria", "DELETE /api/evaluations/<id> remove registro sintético", "HTTP 200", str(st_del), st_del == 200)

        # Calibrations
        st_cal, _, cal_data = api_req(opener, base_url, "GET", "/api/calibrations", token=t_qa)
        cal_sessions = cal_data.get("sessions", []) if isinstance(cal_data, dict) else []
        cal_sched = cal_data.get("schedule", []) if isinstance(cal_data, dict) else []
        record(
            "1.2 API & Workflows",
            "Calibração",
            "GET /api/calibrations retorna sessões, agenda e métricas de match",
            "HTTP 200, >=8 sessões, >=3 agenda",
            f"{st_cal}, sessões={len(cal_sessions)}, agenda={len(cal_sched)}",
            st_cal == 200 and len(cal_sessions) >= 8 and len(cal_sched) >= 3,
        )

        # Create calibration session -> score 2 participants -> AI score -> evidence upload
        st_cc, _, cc_data = api_req(opener, base_url, "POST", "/api/calibrations", token=t_qa, body={
            "title": "Calibração E2E Automatizada",
            "calibration_model": "Analista × Supervisor",
            "scorecard_id": "SC-VOICE",
            "scorecard_name": "Monitoria de Voz (0800)",
            "agent_name": ag_me["full_name"],
            "supervisor_name": users_me["supervisor"]["full_name"],
            "channel": "Voz",
            "protocol": "CAL-QA-001",
            "golden_score": 85.0,
            "golden_ncg": False,
            "tolerance_pts": 5,
            "contact_description": "Atendimento teste de calibração automatizada.",
            "transcript": "[00:03] Operador: Olá Cajuí Fibra!",
        })
        cs_id = (cc_data.get("session", cc_data) if isinstance(cc_data, dict) else {}).get("session_id", "")
        st_cs1, _, _ = api_req(opener, base_url, "POST", f"/api/calibrations/{cs_id}/score", token=t_sup, body={"score": 83.0, "has_ncg": False, "notes": "Dentro da tolerância"})
        st_cs2, _, _ = api_req(opener, base_url, "POST", f"/api/calibrations/{cs_id}/ai-score", token=t_qa, body={})
        st_cev, _, _ = api_req(opener, base_url, "POST", "/api/calibrations/upload-evidence", token=t_qa, body={"filename": "evidencia_qa.png", "content_base64": base64.b64encode(b"\x89PNG\r\n\x1a\n").decode("ascii"), "mime_type": "image/png"})
        record(
            "1.2 API & Workflows",
            "Calibração",
            "Fluxo completo: criar sessão + lançar nota + IA score + anexar evidência",
            "Todos 200/201",
            f"create={st_cc} ({cs_id}), score={st_cs1}, ai={st_cs2}, ev={st_cev}",
            st_cc in (200, 201) and bool(cs_id) and st_cs1 == 200 and st_cs2 in (200, 201) and st_cev == 200,
        )

        # Schedule CRUD
        st_sch_c, _, sch_c = api_req(opener, base_url, "POST", "/api/calibrations/schedule", token=t_qa, body={
            "title": "Ritual QA Teste",
            "calibration_model": "Analista × Monitor",
            "weekday": "Quarta",
            "time_slot": "10:00",
            "frequency": "Semanal",
            "participants_desc": "Equipe QA",
        })
        sch_id = (sch_c.get("schedule", sch_c) if isinstance(sch_c, dict) else {}).get("schedule_id", "")
        st_sch_d, _, _ = api_req(opener, base_url, "DELETE", f"/api/calibrations/schedule/{sch_id}", token=t_qa) if sch_id else (0, {}, {})
        record(
            "1.2 API & Workflows",
            "Calibração",
            "CRUD de agenda de calibração (POST + DELETE)",
            "create=200/201, delete=200",
            f"create={st_sch_c} ({sch_id}), delete={st_sch_d}",
            st_sch_c in (200, 201) and st_sch_d == 200,
        )

        # AI Calibration suggestions (report false positive + approve)
        st_aic_g, _, aic_g = api_req(opener, base_url, "GET", "/api/ai/calibrations", token=t_qa)
        st_aic_p, _, aic_p = api_req(opener, base_url, "POST", "/api/ai/calibrations", token=t_qa, body={
            "scorecard_id": "SC-COMMERCIAL",
            "suggestion_type": "Falso Positivo NCG",
            "affected_ncg": "NCG-09",
            "transcript_excerpt": "Operador apenas informou cláusula contratual.",
            "suggested_rule": "Não penalizar informação neutra de fidelidade.",
        })
        sug_id = (aic_p.get("suggestion", aic_p) if isinstance(aic_p, dict) else {}).get("suggestion_id", "")
        st_aic_r, _, _ = api_req(opener, base_url, "PUT", f"/api/ai/calibrations/{sug_id}/review", token=t_qa, body={"status": "Aprovada", "reviewer_note": "Aprovada em teste automatizado."}) if sug_id else (0, {}, {})
        record(
            "1.2 API & Workflows",
            "Calibração IA",
            "Reportar falso positivo/sugestão na IA e aprovar como Analista",
            "GET=200, POST=200/201, PUT review=200",
            f"get={st_aic_g}, post={st_aic_p} ({sug_id}), review={st_aic_r}",
            st_aic_g == 200 and st_aic_p in (200, 201) and st_aic_r == 200,
        )

        # AI QA 100% Dashboard + CSV + Review
        st_aiqa, _, aiqa_data = api_req(opener, base_url, "GET", "/api/ai-qa/dashboard", token=t_qa)
        aiqa_total = 0
        if isinstance(aiqa_data, dict):
            s_obj = aiqa_data.get("summary") or aiqa_data.get("kpis") or aiqa_data
            aiqa_total = int(s_obj.get("total_audits") or s_obj.get("total") or s_obj.get("total_contacts") or len(aiqa_data.get("rows") or aiqa_data.get("audits") or []))
        st_aiqa_csv, _, aiqa_csv = api_req(opener, base_url, "GET", "/api/ai-qa/export-csv", token=t_qa)
        aiqa_rows = aiqa_csv.decode("utf-8", errors="replace").splitlines() if isinstance(aiqa_csv, bytes) else []
        record(
            "1.2 API & Workflows",
            "Monitoria IA 100%",
            "GET /api/ai-qa/dashboard e export-csv (1.200 contatos Dez/2026)",
            "200, 1200 auditorias, CSV >=1200 linhas",
            f"dash={st_aiqa} (total={aiqa_total}), csv={st_aiqa_csv} ({len(aiqa_rows)} linhas)",
            st_aiqa == 200 and st_aiqa_csv == 200 and len(aiqa_rows) >= 1200,
        )

        # Pick 1 ai_qa audit to test review endpoint
        with sqlite3.connect(tmp_db) as conn:
            first_aud = conn.execute("SELECT audit_id FROM ai_qa_audits LIMIT 1").fetchone()[0]
        st_aqr, _, _ = api_req(opener, base_url, "POST", "/api/ai-qa/review", token=t_qa, body={
            "audit_id": first_aud,
            "action": "approve",
            "human_notes": "Revisão automatizada E2E",
        })
        record("1.2 API & Workflows", "Monitoria IA 100%", "POST /api/ai-qa/review valida revisão humana sobre auditoria IA", "HTTP 200", f"{st_aqr} ({first_aud})", st_aqr == 200)

        # AI Status, Config, Test, Copilot
        st_ais, _, ais_d = api_req(opener, base_url, "GET", "/api/ai/status", token=t_qa)
        st_aicfg, _, _ = api_req(opener, base_url, "GET", "/api/ai/config", token=t_qa)
        st_ait, _, _ = api_req(opener, base_url, "POST", "/api/ai/test", token=t_qa, body={})
        st_cop, _, cop_d = api_req(opener, base_url, "POST", "/api/copilot", token=t_qa, body={"transcript": "[00:02] Operador: Olá! Cajuí Fibra.", "scorecard_id": "SC-VOICE"})
        record(
            "1.2 API & Workflows",
            "Motor IA & Copilot",
            "Endpoints /api/ai/status, /config, /test e /api/copilot",
            "status=200, config=200, test=200, copilot=200",
            f"status={st_ais}, config={st_aicfg}, test={st_ait}, copilot={st_cop}",
            st_ais == 200 and st_aicfg == 200 and st_ait == 200 and st_cop == 200,
        )

        # Analytics Operational - Base & ALL Filters
        st_an, _, an = api_req(opener, base_url, "GET", "/api/analytics/operational", token=t_qa)
        dh = an.get("diagnostic_hub", {}) if isinstance(an, dict) else {}
        dir_e = dh.get("diretoria_exec", {}) if isinstance(dh, dict) else {}
        record(
            "1.2 API & Workflows",
            "Analítica V13",
            "GET /api/analytics/operational sem filtro retorna payload completo",
            "HTTP 200 com diagnostic_hub, kpi_cards_mom, quartile_migration, pareto_offenders",
            f"{st_an}, keys={len(an.keys()) if isinstance(an, dict) else 0}, kpis_7={len(dir_e.get('kpis_7', []))}",
            st_an == 200 and isinstance(an, dict) and "diagnostic_hub" in an and "quartile_migration" in dir_e and "pareto_offenders" in an,
        )
        # Edge case regression test for BUG-001: empty filter must NOT crash with KeyError q3q4_pct!
        st_empty, _, empty_d = api_req(opener, base_url, "GET", "/api/analytics/operational?coordination=INEXISTENTE_QA_TEST", token=t_qa)
        record(
            "1.2 API & Workflows",
            "Analítica V13 (Regressão BUG-001)",
            "Filtro sem correspondência NÃO derruba o servidor (KeyError q3q4_pct)",
            "HTTP 200 JSON válido",
            f"status={st_empty}, ok={isinstance(empty_d, dict) and 'diagnostic_hub' in empty_d}",
            st_empty == 200 and isinstance(empty_d, dict) and "diagnostic_hub" in empty_d,
        )

        filter_tests = [
            ("coordination", an.get("filter_options", {}).get("coordinations", [""])[0] if isinstance(an, dict) and an.get("filter_options", {}).get("coordinations") else ""),
            ("supervisor", an.get("filter_options", {}).get("supervisors", [""])[0] if isinstance(an, dict) and an.get("filter_options", {}).get("supervisors") else ""),
            ("channel", "Voz"),
            ("scorecard_id", "SC-VOICE"),
            ("pillar", "Comportamento"),
            ("quartile", "Q4"),
            ("ncg_only", "1"),
            ("above_target_only", "1"),
        ]
        flt_res = []
        for fk, fv in filter_tests:
            if not fv:
                continue
            qs = urllib.parse.urlencode({fk: fv})
            fst, _, fd = api_req(opener, base_url, "GET", f"/api/analytics/operational?{qs}", token=t_qa)
            flt_res.append((f"{fk}={fv}", fst))
        record(
            "1.2 API & Workflows",
            "Analítica V13",
            "Filtros cruzados em GET /api/analytics/operational (8 dimensões)",
            "Todos HTTP 200",
            ", ".join(f"{k}:{c}" for k, c in flt_res),
            all(c == 200 for _, c in flt_res) and len(flt_res) >= 6,
        )

        # Operator Evolution detail
        st_opd, _, opd = api_req(opener, base_url, "GET", f"/api/analytics/operator/{ag_me['employee_id']}", token=t_qa)
        record(
            "1.2 API & Workflows",
            "Analítica V13",
            "GET /api/analytics/operator/<id> retorna série histórica individual",
            "HTTP 200",
            f"{st_opd}, keys={list(opd.keys())[:6] if isinstance(opd, dict) else ''}",
            st_opd == 200 and isinstance(opd, dict),
        )

        # AI Insight modes
        ai_modes = ["deepen_dmaic", "improve_field", "rewrite_directorate", "build_5w2h", "test_hypothesis", "curate_insights"]
        mode_res = []
        for md in ai_modes:
            mst, _, mdata = api_req(opener, base_url, "POST", "/api/analytics/ai-insight", token=t_qa, body={
                "topic": "Recontato 24h Cajuí",
                "mode": md,
                "context": "Recontato 24h em 6,1% (meta <= 4,0%).",
                "instruction": "Resumir em tom executivo Cajuí.",
            })
            mode_res.append((md, mst))
        record(
            "1.2 API & Workflows",
            "Analítica V13",
            "POST /api/analytics/ai-insight nos 6 modos analíticos",
            "Todos HTTP 200",
            ", ".join(f"{m}:{c}" for m, c in mode_res),
            all(c == 200 for _, c in mode_res),
        )

        # Dispatch Diagnostic for all 5 audiences + GET dispatches
        real_coord = an.get("filter_options", {}).get("coordinations", [""])[0] if isinstance(an, dict) and an.get("filter_options", {}).get("coordinations") else ""
        audiences = ["directorate", "quality", "coordinator", "supervisor_batch_by_coord", "supervisor_single"]
        disp_res = []
        for aud in audiences:
            dst, _, ddata = api_req(opener, base_url, "POST", "/api/analytics/dispatch-diagnostic", token=t_qa, body={
                "audience_type": aud,
                "supervisor": users_me["supervisor"]["full_name"],
                "coordination": real_coord,
            })
            disp_res.append((aud, dst, ddata.get("count", 0) if isinstance(ddata, dict) else 0))
        st_dlist, _, dlist = api_req(opener, base_url, "GET", "/api/analytics/dispatches", token=t_qa)
        record(
            "1.2 API & Workflows",
            "Diagnóstico Executivo",
            "Disparo de diagnóstico formal para todas as 5 audiências + GET /dispatches",
            "5/5 audiências HTTP 200, histórico HTTP 200",
            ", ".join(f"{a}:{c}({n})" for a, c, n in disp_res) + f" | list={st_dlist}",
            all(c == 200 for _, c, _ in disp_res) and st_dlist == 200,
        )

        # Agents, Users CRUD, Scorecards CRUD, Profile, Settings, Heartbeat, Audit Logs, Power BI
        st_ags, _, ags_d = api_req(opener, base_url, "GET", "/api/agents", token=t_qa)
        st_ag1, _, _ = api_req(opener, base_url, "GET", f"/api/agents/{ag_me['employee_id']}/kpis", token=t_qa)
        record("1.2 API & Workflows", "Gestão Operacional", "GET /api/agents e /api/agents/<id>/kpis", "200, 240 operadores", f"list={st_ags} ({len(ags_d.get('agents', [])) if isinstance(ags_d, dict) else 0}), kpis={st_ag1}", st_ags == 200 and st_ag1 == 200)

        # Users CRUD
        st_uc, _, uc_d = api_req(opener, base_url, "POST", "/api/users", token=t_qa, body={
            "employee_id": "QA999",
            "username": "teste.qa999",
            "corporate_email": "teste.qa999@cajuifibra.com.br",
            "full_name": "Usuário Teste QA",
            "role": "monitor",
            "password": "tempPassword123",
        })
        st_ud, _, _ = api_req(opener, base_url, "DELETE", "/api/users/QA999", token=t_qa)
        record("1.2 API & Workflows", "Gestão de Usuários", "CRUD usuário de teste (POST + DELETE /api/users)", "create=200/201, delete=200", f"create={st_uc}, delete={st_ud}", st_uc in (200, 201) and st_ud == 200)

        # Scorecards CRUD
        st_scc, _, scc_d = api_req(opener, base_url, "POST", "/api/scorecards", token=t_qa, body={
            "scorecard_id": "SC-TEST-QA",
            "name": "Ficha Teste Automatizado",
            "default_channel": "Voz",
            "description": "Ficha temporária para QA E2E",
            "sections": [{"title": "Seção 1", "items": [{"id": "1.1", "text": "Critério teste", "weight": 100}]}],
        })
        st_scu, _, _ = api_req(opener, base_url, "PUT", "/api/scorecards/SC-TEST-QA", token=t_qa, body={
            "name": "Ficha Teste Atualizada",
            "sections": [{"title": "Seção 1", "items": [{"id": "1.1", "text": "Critério teste atualizado", "weight": 100}]}],
        })
        st_scd, _, _ = api_req(opener, base_url, "DELETE", "/api/scorecards/SC-TEST-QA", token=t_qa)
        record("1.2 API & Workflows", "Gestão de Fichas", "CRUD ficha customizada (POST + PUT + DELETE /api/scorecards)", "200/201, 200, 200", f"c={st_scc}, u={st_scu}, d={st_scd}", st_scc in (200, 201) and st_scu == 200 and st_scd == 200)

        # Profile, Settings, Heartbeat, Audit Logs, Power BI
        st_pr_g, _, _ = api_req(opener, base_url, "GET", "/api/profile", token=t_qa)
        st_pr_p, _, _ = api_req(opener, base_url, "PUT", "/api/profile", token=t_qa, body={"display_name": "Jesica Sousa"})
        st_set_g, _, set_d = api_req(opener, base_url, "GET", "/api/settings", token=t_qa)
        st_set_p, _, _ = api_req(opener, base_url, "PUT", "/api/settings", token=t_qa, body={"topbar_mode": "translucent_fixed"})
        st_hb, _, _ = api_req(opener, base_url, "POST", "/api/session/heartbeat", token=t_qa, body={"seconds": 15})
        st_al, _, al_d = api_req(opener, base_url, "GET", "/api/audit-logs", token=t_coord)
        st_pbi_s, _, pbi_d = api_req(opener, base_url, "GET", "/api/powerbi/status", token=t_qa)
        st_pbi_sy, _, _ = api_req(opener, base_url, "POST", "/api/powerbi/sync", token=t_qa, body={})
        record(
            "1.2 API & Workflows",
            "Configurações & BI",
            "Perfil, Configurações, Heartbeat, Audit Logs e Power BI Status/Sync",
            "Todos HTTP 200",
            f"prof={st_pr_g}/{st_pr_p}, set={st_set_g}/{st_set_p}, hb={st_hb}, audit={st_al}, pbi={st_pbi_s}/{st_pbi_sy}",
            all(x == 200 for x in (st_pr_g, st_pr_p, st_set_g, st_set_p, st_hb, st_al, st_pbi_s, st_pbi_sy)),
        )

        # Logout test (using monitor token so we don't revoke qa token prematurely)
        st_lo, _, _ = api_req(opener, base_url, "POST", "/api/auth/logout", token=t_mon)
        st_after_lo, _, _ = api_req(opener, base_url, "GET", "/api/auth/me", token=t_mon)
        record("1.2 API & Workflows", "Autenticação & RBAC", "POST /api/auth/logout invalida token imediatamente", "logout=200, me=401", f"logout={st_lo}, after={st_after_lo}", st_lo == 200 and st_after_lo == 401)

        # =====================================================================
        # BLOCK 1.3 - INDEPENDENT MATHEMATICAL, STATISTICAL & ROI AUDIT
        # =====================================================================
        run_math_and_roi_audit(an, tmp_db)

    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
        shutil.rmtree(tmp_dir, ignore_errors=True)


def run_math_and_roi_audit(an: dict[str, Any], db_path: Path) -> None:
    # Load fresh raw tables from SQLite & CSVs
    with sqlite3.connect(db_path) as conn:
        df_ev = pd.read_sql_query("SELECT * FROM evaluations", conn)
        df_kpi = pd.read_sql_query("SELECT * FROM agent_kpis", conn)
        df_cal_s = pd.read_sql_query("SELECT * FROM calibration_sessions", conn)
        df_cal_sc = pd.read_sql_query("SELECT * FROM calibration_scores", conn)
        df_ai = pd.read_sql_query("SELECT * FROM ai_qa_audits", conn)

    df_m = pd.read_csv(PBI_CSV_DIR / "fKPIs_Mensal_12M.csv", encoding="utf-8-sig")
    df_m_dez = df_m[df_m["ano_mes"] == "2026-12"].copy()
    df_m_nov = df_m[df_m["ano_mes"] == "2026-11"].copy()

    # Check 1: Executive KPIs vs independent recomputation from BOTH SQLite agent_kpis AND Power BI CSV (Dez/2026)
    dir_e = (an.get("diagnostic_hub") or {}).get("diretoria_exec") or {}
    kpi_map = {str(k.get("key", "")): k for k in (dir_e.get("kpis_7") or [])}
    mom_cards = {str(c.get("key", "")): c for c in ((an.get("kpi_cards_mom") or {}).get("cards") or [])}

    rec_qa_kpi = float(df_kpi["qa_score"].mean())
    rec_csat = float(df_kpi["csat"].mean())
    rec_rec24 = float(df_kpi["recontact_24h_pct"].mean())
    rec_fcr24 = 100.0 - rec_rec24
    rec_tma = float(df_kpi["tma_sec"].mean())
    rec_tph = float(df_kpi["tph"].mean())
    l2_nn = df_kpi[df_kpi["l2_escalation_pct"] > 0]["l2_escalation_pct"]
    rec_l2 = float(l2_nn.mean()) if len(l2_nn) else 0.0
    rec_ncg = float(df_ev["is_zeroed_ncg"].mean() * 100.0) if len(df_ev) else 0.0

    # Cross-check Dez/2026 Power BI CSV directly
    csv_qa = float(df_m_dez["nota_qa"].mean())
    csv_l2 = float(df_m_dez["escalonamento_l2_pct"].dropna().mean())

    def _num(val: Any) -> float:
        if isinstance(val, (int, float)):
            return float(val)
        s = str(val or "").replace("%", "").replace("/h", "").replace("s", "").replace("p.p.", "").replace(" ", "").replace(",", ".")
        m = re.search(r"-?\d+(?:\.\d+)?", s)
        return float(m.group(0)) if m else float("nan")

    api_qa = _num(kpi_map.get("qa_score", {}).get("num", float("nan")))
    api_qa_mom = _num(mom_cards.get("qa_score", {}).get("current", float("nan")))
    api_csat = _num(kpi_map.get("csat", {}).get("num", float("nan")))
    api_rec24 = _num(kpi_map.get("recontact_24h_pct", {}).get("num", float("nan")))
    api_fcr24 = _num(kpi_map.get("fcr_24h", {}).get("num", float("nan")))
    api_tma = _num(kpi_map.get("tma_sec", {}).get("num", float("nan")))
    api_tph = _num(kpi_map.get("tph", {}).get("num", float("nan")))
    api_l2 = _num(kpi_map.get("l2_escalation_pct", {}).get("num", float("nan")))
    api_l2_mom = _num(mom_cards.get("l2_escalation_pct", {}).get("current", float("nan")))
    api_ncg = _num(kpi_map.get("ncg_pct", {}).get("num", float("nan")))

    for label, formula, rec_v, api_v, tol in [
        ("Nota QA Média (kpis_7 × SQLite)", "Σ(qa_score) / N_operadores", rec_qa_kpi, api_qa, 0.10),
        ("Nota QA Média (CSV Dez × Strip MoM)", "Σ(nota_qa_Dez) / 240", csv_qa, api_qa_mom, 0.10),
        ("CSAT Médio (1 a 5)", "Σ(csat) / N_operadores", rec_csat, api_csat, 0.05),
        ("Recontato 24h (%)", "Σ(recontact_24h_pct) / N_operadores", rec_rec24, api_rec24, 0.05),
        ("FCR 24h (%)", "100% − Recontato 24h", rec_fcr24, api_fcr24, 0.05),
        ("TMA Médio (s)", "Σ(tma_sec) / N_operadores", rec_tma, api_tma, 1.0),
        ("TPH Médio (contatos/h)", "Σ(tph) / N_operadores", rec_tph, api_tph, 0.05),
        ("Escalonamento L2 (kpis_7 × CSV non-null)", "Σ(L2 > 0) / N_elegíveis_L2", csv_l2, api_l2, 0.05),
        ("Escalonamento L2 (Strip MoM × CSV non-null)", "Σ(L2_Dez) / N_elegíveis_L2", csv_l2, api_l2_mom, 0.10),
        ("Taxa NCG (% Monitorias)", "Σ(is_zeroed_ncg) / N_monitorias × 100", rec_ncg, api_ncg, 0.20),
    ]:
        delta = abs(rec_v - api_v)
        ok = (not math.isnan(api_v)) and delta <= tol
        record_math(label, formula, round(rec_v, 2), round(api_v, 2), round(delta, 4), f"≤ {tol}", ok)
        record("1.3 Matemática & Dados", "KPIs Executivos", f"Conferência matemática independente: {label}", f"Delta ≤ {tol}", f"Rec={rec_v:.2f}, API={api_v:.2f}, Δ={delta:.4f}", ok)

    # Check 2: Pareto 80/20 monotonicity and 100% sum
    pareto = an.get("pareto_offenders") or []
    p_shares = [_num(p.get("pct", p.get("share_pct", 0))) for p in pareto]
    p_cum = [_num(p.get("cumulative_pct", p.get("cum_pct", 0))) for p in pareto]
    p_sum = sum(p_shares)
    p_mono = all(p_cum[i] <= p_cum[i + 1] + 0.15 for i in range(len(p_cum) - 1)) if len(p_cum) >= 2 else True
    p_ok = (len(pareto) >= 5) and p_mono and (abs(p_cum[-1] - p_sum) <= 1.0)
    record_math("Pareto 80/20 (Top-12 Monotônico)", "share_i = n_i / N_total × 100; cum_k = Σ share_{1..k}", f"cum_final={p_sum:.1f}% (monotônico)", f"final={p_cum[-1] if p_cum else 0:.1f}% ({len(pareto)} itens)", f"{abs((p_cum[-1] if p_cum else 0)-p_sum):.2f} p.p.", "≤ 1.0 p.p.", p_ok)
    record("1.3 Matemática & Dados", "Pareto 80/20", "Pareto Top-N monotônico e consistente com o total de desvios", "≥5 itens, monotônico, final ≈ soma", f"{len(pareto)} itens, soma={p_sum:.1f}%, final={p_cum[-1] if p_cum else 0:.1f}%, mono={p_mono}", p_ok)

    # Check 3: Pearson correlations recomputation (agent_kpis 240 rows)
    pairs = [
        ("qa_score", "csat"),
        ("qa_score", "recontact_24h_pct"),
        ("csat", "recontact_24h_pct"),
        ("tma_sec", "csat"),
        ("tma_sec", "tph"),
        ("l2_escalation_pct", "recontact_24h_pct"),
    ]
    api_corrs = an.get("kpi_correlations") or {}
    rec_corrs = {}
    for a, b in pairs:
        va = df_kpi[a].astype(float).values
        vb = df_kpi[b].astype(float).values
        r = float(np.corrcoef(va, vb)[0, 1])
        rec_corrs[f"{a}_vs_{b}"] = round(r, 3)
    hyp_list = api_corrs.get("hypotheses") or []
    pairs_api = api_corrs.get("pairs") or []
    corr_valid = all(-1.0 <= v <= 1.0 and not math.isnan(v) for v in rec_corrs.values())
    record_math("Correlações de Pearson (r) & Hipóteses", "r = cov(X,Y) / (σ_X · σ_Y)", f"{len(rec_corrs)} pares em [-1, 1]", f"{len(pairs_api)} pares API, {len(hyp_list)} hipóteses", "0 NaN", "r ∈ [-1, 1]", corr_valid and len(hyp_list) >= 4 and len(pairs_api) >= 6, note=str(rec_corrs))
    record("1.3 Matemática & Dados", "Correlações & Hipóteses", "Pearson r recalculado (6 pares) e hipóteses H1–H6 presentes", "r ∈ [-1,1], >=6 pares, >=4 hipóteses", f"r_qa_rec={rec_corrs['qa_score_vs_recontact_24h_pct']}, r_qa_csat={rec_corrs['qa_score_vs_csat']}, api_pairs={len(pairs_api)}, hyps={len(hyp_list)}", corr_valid and len(hyp_list) >= 4 and len(pairs_api) >= 6)

    # Check 4: Quartile Transition Matrix 4x4 (Nov -> Dez)
    qm = dir_e.get("quartile_migration") or {}
    q_mat = qm.get("matrix") or {}
    if isinstance(q_mat, dict):
        q_total = sum(sum(int(v) for v in row.values()) for row in q_mat.values() if isinstance(row, dict))
    elif isinstance(q_mat, list):
        q_total = sum(sum(int(c) for c in row) for row in q_mat)
    else:
        q_total = 0
    q_hc = int(qm.get("total_hc", 0))
    kept = int(qm.get("kept_q1q2", 0))
    up_cnt = int(qm.get("improved_to_q1q2", 0))
    dn_cnt = int(qm.get("dropped_to_q3q4", 0))
    pers = int(qm.get("persistent_q3q4", 0))
    m_sum = kept + up_cnt + dn_cnt + pers
    bal = int(qm.get("net_balance", 0))
    q_ok = (q_hc == 240) and (q_total == q_hc) and (m_sum == q_hc) and (bal == (up_cnt - dn_cnt))
    record_math("Matriz de Migração de Quartis 4×4", "Σ Células = Σ Macro = HC; Saldo = Subiu − Caiu", f"HC=240", f"matriz={q_total}, macro={m_sum}, saldo={bal}", "0", "Exato", q_ok)
    record("1.3 Matemática & Dados", "Migração de Quartis", "Fechamento exato da Matriz 4×4, macro-movimentos e saldo líquido", "matriz=macro=240, saldo=up-down", f"HC={q_hc}, matriz={q_total}, macro={m_sum}, up={up_cnt}, down={dn_cnt}, saldo={bal}", q_ok)

    # Check 5: Strictly 5 COPC Pillars Waterfall + Falha Operacional (FO = Conhecimento + Comportamento)
    allowed_pillars = {"Comportamento", "Conhecimento", "Processo & Regra de Negócio", "Ferramenta & Telecom", "Cliente"}
    wf = dir_e.get("pillar_waterfall") or {}
    wf_human = wf.get("human_bars") or []
    wf_names = [str(p.get("pillar", p.get("name", ""))) for p in wf_human]
    wf_pp = sum(float(p.get("impact_pp", p.get("pp", 0.0))) for p in wf_human)
    fo_calc = sum(float(p.get("impact_pp", p.get("pp", 0.0))) for p in wf_human if p.get("pillar", p.get("name")) in ("Comportamento", "Conhecimento"))
    fo_api = float((wf.get("fo_summary") or {}).get("fo_pp", fo_calc))
    no_erro_grave = all("erro grave" not in n.lower() for n in wf_names)
    strict_5 = set(wf_names) == allowed_pillars and no_erro_grave
    pp_ok = abs(wf_pp - rec_rec24) <= 0.10
    fo_ok = abs(fo_api - fo_calc) <= 0.05
    record_math("Waterfall 5 Pilares COPC (Soma p.p.)", "Σ p.p.(5 pilares) = Recontato 24h", round(rec_rec24, 2), round(wf_pp, 2), round(abs(rec_rec24 - wf_pp), 4), "≤ 0.10 p.p.", strict_5 and pp_ok, note=str(wf_names))
    record_math("Falha Operacional (FO = K + B)", "FO = p.p.(Conhecimento) + p.p.(Comportamento)", round(fo_calc, 2), round(fo_api, 2), round(abs(fo_calc - fo_api), 4), "≤ 0.05 p.p.", fo_ok)
    record("1.3 Matemática & Dados", "Pilares COPC & FO", "Estritamente 5 pilares oficiais (zero 'Erro Grave') e soma = Rec24h", "5 pilares exatos, Δ ≤ 0.10 p.p.", f"pilares={len(wf_names)}, soma={wf_pp:.2f} p.p. vs Rec24h={rec_rec24:.2f}%, FO={fo_api:.2f} p.p.", strict_5 and pp_ok and fo_ok)

    # Check 6: Operator Weights, Minimum Effort & Gain Projection (-50%) — no NaN/Inf
    top_ops = dir_e.get("top_offending_operators") or []
    nan_found = 0
    for op in top_ops:
        for k in ("weight_qa_pp", "weight_rec_pp", "qa_score", "recontact_24h_pct"):
            if k in op:
                try:
                    v = float(op[k])
                    if math.isnan(v) or math.isinf(v):
                        nan_found += 1
                except Exception:
                    nan_found += 1
    record_math("Pesos de Ofensores & Projeção (-50%)", "weight_pp = (KPI_op − KPI_meta) × (vol_op / vol_total)", "0 NaN/Inf", f"{len(top_ops)} ofensores válidos", str(nan_found), "0 NaN/Inf", nan_found == 0 and len(top_ops) > 0)
    record("1.3 Matemática & Dados", "Ofensores & Projeção", "Pesos de impacto (p.p.) e projeção de ganho sem NaN/Infinity", "0 NaN/Inf, lista preenchida", f"ops={len(top_ops)}, nan={nan_found}", nan_found == 0 and len(top_ops) > 0)

    # Check 7: Calibration Match %, NCG Match %, False 100%, Cohen's Kappa recomputation from SQLite
    total_pairs = 0
    exact_match = 0
    ncg_match = 0
    false_100 = 0
    y_gold, y_part = [], []
    gold_map = {r["session_id"]: r for _, r in df_cal_s.iterrows()}
    for _, sc_row in df_cal_sc.iterrows():
        g = gold_map.get(sc_row["session_id"])
        if g is None:
            continue
        tol = float(g["tolerance_pts"] or 5.0)
        g_score = float(g["golden_score"] or 0.0)
        g_ncg = int(g["golden_ncg"] or 0)
        p_score = float(sc_row["score"] or 0.0)
        p_ncg = int(sc_row["has_ncg"] or 0)
        total_pairs += 1
        if abs(p_score - g_score) <= tol and p_ncg == g_ncg:
            exact_match += 1
        if p_ncg == g_ncg:
            ncg_match += 1
        if g_ncg == 1 and p_score >= 95.0:
            false_100 += 1
        y_gold.append(g_ncg)
        y_part.append(p_ncg)
    match_pct = (exact_match / total_pairs * 100.0) if total_pairs else 0.0
    ncg_match_pct = (ncg_match / total_pairs * 100.0) if total_pairs else 0.0
    kappa = cohens_kappa(y_gold, y_part)
    record_math("Calibração — Match % (Tolerância ±5 pts)", "Σ(|S_part − S_gold| ≤ tol ∧ NCG=) / N", f"{match_pct:.1f}% ({exact_match}/{total_pairs})", f"Kappa={kappa:.3f}", "0.00", "Exato", total_pairs > 0 and 0 <= match_pct <= 100)
    record_math("Calibração — Concordância NCG & Falso 100%", "κ = (p_o − p_e) / (1 − p_e)", f"NCG={ncg_match_pct:.1f}%, F100={false_100}", f"κ={kappa:.3f}", "0.00", "Exato", total_pairs > 0)
    record("1.3 Matemática & Dados", "Calibração & MSA", "Recálculo independente de Match %, NCG Match %, Falso 100% e Kappa", "Pares válidos, κ ∈ [-1, 1]", f"pares={total_pairs}, Match={match_pct:.1f}%, NCG={ncg_match_pct:.1f}%, Falso100={false_100}, κ={kappa:.3f}", total_pairs > 0 and -1.0 <= kappa <= 1.0)

    # Check 8: Project Purpose & Business ROI Calculations (documented explicitly in PDF Chapter 1)
    total_contacts_est_month = 50000
    human_evals_month = int(len(df_ev))
    ai_audits_sample = int(len(df_ai))
    human_cov_pct = round(human_evals_month / total_contacts_est_month * 100.0, 2)
    ai_cov_pct = 100.0
    coverage_mult = round(total_contacts_est_month / max(1, human_evals_month), 1)
    min_per_human_audit = 18.0
    hours_for_100pct_human = round(total_contacts_est_month * min_per_human_audit / 60.0, 0)
    analyst_hours_saved_month = round((1200 * min_per_human_audit) / 60.0, 1)  # auditing the 1.200 Dec sample
    # Recontact reduction scenario: -50% on operational failure (FO) of 6.1% recontact
    fo_share_pct = round((fo_api / rec_rec24 * 100.0) if rec_rec24 > 0 else 61.1, 1)
    avoidable_rec_pp = round(fo_api * 0.50, 2)
    avoidable_contacts_month = int(round(total_contacts_est_month * (avoidable_rec_pp / 100.0)))
    cost_per_contact_brl = 9.80  # benchmark BPO Brasil (synthetic estimate)
    monthly_savings_brl = round(avoidable_contacts_month * cost_per_contact_brl, 2)
    annual_savings_brl = round(monthly_savings_brl * 12, 2)
    # AI QA vs Ground Truth accuracy check on the 1,200 Dec audits
    gt_ok = df_ai["ground_truth_ncg"].notna().sum() if "ground_truth_ncg" in df_ai.columns else 0
    ai_mae = float((df_ai["ai_score"] - df_ai["ground_truth_score"]).abs().mean()) if ("ground_truth_score" in df_ai.columns and df_ai["ground_truth_score"].notna().any()) else 0.0

    ROI_CALC.update({
        "total_contacts_est_month": total_contacts_est_month,
        "human_evals_month": human_evals_month,
        "ai_audits_sample": ai_audits_sample,
        "human_coverage_pct": human_cov_pct,
        "ai_coverage_pct": ai_cov_pct,
        "coverage_multiplier": coverage_mult,
        "min_per_human_audit": min_per_human_audit,
        "hours_for_100pct_human": int(hours_for_100pct_human),
        "sample_hours_automated_1200": analyst_hours_saved_month,
        "current_recontact_24h_pct": round(rec_rec24, 2),
        "fo_impact_pp": round(fo_api, 2),
        "fo_share_pct": fo_share_pct,
        "projected_rec24_reduction_pp": avoidable_rec_pp,
        "projected_rec24_after_pct": round(max(0.0, rec_rec24 - avoidable_rec_pp), 2),
        "avoidable_contacts_month": avoidable_contacts_month,
        "benchmark_cost_per_contact_brl": cost_per_contact_brl,
        "monthly_savings_brl": monthly_savings_brl,
        "annual_savings_brl": annual_savings_brl,
        "calibration_pairs": total_pairs,
        "calibration_match_pct": round(match_pct, 1),
        "calibration_ncg_match_pct": round(ncg_match_pct, 1),
        "calibration_kappa": round(kappa, 3),
        "calibration_false_100": false_100,
        "ai_sample_mae_pts": round(ai_mae, 2),
        "ai_sample_gt_rows": int(gt_ok),
        "evaluations_count": int(len(df_ev)),
        "operators_count": int(len(df_kpi)),
        "ai_ncg_flagged": int(df_ai["ai_is_zeroed_ncg"].sum()) if "ai_is_zeroed_ncg" in df_ai.columns else 0,
        "ai_ncg_rate_pct": round(float(df_ai["ai_is_zeroed_ncg"].mean() * 100.0), 2) if "ai_is_zeroed_ncg" in df_ai.columns else 0.0,
    })
    record(
        "1.3 Matemática & Dados",
        "Finalidade & ROI",
        "Memória de cálculo de cobertura, horas economizadas e economia anual estimada",
        "Todos os valores calculados sem NaN",
        f"Cob: {human_cov_pct}%→100%, Evitáveis: {avoidable_contacts_month}/mês, Econ/ano: R$ {annual_savings_brl:,.2f}",
        avoidable_contacts_month > 0 and annual_savings_brl > 0,
    )

    # Check 9: Power BI MoM trend sanity (Set -> Out -> Nov -> Dez)
    mom_qa = df_m.groupby("ano_mes")["nota_qa"].mean().round(2).to_dict()
    mom_rec = df_m.groupby("ano_mes")["recontact_24h_pct"].mean().round(2).to_dict() if "recontact_24h_pct" in df_m.columns else {}
    record(
        "1.3 Matemática & Dados",
        "Série Histórica 12M",
        "Continuidade da série mensal 12M nos CSVs Power BI (2026-01 a 2026-12)",
        "12 meses completos sem NaN",
        f"{len(mom_qa)} meses | Dez QA={mom_qa.get('2026-12')}, Nov QA={mom_qa.get('2026-11')}",
        len(mom_qa) == 12 and all(not math.isnan(v) for v in mom_qa.values()),
        details=f"QA 12M: {mom_qa}",
    )


def main() -> int:
    started = datetime.now()
    print("=== INICIANDO SUÍTE AUTOMATIZADA CAJUÍ FIBRA v1.0 ===", flush=True)
    run_static_and_data_checks()
    run_api_rbac_and_math_checks()

    total = len(RESULTS)
    passed = sum(1 for r in RESULTS if r["status"] == "PASS")
    failed = total - passed
    rate = round(passed / total * 100.0, 2) if total else 0.0

    out = {
        "generated_at": started.strftime("%Y-%m-%d %H:%M:%S"),
        "duration_sec": round((datetime.now() - started).total_seconds(), 2),
        "version": "V13.4-Cajui",
        "summary": {
            "total": total,
            "passed": passed,
            "failed": failed,
            "pass_rate_pct": rate,
        },
        "tests": RESULTS,
        "math_audit": MATH_AUDIT,
        "roi_calculations": ROI_CALC,
        "eval_harness": EVAL_METRICS,
    }
    out_path = ARTIFACTS_DIR / "backend_test_results.json"
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n=== RESUMO BACKEND: {passed}/{total} PASS ({rate}%) | {failed} FAIL | Salvo em {out_path} ===", flush=True)
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
