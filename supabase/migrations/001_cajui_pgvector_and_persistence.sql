-- Cajuí Fibra & Cajuí Móvel — Fase 2: pgvector + Full-Text Search (RRF) + Persistência Cloud
-- Compatível com Supabase PostgreSQL 15+ (pgvector habilitado)
-- Segurança: RLS habilitado em todas as tabelas com acesso restrito a service_role.

-- 1. Extensão pgvector para busca vetorial semântica (cosine similarity)
create extension if not exists vector;

-- 2. Base de Conhecimento Vetorial + Full-Text Search (PT-BR)
create table if not exists public.kb_chunks (
  chunk_id text primary key,
  doc_id text not null,
  title text not null,
  sector text not null default '',
  chunk_text text not null,
  metadata jsonb not null default '{}'::jsonb,
  embedding_model text not null default 'gemini-embedding-001',
  embedding vector(768),
  search_vector tsvector generated always as (
    to_tsvector(
      'portuguese',
      coalesce(doc_id, '') || ' ' || coalesce(title, '') || ' ' || coalesce(chunk_text, '')
    )
  ) stored,
  updated_at timestamptz not null default now()
);

create index if not exists kb_chunks_embedding_hnsw_idx
  on public.kb_chunks using hnsw (embedding vector_cosine_ops);

create index if not exists kb_chunks_search_gin_idx
  on public.kb_chunks using gin (search_vector);

create index if not exists kb_chunks_doc_id_idx
  on public.kb_chunks (doc_id);

-- 3. Função SQL nativa de busca híbrida com Reciprocal Rank Fusion (RRF)
create or replace function public.match_kb_hybrid(
  query_text text,
  query_embedding vector(768),
  match_count int default 5,
  rrf_k int default 60
)
returns table (
  chunk_id text,
  doc_id text,
  title text,
  chunk_text text,
  rrf_score double precision,
  lexical_rank bigint,
  semantic_rank bigint,
  cosine_similarity double precision
)
language sql
stable
as $$
with lexical as (
  select
    c.chunk_id,
    row_number() over (
      order by ts_rank_cd(
        c.search_vector,
        websearch_to_tsquery('portuguese', coalesce(query_text, ''))
      ) desc
    ) as rank_ix
  from public.kb_chunks c
  where coalesce(trim(query_text), '') <> ''
    and c.search_vector @@ websearch_to_tsquery('portuguese', query_text)
  order by rank_ix
  limit greatest(match_count * 4, 20)
),
semantic as (
  select
    c.chunk_id,
    1.0 - (c.embedding <=> query_embedding) as sim,
    row_number() over (order by c.embedding <=> query_embedding) as rank_ix
  from public.kb_chunks c
  where c.embedding is not null
  order by c.embedding <=> query_embedding
  limit greatest(match_count * 4, 20)
)
select
  c.chunk_id,
  c.doc_id,
  c.title,
  c.chunk_text,
  (coalesce(1.0 / (rrf_k + lexical.rank_ix), 0.0)
   + coalesce(1.0 / (rrf_k + semantic.rank_ix), 0.0))::double precision as rrf_score,
  lexical.rank_ix as lexical_rank,
  semantic.rank_ix as semantic_rank,
  coalesce(semantic.sim, 0.0)::double precision as cosine_similarity
from lexical
full outer join semantic on lexical.chunk_id = semantic.chunk_id
join public.kb_chunks c on c.chunk_id = coalesce(lexical.chunk_id, semantic.chunk_id)
order by rrf_score desc
limit greatest(match_count, 1);
$$;

-- 4. Tabelas de persistência em nuvem (evita perda em cold-start do Render)
create table if not exists public.cajui_evaluations (
  evaluation_id text primary key,
  agent_employee_id text,
  score double precision,
  status text,
  payload jsonb not null,
  updated_at timestamptz not null default now()
);

create index if not exists cajui_evaluations_agent_idx
  on public.cajui_evaluations (agent_employee_id);

create index if not exists cajui_evaluations_updated_idx
  on public.cajui_evaluations (updated_at desc);

create table if not exists public.cajui_calibration_sessions (
  calibration_id text primary key,
  payload jsonb not null,
  updated_at timestamptz not null default now()
);

create table if not exists public.cajui_ai_calibration_suggestions (
  suggestion_id bigint primary key,
  status text not null,
  payload jsonb not null,
  updated_at timestamptz not null default now()
);

create index if not exists cajui_ai_cal_sugg_status_idx
  on public.cajui_ai_calibration_suggestions (status);

create table if not exists public.cajui_llm_telemetry (
  telemetry_id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  turn_id text not null,
  feature text not null,
  provider text not null,
  model text not null,
  tool_name text not null,
  input_tokens integer not null default 0,
  output_tokens integer not null default 0,
  cost_usd double precision not null default 0,
  cost_brl double precision not null default 0,
  latency_ms double precision not null default 0,
  retries integer not null default 0,
  fallback_used boolean not null default false,
  rbac_allowed boolean not null default true,
  status text not null default 'ok',
  error_message text not null default '',
  payload jsonb not null default '{}'::jsonb
);

create index if not exists cajui_llm_telemetry_created_idx
  on public.cajui_llm_telemetry (created_at desc);

create index if not exists cajui_llm_telemetry_provider_feature_idx
  on public.cajui_llm_telemetry (provider, feature);

-- 5. Row Level Security (RLS) — acesso exclusivo via service_role (backend)
alter table public.kb_chunks enable row level security;
alter table public.cajui_evaluations enable row level security;
alter table public.cajui_calibration_sessions enable row level security;
alter table public.cajui_ai_calibration_suggestions enable row level security;
alter table public.cajui_llm_telemetry enable row level security;

drop policy if exists kb_chunks_service_role_all on public.kb_chunks;
create policy kb_chunks_service_role_all on public.kb_chunks
  for all to service_role using (true) with check (true);

drop policy if exists cajui_evaluations_service_role_all on public.cajui_evaluations;
create policy cajui_evaluations_service_role_all on public.cajui_evaluations
  for all to service_role using (true) with check (true);

drop policy if exists cajui_calibration_sessions_service_role_all on public.cajui_calibration_sessions;
create policy cajui_calibration_sessions_service_role_all on public.cajui_calibration_sessions
  for all to service_role using (true) with check (true);

drop policy if exists cajui_ai_cal_sugg_service_role_all on public.cajui_ai_calibration_suggestions;
create policy cajui_ai_cal_sugg_service_role_all on public.cajui_ai_calibration_suggestions
  for all to service_role using (true) with check (true);

drop policy if exists cajui_llm_telemetry_service_role_all on public.cajui_llm_telemetry;
create policy cajui_llm_telemetry_service_role_all on public.cajui_llm_telemetry
  for all to service_role using (true) with check (true);
