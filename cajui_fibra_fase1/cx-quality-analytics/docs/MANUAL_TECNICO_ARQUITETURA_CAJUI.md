# Manual Técnico & Arquitetura ("Por Debaixo dos Panos") — Ecossistema Cajuí QA & BI

> **Documento de Apoio Técnico & Playbook de Reconstrução**  
> **Projeto:** Cajuí Fibra & Cajuí Móvel (CX, Qualidade, Power BI, IA Híbrida & Salesforce)  
> **Autora:** Jesica Sousa · **Versão:** V12 Executive BI · **Data:** 30/12/2026  

---

## 1. Visão Geral: Como o Projeto Roda por Debaixo dos Panos

O projeto **Cajuí QA** foi projetado sob uma arquitetura **Zero-Bloat / Local-First**: ele roda 100% no computador (Windows, Linux ou macOS) **sem precisar pagar servidor em nuvem, sem Docker obrigatório e sem frameworks web pesados** (não usa Django, Flask, React, Angular nem Node.js em produção).

```text
Navegador (HTML5 + CSS3 + JS ES6 SPA)
        │  HTTP + JSON (X-Session-Token · REST API /api/*)
        ▼
Servidor Python Local (ThreadingHTTPServer · porta 8500 · portal_monitoria_app.py)
   ├──► SQLite (data/cajui_qa_portal.db · 14 tabelas · WAL/ACID)
   ├──► Motor de IA Híbrida (ai_engine.py · RAG 73 KBs · HTTP urllib → Gemini / Groq / Ollama)
   ├──► Motor BI & Estatística (analytics_v12.py · Pearson · Pareto · OLS · Esforço Mínimo · SMTP)
   └──► Conector Power BI Bidirecional (powerbi_connector.py ↔ powerbi/star_schema_csv/*.csv)
                │
                ▼
       Power BI Desktop (Cajui_CX_Quality_BI.pbip · TMSL model.bim · 34 DAX · 60 visuais)
```

### Por que essa arquitetura funciona tão bem?
1. **Portabilidade total:** basta ter **Python 3.12** instalado e dar duplo clique em `Abrir_Portal_Monitoria.bat` (que inicia `portal_monitoria_app.py --port 8500` e abre o navegador).
2. **Separação limpa de responsabilidades:** o código-fonte segue convenção 100% em inglês (IDs HTML, CSS, rotas REST, funções Python/JS, colunas SQL), mantendo o português brasileiro estritamente na interface do usuário e nos dados de domínio da Cajuí.
3. **Zero dependência externa crítica:** até a geração de planilhas Excel (`.xlsx`), projetos Power BI (`.pbip`), gráficos vetoriais (SVG), prints de diagnóstico (PNG via Canvas 2D) e relatórios PDF (Chrome/Edge Headless) funciona sem bibliotecas pagas ou APIs proprietárias obrigatórias.

---

## 2. Stack Tecnológica: Linguagens, Bibliotecas, APIs & Ferramentas

### 2.1 Linguagens Utilizadas
| Linguagem | Onde é usada no projeto | Papel Técnico |
|---|---|---|
| **Python 3.12** | `src/*.py` (~17.000 linhas) | Servidor HTTP multithread, API REST, SQLite, ETL de dados sintéticos, motores estatísticos, conector Power BI, IA HTTP client e geradores de HTML/XLSX/PBIP/PDF. |
| **JavaScript (ES6+ Vanilla)** | `gerar_portal_monitoria.py` + `analytics_frontend_v12.js` | Interface SPA sem framework, estado reativo, preservação de scroll (*Zero Scroll Jump*), gráficos SVG interativos, Canvas 2D (Print PNG), Web Audio API (bipes) e MediaRecorder API (microfone). |
| **HTML5 + CSS3** | `dashboard/portal_monitoria.html` + `docs/*.html` | Layout responsivo, Navbar TranslucentTB (*glassmorphism* com `backdrop-filter: blur`), Dark Mode via variáveis CSS (`:root` / `body.dark-mode`) e CSS `@page` para impressão PDF. |
| **SQL (SQLite)** | `data/cajui_qa_portal.db` | Persistência relacional transacional em arquivo único (14 tabelas), RBAC, auditoria, sessões, monitorias e calibrações. |
| **DAX & Power Query M** | `powerbi/Cajui_CX_Quality_BI.SemanticModel/model.bim` | 34 medidas DAX em 4 pastas + scripts M (`Csv.Document` com cultura `"en-US"` para importação segura de decimais em Windows PT-BR). |
| **Apex / LWC (Salesforce)** | `kb_upgrade_planos/` + `kb_cajui_todos_os_clientes/` | Base de Conhecimento guiada (73 artigos), motor transparente de planos (`kbCajuiPlanos.js`) e índice de 168.547 clientes. |

### 2.2 Bibliotecas & Dependências (95% Python Standard Library!)
- **Python Standard Library (nativas — 0 `pip install`):**
  - `http.server` (`ThreadingHTTPServer`, `BaseHTTPRequestHandler`) — servidor web multithread.
  - `sqlite3` — banco de dados relacional embutido.
  - `urllib.request` / `urllib.error` — cliente HTTP puro para APIs de IA (Gemini, Groq, Ollama).
  - `zipfile` + `xml.etree.ElementTree` — gerador nativo de planilhas `.xlsx` (padrão OOXML) sem precisar de `openpyxl`!
  - `smtplib` + `email.mime` — disparo opcional de diagnósticos por e-mail SMTP real.
  - `hashlib` + `secrets` — hash de senhas (SHA-256 + salt), geração de tokens de sessão e senhas únicas OTP (`CJ-XXXX`).
  - `csv`, `json`, `re`, `math`, `base64`, `wave`, `struct`, `pathlib`, `datetime`, `subprocess`.
- **Dependências Python auxiliares (opcionais/já presentes):**
  - `pandas` — sincronização rápida de CSVs (`kpi_operadores_cajui.csv`).
  - `imageio-ffmpeg` — utilitário multimídia para extração de áudio/frames de vídeo quando necessário.
- **Ferramentas do Ecossistema:**
  - **Power BI Desktop:** abre diretamente `powerbi/Cajui_CX_Quality_BI.pbip` (TMSL `model.bim` v1.0 + `report.json` v1.0).
  - **Node.js (apenas em desenvolvimento/CI):** usado para validar sintaxe JS com `node --check` após cada build.
  - **Google Chrome / Microsoft Edge Headless:** usado via `--headless=new --print-to-pdf` para gerar PDFs vetoriais em qualidade editorial.
  - **Git + `.gitignore`:** versionamento protegendo `data/ai_config.json` (chaves API), `data/uploads/` e o banco local.

### 2.3 APIs Externas de IA Híbrida (`src/ai_engine.py`)
O motor de IA foi construído de forma **plugável** (o usuário escolhe o provedor na tela *Configurações de IA* e a chave fica salva apenas localmente em `data/ai_config.json`, nunca enviada ao GitHub):

| Provedor | Endpoint HTTP Utilizado | Modelos | Uso no Portal |
|---|---|---|---|
| **Google Gemini** | `POST https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent` | `gemini-3.5-flash-lite` | **STT Multimodal Nativo** (envia áudio em `inline_data` base64 e devolve transcrição diarizada `[MM:SS] Operador/Cliente`) + **Copiloto RAG** + **Insights BI**. |
| **Groq Cloud** | `POST https://api.groq.com/openai/v1/audio/transcriptions`<br>`POST https://api.groq.com/openai/v1/chat/completions` | `whisper-large-v3-turbo`<br>`llama-3.3-70b-versatile` | Transcrição Whisper ultrarrápida (<1s) + diarização e Copiloto RAG (camada gratuita generosa). |
| **Ollama (Local)** | `POST http://127.0.0.1:11434/api/chat` + `faster-whisper` | `qwen2.5:3b` + Whisper `base` | Execução 100% offline, custo zero e privacidade máxima sem tráfego externo. |

---

## 3. Mapa de Arquivos-Chave (O Que Cada Módulo Faz)

| Arquivo (`cajui_fibra_fase1/cx-quality-analytics/src/`) | Linhas | Responsabilidade |
|---|---:|---|
| `portal_monitoria_app.py` | 4.335 | Servidor HTTP (porta `8500`), inicialização do SQLite (14 tabelas), RBAC, 40 rotas REST `/api/*`, workflow de monitoria, calibração e produtividade. |
| `gerar_portal_monitoria.py` | 5.958 | Compila o frontend completo em arquivo único (`dashboard/portal_monitoria.html`), injetando CSS, HTML, JS principal, logo SVG e `analytics_frontend_v12.js`. |
| `analytics_frontend_v12.js` | 1.883 | Todo o módulo de **Analítica Operacional & Diagnóstico BI V12** (5 sub-abas, Zero Scroll Jump, Matriz KPI×KPI, Pareto SVG, Calibração Semanal, Simulador What-If, Card Verde e exportação PNG Canvas 2D). |
| `ai_engine.py` | 1.119 | Motor híbrido de IA (Gemini/Groq/Ollama), indexador **RAG em memória** dos 73 artigos KB + KBs de Fraude/Transferência + regras aprovadas, telemetria de silêncio (`>5s`, `>60s NCG-02`) e detecção de falhas de áudio. |
| `analytics_v12.py` | 999 | Motores analíticos do backend: normalização dos 5 Pilares, séries KPI MoM/WoW, evolução semanal de calibração, **Regressão Linear (OLS)** para tendência, **Esforço Mínimo Individual**, planos de ação comprovados e disparo de diagnósticos por e-mail. |
| `powerbi_connector.py` | 571 | Ponte **bidirecional** entre `powerbi/star_schema_csv/` e o Portal QA (leitura com cache por `mtime`, sync p/ SQLite, write-back p/ CSV, validador de turno + pausas NR-17 e parser de nome de arquivo/sidecar `.meta.json`). |
| `generate_raw_master_workbooks.py` | 804 | Gera `dados_brutos/Matriz_Colaboradores_e_KPIs_Cajui.xlsx` (5 abas) + 4 CSVs com CPFs Módulo 11, pausas NR-17 `10+20+10`, exclusividade Voz×Chat e KPIs correlacionados (12M + 9 semanas). |
| `generate_powerbi_project.py` | 965 | Gera o projeto Power BI Desktop completo (`powerbi/Cajui_CX_Quality_BI.pbip`): 6 CSVs Star Schema, `model.bim` (TMSL 1567 + 34 DAX), `report.json` (60 visuais / 5 páginas) e `GUIA_POWERBI.md`. |
| `generate_executive_pdf.py` | 693 | Gera a Documentação Executiva em PDF (`Documentacao_Executiva_BI_Cajui_QA.pdf`) via Chrome/Edge Headless. |

---

## 4. Banco de Dados SQLite (`data/cajui_qa_portal.db` · 14 Tabelas)

| Tabela | Colunas | Função no Sistema |
|---|---:|---|
| `users` | 14 | Contas de acesso (`coordinator`, `qa_analyst`, `monitor`, `supervisor`, `agent`), senha hash, avatar, `display_name` e preferências JSON. |
| `sessions` | 4 | Tokens `X-Session-Token` persistentes (usuário permanece logado mesmo se o servidor reiniciar). |
| `scorecards` | 9 | As 12 fichas configuráveis com blocos, pesos e critérios eliminatórios (NCG) em `sections_json`. |
| `evaluations` | 54 | Coração do portal: dados do contato, protocolo, transcrição, áudio, respostas item a item, nota final, NCG, 5 Pilares (ACR), snapshot KPIs, ciência OTP (`agent_otp_code`), contestação e fechamento. |
| `agent_kpis` | 14 | KPIs vigentes dos 240 operadores sincronizados com o Power BI Star Schema e atualizados ao vivo após cada monitoria. |
| `calibration_sessions` | 32 | Sessões COPC (gabarito QA, modelo, áudio/chat, evidência sistêmica CRM, modo cego, ata e plano de ação). |
| `calibration_scores` | 13 | Notas lançadas por cada participante (supervisores, monitores, cliente, IA) para cálculo de Match %, viés e Falsos 100. |
| `calibration_schedule` | 11 | Agenda semanal fixa de calibrações. |
| `ai_calibration_suggestions` | 14 | Sugestões/reportes de erro da IA enviados por monitores e aprovados por Analista/Coordenação (retroalimentam o prompt RAG!). |
| `transcript_feedback_logs` | 6 | Histórico de correções manuais de transcrição (STT) reportadas pelos avaliadores. |
| `diagnostic_dispatches` | 12 | Log completo de diagnósticos disparados por e-mail (público, destinatário, assunto, corpo HTML/texto e status SMTP/Portal). |
| `user_sessions_log` | 4 | Registro diário de tempo logado na ferramenta (alimentado por heartbeat a cada 30s) para a aba de Produtividade. |
| `portal_settings` | 3 | Metas diárias (Voz 20/dia, Chat 30/dia), paginação e modo da barra superior. |
| `audit_logs` | 7 | Trilha completa de auditoria (quem fez o quê, quando e em qual registro — visível para Coordenação). |

---

## 5. Catálogo da API REST (`/api/*` · 40 Rotas)

| Módulo | Rotas Principais | Métodos |
|---|---|---|
| **Autenticação & Perfil** | `/api/auth/login`, `/api/auth/logout`, `/api/auth/me`, `/api/profile`, `/api/profile/avatar`, `/api/session/heartbeat` | `GET`, `POST`, `PUT` |
| **Monitoria & Workflow** | `/api/scorecards`, `/api/agents`, `/api/agents/<id>/kpis`, `/api/fcr/lookup`, `/api/evaluations`, `/api/evaluations/<id>/(approve\|dispute\|close\|adjudicate)`, `/api/evaluations/export` | `GET`, `POST`, `PUT`, `DELETE` |
| **Mídia, STT & IA RAG** | `/api/media/upload`, `/api/media/reanalyze`, `/api/copilot`, `/api/ai/status`, `/api/ai/config`, `/api/ai/test`, `/api/ai/calibrations` | `GET`, `POST`, `PUT` |
| **Analítica BI & Disparo** | `/api/analytics/operational`, `/api/analytics/operator/<id>`, `/api/analytics/ai-insight`, `/api/analytics/dispatch-diagnostic`, `/api/analytics/dispatches` | `GET`, `POST` |
| **Calibração COPC** | `/api/calibrations`, `/api/calibrations/<id>/(score\|ai-score\|update)`, `/api/calibrations/upload-evidence`, `/api/calibrations/schedule` | `GET`, `POST`, `DELETE` |
| **Power BI, Gestão & Prod.** | `/api/powerbi/status`, `/api/powerbi/sync`, `/api/productivity`, `/api/users`, `/api/settings`, `/api/audit-logs` | `GET`, `POST`, `PUT`, `DELETE` |

---

## 6. Como os Motores Matemáticos e de IA Funcionam por Dentro

1. **RAG em Memória (`ai_engine.py → load_kb_rag_index`):**
   - Ao iniciar, lê todos os 73 artigos de `kbCajuiDados.json` + `kbCajuiPlanos.js` + `KB_FRAUDE_CAJUI.md` + `KB_TRANSFERENCIAS_CAJUI.md`, tokeniza cada documento e busca os Top-5 artigos por sobreposição de termos relevantes + injeta as regras aprovadas de `ai_calibration_suggestions` diretamente no *system prompt*.
2. **Telemetria de Silêncio (apenas Voz):**
   - Regex `^\[(\d{1,2}):(\d{2})\]\s*([^:]+):` calcula o atraso da 1ª fala do operador (`>5s` = penalidade proporcional, nunca zera sozinho) e intervalos sem resposta (`≥30s` alerta, `>60s` = `NCG-02`). Bloqueada automaticamente em canais digitais assíncronos (WhatsApp/Chat/Reclame Aqui).
3. **Tendência Dinâmica (Regressão Linear OLS — `analytics_v12.py`):**
   - Para uma série temporal $(x_i, y_i)$, calcula o coeficiente angular $b = \frac{\sum (x_i - \bar{x})(y_i - \bar{y})}{\sum (x_i - \bar{x})^2}$ e projeta o próximo período ($\hat{y}_{t+1} = y_t + b$). Classifica automaticamente em **Melhora 📈**, **Estável ➡️** ou **Queda 📉**.
4. **Esforço Mínimo Individual por Integrante (`compute_trend_and_minimum_effort`):**
   - Dado o gap da equipe $\Delta_{\text{equipe}} = \text{Meta} - \bar{y}$ com $N$ integrantes, o esforço total necessário é $E_{\text{total}} = \max(0, \Delta_{\text{equipe}} \cdot N)$. Cada operador abaixo da meta recebe uma fração proporcional ao seu déficit $d_i = \max(0, \text{Meta} - y_i)$: $e_i = E_{\text{total}} \cdot \frac{d_i}{\sum d_j}$, respeitando tetos realistas (ex.: QA ≤ 100, CSAT ≤ 5,0). O impacto na média do time é exatamente $+\frac{e_i}{N}$.
5. **Correlação de Pearson *r* & Quartis BPO:**
   - $r = \frac{\sum (x_i - \bar{x})(y_i - \bar{y})}{\sqrt{\sum (x_i - \bar{x})^2 \sum (y_i - \bar{y})^2}}$. Os 240 operadores são ranqueados pelo índice composto (`40% QA + 25% CSAT + 20% FCR + 15% TMA`) e particionados em `Q1` (Top 25%), `Q2`, `Q3` e `Q4` (Crítico 25%).
6. **Zero Scroll Jump & Print PNG (Frontend):**
   - Antes de atualizar o DOM da Analítica, salva `window.scrollY`, mantém o conteúdo atual visível durante o `fetch` (mostrando apenas um selo fixo) e restaura `window.scrollTo({ top: savedY, behavior: 'instant' })` no `requestAnimationFrame`. O Print PNG desenha o relatório executivo em um `<canvas>` 1280×860 nativo e exporta via `canvas.toDataURL('image/png')`.

---

## 7. Playbook Passo a Passo: Como Criar Outro Projeto Igual do Zero

Siga exatamente estas **8 etapas** para replicar este ecossistema para qualquer outro setor (Banco Digital, Plano de Saúde, E-commerce, SaaS, Logística):

### Etapa 1 — Definir o Universo de Negócio & Regras (Dia 1)
1. Crie um documento institucional (`empresa.html`) definindo: nome fictício, produtos/planos, cidades/sites, metas de KPIs, organograma, turnos (ex.: 6h20 · NR-17), canais e eventos históricos do ano.
2. Escreva a Base de Conhecimento estruturada em JSON (`kbDados.json`) + regras críticas eliminatórias (NCGs: LGPD, regulatório do setor, fraude, conduta) + os 5 Pilares de Causa Raiz.

### Etapa 2 — Gerar os Dados Brutos Correlacionados (Dia 1–2)
1. Escreva um gerador determinístico (`random.Random(seed)`) que produza:
   - **Matriz de Colaboradores** (CPFs válidos no Módulo 11, matrículas únicas, e-mails, hierarquia completa, admissão e escala).
   - **Operadores** correlacionados 1:1 pela matrícula, com **pausas NR-17 (`10+20+10 = 40 min`)** escalonadas em ondas e **exclusividade estrita de canal**.
   - **KPIs Mensais (12M) e Semanais** derivados de variáveis latentes (para garantir correlações matemáticas reais como `Rec24h × CSAT < -0,85` e reconciliação semanal → mensal).
2. Exporte em `.xlsx` (OOXML `zipfile`) e CSV (`utf-8-sig`).

### Etapa 3 — Gerar o Projeto Power BI Desktop `.pbip` em Star Schema (Dia 2)
1. Separe os CSVs em Dimensões (`dCalendario`, `dSemanas`, `dColaboradores`, `dOperadores`) e Fatos enxutas (`fKPIs_Mensal`, `fKPIs_Semanal`).
2. Gere a pasta `.pbip` padrão v1.0 (`*.pbip`, `SemanticModel/definition.pbism` + `model.bim`, `Report/definition.pbir` + `report.json` + tema JSON).
3. **Regra de ouro em Windows PT-BR:** nas queries Power Query M, use sempre `Table.TransformColumnTypes(..., "en-US")` ao ler CSVs com ponto decimal!

### Etapa 4 — Construir o Backend Python + SQLite (Dia 3)
1. Crie `init_database()` com `CREATE TABLE IF NOT EXISTS` para usuários, sessões, fichas, monitorias, KPIs, calibrações e logs.
2. Suba um `ThreadingHTTPServer` expondo rotas REST JSON (`/api/*`) com validação RBAC por perfil (`_require_auth(ALLOWED_ROLES)`) e auditoria automática (`write_audit_log`).

### Etapa 5 — Integrar a Camada de IA Híbrida (Dia 4)
1. Implemente um cliente HTTP puro (`urllib.request`) suportando Gemini, Groq e Ollama com configuração isolada em `data/ai_config.json` (protegido no `.gitignore`).
2. Monte um indexador **RAG em memória** sobre sua KB + fila de aprovação humana de sugestões da IA (`ai_calibration_suggestions`) para calibração contínua.

### Etapa 6 — Construir o Frontend SPA + BI Interativo (Dia 5–6)
1. Crie um script gerador (`gerar_portal_monitoria.py`) que empacota CSS (com variáveis claras/escuras bem definidas), HTML e módulos JS (`analytics_frontend_v12.js`) em um único HTML leve.
2. Use SVGs vetoriais nativos para Donut, Pareto 80/20 Dual-Axis, Scatter KPI×KPI e Barras Agrupadas, implemente preservação de scroll (`getCurrentScrollY`/`restoreScrollY`) e exportação PNG via Canvas 2D.

### Etapa 7 — Criar o Conector Bidirecional Power BI ↔ Portal (Dia 6)
1. Crie `powerbi_connector.py` para ler os CSVs do Star Schema com cache por `mtime`, sincronizar `agent_kpis` no SQLite, exibir o perfil completo do operador na tela do monitor, validar horários contra turno + pausas NR-17 e gravar de volta (*write-back*) novas monitorias no CSV do Power BI.

### Etapa 8 — Homologar, Proteger Credenciais e Documentar (Dia 7)
1. Automatize 4 validações obrigatórias:
   - `python -m py_compile src/*.py` (zero erro Python)
   - `node --check` no JS extraído do HTML (zero erro JS)
   - Auditoria de variáveis CSS indefinidas, views e handlers `onclick`
   - Auditoria do `.pbip` (chaves únicas, 0 FKs órfãs, 100% visuais resolvidos)
2. Garanta `.gitignore` bloqueando chaves API, uploads e `.db` local, e gere a documentação executiva + manual técnico em PDF via Chrome/Edge Headless (`--headless=new --print-to-pdf`).
