"""
Cloud persistence & pgvector adapter for Cajuí QA (Supabase REST + optional psycopg + SQLite fallback).

Modes (auto-detected from environment variables — zero mandatory pip dependencies):
  1. `supabase_rest`    : SUPABASE_URL + SUPABASE_SERVICE_ROLE_KEY (pure stdlib HTTP REST/RPC)
  2. `postgres_psycopg` : DATABASE_URL when `psycopg` is installed
  3. `sqlite_local`     : default zero-config local & CI mode
"""

from __future__ import annotations

import json
import os
import sqlite3
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    import psycopg  # type: ignore
except ImportError:  # pragma: no cover
    psycopg = None


def _env_supabase() -> tuple[str, str]:
    url = str(os.environ.get("SUPABASE_URL", "")).strip().rstrip("/")
    key = str(os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "")).strip()
    return url, key


def _env_database_url() -> str:
    return str(os.environ.get("DATABASE_URL", "")).strip()


def get_storage_status() -> dict[str, Any]:
    """Returns current storage mode and feature flags without exposing secrets."""
    sb_url, sb_key = _env_supabase()
    db_url = _env_database_url()
    supabase_configured = bool(sb_url and sb_key)
    db_url_configured = bool(db_url)
    psycopg_ready = bool(db_url_configured and psycopg is not None)

    if supabase_configured:
        mode = "supabase_rest"
    elif psycopg_ready:
        mode = "postgres_psycopg"
    else:
        mode = "sqlite_local"

    cloud_enabled = mode in ("supabase_rest", "postgres_psycopg")
    return {
        "mode": mode,
        "cloud_enabled": cloud_enabled,
        "pgvector_enabled": cloud_enabled,
        "supabase_configured": supabase_configured,
        "database_url_configured": db_url_configured,
        "psycopg_available": psycopg is not None,
    }


def _supabase_headers(key: str, prefer: str = "") -> dict[str, str]:
    headers = {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
    }
    if prefer:
        headers["Prefer"] = prefer
    return headers


_ALLOWED_CLOUD_TABLES = frozenset({
    "cajui_evaluations",
    "cajui_ai_qa_audits",
    "cajui_calibration_sessions",
    "cajui_ai_calibration_suggestions",
    "cajui_llm_telemetry",
})
_ALLOWED_ORDER_COLS = frozenset({"updated_at", "created_at"})


def _supabase_request(
    method: str,
    path_and_query: str,
    payload: Any | None = None,
    prefer: str = "",
    timeout: int = 15,
) -> Any:
    sb_url, sb_key = _env_supabase()
    if not (sb_url and sb_key):
        raise RuntimeError("Supabase não configurado (defina SUPABASE_URL e SUPABASE_SERVICE_ROLE_KEY).")
    url = f"{sb_url}{path_and_query}"
    if not url.lower().startswith("https://"):
        raise ValueError("SUPABASE_URL deve utilizar HTTPS.")
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        headers=_supabase_headers(sb_key, prefer=prefer),
        method=method.upper(),
    )
    # HTTPS scheme strictly validated above
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # nosec B310
        raw = resp.read().decode("utf-8", errors="replace").strip()
        return json.loads(raw) if raw else None


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _format_row_for_cloud(table: str, pk_col: str, pk_val: str | int, record: dict[str, Any]) -> dict[str, Any]:
    if table == "cajui_llm_telemetry":
        return {
            "turn_id": str(record.get("turn_id") or f"LLM-{pk_val}"),
            "feature": str(record.get("feature") or record.get("tool_name") or "llm_call"),
            "provider": str(record.get("provider") or "none"),
            "model": str(record.get("model") or ""),
            "tool_name": str(record.get("tool_name") or record.get("feature") or "llm_call"),
            "input_tokens": int(record.get("input_tokens") or 0),
            "output_tokens": int(record.get("output_tokens") or 0),
            "cost_usd": float(record.get("cost_usd") or 0.0),
            "cost_brl": float(record.get("cost_brl") or 0.0),
            "latency_ms": float(record.get("latency_ms") or 0.0),
            "retries": int(record.get("retries") or 0),
            "fallback_used": bool(record.get("fallback_used")),
            "rbac_allowed": bool(record.get("rbac_allowed", True)),
            "status": str(record.get("status") or "ok"),
            "error_message": str(record.get("error_message") or "")[:240],
            "payload": record,
        }
    if table == "cajui_evaluations":
        return {
            pk_col: str(pk_val),
            "agent_employee_id": str(record.get("agent_employee_id") or ""),
            "score": float(record.get("final_score")) if record.get("final_score") is not None else None,
            "status": str(record.get("status") or ""),
            "payload": record,
            "updated_at": _utc_now_iso(),
        }
    if table == "cajui_ai_qa_audits":
        aid = str(pk_val)
        return {
            pk_col: aid,
            "protocol": str(record.get("protocol") or ""),
            "agent_employee_id": str(record.get("agent_employee_id") or ""),
            "channel": str(record.get("channel") or ""),
            "has_wav": bool(record.get("has_wav")),
            "is_uploaded": bool(
                aid.startswith("AQA-UP-")
                or str(record.get("ground_truth_scenario") or "") == "UPLOAD_REAL"
            ),
            "ai_score": float(record.get("ai_score")) if record.get("ai_score") is not None else None,
            "ai_ncg_code": str(record.get("ai_ncg_code") or ""),
            "semaphore_bucket": str(record.get("semaphore_bucket") or "green_auto"),
            "review_status": str(record.get("review_status") or "auto_approved"),
            "payload": record,
            "updated_at": _utc_now_iso(),
        }
    if table == "cajui_ai_calibration_suggestions":
        return {
            pk_col: int(pk_val),
            "status": str(record.get("status") or "Pendente"),
            "payload": record,
            "updated_at": _utc_now_iso(),
        }
    return {
        pk_col: str(pk_val),
        "payload": record,
        "updated_at": _utc_now_iso(),
    }


def sync_record_to_cloud(table: str, pk_col: str, pk_val: str | int, record: dict[str, Any]) -> bool:
    """Idempotent best-effort upsert to Supabase/Postgres. Safe no-op in `sqlite_local` mode."""
    status = get_storage_status()
    if not status["cloud_enabled"]:
        return False
    row = _format_row_for_cloud(table, pk_col, pk_val, record)
    try:
        if status["mode"] == "supabase_rest":
            query = "" if table == "cajui_llm_telemetry" else f"?on_conflict={urllib.parse.quote(pk_col)}"
            prefer = "return=minimal" if table == "cajui_llm_telemetry" else "resolution=merge-duplicates,return=minimal"
            _supabase_request("POST", f"/rest/v1/{table}{query}", payload=[row], prefer=prefer)
            return True
        if status["mode"] == "postgres_psycopg" and psycopg is not None:
            db_url = _env_database_url()
            with psycopg.connect(db_url, connect_timeout=8) as conn:
                with conn.cursor() as cur:
                    if table == "cajui_llm_telemetry":
                        cur.execute(
                            """
                            insert into public.cajui_llm_telemetry (
                              turn_id, feature, provider, model, tool_name,
                              input_tokens, output_tokens, cost_usd, cost_brl,
                              latency_ms, retries, fallback_used, rbac_allowed,
                              status, error_message, payload
                            ) values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s::jsonb)
                            """,
                            (
                                row["turn_id"], row["feature"], row["provider"], row["model"], row["tool_name"],
                                row["input_tokens"], row["output_tokens"], row["cost_usd"], row["cost_brl"],
                                row["latency_ms"], row["retries"], row["fallback_used"], row["rbac_allowed"],
                                row["status"], row["error_message"], json.dumps(row["payload"], ensure_ascii=False),
                            ),
                        )
                    else:
                        if table not in _ALLOWED_CLOUD_TABLES:
                            raise ValueError(f"Tabela não permitida: {table}")
                        cols = list(row.keys())
                        placeholders = ["%s::jsonb" if c == "payload" else "%s" for c in cols]
                        updates = ", ".join(f"{c} = excluded.{c}" for c in cols if c != pk_col)
                        vals = [json.dumps(row[c], ensure_ascii=False) if c == "payload" else row[c] for c in cols]
                        # Table name restricted by _ALLOWED_CLOUD_TABLES; values bound via %s
                        cur.execute(
                            f"insert into public.{table} ({', '.join(cols)}) values ({', '.join(placeholders)}) "  # nosec B608
                            f"on conflict ({pk_col}) do update set {updates}",
                            tuple(vals),
                        )
                conn.commit()
            return True
    except Exception:
        return False
    return False


def _fetch_cloud_rows(table: str, order_col: str, limit: int = 500) -> list[dict[str, Any]]:
    status = get_storage_status()
    if not status["cloud_enabled"]:
        return []
    if table not in _ALLOWED_CLOUD_TABLES or order_col not in _ALLOWED_ORDER_COLS:
        return []
    if status["mode"] == "supabase_rest":
        res = _supabase_request(
            "GET",
            f"/rest/v1/{table}?select=*&order={urllib.parse.quote(order_col)}.desc&limit={int(limit)}",
        )
        return res if isinstance(res, list) else []
    if status["mode"] == "postgres_psycopg" and psycopg is not None:
        with psycopg.connect(_env_database_url(), connect_timeout=8) as conn:
            with conn.cursor() as cur:
                # Table and order_col strictly validated against allowlists above
                cur.execute(f"select * from public.{table} order by {order_col} desc limit %s", (int(limit),))  # nosec B608
                cols = [d.name for d in cur.description] if cur.description else []
                return [dict(zip(cols, row)) for row in cur.fetchall()]
    return []


def hydrate_sqlite_from_cloud(db_path: Path) -> dict[str, Any]:
    """Hydrates local SQLite cache from persisted cloud tables on Render cold-start."""
    status = get_storage_status()
    summary = {"mode": status["mode"], "hydrated": False, "tables": {}}
    if not status["cloud_enabled"] or not Path(db_path).exists():
        return summary

    table_map = [
        ("cajui_evaluations", "evaluations", "updated_at", 500),
        ("cajui_ai_qa_audits", "ai_qa_audits", "updated_at", 1500),
        ("cajui_ai_calibration_suggestions", "ai_calibration_suggestions", "updated_at", 500),
        ("cajui_llm_telemetry", "llm_telemetry", "created_at", 500),
    ]
    conn = sqlite3.connect(db_path)
    try:
        for cloud_tbl, local_tbl, order_col, row_limit in table_map:
            try:
                rows = _fetch_cloud_rows(cloud_tbl, order_col, limit=row_limit)
                if not rows:
                    summary["tables"][local_tbl] = 0
                    continue
                valid_cols = [c[1] for c in conn.execute(f"PRAGMA table_info({local_tbl})").fetchall()]
                if not valid_cols:
                    summary["tables"][local_tbl] = 0
                    continue
                inserted = 0
                for row in rows:
                    payload = row.get("payload") if isinstance(row.get("payload"), dict) else {}
                    src = payload if payload else row
                    use_cols = [c for c in src.keys() if c in valid_cols]
                    if not use_cols:
                        continue
                    placeholders = ",".join(["?"] * len(use_cols))
                    sql = f"INSERT OR REPLACE INTO {local_tbl} ({', '.join(use_cols)}) VALUES ({placeholders})"
                    conn.execute(sql, tuple(src.get(c) for c in use_cols))
                    inserted += 1
                conn.commit()
                summary["tables"][local_tbl] = inserted
                if inserted > 0:
                    summary["hydrated"] = True
            except Exception:
                summary["tables"][local_tbl] = 0
    finally:
        conn.close()
    return summary


def upsert_kb_chunks_cloud(chunks: list[dict[str, Any]], batch_size: int = 25) -> int:
    """Upserts KB chunks with 768d embeddings into `public.kb_chunks` (pgvector + FTS)."""
    status = get_storage_status()
    if not status["cloud_enabled"]:
        raise RuntimeError("Nuvem não configurada. Defina SUPABASE_URL + SUPABASE_SERVICE_ROLE_KEY ou DATABASE_URL.")
    if not chunks:
        return 0

    total = 0
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i : i + batch_size]
        rows = []
        for ch in batch:
            emb = ch.get("embedding")
            emb_str = "[" + ",".join(f"{float(v):.6f}" for v in emb) + "]" if isinstance(emb, list) and emb else None
            rows.append({
                "chunk_id": str(ch["chunk_id"]),
                "doc_id": str(ch["doc_id"]),
                "title": str(ch.get("title") or ""),
                "sector": str(ch.get("sector") or ""),
                "chunk_text": str(ch.get("chunk_text") or ""),
                "metadata": ch.get("metadata") or {},
                "embedding_model": str(ch.get("embedding_model") or "gemini-embedding-001"),
                "embedding": emb_str,
                "updated_at": _utc_now_iso(),
            })
        if status["mode"] == "supabase_rest":
            _supabase_request(
                "POST",
                "/rest/v1/kb_chunks?on_conflict=chunk_id",
                payload=rows,
                prefer="resolution=merge-duplicates,return=minimal",
                timeout=30,
            )
            total += len(rows)
        elif status["mode"] == "postgres_psycopg" and psycopg is not None:
            with psycopg.connect(_env_database_url(), connect_timeout=15) as conn:
                with conn.cursor() as cur:
                    for r in rows:
                        cur.execute(
                            """
                            insert into public.kb_chunks (
                              chunk_id, doc_id, title, sector, chunk_text,
                              metadata, embedding_model, embedding, updated_at
                            ) values (%s,%s,%s,%s,%s,%s::jsonb,%s,%s::vector,%s)
                            on conflict (chunk_id) do update set
                              doc_id = excluded.doc_id,
                              title = excluded.title,
                              sector = excluded.sector,
                              chunk_text = excluded.chunk_text,
                              metadata = excluded.metadata,
                              embedding_model = excluded.embedding_model,
                              embedding = excluded.embedding,
                              updated_at = excluded.updated_at
                            """,
                            (
                                r["chunk_id"], r["doc_id"], r["title"], r["sector"], r["chunk_text"],
                                json.dumps(r["metadata"], ensure_ascii=False),
                                r["embedding_model"], r["embedding"], r["updated_at"],
                            ),
                        )
                conn.commit()
            total += len(rows)
    return total


def match_kb_hybrid_cloud(
    query_text: str,
    query_embedding: list[float],
    top_k: int = 5,
    rrf_k: int = 60,
) -> list[dict[str, Any]]:
    """Calls Postgres `public.match_kb_hybrid` (pgvector HNSW + FTS PT-BR + RRF)."""
    status = get_storage_status()
    if not status["cloud_enabled"] or not query_embedding:
        return []
    emb_str = "[" + ",".join(f"{float(v):.6f}" for v in query_embedding) + "]"
    try:
        if status["mode"] == "supabase_rest":
            res = _supabase_request(
                "POST",
                "/rest/v1/rpc/match_kb_hybrid",
                payload={
                    "query_text": str(query_text or ""),
                    "query_embedding": emb_str,
                    "match_count": int(top_k),
                    "rrf_k": int(rrf_k),
                },
                timeout=15,
            )
            return res if isinstance(res, list) else []
        if status["mode"] == "postgres_psycopg" and psycopg is not None:
            with psycopg.connect(_env_database_url(), connect_timeout=10) as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        "select * from public.match_kb_hybrid(%s, %s::vector, %s, %s)",
                        (str(query_text or ""), emb_str, int(top_k), int(rrf_k)),
                    )
                    cols = [d.name for d in cur.description] if cur.description else []
                    return [dict(zip(cols, row)) for row in cur.fetchall()]
    except Exception:
        return []
    return []
