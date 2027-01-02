-- Cajuí Fibra & Cajuí Móvel — Persistência Cloud de Auditorias IA (cajui_ai_qa_audits)
-- Compatível com Supabase PostgreSQL 15+ (com RLS habilitado para service_role).

create table if not exists public.cajui_ai_qa_audits (
  audit_id text primary key,
  protocol text not null default '',
  agent_employee_id text not null default '',
  channel text not null default '',
  has_wav boolean not null default false,
  is_uploaded boolean not null default false,
  ai_score double precision,
  ai_ncg_code text not null default '',
  semaphore_bucket text not null default 'green_auto',
  review_status text not null default 'auto_approved',
  payload jsonb not null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create index if not exists cajui_ai_qa_audits_updated_idx
  on public.cajui_ai_qa_audits (updated_at desc);

create index if not exists cajui_ai_qa_audits_uploaded_idx
  on public.cajui_ai_qa_audits (is_uploaded, created_at desc);

create index if not exists cajui_ai_qa_audits_agent_idx
  on public.cajui_ai_qa_audits (agent_employee_id);

create index if not exists cajui_ai_qa_audits_sem_idx
  on public.cajui_ai_qa_audits (semaphore_bucket);

-- Row Level Security (RLS) — acesso exclusivo via service_role (backend)
alter table public.cajui_ai_qa_audits enable row level security;

drop policy if exists cajui_ai_qa_audits_service_role_all on public.cajui_ai_qa_audits;
create policy cajui_ai_qa_audits_service_role_all on public.cajui_ai_qa_audits
  for all to service_role using (true) with check (true);

-- Hardening de search_path para função híbrida pgvector + FTS (se já existir)
do $$
begin
  alter function public.match_kb_hybrid(text, vector, int, int)
    set search_path = public, extensions;
exception
  when undefined_function then
    null;
end $$;
