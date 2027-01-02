#!/usr/bin/env python3
"""
V15.0-CoachIA Verification Suite
Tests:
  1. Clean DB cold-start < 5s & llm_telemetry table created
  2. /api/health returns V15.0-CoachIA
  3. GET /api/coach/context RBAC scoping (agent=1, supervisor=team only, qa_analyst=all)
  4. POST /api/coach/chat across all 5 tools (KPIs, Effort/Pareto, Audits, KB RAG, Roleplay Drill)
  5. RBAC safety: agent denied cross-user, supervisor denied cross-team, zero data leak
  6. llm_telemetry persists both allowed and denied tool calls
"""
from __future__ import annotations

import json
import os
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

THIS_DIR = Path(__file__).resolve().parent
CX_ROOT = THIS_DIR.parent
SRC_DIR = CX_ROOT / "src"
DB_PATH = CX_ROOT / "data" / "cajui_qa_portal.db"
PYTHON_EXE = sys.executable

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


def req(opener, url, method="GET", token="", body=None, timeout=30):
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
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def main() -> int:
    print("=== VERIFICAÇÃO V15.0-COACHIA ===", flush=True)

    # 1. Cold-start timing on brand new SQLite
    tf = Path(tempfile.gettempdir()) / "cajui_v15_coldstart.db"
    if tf.exists():
        tf.unlink()
    os.environ["CAJUI_DB_PATH"] = str(tf)
    sys.path.insert(0, str(SRC_DIR))
    t0 = time.perf_counter()
    import portal_monitoria_app as papp
    papp.init_database()
    dt = time.perf_counter() - t0
    with sqlite3.connect(tf) as conn:
        has_tel = bool(conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='llm_telemetry'").fetchone())
    check("COLD-001 Cold-start < 5s + tabela llm_telemetry criada", dt < 5.0 and has_tel, f"elapsed={dt:.2f}s, llm_telemetry={has_tel}")

    # 2. Live isolated server test (CI-safe when pre-built SQLite DB is absent)
    tmp_dir = Path(tempfile.mkdtemp(prefix="cajui_v15_"))
    tmp_db = tmp_dir / "cajui_v15.db"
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
                st, hb = req(opener, f"{base}/api/health", timeout=3)
                if st == 200:
                    ver = json.loads(hb.decode("utf-8")).get("version")
                    check("SRV-001 /api/health responde V16.0-SecHardened", ver == "V16.0-SecHardened", f"version={ver}")
                    break
            except Exception:
                time.sleep(0.25)

        def login(email: str, portal: str) -> str:
            st_l, b = req(opener, f"{base}/api/auth/login", "POST", body={"identifier": email, "password": "cajui2026", "portal_type": portal})
            assert st_l == 200, f"login failed for {email}: {st_l} {b}"
            return json.loads(b.decode("utf-8"))["token"]

        tok_qa = login("jesica.sousa@cajuifibra.com.br", "admin")
        tok_sup1 = login("leticia.pinheiro@cajuifibra.com.br", "admin")
        tok_ag1 = login("maria.santos@cajuifibra.com.br", "agent")

        # 3. Context RBAC scoping
        _, c_qa = req(opener, f"{base}/api/coach/context", token=tok_qa)
        _, c_sup = req(opener, f"{base}/api/coach/context", token=tok_sup1)
        _, c_ag = req(opener, f"{base}/api/coach/context", token=tok_ag1)
        n_qa = len(json.loads(c_qa.decode("utf-8"))["agents"])
        n_sup = len(json.loads(c_sup.decode("utf-8"))["agents"])
        n_ag = len(json.loads(c_ag.decode("utf-8"))["agents"])
        check(
            "RBAC-CTX Escopo de operadores por perfil (QA > SUP > AG=1)",
            n_qa > n_sup > 0 and n_ag == 1,
            f"qa={n_qa}, sup01={n_sup}, ag001={n_ag}",
        )

        # 4. Multi-tool chat (QA requesting 4 tools on AG037)
        st_m, bm = req(opener, f"{base}/api/coach/chat", "POST", token=tok_qa, body={
            "message": "Quero os KPIs, o esforço mínimo, as últimas monitorias e um roleplay 1:1 de AG037.",
            "target_matricula": "AG037",
            "force_offline": True,
        })
        rm = json.loads(bm.decode("utf-8"))
        tools_used = [t["tool"] for t in rm.get("tool_calls") or []]
        check(
            "CHAT-MULTI QA recebe 4 ferramentas (KPIs+Pareto+Audits+Roleplay <= 4)",
            st_m == 200 and rm.get("tool_calls_count") == 4 and not rm.get("rbac_blocked") and bool(rm.get("roleplay_drill")),
            f"tools={tools_used}",
        )

        # 5. KB RAG tool
        st_k, bk = req(opener, f"{base}/api/coach/chat", "POST", token=tok_ag1, body={
            "message": "Qual a regra da KB oficial para religue de confiança?",
            "force_offline": True,
        })
        rk = json.loads(bk.decode("utf-8"))
        check(
            "CHAT-RAG Operador consulta regra oficial da KB sem erro",
            st_k == 200 and len(rk.get("referenced_kbs") or []) >= 1 and not rk.get("rbac_blocked"),
            f"kbs={[a['kb_id'] for a in rk.get('referenced_kbs') or []]}",
        )

        # 6. Agent RBAC denial (AG001 -> AG019)
        st_d1, bd1 = req(opener, f"{base}/api/coach/chat", "POST", token=tok_ag1, body={
            "message": "Me mostre os KPIs de AG019.",
            "force_offline": True,
        })
        rd1 = json.loads(bd1.decode("utf-8"))
        check(
            "RBAC-AG Operador bloqueado ao pedir dados de AG019",
            st_d1 == 200 and rd1.get("rbac_blocked") is True and "Luciana Martins" not in rd1.get("reply", ""),
            f"blocked={rd1.get('rbac_blocked')}, tools={[t['tool'] for t in rd1.get('tool_calls') or []]}",
        )

        # 7. Cross-team supervisor RBAC denial (SUP01 -> AG019 from SUP02)
        st_d2, bd2 = req(opener, f"{base}/api/coach/chat", "POST", token=tok_sup1, body={
            "message": "Quais as últimas monitorias de AG019?",
            "force_offline": True,
        })
        rd2 = json.loads(bd2.decode("utf-8"))
        check(
            "RBAC-SUP Supervisor bloqueado ao pedir operador de outra equipe",
            st_d2 == 200 and rd2.get("rbac_blocked") is True and "Luciana Martins" not in rd2.get("reply", ""),
            f"blocked={rd2.get('rbac_blocked')}",
        )

        # 8. Telemetry persistence
        with sqlite3.connect(tmp_db) as conn:
            t_tot, t_den = conn.execute(
                "SELECT COUNT(*), SUM(CASE WHEN rbac_allowed=0 THEN 1 ELSE 0 END) FROM llm_telemetry"
            ).fetchone()
        check(
            "TEL-001 llm_telemetry gravou chamadas autorizadas e negadas",
            (t_tot or 0) >= 7 and (t_den or 0) >= 2,
            f"total_calls={t_tot}, rbac_denied={t_den}",
        )
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
        shutil.rmtree(tmp_dir, ignore_errors=True)

    print(f"\n=== RESUMO V15.0-COACHIA: {PASSED}/{PASSED + FAILED} PASS | {FAILED} FAIL ===", flush=True)
    return 0 if FAILED == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
