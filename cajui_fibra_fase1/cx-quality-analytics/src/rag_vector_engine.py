"""
Hybrid Vector + Lexical (RRF) Retrieval Engine for Cajuí QA KB.

Supports two vector layers seamlessly:
  1. Remote Dense Embeddings (production): Google Gemini `gemini-embedding-001` (768 dims, L2-normalized)
     backed by Supabase PostgreSQL + `pgvector` HNSW (`db_adapter.match_kb_hybrid_cloud`) or local
     `data/kb_embeddings.json` cache.
  2. Offline Semantic Vector Layer (CI / local zero-key): PT-BR normalized stemming + character n-grams
     (3-5) + domain Telecom/CX semantic concept expansion in L2-normalized TF-IDF vector space.

Fusion:
  Reciprocal Rank Fusion (RRF): score(d) = 1/(k + r_lex) + 1/(k + r_vec), plus exact KB-ID boost.
"""

from __future__ import annotations

import json
import math
import os
import re
import unicodedata
from collections import Counter, OrderedDict
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
EMBEDDING_MODEL = os.environ.get("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001")
EMBEDDING_DIMS = 768
EMBEDDINGS_CACHE_PATH = DATA_DIR / "kb_embeddings.json"

_KB_ID_RE = re.compile(r"\b(KB-(?:FRD-|TRF-)?\d{2,3})\b", re.IGNORECASE)
_STOPWORDS_PT = {
    "para", "com", "que", "uma", "uns", "umas", "seu", "sua", "seus", "suas",
    "meu", "minha", "meus", "minhas", "aqui", "vou", "hoje", "isso", "esse",
    "essa", "este", "esta", "pelo", "pela", "pelos", "pelas", "dos", "das",
    "nos", "nas", "num", "numa", "por", "mais", "como", "esta", "estou",
    "tudo", "sobre", "quando", "porque", "onde", "qual", "pode", "posso",
    "preciso", "quero", "tenho", "esta", "está", "foi", "era", "sao", "são",
    "ser", "ter", "nao", "não", "sim", "mas", "nem", "ate", "até", "ela",
    "ele", "eles", "elas", "voce", "você", "disso", "mesmo", "agora", "ontem",
    "depois", "antes", "ainda", "sempre", "nunca", "muito", "muita", "bem",
}

# Telecom/CX semantic concept clusters (maps colloquial PT-BR expressions to canonical intent tokens)
_CONCEPT_CLUSTERS: list[tuple[str, tuple[str, ...]]] = [
    ("c_nome_sujo", ("serasa", "spc", "negativ", "restrit", "nome sujo", "protest", "cadin", "sujou meu nome", "limpar nome", "divida ativa")),
    ("c_pagou_duplo", ("duas vezes", "duplic", "em dobro", "dobrad", "repetid", "cobranca dupla", "pix repetido", "boleto repetido", "debitou duas", "paguei duas", "estorno duplic")),
    ("c_fio_caido", ("fio caid", "cabo na rua", "arrebent", "poste", "faisc", "faísc", "pendurad", "risco eletric", "cabo solto", "cabo caid")),
    ("c_chip_roubado", ("roub", "assalt", "furt", "perdi o chip", "perdi meu celular", "sumiu meu celular", "bloquear linha", "bloquear chip", "impedir uso chip")),
    ("c_portabilidade", ("portabil", "trazer meu numero", "trazer numero", "outra operadora", "manter meu numero", "mesmo numero", "vir pra cajui")),
    ("c_pausar_plano", ("pausar", "congel", "suspens", "temporar", "viaj", "ferias", "férias", "passar fora", "ausent")),
    ("c_arrependimento", ("arrepend", "desist", "7 dias", "sete dias", "lei do arrependimento", "comprei ontem", "acabei de contratar e quero cancelar")),
    ("c_tecnico_faltou", ("nao apareceu", "não apareceu", "nao veio", "não veio", "deu bolo", "nao comparec", "não comparec", "faltou", "fiquei esperando tecnico", "ninguem veio")),
    ("c_lag_jogos", ("ping", "lag", "latenc", "valorant", "fortnite", "free fire", "cs2", "jogo", "zoom", "teams", "meet", "chamada de video", "reuniao travando", "video travando")),
    ("c_golpe", ("golp", "estelionat", "fraude boleto", "link falso", "whatsapp falso", "pix suspeit", "falsific", "se passando pela cajui", "cobranca falsa")),
    ("c_vencimento", ("dia de vencimento", "data de vencimento", "dia do boleto", "data do boleto", "mudar vencimento", "alterar vencimento", "mensalidade vence", "trocar data")),
    ("c_desconto_queda", ("dias sem internet", "abatimento", "desconto proporcional", "dias parado", "descontar os dias", "credito pelos dias", "sem sinal por dias")),
    ("c_paguei_bloqueado", ("ja paguei", "já paguei", "quitei", "paguei ontem", "continua bloquead", "continuo bloquead", "continua cortad", "ainda cortad", "ainda bloquead", "nao liberou")),
    ("c_troca_titular_obito", ("obito", "óbito", "falec", "faleceu", "morreu", "trocar titular", "mudar titularidade", "passar o contrato", "passar pra minha mae", "herdeir")),
    ("c_mudar_endereco", ("mudar de casa", "mudanca de endereco", "mudança de endereço", "outro bairro", "casa nova", "apartamento novo", "me mudei", "novo endereco", "levar a internet")),
    ("c_trocar_senha_wifi", ("senha do wifi", "senha do wi-fi", "trocar senha", "mudar senha", "nome da rede", "trocar nome", "vizinho pegando", "mudar o nome do wifi")),
    ("c_devolver_modem", ("devolv", "entreg", "comodato", "retirada", "devolver caixinha", "devolver modem", "devolver aparelho", "devolver roteador", "entregar equipamento", "entregar caixinha", "cobranca do aparelho", "multa aparelho")),
    ("c_mudar_ponto", ("mudar a caixinha de lugar", "mudar de comodo", "mudar de cômodo", "puxar pro escritorio", "trocar ponto", "ponto de instalacao", "levar caixinha para")),
    ("c_luz_vermelha", ("luz vermelha", "los piscando", "los aceso", "led vermelho", "caixinha vermelha")),
    ("c_wifi_quarto", ("quarto do fundo", "sinal fraco", "nao pega no quarto", "não pega no quarto", "alcance wifi", "longe do roteador")),
    ("c_religue", ("religue", "desbloqueio de confianca", "desbloqueio em confianca", "liberar 3 dias", "confianca")),
    ("c_renegociacao", ("renegoci", "parcelar", "dividir atraso", "acordo fatura", "varias faturas")),
    ("c_contestacao", ("nao reconheco", "não reconheço", "cobranca indevida", "valor a mais", "veio mais caro")),
    ("c_upgrade", ("upgrade", "aumentar velocidade", "mais rapido", "mais velocidade", "subir plano", "1 giga", "1,5 giga")),
    ("c_downgrade", ("downgrade", "pagar menos", "plano menor", "mais barato", "economizar", "reduzir plano")),
    ("c_cancelamento", ("quero cancelar", "cancelamento", "encerrar contrato", "desligar definitivamente", "rgc anatel")),
    ("c_lgpd_terceiro", ("nao sou titular", "não sou titular", "terceiro sem cpf", "vazamento", "confirmacao passiva", "lgpd")),
    ("c_transferencia", ("transferencia assistida", "transferencia quente", "passar contexto", "nao derrubar", "ping pong")),
    ("c_ouvidoria_l2", ("ouvidoria", "escalonar", "passar para l2", "supervisor", "nivel 2")),
    ("c_tabulacao", ("tabulacao", "palitagem", "desfecho oficial", "registro salesforce")),
    ("c_chip_sem_sinal", ("chip sem sinal", "sem dados moveis", "nao entra no 4g", "chip cajui movel")),
    ("c_reincidencia", ("tecnico veio", "voltou o problema", "reincid", "mesmo defeito")),
    ("c_sem_internet", ("estou sem internet", "sem internet na casa", "casa inteira", "nenhum aparelho", "parou de funcionar", "sem conexao", "caiu tudo")),
    ("c_luz_normal_nada_abre", ("luz esta normal", "luz está normal", "nada abre", "conectada e nenhum site")),
]

# In-memory caches
_OFFLINE_VEC_STATE: dict[str, Any] | None = None
_GEMINI_CACHE_STATE: dict[str, Any] | None = None
_QUERY_EMB_CACHE: "OrderedDict[str, list[float]]" = OrderedDict()
_QUERY_CACHE_MAX = 128


def _strip_accents(text: str) -> str:
    return "".join(
        ch for ch in unicodedata.normalize("NFKD", str(text or ""))
        if not unicodedata.combining(ch)
    )


def _l2_normalize(vec: list[float]) -> list[float]:
    norm_sq = sum(float(x) * float(x) for x in vec)
    if norm_sq <= 1e-18:
        return [0.0 for _ in vec]
    inv = 1.0 / math.sqrt(norm_sq)
    return [float(x) * inv for x in vec]


def _cosine_dot(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    return float(sum(x * y for x, y in zip(a, b)))


def _light_stem_pt(word: str) -> str:
    w = word
    for suf in ("amentos", "imentos", "amento", "imento", "acoes", "icoes", "acao", "icao", "ando", "endo", "indo", "aram", "eram", "iram", "ados", "idos", "adas", "idas", "mente", "idade", "aveis", "iveis", "ar", "er", "ir", "es", "s"):
        if len(w) >= len(suf) + 4 and w.endswith(suf):
            return w[: -len(suf)]
    return w


def _semantic_features(text: str, title_text: str = "") -> Counter[str]:
    norm_all = _strip_accents(f"{title_text} {title_text} {text}").lower()
    norm_clean = re.sub(r"[^a-z0-9\s]+", " ", norm_all)
    tokens = [t for t in norm_clean.split() if len(t) >= 3 and t not in _STOPWORDS_PT]
    feats: Counter[str] = Counter()

    for tok in tokens:
        feats[f"w:{tok}"] += 1.0
        st = _light_stem_pt(tok)
        feats[f"s:{st}"] += 1.4
        if len(tok) >= 4:
            padded = f"<{tok}>"
            for n in (3, 4):
                for i in range(0, len(padded) - n + 1):
                    feats[f"g{n}:{padded[i:i+n]}"] += 0.25

    for cname, phrases in _CONCEPT_CLUSTERS:
        if any(ph in norm_all for ph in phrases):
            feats[f"c:{cname}"] += 4.5
    return feats


def _build_offline_vector_index(docs: list[dict[str, Any]]) -> dict[str, Any]:
    global _OFFLINE_VEC_STATE
    doc_sig = (len(docs), tuple(d.get("id", "") for d in docs[:5]))
    if _OFFLINE_VEC_STATE is not None and _OFFLINE_VEC_STATE.get("sig") == doc_sig:
        return _OFFLINE_VEC_STATE

    n_docs = len(docs)
    raw_vecs: list[Counter[str]] = []
    df: Counter[str] = Counter()

    for d in docs:
        f = _semantic_features(
            text=str(d.get("text") or ""),
            title_text=f"{d.get('id', '')} {d.get('title', '')}",
        )
        raw_vecs.append(f)
        for k in f.keys():
            df[k] += 1

    idf = {k: math.log((n_docs + 1.0) / (cnt + 1.0)) + 1.0 for k, cnt in df.items()}
    doc_vectors: list[dict[str, float]] = []
    for f in raw_vecs:
        weighted = {k: (1.0 + math.log(v)) * idf.get(k, 1.0) for k, v in f.items()}
        norm = math.sqrt(sum(val * val for val in weighted.values())) or 1.0
        doc_vectors.append({k: val / norm for k, val in weighted.items()})

    _OFFLINE_VEC_STATE = {
        "sig": doc_sig,
        "docs": docs,
        "idf": idf,
        "doc_vectors": doc_vectors,
    }
    return _OFFLINE_VEC_STATE


def _load_gemini_embeddings_cache() -> dict[str, Any] | None:
    global _GEMINI_CACHE_STATE
    if not EMBEDDINGS_CACHE_PATH.exists():
        return None
    mtime = EMBEDDINGS_CACHE_PATH.stat().st_mtime
    if _GEMINI_CACHE_STATE is not None and _GEMINI_CACHE_STATE.get("mtime") == mtime:
        return _GEMINI_CACHE_STATE
    try:
        raw = json.loads(EMBEDDINGS_CACHE_PATH.read_text(encoding="utf-8"))
        chunks = raw.get("chunks") or []
        if not chunks:
            return None
        _GEMINI_CACHE_STATE = {
            "mtime": mtime,
            "model": str(raw.get("model") or EMBEDDING_MODEL),
            "dims": int(raw.get("dims") or EMBEDDING_DIMS),
            "chunks": chunks,
        }
        return _GEMINI_CACHE_STATE
    except Exception:
        return None


def embed_text_gemini(
    text: str,
    api_key: str,
    task_type: str = "RETRIEVAL_QUERY",
    title: str = "",
    dims: int = EMBEDDING_DIMS,
    model: str = EMBEDDING_MODEL,
) -> list[float]:
    """Calls Gemini `embedContent` REST API (L2-normalized for dims < 3072 per official spec)."""
    import ai_engine  # local import avoids circular dependency

    clean_text = str(text or "").strip()
    if not clean_text:
        return []
    cache_key = f"{model}|{dims}|{task_type}|{title}|{clean_text[:300]}"
    if task_type == "RETRIEVAL_QUERY" and cache_key in _QUERY_EMB_CACHE:
        _QUERY_EMB_CACHE.move_to_end(cache_key)
        return _QUERY_EMB_CACHE[cache_key]

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:embedContent?key={api_key}"
    payload: dict[str, Any] = {
        "model": f"models/{model}",
        "content": {"parts": [{"text": clean_text[:6000]}]},
        "embedContentConfig": {
            "taskType": task_type,
            "outputDimensionality": int(dims),
        },
    }
    if title and task_type == "RETRIEVAL_DOCUMENT":
        payload["embedContentConfig"]["title"] = str(title)[:200]

    data = ai_engine._http_json(url, payload, {"Content-Type": "application/json"}, timeout=30)
    values = ((data.get("embedding") or {}).get("values")) or []
    vec = _l2_normalize([float(v) for v in values]) if values else []
    if vec and task_type == "RETRIEVAL_QUERY":
        _QUERY_EMB_CACHE[cache_key] = vec
        if len(_QUERY_EMB_CACHE) > _QUERY_CACHE_MAX:
            _QUERY_EMB_CACHE.popitem(last=False)
    return vec


def rank_vector_docs(
    docs: list[dict[str, Any]],
    transcript: str,
    query: str,
    top_k: int = 5,
    allow_remote: bool = False,
) -> list[tuple[float, dict[str, Any]]]:
    """Ranks KB docs via cosine similarity (Gemini 768d cache when enabled, else offline semantic vector index)."""
    if not docs:
        return []
    combined_query = f"{query or ''} {(transcript or '')[:1200]}".strip()
    if not combined_query:
        return []

    # Optional production dense embeddings via Gemini cache
    if allow_remote:
        cache = _load_gemini_embeddings_cache()
        gem_key = str(os.environ.get("GEMINI_API_KEY", "")).strip()
        if not gem_key:
            try:
                import ai_engine
                gem_key = str(ai_engine.load_ai_config().get("gemini_api_key") or "").strip()
            except Exception:
                gem_key = ""
        if cache and gem_key:
            try:
                q_vec = embed_text_gemini(
                    combined_query,
                    gem_key,
                    task_type="RETRIEVAL_QUERY",
                    dims=int(cache["dims"]),
                    model=str(cache["model"]),
                )
                if q_vec:
                    by_id = {str(d.get("id", "")).upper(): d for d in docs}
                    best_by_doc: dict[str, float] = {}
                    for ch in cache["chunks"]:
                        did = str(ch.get("doc_id", "")).upper()
                        sim = _cosine_dot(q_vec, ch.get("embedding") or [])
                        if did in by_id and (did not in best_by_doc or sim > best_by_doc[did]):
                            best_by_doc[did] = sim
                    ranked = sorted(
                        [(round(score, 6), by_id[did]) for did, score in best_by_doc.items() if score > 0.0],
                        key=lambda x: x[0],
                        reverse=True,
                    )
                    if ranked:
                        return ranked[:top_k]
            except Exception:
                pass

    # Always-available deterministic semantic vector space (offline / CI)
    state = _build_offline_vector_index(docs)
    idf = state["idf"]
    doc_vectors = state["doc_vectors"]
    q_feats = _semantic_features(text=combined_query, title_text=str(query or ""))
    q_weighted = {k: (1.0 + math.log(v)) * idf.get(k, 1.0) for k, v in q_feats.items() if k in idf}
    q_norm = math.sqrt(sum(val * val for val in q_weighted.values()))
    if q_norm <= 1e-12:
        return []
    q_vec_sparse = {k: val / q_norm for k, val in q_weighted.items()}

    scored: list[tuple[float, dict[str, Any]]] = []
    for d, dv in zip(docs, doc_vectors):
        sim = 0.0
        for k, qv in q_vec_sparse.items():
            d_val = dv.get(k)
            if d_val:
                sim += qv * d_val
        if sim > 0.0:
            scored.append((round(sim, 6), d))
    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[:top_k]


def rank_hybrid_rrf(
    docs: list[dict[str, Any]],
    lexical_scored: list[tuple[float, dict[str, Any]]],
    transcript: str,
    query: str,
    top_k: int = 5,
    rrf_k: int = 20,
    allow_remote: bool = False,
) -> list[tuple[float, dict[str, Any]]]:
    """Combines lexical (IDF) + vector (cosine) rankings with Reciprocal Rank Fusion (RRF)."""
    if not docs:
        return []

    # Optional native Supabase pgvector RRF RPC when remote cloud is configured
    if allow_remote:
        try:
            import ai_engine
            import db_adapter

            st = db_adapter.get_storage_status()
            gem_key = str(os.environ.get("GEMINI_API_KEY", "")).strip() or str(
                ai_engine.load_ai_config().get("gemini_api_key") or ""
            ).strip()
            if st.get("pgvector_enabled") and gem_key:
                q_text = f"{query or ''} {(transcript or '')[:800]}".strip()
                q_vec = embed_text_gemini(q_text, gem_key, task_type="RETRIEVAL_QUERY", dims=EMBEDDING_DIMS)
                rows = db_adapter.match_kb_hybrid_cloud(q_text, q_vec, top_k=top_k, rrf_k=rrf_k)
                if rows:
                    by_id = {str(d.get("id", "")).upper(): d for d in docs}
                    cloud_out: list[tuple[float, dict[str, Any]]] = []
                    for r in rows:
                        did = str(r.get("doc_id") or "").upper()
                        if did in by_id:
                            cloud_out.append((round(float(r.get("rrf_score") or 0.0), 6), by_id[did]))
                    if cloud_out:
                        return cloud_out[:top_k]
        except Exception:
            pass

    vector_scored = rank_vector_docs(docs, transcript, query, top_k=len(docs), allow_remote=allow_remote)
    by_id = {str(d.get("id", "")).upper(): d for d in docs}

    lex_ranks = {str(d.get("id", "")).upper(): i for i, (_, d) in enumerate(lexical_scored, start=1)}
    vec_ranks = {str(d.get("id", "")).upper(): i for i, (_, d) in enumerate(vector_scored, start=1)}
    vec_sims = {str(d.get("id", "")).upper(): float(sim) for sim, d in vector_scored}
    explicit_ids = {m.upper() for m in _KB_ID_RE.findall(f"{query or ''} {transcript or ''}")}

    w_lex = 0.55
    w_vec = 0.45
    all_ids = set(lex_ranks.keys()) | set(vec_ranks.keys())
    fused: list[tuple[float, dict[str, Any]]] = []
    for did in all_ids:
        doc = by_id.get(did)
        if not doc:
            continue
        score = 0.0
        if did in lex_ranks:
            score += w_lex / (rrf_k + lex_ranks[did])
        if did in vec_ranks:
            score += w_vec / (rrf_k + vec_ranks[did])
            score += 0.015 * vec_sims.get(did, 0.0)
        if did in explicit_ids:
            score += 0.05
        fused.append((round(score, 6), doc))

    fused.sort(key=lambda x: x[0], reverse=True)
    return fused[:top_k]


def get_rag_engine_status() -> dict[str, Any]:
    cache = _load_gemini_embeddings_cache()
    pg_ready = False
    try:
        import db_adapter
        pg_ready = bool(db_adapter.get_storage_status().get("pgvector_enabled"))
    except Exception:
        pg_ready = False
    return {
        "retrieval_mode": "hybrid_rrf",
        "embedding_model": EMBEDDING_MODEL,
        "embedding_dims": EMBEDDING_DIMS,
        "embeddings_cache_ready": bool(cache),
        "embeddings_cached_chunks": len(cache["chunks"]) if cache else 0,
        "pgvector_cloud_ready": pg_ready,
        "semantic_concepts_count": len(_CONCEPT_CLUSTERS),
    }
