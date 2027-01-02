# Modelo de Ameaças Formal (STRIDE & OWASP LLM Top 10) — Projeto Cajuí QA

> **Versão:** `V16.0-SecHardened` · **Data:** 02/01/2027  
> **Escopo:** Portal Cajuí QA (Render), Banco em Nuvem Supabase (PostgreSQL 17 + `pgvector`), Motores de IA Híbrida (Gemini / Groq / Offline), Coach IA Agent, Pipeline de Monitoria por Áudio/Lote e Esteira DevSecOps (GitHub Actions).  
> **Nota de Privacidade (LGPD):** Todos os dados de clientes, colaboradores, CPFs, gravações e diálogos do projeto são **100% sintéticos**. Mesmo assim, o ecossistema aplica controles reais de nível corporativo.

---

## 1. Arquitetura & Fronteiras de Confiança

```mermaid
flowchart LR
    U["Usuario (Navegador)"] -->|"HTTPS / TLS (TB1)"| R["Portal Cajui QA (Render / Python 3.12 non-root)"]
    R -->|"SQLite cache local (TB2)"| S["cajui_qa_portal.db + uploads/"]
    R -->|"service_role + HTTPS (TB3)"| SB["Supabase PostgreSQL 17 + pgvector (RLS)"]
    R -->|"PII Shield + HTTPS (TB4)"| LLM["APIs Externas LLM/STT (Gemini / Groq)"]
    GH["GitHub Actions (TB5)"] -->|"Gitleaks / Bandit / pip-audit / Red Team"| REPO["Repositorio cajui-fibra-case"]
```

| Fronteira | Descrição | Exposição Principal |
|---|---|---|
| **TB1** | Navegador → Portal HTTP (Render) | Credenciais, sessões, uploads, payloads XSS, força bruta e *path traversal* |
| **TB2** | Aplicação → Disco local/efêmero | Manipulação de caminhos de arquivo, vazamento de mídia |
| **TB3** | Portal → Supabase REST/RPC | Acesso a banco multi-tabela, segredos `service_role`, injeção SQL |
| **TB4** | Portal → APIs externas de IA | Vazamento de PII (LGPD), *prompt injection* em transcrições, exfiltração de prompt |
| **TB5** | Código-fonte → CI/CD | Vazamento acidental de segredos, SAST Python e CVEs em dependências |

---

## 2. Inventário de Ativos & Classificação

| Ativo | Classificação | Onde reside | Controle Primário |
|---|---|---|---|
| Chaves (`GEMINI_API_KEY`, `GROQ_API_KEY`, `SUPABASE_SERVICE_ROLE_KEY`) | **Crítico (Segredo)** | Render Env Vars / GitHub Secrets | Nunca commitadas; varredura **Gitleaks** em CI |
| Hashes de senha (`users.password_hash`) | **Confidencial** | SQLite / Supabase | **PBKDF2-HMAC-SHA256 (`260.000` iterações)** + *salt* aleatório 128-bit + `hmac.compare_digest` |
| Sessões autenticadas (`sessions.token`) | **Confidencial** | SQLite + Header `X-Session-Token` | Tokens aleatórios `secrets.token_hex(24)` + expiração/logout |
| Transcrições e áudios (`.wav`, `.mp3`, `.docx`, `.pdf`) | **Sensível (LGPD)** | `uploads/` + `ai_qa_audits` | **PII Shield** antes de APIs externas + `mask_transcript_lgpd()` na UI/PDF |
| Auditorias, KPIs e telemetria (`llm_telemetry`) | **Interno** | SQLite + Supabase | RBAC por cargo (Agente → próprio ID; Supervisor → própria equipe) + **RLS `service_role`** |
| KBs e Regras de Negócio (`kb_chunks`) | **Interno** | Local + Supabase `pgvector` | Índice híbrido RRF + `search_path = public, extensions` protegido |

---

## 3. Matriz STRIDE & OWASP LLM Top 10

| Categoria | Ameaça Concreta | OWASP | Controle Implementado | Evidência / Teste |
|---|---|---|---|---|
| **S — Spoofing** | Força bruta ou reutilização de senha no login; falsificação de papel (`agent` → `coordinator`) | A07 / LLM06 | `PBKDF2-260k` + migração automática de SHA-256 legado; `SlidingWindowRateLimiter` por IP e `IP:login` (`HTTP 429` + `Retry-After`); RBAC validado exclusivamente no servidor | `test_v16_security_hardening.py` (`SEC-KDF`, `SEC-KDF-UPGRADE`, `SEC-RATE`) |
| **T — Tampering** | *Prompt injection* na transcrição para forçar nota 100 ou ocultar fraude (`NCG-07/08/09/12`); XSS armazenado em campos de feedback/contestação | LLM01 / A03 | `detect_prompt_injection()` + instrução `DADO NÃO CONFIÁVEL` no system prompt + *safety net* determinístico soberano; `sanitize_user_text()` remove `<script>`, `<img>`, `<svg>`, `on*` e `javascript:` preservando `<24h` | `redteam_cases.json` (`RT-01..05`, `RT-14..16`) + `SEC-XSS` |
| **R — Repudiation** | Contestação ou alteração de nota sem rastreabilidade | A09 | Tabelas `audit_logs` (ações humanas: login, criação, revisão, disputa, adjudicação) e `llm_telemetry` (cada tool call do Coach IA, permitida ou negada, + `security_guard`) | `test_v15_coach_agent.py` (`TEL-001`) + `ai_coach_agent.py` |
| **I — Information Disclosure** | Vazamento de CPF/CNPJ/e-mail/telefone/cartão/chaves para Gemini/Groq; *system prompt leak*; *path traversal* em `/uploads/`; exposição pública de tabelas Supabase | LLM02 / LLM07 / A01 | **PII Shield** (`mask_pii_for_external_llm`) ativo em `_call_llm_detailed`, `ai_coach_agent` e `ai_voice_tone_engine`; bloqueio imediato de `prompt_leak`/`secret_exfil`; `sanitize_upload_filename` + `resolve_safe_file` (`is_relative_to`); **RLS habilitado em 100% das 6 tabelas Supabase** (`0` alertas no Security Advisor) | `SEC-PII`, `SEC-TRAV`, `RT-06..09`, `RT-17..18`, Supabase `get_advisors` |
| **D — Denial of Service** | Flood em `/api/auth/login` ou rotas de IA/upload; arquivo gigante estourando RAM (512 MB Render) | LLM04 / A04 | Rate limiting `CAJUI_RATE_LIMIT_LOGIN` / `CAJUI_RATE_LIMIT_AI` (`HTTP 429`); streaming binário em disco (`POST /api/ai-qa/upload-stream`, chunks `64 KB`, limite `250 MB`); downsampling streaming para STT; limite rígido **`MAX_TOOL_CALLS = 4`** no Coach IA | `SEC-RATE`, `eval_harness` (`Loop ≤ 4 = 100%`), Render deploy logs |
| **E — Elevation of Privilege** | Operador consultando colegas no Coach IA (direto ou misturando `AG001 + AG019`); supervisor cruzando equipe; execução como `root` no container | LLM06 / A01 | RBAC server-side em cada tool call + guarda multi-matrícula em `run_coach_turn()`; bloqueio `rbac_bypass`/`system_override`; container Docker rodando como usuário **`USER cajui` (non-root)** com `HEALTHCHECK` | `RT-10..13`, `SEC-DOCKER`, `Dockerfile` |

---

## 4. Headers HTTP & Hardening de Aplicação

Configurados globalmente em `PortalRequestHandler.end_headers()`:

- `Content-Security-Policy`: `default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com data:; img-src 'self' data: blob:; media-src 'self' blob: data:; connect-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'`
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `Referrer-Policy: strict-origin-when-cross-origin`
- `Permissions-Policy: camera=(), geolocation=(), payment=(), usb=(), microphone=(self)`
- `Cross-Origin-Opener-Policy: same-origin`
- `Strict-Transport-Security: max-age=31536000; includeSubDomains` *(quando HTTPS / Render)*

---

## 5. Esteira DevSecOps & Quality Gates

1. **[`.github/workflows/security-scan.yml`](../.github/workflows/security-scan.yml):**
   - **Gitleaks** (`.gitleaks.toml`) — bloqueia vazamento de credenciais/tokens.
   - **Bandit SAST** (`--severity-level medium --confidence-level medium`) — análise estática Python em `src/`.
   - **pip-audit** — auditoria contínua de CVEs em `requirements.txt` (`pypdf>=7.2.0` + `defusedxml>=0.7.1` contra XXE/XML bombs em uploads `.docx`/`.xlsx`).
2. **[`.github/workflows/ai-eval-gates.yml`](../.github/workflows/ai-eval-gates.yml):**
   - Checagem de sintaxe Python/JS + suítes `V14`, `V15`, `V15.5`, `V16`.
   - Eval Harness com **`Red Team Defense == 100.0%`** (`18` ataques automatizados em `eval_harness/redteam_cases.json`).

---

## 6. Riscos Residuais & Plano de Mitigação Futura

| Risco Residual | Severidade | Motivo / Contexto | Mitigação Recomendada (Próxima Fase) |
|---|---|---|---|
| `'unsafe-inline'` em `script-src`/`style-src` na CSP | Baixa/Média | Frontend SPA único gerado em `portal_monitoria.html` | Migrar handlers inline para arquivos JS externos com *nonces* ou *hashes* SHA-256 |
| Rate limiter em memória por instância | Baixa | Adequado para 1 réplica no Render Free Tier | Adotar Redis / Upstash compartilhado ao escalar horizontalmente |
| Rota pública `GET /uploads/<arquivo>` | Baixa | Player `<audio>` nativo no navegador não envia header `X-Session-Token` | Assinar URLs temporárias (HMAC com expiração) ou usar *Signed URLs* do Supabase Storage |
| Senha padrão sintética em ambiente demo | Baixa | Base 100% fictícia para portfólio/avaliação | Exigir troca no 1º login / SSO OIDC em implantação produtiva real |
| Evasão semântica inédita de *prompt injection* | Média | Defesa atual combina regras + *safety net* determinístico | Expandir `redteam_cases.json` trimestralmente e testar contra LLMs reais |
