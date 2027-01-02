# Roadmap · Projeto Cajuí Fibra & Cajuí Móvel (CX, Qualidade, Analytics & QA de IA)

> **Portfólio profissional de Jesica Sousa** — *CX & Quality Analytics · QA de IA*  
> **Empresa fictícia:** Cajuí Fibra & Cajuí Móvel (provedor regional de fibra óptica FTTH nos **9 estados do Nordeste** · **22 cidades** · **148.245 clientes ativos / 168.547 base total** em nov/2026 · **600 funcionários próprios + 50 técnicos terceirizados**). Todos os dados, pessoas e atendimentos são 100% sintéticos (LGPD).

## Links Oficiais Online & Deploy

| Recurso | Link |
|---|---|
| **Hub Online (GitHub Pages)** | https://1sjesz.github.io/cajui-fibra-case/ |
| **Repositório GitHub** | https://github.com/1sJESz/cajui-fibra-case |
| **Deploy 1-Clique do Portal QA + IA (Render)** | https://dashboard.render.com/blueprint/new?repo=https://github.com/1sJESz/cajui-fibra-case |
| **Portal Cajuí QA Ao Vivo (Render)** | https://cajui-fibra-qa.onrender.com |

---

## 1. Fonte Única da Verdade (Arquivos Oficiais Mais Atuais)

| Domínio | Arquivo / Pasta Oficial | Resumo |
|---|---|---|
| **Empresa, Estrutura & KPIs** | `cajui_fibra_empresa.html` | 600 colaboradores próprios + 50 terceirizados, 1.016.191 contatos Jan–Nov/26, KPIs de Nov/26 e stack oficial (**Genesys Cloud CX · Salesforce Service Cloud · Blip · Olos · IXC Provedor · Zabbix**). |
| **Quadro Oficial de Funcionários** | `funcionarios_cajui.csv` e `funcionarios_cajui.xlsx` | Todos os **650 colaboradores** (240 atendimento L1/L2/L3, 14 supervisores, 5 Qualidade, 4 coord./gerência, 4 diretoria, 38 NOC, 130 técnicos próprios + 50 terceirizados e áreas corporativas) com nomes brasileiros diversos e e-mail `@cajuifibra.com.br`. |
| **KB, Planos & Lógica de Suporte** | `kb_upgrade_planos/` (`kbCajuiDados.json`, `kbCajuiPlanos.js`, `kbCajui.js`) | **73 artigos oficiais**, 11 grupos, 6 canais com tom de voz, 17 desfechos de tabulação e **Planos Fibra (`500 Mega R$ 79,90` · `700 Mega R$ 89,90` · `1 Giga R$ 99,90` · `1,5 Giga R$ 119,90`)** + **Cajuí Móvel (`10/25/40/100 GB`)** sob a regra transparente *"indicar o menor plano que atende"*. |
| **Base Completa de Clientes & CRM** | `kb_cajui_todos_os_clientes/` (`idx.json`, `kbCajuiCrm.js`, `base_de_conhecimento.xlsx`) | 168.547 clientes (148.245 ativos), faturas, eventos de rede, 76 submotivos e 22 cidades dos 9 estados do NE. |
| **Portal Cajuí QA & IA Híbrida** | `cajui_fibra_fase1/cx-quality-analytics/src/portal_monitoria_app.py` + `ai_engine.py` | Plataforma QM/CYF com login inteligente (`Admin` / `Agente`), 8 fichas (incluindo QA de IA e Agente Pessoal de IA), STT real + Copiloto RAG (Groq / Google Gemini / Ollama). |

---

## 2. Estrutura da Área de Qualidade (O Gargalo Real do Case)

Em novembro/2026 a central recebeu **110.096 contatos** (**95.034 humanos**), mas a monitoria humana cobria apenas **0,9%** do volume do L1:

| Papel | Qtd | Canal / Foco | Capacidade Realista (5x2) |
|---|---:|---|---|
| **Diretoria / Gerência / Coordenações** | 4 + 4 | Operações, CX, Suporte/L2, Fin/Vendas/Retenção e Ouvidoria | Governança e calibração |
| **Análise de Qualidade & CX** | **2** | **Jesica Sousa** e **Yasmin Carolina Feitosa Silva** | Auditorias críticas, recalibração, Power BI, KB Salesforce, Portal QA e Auditor IA |
| **Monitoria de Chat/Digital** | **2** | Priscila Beatriz e Wesley Gabriel · WhatsApp / Chat / E-mail | Até **30 conversas/dia** cada (**60/dia** bruto) |
| **Monitoria de Voz** | **1** | Felipe Paulo · Telefone 0800 (Genesys) | Até **20 ligações/dia** (**20/dia** bruto) — maior gargalo |
| **Supervisão de Atendimento** | **14** | 240 operadores (L1: 203 · L2: 30 · L3: 7) em 3 turnos (6x1) | Fechamento de feedback, Rechamada 7d, fila e escala |

> **Solução do case:** unir a **KB guiada no Salesforce** (prevenção na ponta), o **Portal Cajuí QA com Copiloto RAG e STT real** (produtividade e precisão da monitoria humana) e o **Auditor IA** (cobertura de 100% do gap não auditado + QA do Assistente Virtual Caju).

---

## 3. Problemas Mapeados no Case (KPIs Nov/2026)

| Código | Problema / Desvio | Metodologia / Entrega Conectada |
|---|---|---|
| **P1** | Reincidência técnica: lote ONT **Velox VX-200** e terceirizada (**Fibra Rápida Serviços**) | DMAIC / Black Belt + Power BI |
| **P2** | Visita improdutiva (reduzida após confirmação por WhatsApp em 04/08) | Antes × Depois / Controle |
| **P3** | Pico de *"Fatura não chegou"* após migração de cobrança (mar → abr) | PDCA |
| **P4** | Lentidão em Mossoró (saturação de OLT) + OS *"sem defeito encontrado"* | Ishikawa + 5 Porquês |
| **P5** | Assistente virtual **Caju** (Blip) gerando falsa resolução / baixa contenção em quedas massivas | Pareto + 5W2H + **Ficha `SC-AI-QA` (Contenção × Resolução)** |
| **P6** | Diagnóstico remoto falho gerando reparos sem defeito e Recontato 24h de 4,5% (meta 4%) | Causa raiz + **KB Salesforce (73 artigos)** |
| **P7** | Baixa cobertura humana (**0,9%**) e calibração entre monitores | MSA (Kappa) + **Portal Cajuí QA + Auditor IA** |
| **P8** | Churn mensal 1,7% (meta 1,4%), Retenção 28,5% (meta 40%) e fraude esporádica no Chip Cajuí Móvel | Ficha `SC-COMMERCIAL` (`kbCajuiPlanos.js`) + `SC-FRAUD` |
| **P9** | Novo vetor CX: **Agentes Pessoais de IA** tentando cancelar/pedir reembolso sem código OTP | **Ficha `SC-AI-CLIENT` ("Sem código, sem alteração na conta")** |

---

## 4. Checklist dos 5 Pilares

### Pilar 1 — Base, Empresa, Funcionários e Governança QA
- [x] Documento institucional atualizado (`cajui_fibra_empresa.html` — planos `500M/700M/1G/1,5G` + Cajuí Móvel, 22 cidades, 73 artigos KB, stack Genesys/Salesforce/Blip/Olos/IXC/Zabbix)
- [x] Quadro oficial unificado de **650 colaboradores** (`funcionarios_cajui.csv` + `funcionarios_cajui.xlsx`) com nomes brasileiros diversos e `@cajuifibra.com.br`
- [x] Trilha Oficial de Monitoria v3 (`docs/TRILHA_MONITORIA_CAJUI.md`) + 5 Pilares (`B+K = Falha Operacional`), RGC Anatel/CDC/LGPD em 100% das fichas e Módulos A/B/C/D + QA de IA
- [x] Amostras de teste realistas por ficha (`data/amostras_monitoria/por_ficha/` — 9 arquivos incluindo `.wav` reais, `KB-032` upgrade transparente, Bot Caju falsa resolução e Agente Pessoal de IA)

### Pilar 2 — Análises Estatísticas e Metodologias (`notebooks/`)
- [x] Notebook 01: Panorama de CX, Pareto de rechamada (Top 4 = 77,7%), PDCA de faturas (P3: -87,7%) e Bot Caju em massiva (P5: 4,2% vs 54,4%) + 4 gráficos SVG e HTML no GitHub Pages (`notebooks/01_Panorama_CX_Pareto_PDCA.ipynb`)
- [x] Notebook 02: DMAIC / Black Belt de reincidência técnica (VX-200 RR 2,61x), terceirizada (RR 1,54x), Mossoró OLT (26,6% → 51,9%), Churn/MRR (R$ 1,20M/mês) e `p-Chart` WhatsApp 04/08 (-56,7%) + 5 gráficos SVG e HTML no GitHub Pages (`notebooks/02_DMAIC_BlackBelt_Reincidencia_Tecnica.ipynb`)
- [x] Notebook 03: MSA / Calibração (Kappa / Gage R&R por atributos — P7) e benchmark Monitor Humano × Auditor IA × Gabarito + HTML no GitHub Pages (`notebooks/03_MSA_Kappa_Eval_Harness_IA.ipynb` + `eval_harness/`)

### Pilar 3 — Gestão Executiva: OKRs & Power BI (`dashboard/` e `powerbi/`)
- [x] Painel de OKRs gerado (`dashboard/okr.html` e `data/okr.json`)
- [x] Tema Power BI *Espresso Editorial* (`estilo/tema_powerbi_espresso.json`)
- [x] Guia técnico de modelagem, relacionamentos e medidas DAX (`powerbi/GUIA_POWERBI.md`)
- [x] Arquivo `.pbix`/`.pbip` no Power BI Desktop (`powerbi/Cajui_CX_Quality_BI.pbip` — 7 páginas, 8 tabelas Star Schema, 61 medidas DAX, 88 visuais)

### Pilar 4 — Operação na Ponta: KB no Salesforce (`kb_upgrade_planos/` + `kb_cajui_todos_os_clientes/`)
- [x] App `KB Cajuí Fibra` instalado e validado na org Developer Edition com 73 processos guiados
- [x] Base completa de 168.547 clientes via Static Resources (`kbCajuiIndice` + `kbCajuiClientes1..7` + `kbCajuiCrm`)
- [x] Motor transparente de planos (`kbCajuiPlanos.js` — `500M / 700M / 1G / 1,5G`, `KB-030`, `KB-032`, `KB-041`)
- [x] Copiloto de IA, `Atendimentos da KB` e `Melhorias de KB`
- [x] Capturar prints/evidências visuais do portfólio (`docs/img/` — Salesforce `Atendimentos da KB`, Portal QA, `p-Chart` GitHub Pages e SVGs vetoriais)

### Pilar 5 — Portal Cajuí QA (QM/CYF) & IA Generativa Real
- [x] **Portal Cajuí QA** em código 100% inglês (`portal_monitoria_app.py`, `ai_engine.py`, `gerar_portal_monitoria.py`) com interface PT-BR na identidade **Verde Cajuí**
- [x] Login inteligente (`Admin` × `Agente`) com RBAC automático (`coordinator`, `qa_analyst`, `monitor`, `supervisor`, `agent`), 264 usuários sincronizados com `funcionarios_cajui.csv`
- [x] **8 fichas completas**, cronômetro, salvamento automático de rascunho, upload real de áudio/chat + gravador de microfone, edição/divisão de falas na transcrição, alerta automático de NCG com marcação em 1 clique, botão ON/OFF de ajuda da IA, Copiloto contínuo RAG conectado à KB mais atual (`kb_upgrade_planos`), ACR cascata (Pilar → Motivo → Submotivo), sugestão de fala no recado ao operador, PDF, contestação item a item, ciência com senha única (`CJ-XXXX`) e exportação CSV
- [x] **IA Real Híbrida** validada ao vivo (Google Gemini `gemini-3.5-flash-lite` / Groq `whisper-large-v3-turbo` + `llama-3.3-70b-versatile` / Ollama local) com `.gitignore` protegendo credenciais
- [x] **Analítica Operacional & Diagnóstico BI V12** (6 KPIs MoM/WoW, sub-abas sem scroll jump, Matriz KPI × KPI configurável, Pareto 80/20 real, evolução semanal de calibração por supervisor, Motor de Tendência & Esforço Mínimo Individual, Card Verde de Diagnóstico com planos de ação comprovados, Print PNG e disparo de e-mails)
- [x] **Coach IA Cajuí (`v2.0` / `V15.0–V15.4` — Concluído em 02/01/2027):** assistente inteligente de coaching personalizado para operadores e supervisores **autoalimentado** pelas **86 KBs**, **12 fichas de monitoria** e **atendimentos bons e ruins anonimizados** (`get_agent_kpis`, `get_agent_effort_plan`, `get_recent_audits`, `search_kb_hybrid`, `get_scorecard_guidelines`, `get_best_and_worst_examples`, `create_roleplay_drill`, máx. `4`/turno, RBAC estrito e `llm_telemetry`).
  - **Voice IA & Lote (`V15.1–V15.4`):** streaming binário até `250 MB` (`POST /api/ai-qa/upload-stream`), downsampling automático `16 kHz` mono para STT, pareamento automático de metadados (`sidecar`), Range `206` no player, detecção DSP de ruído/chiado/micro-quedas invariante à taxa de amostragem, bloco **VOC · Voz do Cliente**, **Inteligência de Negócio** (upgrades/funcionalidades/App Cajuí), **Gate 0 `FORA-CTX`**, `KB-GAP`, `FCR-24H` e novos NCGs (`NCG-10/12/13/14`).
  - **Eval de Agente no `eval_harness/`:** suíte `agent_cases.json` (`10` cenários · baseline `agent_v1`) validando *Tool Call Accuracy* (`100%`), *Grounding* (`100%`), *RBAC Safety* (`100%`) e *Loop Bound ≤ 4* (`100%`).
- [x] **Etapa 6 — Escala, Engenharia & CI/CD (`v2.x` / `V15.5-CloudScale` — Concluído em 02/01/2027):**
  - **GitHub Actions CI/CD:** `.github/workflows/ai-eval-gates.yml` executando `py_compile`, `node --check`, `test_v14_universal_submission.py`, `test_v15_coach_agent.py`, `test_v155_cloud_and_library.py` e `eval_harness/run_eval.py --mode compare-offline --suite all --compare-baseline offline_v3 --fail-on-gate`.
  - **Persistência Cloud & `pgvector` HNSW (Supabase/PostgreSQL):** migrations `001_cajui_pgvector_and_persistence.sql` + `002_cajui_ai_qa_audits_persistence.sql` com RLS estrito (`service_role`), `search_path` protegido e sincronização automática em `db_adapter.py` (`cajui_evaluations`, `cajui_ai_qa_audits`, `cajui_ai_calibration_suggestions`, `cajui_llm_telemetry`).
  - **Biblioteca Unificada (`V15.5`):** contabiliza e exibe no topo novas submissões de todos os formatos (`.wav/.mp3/.ogg/.m4a/.webm/.docx/.pdf/.xlsx/.csv/.md/.txt`) com filtros rápidos (`Todas`, `Novas Submissões`, `Áudios`, `Docs & Planilhas`).
  - **Pipeline Mensal Automatizado:** `src/monthly_closing_pipeline.py` com pareamento automático de *sidecars*, idempotência (`--skip-existing`) e exportação de `fMonitoria_IA_<YYYY-MM>.csv`, `Fechamento_Monitoria_IA_<YYYY-MM>.xlsx` e `resumo_fechamento_<YYYY-MM>.json`.
- [x] **Etapa 7 — Segurança, DevSecOps & Red Team (`V16.0-SecHardened` — Concluído em 02/01/2027):**
  - **Hardening Portal & Container:** headers HTTP (`CSP`, `nosniff`, `DENY`, `Referrer-Policy`, `Permissions-Policy`, `COOP`, `HSTS`), *rate limiting* por IP/usuário (`HTTP 429`), **PBKDF2-HMAC-SHA256 (`260k` + migração automática de legado)**, validação anti-*path traversal*, sanitização XSS server-side e `Dockerfile` com usuário *non-root* (`USER cajui`) + `HEALTHCHECK`.
  - **PII Shield & Red Team:** mascaramento automático de CPF/CNPJ/e-mail/telefone/cartão/chaves antes de chamadas externas Gemini/Groq, defesa contra *prompt injection* + suíte `eval_harness/redteam_cases.json` (`18` ataques · gate `Red Team Defense == 100%`).
  - **DevSecOps & Threat Model:** workflow `.github/workflows/security-scan.yml` (**Gitleaks + Bandit SAST + pip-audit**) e modelo de ameaças formal [docs/THREAT_MODEL_STRIDE.md](docs/THREAT_MODEL_STRIDE.md).
- [x] **Dados Brutos & Carga Salesforce:** planilha matriz completa de colaboradores (`dados_brutos/Matriz_Colaboradores_e_KPIs_Cajui.xlsx`), histórico de 12 meses + semanal Nov/Dez de KPIs correlacionados e carga real de `600/600` casos no Salesforce (`Atendimento_KB__c`)
- [x] `README.md` final `v1.0` integrando todos os 5 pilares para publicação no GitHub e LinkedIn (+ Eval Harness HTML online)

---

## 5. Mapa Rápido da Pasta

```text
Projeto Cajuí/
├── ROADMAP.md                                  ← Este guia mestre
├── cajui_fibra_empresa.html                    ← Documento institucional atualizado (Espresso Editorial)
├── funcionarios_cajui.csv                      ← Quadro oficial de 650 colaboradores (fonte única)
├── funcionarios_cajui.xlsx                     ← Planilha Excel oficial (Funcionarios_Cajui + Resumo_por_Area)
├── Abrir_Portal_Monitoria.bat                  ← Atalho 1-clique para iniciar o Portal Cajuí QA (porta 8500)
├── .gitignore                                  ← Protege chaves de API, banco local e uploads no GitHub
├── kb_upgrade_planos/                          ← KB mais atual (73 artigos, kbCajuiPlanos.js, kbCajui.js)
├── kb_cajui_todos_os_clientes/                 ← Base completa de 168.547 clientes, kbCajuiCrm.js e Excel da KB
└── cajui_fibra_fase1/cx-quality-analytics/
    ├── docs/TRILHA_MONITORIA_CAJUI.md          ← Trilha Oficial de Monitoria v3 (atualizada)
    ├── docs/CREDENCIAIS_PORTAL_QA.md           ← Referência local de logins do Portal (264 usuários)
    ├── dashboard/portal_monitoria.html         ← Portal de Monitoria Cajuí QA (identidade Verde Cajuí)
    ├── dashboard/okr.html                      ← Painel de OKRs interativo (Espresso Editorial)
    ├── src/portal_monitoria_app.py             ← Servidor HTTP + SQLite do Portal Cajuí QA
    ├── src/ai_engine.py                        ← Motor de IA Híbrida + STT Real + RAG KB/Planos
    ├── src/gerar_portal_monitoria.py           ← Gerador do frontend HTML/JS do Portal
    ├── src/generate_employees_roster.py        ← Gerador reproduzível de funcionarios_cajui.csv/.xlsx
    ├── src/motor_dialogos_kb.py                ← Gerador realista de diálogos conectado à KB
    ├── eval_harness/                           ← Eval Harness de IA (Golden 22, Dez/26 1.200, RAG 15, baselines, HTML)
    ├── notebooks/03_MSA_Kappa_Eval_Harness_IA.ipynb ← Notebook 03 executado (MSA Kappa + Eval Harness)
    ├── data/amostras_monitoria/por_ficha/      ← 9 amostras de teste (1 por ficha + KB-032)
    └── powerbi/                                ← Guia DAX/modelagem e .pbix (próxima etapa)
```
