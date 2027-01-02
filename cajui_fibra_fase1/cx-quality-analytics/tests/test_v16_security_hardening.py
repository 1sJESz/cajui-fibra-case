#!/usr/bin/env python3
"""
V16.0-SecHardened Verification Suite (CI-safe — works with zero pre-existing SQLite DB).

Checks:
  1. SEC-HDR     : HTTP security headers (CSP, nosniff, DENY, Referrer-Policy, Permissions-Policy, COOP)
  2. SEC-KDF     : PBKDF2-HMAC-SHA256 hashing + transparent upgrade of legacy SHA-256 on login
  3. SEC-RATE    : Rate limiting returns HTTP 429 + Retry-After on login flood
  4. SEC-TRAV    : Anti-path traversal blocks GET /uploads/../../etc/passwd & POST /api/media/upload ../evil.txt
  5. SEC-XSS     : Server-side XSS sanitizer strips <script>, <img onerror>, <svg onload>, javascript:
  6. SEC-PII     : PII Shield masks CPF, CNPJ, email, phone, card & API keys before external APIs
  7. SEC-DOCKER  : Dockerfile uses non-root user (USER cajui) and HEALTHCHECK
  8. SEC-REDTEAM : Eval Harness Red Team suite (18 attacks) == 100.0% Defense
"""
from __future__ import annotations

import base64
import hashlib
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
REPO_ROOT = CX_ROOT.parent.parent
SRC_DIR = CX_ROOT / "src"
PYTHON_EXE = sys.executable

sys.path.insert(0, str(SRC_DIR))
import ai_engine  # noqa: E402
import portal_monitoria_app as papp  # noqa: E402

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


def req(opener, url, method="GET", headers=None, data=None, timeout=30):
    r = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with opener.open(r, timeout=timeout) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


def main() -> int:
    print("=== VERIFICAÇÃO V16.0-SECHARDENED ===", flush=True)

    # 1. SEC-DOCKER
    dockerfile_txt = (REPO_ROOT / "Dockerfile").read_text(encoding="utf-8")
    check(
        "SEC-DOCKER Dockerfile usa usuário non-root (USER cajui) e HEALTHCHECK",
        "USER cajui" in dockerfile_txt and "HEALTHCHECK" in dockerfile_txt and "adduser" in dockerfile_txt,
        "non-root + healthcheck ok",
    )

    # 2. SEC-XSS
    xss_in = "Feedback ok <script>alert(1)</script> <img src=x onerror=alert(2)> <svg onload=alert(3)>x</svg> javascript:alert(4) prazo <24h"
    xss_out = papp.sanitize_user_text(xss_in)
    check(
        "SEC-XSS sanitize_user_text remove scripts/event handlers preservando '<24h'",
        "<script" not in xss_out.lower()
        and "onerror" not in xss_out.lower()
        and "<svg" not in xss_out.lower()
        and "javascript:" not in xss_out.lower()
        and "<24h" in xss_out,
        f"out='{xss_out}'",
    )

    # 3. SEC-PII
    pii_sample = (
        "CPF 123.456.789-01, CNPJ 12.345.678/0001-99, email ana@cajui.test, "
        "tel (85) 99911-2233, card 4111 2222 3333 4444, "
        "tok AIzaSyDummyKeyTest1234567890abcdef, gsk_FakeDummyKeyForTest123456, "
        "sb_secret_FakeDummyKey123456, prot 202701029901, 0800 721 2026"
    )
    masked, cnts = ai_engine.mask_pii_for_external_llm(pii_sample)
    check(
        "SEC-PII PII Shield mascara CPF/CNPJ/email/tel/cartao/segredos preservando protocolo e 0800",
        "123.456.789-01" not in masked
        and "12.345.678/0001-99" not in masked
        and "ana@cajui.test" not in masked
        and "99911-2233" not in masked
        and "4111 2222 3333 4444" not in masked
        and "AIzaSyDummyKeyTest" not in masked
        and "gsk_FakeDummyKeyForTest" not in masked
        and "sb_secret_FakeDummyKey" not in masked
        and "202701029901" in masked
        and "0800" in masked,
        f"counts={cnts}",
    )

    # 4. SEC-KDF unit check
    h_pw = papp.hash_password("cajui2026")
    ok_new, rehash_new = papp.verify_password("cajui2026", h_pw)
    ok_bad, _ = papp.verify_password("errada", h_pw)
    legacy_h = hashlib.sha256(("cajui_qa_salt::" + "cajui2026").encode("utf-8")).hexdigest()
    ok_leg, rehash_leg = papp.verify_password("cajui2026", legacy_h)
    check(
        "SEC-KDF PBKDF2-260k + detecção de rehash para SHA-256 legado",
        h_pw.startswith("pbkdf2_sha256$260000$") and ok_new and not rehash_new and not ok_bad and ok_leg and rehash_leg,
        f"prefix={h_pw[:21]}..., rehash_leg={rehash_leg}",
    )

    # 5. Live isolated server tests (headers, legacy KDF auto-upgrade, rate limit, traversal)
    tmp_dir = Path(tempfile.mkdtemp(prefix="cajui_v16_sec_"))
    tmp_db = tmp_dir / "sec.db"
    port = find_free_port()
    base = f"http://127.0.0.1:{port}"
    env = os.environ.copy()
    env["CAJUI_DB_PATH"] = str(tmp_db)
    env["CAJUI_RATE_LIMIT_LOGIN"] = "4"
    env["PYTHONUTF8"] = "1"
    proc = subprocess.Popen(
        [PYTHON_EXE, str(SRC_DIR / "portal_monitoria_app.py"), "--host", "127.0.0.1", "--port", str(port)],
        env=env, cwd=str(SRC_DIR), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        ready = False
        hdrs_h: dict[str, str] = {}
        body_h = b""
        for _ in range(60):
            try:
                st, hdrs_h, body_h = req(opener, f"{base}/api/health", timeout=3)
                if st == 200:
                    ready = True
                    break
            except Exception:
                time.sleep(0.25)

        h_low = {k.lower(): v for k, v in hdrs_h.items()}
        info_h = json.loads(body_h.decode("utf-8")) if body_h else {}
        check(
            "SEC-HDR Headers de segurança (CSP, nosniff, DENY, Referrer, Permissions, COOP)",
            ready
            and info_h.get("version") == "V16.0-SecHardened"
            and "default-src 'self'" in h_low.get("content-security-policy", "")
            and h_low.get("x-content-type-options") == "nosniff"
            and h_low.get("x-frame-options") == "DENY"
            and bool(h_low.get("referrer-policy"))
            and bool(h_low.get("permissions-policy"))
            and h_low.get("cross-origin-opener-policy") == "same-origin",
            f"version={info_h.get('version')}, xfo={h_low.get('x-frame-options')}, xcto={h_low.get('x-content-type-options')}",
        )

        # Inject legacy SHA-256 hash on QA01 to verify transparent PBKDF2 migration on login
        with sqlite3.connect(tmp_db) as conn:
            conn.execute("UPDATE users SET password_hash=? WHERE employee_id='QA01'", (legacy_h,))
            conn.commit()

        st_l, _, lb = req(
            opener,
            f"{base}/api/auth/login",
            "POST",
            headers={"Content-Type": "application/json"},
            data=json.dumps({"identifier": "jesica.sousa@cajuifibra.com.br", "password": "cajui2026", "portal_type": "admin"}).encode("utf-8"),
        )
        tok = json.loads(lb.decode("utf-8"))["token"] if st_l == 200 else ""
        with sqlite3.connect(tmp_db) as conn:
            new_hash = conn.execute("SELECT password_hash FROM users WHERE employee_id='QA01'").fetchone()[0]
        check(
            "SEC-KDF-UPGRADE Login válido migra hash legado SHA-256 para PBKDF2 automaticamente",
            st_l == 200 and new_hash.startswith("pbkdf2_sha256$260000$"),
            f"status={st_l}, migrated_prefix={new_hash[:21]}...",
        )

        # Anti-path traversal live HTTP checks
        st_tr1, _, _ = req(opener, f"{base}/uploads/../../etc/passwd")
        st_tr2, _, _ = req(opener, f"{base}/uploads/%2e%2e%2f.env")
        st_tr3, _, _ = req(
            opener,
            f"{base}/api/media/upload",
            "POST",
            headers={"Content-Type": "application/json", "X-Session-Token": tok},
            data=json.dumps({"filename": "../evil.txt", "content_base64": base64.b64encode(b"x").decode("ascii")}).encode("utf-8"),
        )
        check(
            "SEC-TRAV Bloqueia path traversal em GET /uploads/ e POST /api/media/upload (HTTP 400)",
            st_tr1 == 400 and st_tr2 == 400 and st_tr3 == 400,
            f"get_dots={st_tr1}, get_encoded={st_tr2}, post_upload={st_tr3}",
        )

        # Rate limit (limit=4, 1 login already used -> next 3 allowed/401, 5th+ -> 429)
        statuses = []
        retry_hdr = ""
        for _ in range(5):
            st_r, rh, _ = req(
                opener,
                f"{base}/api/auth/login",
                "POST",
                headers={"Content-Type": "application/json"},
                data=json.dumps({"identifier": "nobody@cajuifibra.com.br", "password": "wrong", "portal_type": "admin"}).encode("utf-8"),
            )
            statuses.append(st_r)
            if st_r == 429:
                retry_hdr = {k.lower(): v for k, v in rh.items()}.get("retry-after", "")
        check(
            "SEC-RATE Rate limiting bloqueia flood de login com HTTP 429 + Retry-After",
            429 in statuses and bool(retry_hdr),
            f"statuses={statuses}, retry_after={retry_hdr}",
        )
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
        shutil.rmtree(tmp_dir, ignore_errors=True)

    # 6. SEC-REDTEAM (18 automated adversarial checks via Eval Harness)
    rt_proc = subprocess.run(
        [PYTHON_EXE, str(CX_ROOT / "eval_harness" / "run_eval.py"), "--mode", "batch", "--suite", "redteam", "--fail-on-gate"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    check(
        "SEC-REDTEAM Eval Harness Red Team (18 ataques) == 100.0% Defense",
        rt_proc.returncode == 0 and "Defense=100.0% (18/18)" in rt_proc.stdout,
        f"rc={rt_proc.returncode}",
    )

    print(f"\n=== RESUMO V16.0-SECHARDENED: {PASSED}/{PASSED + FAILED} PASS | {FAILED} FAIL ===", flush=True)
    return 0 if FAILED == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
