# Visão Geral & Roadmap Completo · Projeto Cajuí Fibra & Cajuí Móvel (CX, Qualidade, BI & IA)

> **Caminho local da pasta do projeto:** `c:\Users\jesic\OneDrive\Documentos\Perfil Profissional\Dashboard\Projeto Cajuí`  
> **Status geral:** **Release `v1.0` Oficial Concluída e Publicada!** *(Evoluções futuras em `v2.0+`)*  
> **Última consolidação:** 02/01/2027  
> **Autora:** Jesica Sousa (*CX & Quality Analytics · QA de IA*)  
> **Escopo & LGPD:** Empresa 100% fictícia (**Cajuí Fibra & Cajuí Móvel**), com colaboradores, CPFs, clientes, contratos, gravações e atendimentos **100% sintéticos**.

---

## Links Oficiais Online & Deploy

| Recurso | Endereço Oficial |
|---|---|
| **Hub Online (GitHub Pages)** | https://1sjesz.github.io/cajui-fibra-case/ |
| **Repositório GitHub (Público)** | https://github.com/1sJESz/cajui-fibra-case |
| **Portal Cajuí QA Ao Vivo (Render)** | https://cajui-fibra-qa.onrender.com |
| **Deploy 1-Clique no Render (Blueprint)** | https://dashboard.render.com/blueprint/new?repo=https://github.com/1sJESz/cajui-fibra-case |
| **Salesforce Service Cloud (Org Dev)** | App **KB Cajuí Fibra** (`Atendimento_KB__c` — `600/600` importados) |

---

## 1. Contexto de Negócio & Diagnóstico do Case

A **Cajuí Fibra & Cajuí Móvel** é um provedor regional fictício de fibra óptica FTTH e telefonia móvel operando nos **9 estados do Nordeste** (**22 cidades**):

- **Base de clientes (nov/2026):** `148.245` clientes ativos (`168.547` na base total).
- **Quadro oficial:** `650` colaboradores (`600` próprios + `50` técnicos terceirizados).
- **Operação de atendimento:** `240` operadores distribuídos em 3 sites — **Fortaleza (`124`)**, **Recife (`68`)** e **Natal (`48`)** — organizados em 3 turnos (escala 6x1), com **exclusividade estrita de canal** (`0` sobreposição Voz × Chat) e **pausas NR-17 escalonadas (`10 + 20 + 10 = 40 min`)**.
- **Stack tecnológica oficial:** **Genesys Cloud CX · Salesforce Service Cloud · Blip · Olos · IXC Provedor · Zabbix**.
- **O gargalo real do case:** em novembro/2026 a central recebeu **`110.096` contatos** (`95.034` humanos), mas a monitoria humana cobria apenas **`0,9%`** do volume L1 (`2` analistas de Qualidade, `2` monitores de Chat/Digital com capacidade de `30/dia` cada e `1` monitor de Voz com capacidade de `20/dia`).

### Problemas Mapeados (`P1` a `P9`)

| Código | Problema / Desvio de Negócio | Metodologia / Solução Conectada |
|---|---|---|
| **P1** | Reincidência técnica: lote ONT **Velox VX-200** e terceirizada (**Fibra Rápida Serviços**) | DMAIC / Black Belt + Power BI |
| **P2** | Visita improdutiva (reduzida após confirmação via WhatsApp em 04/08) | Antes × Depois / Controle |
| **P3** | Pico de *"Fatura não chegou"* após migração de cobrança (mar → abr) | PDCA |
| **P4** | Lentidão em Mossoró (saturação de OLT) + OS *"sem defeito encontrado"* | Ishikawa + 5 Porquês |
| **P5** | Assistente virtual **Caju** (Blip) gerando falsa resolução / baixa contenção em quedas massivas | Pareto + 5W2H + **Ficha `SC-AI-QA`** |
| **P6** | Diagnóstico remoto falho gerando reparos sem defeito e Recontato 24h acima da meta (`4%`) | Causa raiz + **KB Salesforce (73 artigos)** |
| **P7** | Baixa cobertura humana (`0,9%`) e necessidade de calibração entre monitores/supervisores | MSA (`Kappa`) + **Portal Cajuí QA + Auditor IA** |
| **P8** | Churn mensal (`1,7%` vs meta `1,4%`), retenção (`28,5%` vs `40%`) e fraude no Chip Cajuí Móvel | `SC-COMMERCIAL` (`kbCajuiPlanos.js`) + `SC-FRAUD` |
| **P9** | Novo vetor CX: **Agentes Pessoais de IA** tentando cancelar/reembolsar sem código OTP | **Ficha `SC-AI-CLIENT`** (*"Sem código, sem alteração"*) |

---

## 2. Tudo o Que Já Foi Feito e Validado (Status Atual)

### Frente 1 — Identidade, Governança & Hub Online (GitHub Pages)
- [x] Hub público publicado em [index.html](index.html) (`.nojekyll`) na identidade **Verde Cajuí** (`Archivo Black` + `Montserrat`), conectando documentação, PDFs e o Portal Render ao vivo.
- [x] Documento institucional completo ([cajui_fibra_empresa.html](cajui_fibra_empresa.html)) e guia de identidade ([marca_cajui_fibra.html](marca_cajui_fibra.html)).
- [x] Painel interativo de OKRs ([okr.html](cajui_fibra_fase1/cx-quality-analytics/dashboard/okr.html)) e Trilha Oficial de Monitoria v3 ([TRILHA_MONITORIA_CAJUI.md](cajui_fibra_fase1/cx-quality-analytics/docs/TRILHA_MONITORIA_CAJUI.md)).

### Frente 2 — Dados Brutos Correlacionados & NR-17
- [x] Matriz oficial de **`650` colaboradores** ([Matriz_Colaboradores_e_KPIs_Cajui.xlsx](dados_brutos/Matriz_Colaboradores_e_KPIs_Cajui.xlsx), [funcionarios_cajui.xlsx](funcionarios_cajui.xlsx) e [funcionarios_cajui.csv](funcionarios_cajui.csv)) com CPFs sintéticos válidos no Módulo 11, matrículas únicas, hierarquia completa (Diretoria → Gerência → Coordenação → `14` Supervisores → `240` Operadores) e e-mails `@cajuifibra.com.br`.
- [x] **`240` operadores correlacionados 1:1** com **`0` violações** de exclusividade de canal (Voz × Chat) ou pausas NR-17 (`10+20+10 = 40 min`).
- [x] Histórico de **12 meses (Jan–Dez/2026) + 9 semanas (Nov/Dez)** calibrado com **desafios reais de negócio** (*queda em Outubro → reação em Novembro → avanço em Dezembro, mantendo gaps claros frente às metas*):
  - `Nota QA`: Out `65,7` → Nov `71,6` → Dez `73,9` *(meta `≥ 90`)*
  - `CSAT`: Out `2,84` → Nov `3,12` → Dez `3,27` *(meta `≥ 4,0`)*
  - `Recontato 24h`: Out `7,94%` → Nov `6,81%` → Dez `6,09%` *(meta `≤ 4,0%`)*
  - `TMA`: Out `625s` → Nov `592s` → Dez `575s` *(meta `≤ 540s`)*
  - `TPH`: Out `3,35` → Nov `3,50` → Dez `3,58` *(meta `≥ 4,0`)*
  - `Escalonamento L2`: Out `11,4%` → Nov `9,9%` → Dez `9,0%` *(meta `≤ 7,0%`)*
- [x] Correlações reais de Pearson preservadas: `Rec24h × CSAT = -0,919`, `FCR × CSAT = +0,912`, `L2 × Rec24h = +0,991`, `TMA × TPH = -0,898`.

### Frente 3 — Salesforce Service Cloud (`KB Cajuí Fibra`)
- [x] App **KB Cajuí Fibra** instalado e validado na org Developer Edition com **`73` artigos oficiais** (`kb_upgrade_planos/`), além das KBs específicas [KB_FRAUDE_CAJUI.md](cajui_fibra_fase1/cx-quality-analytics/docs/KB_FRAUDE_CAJUI.md) e [KB_TRANSFERENCIAS_CAJUI.md](cajui_fibra_fase1/cx-quality-analytics/docs/KB_TRANSFERENCIAS_CAJUI.md).
- [x] Motor transparente de planos (`kbCajuiPlanos.js`): Fibra (`500 Mega R$ 79,90 · 700 Mega R$ 89,90 · 1 Giga R$ 99,90 · 1,5 Giga R$ 119,90`) + Cajuí Móvel (`10/25/40/100 GB`) sob a regra *"indicar o menor plano que atende"*.
- [x] Base completa de **`168.547` clientes** carregada via Static Resources (`kb_cajui_todos_os_clientes/`).
- [x] Importação real via Data Import Wizard no objeto `Atendimento_KB__c`: **`600 / 600` registros importados com `0` falhas** (Job `750fj0000138lkH`, `14/14` campos mapeados).

### Frente 4 — Base de Dezembro/2026 & 60 Áudios `.wav` Reais
- [x] **`1.200` atendimentos correlacionados** em `contatos_dezembro_2026/` ([Base_Atendimentos_Dezembro_2026.xlsx](contatos_dezembro_2026/Base_Atendimentos_Dezembro_2026.xlsx), [Base_Atendimentos_Dezembro_2026.csv](contatos_dezembro_2026/Base_Atendimentos_Dezembro_2026.csv) e espelho [fAtendimentos_Dez2026.csv](powerbi/star_schema_csv/fAtendimentos_Dez2026.csv)):
  - **`0` violações** de canal exclusivo, turno ou pausas NR-17 (`10+20+10`).
  - **`100` cadeias FCR completas (`230` contatos ligados)** entre 1ª, 2ª e 3ª chamada.
  - **Mix realista:** `436` Meta 100%, `286` Parcial 80%, **`116` abandonos transferidos direto para pesquisa CSAT (nota 1)**, `114` outros NCGs (Fraude/religue >30d, RGC/Venda sem aceite, LGPD/Postura/Muda fake) e `248` causas dos pilares Cliente (incl. erro de escala `10→1`), Ferramenta/Headset e Processo/Empresa.
  - **Classificação no Salesforce controlada:** `831` corretas · `190` incorretas/divergentes · `179` em branco.
  - **`60` gravações reais `.wav` neurais PT-BR (`65,09 MB`)** em `contatos_dezembro_2026/audios_wav/` + **`1.200` transcrições `.txt`** + **`1.200` sidecars `.meta.json`**.

### Frente 5 — Portal Cajuí QA Full-Stack Online (Render), BI V12 & Monitoria por IA
- [x] Backend Python 3.12 + SQLite ([portal_monitoria_app.py](cajui_fibra_fase1/cx-quality-analytics/src/portal_monitoria_app.py)): `14` tabelas relacionais, `40+` rotas REST, RBAC de `5` perfis (`coordinator`, `qa_analyst`, `monitor`, `supervisor`, `agent`), senha única de ciência (`CJ-XXXX`) e trilha de auditoria.
- [x] Deploy em nuvem gratuita no **Render** (`render.yaml`, `Dockerfile`, `requirements.txt`, `config.example.env`) com hidratação automática de seed e streaming de áudio com **HTTP `Range` (`206 Partial Content`)**.
- [x] Frontend SPA responsivo ([gerar_portal_monitoria.py](cajui_fibra_fase1/cx-quality-analytics/src/gerar_portal_monitoria.py) / [portal_monitoria.html](cajui_fibra_fase1/cx-quality-analytics/dashboard/portal_monitoria.html)): barra superior translúcida estilo site, modos claro/escuro, **Produtividade** separada da **Analítica**, perfil com avatar e alertas sonoros de áudio/envio.
- [x] **12 fichas de monitoria** com **5 Pilares de Causa Raiz** obrigatórios nas fichas diagnósticas (FCR 24h, CSAT e Transferência) e blocos eliminatórios NCG (incluindo Fraude `KB-FRD`).
- [x] **Motor de IA Híbrida + RAG** ([ai_engine.py](cajui_fibra_fase1/cx-quality-analytics/src/ai_engine.py)): revisão obrigatória da transcrição antes da avaliação automática, telemetria de silêncio, fila de sugestões aprovadas pela Analista e trava contra falsos positivos.
- [x] **Módulo de Calibração COPC:** Analista × Supervisores × Monitores × Cliente × IA com anexo de áudio/chat, evidência CRM, classificação sistêmica, Match %, MAE, viés, Falsos 100 e agenda semanal.
- [x] **Analítica Operacional & Diagnóstico BI V12** ([analytics_v12.py](cajui_fibra_fase1/cx-quality-analytics/src/analytics_v12.py) e [analytics_frontend_v12.js](cajui_fibra_fase1/cx-quality-analytics/src/analytics_frontend_v12.js)): 5 sub-abas sem *scroll jump*, Matriz **KPI × KPI**, **Pareto 80/20**, barras de Pearson, **Quartis BPO (`Q1`–`Q4`)**, **Tendência Linear (OLS)**, **Esforço Mínimo Individual** e **Card Verde Executivo** com Print PNG via Canvas 2D.
- [x] **Monitoria por IA (Auto-QA) em lote** ([ai_qa_batch.py](cajui_fibra_fase1/cx-quality-analytics/src/ai_qa_batch.py) e [ai_qa_frontend.js](cajui_fibra_fase1/cx-quality-analytics/src/ai_qa_frontend.js)): **`1.200` auditorias**, semáforo operacional (`230` 🔴 / `645` 🟡 / `325` 🟢), detector dedicado de abandono para pesquisa CSAT (`NCG-02`), `+78,2h/mês` salvas, **Biblioteca dos `60` áudios `.wav`** (player + botão de download) e exportação CSV para Power BI ([fMonitoria_IA_Dez2026.csv](powerbi/star_schema_csv/fMonitoria_IA_Dez2026.csv)).

### Frente 6 — Power BI Desktop (`.pbip`) & Conector Bidirecional
- [x] Projeto oficial Power BI Desktop ([Cajui_CX_Quality_BI.pbip](powerbi/Cajui_CX_Quality_BI.pbip)) com **Star Schema de `8` tabelas** (`4` dimensões + `4` fatos), **`10` relacionamentos** (`9` ativos + `1` inativo `rel_ai_to_atend`), `0` chaves órfãs, **`61` medidas DAX em `6` pastas**, **`88` visuais em `7` páginas** e cultura `"en-US"` no Power Query M.
- [x] `fAtendimentos_Dez2026.csv` (`1.200` contatos, `100` cadeias FCR, `600` no Salesforce) e `fMonitoria_IA_Dez2026.csv` (`1.200` auditorias IA, `230` 🔴 / `645` 🟡 / `325` 🟢, `116` `NCG-02`, `60` `.wav`, `78,2h/mês` salvas, `Kappa = 0,898`) totalmente integrados ao modelo semântico e às páginas `6. Monitoria IA (Auto-QA)` e `7. Contatos Dez/26, FCR & SF`.
- [x] Conector bidirecional ao vivo ([powerbi_connector.py](cajui_fibra_fase1/cx-quality-analytics/src/powerbi_connector.py)) com *write-back* automático preservado (`156` operadores atualizados ao vivo).
- [x] Guia técnico de modelagem e DAX ([GUIA_POWERBI.md](powerbi/GUIA_POWERBI.md)).

### Frente 7 — Eval Harness de IA & Notebook 03 (MSA Kappa / Calibração COPC)
- [x] **Eval Harness independente** ([eval_harness/](cajui_fibra_fase1/cx-quality-analytics/eval_harness/) · [README](cajui_fibra_fase1/cx-quality-analytics/eval_harness/README.md)) em Python 3.12 stdlib (zero dependências externas): `22` casos Golden & Adversarial, `1.200` contatos gabaritados de Dez/2026 e `15` consultas RAG contra `86` documentos oficiais, relatório HTML offline na identidade Verde Cajuí, diff de baselines e `--fail-on-gate`.
- [x] **6 baselines versionados** em `eval_harness/baselines/`: `offline_v1/v2`, `gemini_golden_v1/v2` e `gemini_dec24_v1/v2`.
- [x] **Resultados comprovados entre baselines (`v1 → v2`):**

| Suíte / Motor | Amostra (`n`) | Evolução Comprovada (`v1 → v2`) |
|---|---:|---|
| **RAG Retrieval** *(IDF + stopwords PT-BR + boost título)* | `15` consultas / `86` docs | `Recall@1`: **`0,800 → 1,000`** · `MRR`: **`0,862 → 1,000`** *(`KB-040`: `#11 → #1`)* |
| **Dez/2026 · `engine-offline`** | `1.200` | `Pass`: **`36,3% → 98,4%`** · `Kappa`: **`0,662 → 1,000`** · `MAE`: **`13,05 → 1,65 pts`** · `Pilar`: **`36,3% → 98,6%`** |
| **Dez/2026 · `batch`** *(correção `14` rótulos `NCG-01 → NCG-08`)* | `1.200` | `Exato NCG`: **`93,9% → 100,0%`** |
| **Golden · Gemini 3.5 Flash Lite** | `22` | `Pass`: **`36,4% → 100,0%`** · `Kappa`: **`0,805 → 1,000`** · `MAE`: **`12,95 → 0,11 pts`** · `Falsos Zeros`: **`22,2% → 0,0%`** · `Pilar`: **`40,9% → 100,0%`** |
| **Dez/2026 estratificado · Gemini 3.5 Flash Lite** | `24` | `Pass`: **`66,7% → 91,7%`** · `Pilar`: **`83,3% → 100,0%`** · `MAE`: **`7,04 → 3,06 pts`** · `Bias`: **`-6,62 → -2,15 pts`** · `Kappa`: **`1,000`** · `F1 = 1,000` nos `7` NCGs (`02/03/06/07/08/09/11`) · `Guardrails`: **`100,0%`** |

- [x] **Notebook 03 executado com saídas reais embarcadas:** [03_MSA_Kappa_Eval_Harness_IA.ipynb](cajui_fibra_fase1/cx-quality-analytics/notebooks/03_MSA_Kappa_Eval_Harness_IA.ipynb) (MSA / Gage R&R por atributos, Cohen's Kappa com IC 95% bootstrap, evolução `v1 → v2`, cenários/NCG e RAG Retrieval).

### Frente 8 — Documentação Executiva & Técnica
- [x] **Documentação Executiva de BI & Qualidade (6 páginas A4):** [Documentacao_Executiva_BI_Cajui_QA.pdf](Documentacao_Executiva_BI_Cajui_QA.pdf)
- [x] **Manual Técnico de Arquitetura & Reconstrução em 8 Etapas (7 páginas A4):** [Manual_Tecnico_Arquitetura_Cajui_QA.pdf](Manual_Tecnico_Arquitetura_Cajui_QA.pdf) e [MANUAL_TECNICO_ARQUITETURA_CAJUI.md](cajui_fibra_fase1/cx-quality-analytics/docs/MANUAL_TECNICO_ARQUITETURA_CAJUI.md)

---

## 3. O Futuro do Projeto — Roadmap Completo (`v1.0` & `v2.0+`)

### Curto Prazo — Fechamento da `v1.0 Oficial`

- [x] **Etapa 1A — Upgrade Power BI `.pbip` (Concluído em 02/01/2027)**
  - `fAtendimentos_Dez2026.csv` e `fMonitoria_IA_Dez2026.csv` conectados no modelo semântico de `powerbi/Cajui_CX_Quality_BI.pbip` (`8` tabelas / `10` relacionamentos / `0` chaves órfãs).
  - `27` novas medidas DAX criadas (`61` no total), incluindo **Cobertura IA %**, **Semáforo 🔴/🟡/🟢**, **Kappa MSA (IA × Humano e IA × Gabarito)**, **Abandonos CSAT (`NCG-02`)**, **Horas Salvas/Mês** e **Impacto por Pilar em `pp`**.
  - `2` novas páginas visuais adicionadas (`6. Monitoria IA (Auto-QA)` e `7. Contatos Dez/26, FCR & SF` → `7` páginas / `88` visuais, `0` vínculos quebrados).
- [ ] **Etapa 1B — Validação Prática no Portal Online (Render)**
  - Realizar auditorias práticas no Portal Render sobre contatos reais de Dez/2026 (áudios `.wav`, chat, WhatsApp, canais críticos, cadeias FCR 1ª→2ª→3ª chamada e revisão de abandonos).
- [x] **Etapa 2 — Notebooks Estatísticos `01`, `02` e `03` + Publicação HTML (Concluído em 02/01/2027)**
  - `01_Panorama_CX_Pareto_PDCA.ipynb` (+ HTML): `403.281` atendimentos, Pareto 80/20 (Top 4 = `77,7%`), PDCA P3 (`-87,7%`, `~1.114 h/mês` salvas, `p < 0,0001`), Bot Caju na massiva P5 (`4,2%` vs `54,4%` URA) + 5W2H e `4` gráficos SVG.
  - `02_DMAIC_BlackBelt_Reincidencia_Tecnica.ipynb` (+ HTML): `76.016` OS & `85.564` clientes, DPMO/Sigma, VX-200 (`RR = 2,61x`), terceirizada (`RR = 1,54x`), Mossoró OLT (`26,6% → 51,9%`), MRR perdido (`R$ 1,20M/mês`), `p-Chart` WhatsApp `04/08` (`-56,7%`, `4` meses abaixo do LCL) e `5` gráficos SVG.
  - `03_MSA_Kappa_Eval_Harness_IA.ipynb` (+ HTML): MSA / Calibração COPC (`Kappa = 0,895` SQLite · `1,000` Golden/Dez24 v2 · `RAG MRR = 1,000`).
  - Os **3 HTMLs** foram publicados em `dashboard/notebooks/` e linkados no hub [index.html](index.html).
- [x] **Etapa 3 — Vitrine Visual & Evidências (`docs/img/`) (Concluído em 02/01/2027)**
  - `7` ativos visuais limpos e sem marca d'água em `docs/img/` (infográfico mestre, Pareto SVG, PDCA SVG, VX-200 × Terceirizada SVG, print ao vivo `p-Chart` GitHub Pages, Portal Cajuí QA e Salesforce `Atendimentos da KB`).
  - Relatório do **Eval Harness de IA** publicado online em `cajui_fibra_fase1/cx-quality-analytics/dashboard/eval_harness_report.html`.
- [x] **Etapa 4 — `README.md` Final & Lançamento `v1.0` (Concluído em 02/01/2027)**
  - Capa executiva definitiva publicada na raiz ([README.md](README.md)) unificando Problema → 5 Pilares → Resultados Reais → Vitrine Visual → Como Executar → Roadmap `v2.0+`.
  - Selo *WIP* substituído por **`Release v1.0 · Oficial`** no hub [index.html](index.html).

### Médio & Longo Prazo — Evolução `v2.0+`

- [x] **Etapa 5 — Coach IA Cajuí Autoalimentado (`v2.0` / `V15.0–V15.4` — Concluído em 02/01/2027)**
  - Assistente inteligente de coaching 1:1 e **Modo Operador** autoalimentado pelas **86 KBs**, **12 fichas de monitoria** e **atendimentos bons e ruins anonimizados** (`get_agent_kpis`, `get_agent_effort_plan`, `get_recent_audits`, `search_kb_hybrid`, `get_scorecard_guidelines`, `get_best_and_worst_examples`, `create_roleplay_drill`, máx. `4`/turno, RBAC estrito e `llm_telemetry`).
  - **Evoluções Voice IA (`V15.1–V15.4`):** streaming binário até `250 MB`, downsampling `16 kHz` mono, sidecar auto-pairing, HTTP Range `206`, detecção DSP de ruído/micro-quedas invariante à taxa de amostragem, bloco **VOC · Voz do Cliente**, **Inteligência de Negócio**, `FORA-CTX`, `KB-GAP`, `FCR-24H`, `NCG-10/12/13/14` e lote de validação de **20 áudios `.wav`** (`REC01–REC20`).
  - **Eval de Agente no `eval_harness/`:** suíte `agent_cases.json` (`10` cenários · baseline `agent_v1`) validando *Tool Call Accuracy* (`100%`), *Grounding* (`100%`), *RBAC Safety* (`100%`) e *Loop Bound ≤ 4* (`100%`).
- [x] **Etapa 6 — Escala, Engenharia & CI/CD (`v2.x` / `V15.5-CloudScale` — Concluído em 02/01/2027)**
  - Workflow no **GitHub Actions** (`.github/workflows/ai-eval-gates.yml`) executando `py_compile`, `node --check`, suítes `V14`/`V15`/`V15.5` e `eval_harness/run_eval.py --mode compare-offline --suite all --compare-baseline offline_v3 --fail-on-gate` em cada commit/PR para impedir regressões de IA e RAG.
  - Persistência em nuvem (**PostgreSQL / Supabase + `pgvector` HNSW**) estruturada e conectada ao `db_adapter.py` com migrations `001` e `002` (RLS habilitado, `service_role`, incluindo `cajui_ai_qa_audits` sem bloquear o seed Dez/26 em *cold-start*).
  - **Biblioteca Unificada (`V15.5`):** contabiliza e destaca no topo novas submissões de áudio e documentos/planilhas (`.wav/.mp3/.ogg/.m4a/.webm/.docx/.pdf/.xlsx/.csv/.md/.txt`).
  - Pipeline automatizado de fechamento mensal em lote (`src/monthly_closing_pipeline.py`) com pareamento automático de metadados, modo idempotente (`--skip-existing`) e exportação de CSV Power BI, Excel executivo e resumo JSON.
- [x] **Etapa 7 — Segurança, DevSecOps & Red Team (`V16.0-SecHardened` — Concluído em 02/01/2027)**
  - Hardening completo do Portal (`CSP`, `nosniff`, `DENY`, *rate limiting* `429`, **PBKDF2-260k**, anti-*path traversal*, sanitização XSS) e `Dockerfile` *non-root* (`USER cajui` + `HEALTHCHECK`).
  - **PII Shield** (`mask_pii_for_external_llm`) ativo antes de APIs externas (Gemini/Groq) + defesa contra *prompt injection* + suíte `eval_harness/redteam_cases.json` (`18` ataques · gate **`Red Team Defense == 100%`**).
  - Esteira **DevSecOps** (`.github/workflows/security-scan.yml`: Gitleaks + Bandit SAST + `pip-audit`) e modelo formal **STRIDE** ([docs/THREAT_MODEL_STRIDE.md](docs/THREAT_MODEL_STRIDE.md)).

---

## 4. Mapa Real da Pasta Local

```text
c:\Users\jesic\OneDrive\Documentos\Perfil Profissional\Dashboard\Projeto Cajuí\
├── VISAO_GERAL_E_ROADMAP_PROJETO_CAJUI.md      ← Este documento consolidado (passado + presente + futuro)
├── PROGRESSO_ATUAL.md                          ← Checkpoint detalhado de entregas e métricas
├── ROADMAP.md                                  ← Roadmap estrutural pelos 5 pilares
├── index.html                                  ← Hub público online (GitHub Pages)
├── cajui_fibra_empresa.html                    ← Documento institucional oficial
├── marca_cajui_fibra.html                      ← Guia de identidade visual (Verde Cajuí)
├── funcionarios_cajui.csv / .xlsx              ← Quadro oficial de 650 colaboradores
├── Abrir_Portal_Monitoria.bat                  ← Atalho local 1-clique para o Portal QA (porta 8500)
├── Documentacao_Executiva_BI_Cajui_QA.pdf      ← Documentação executiva (6 págs A4)
├── Manual_Tecnico_Arquitetura_Cajui_QA.pdf     ← Manual técnico de arquitetura (7 págs A4)
├── Dockerfile / render.yaml / requirements.txt ← Infraestrutura de deploy no Render
├── config.example.env                          ← Modelo seguro de variáveis de ambiente
├── .gitignore / .nojekyll                      ← Proteção de segredos e configuração do Pages
├── dados_brutos/                               ← Matriz de colaboradores, operadores e KPIs 12M + semanal
├── contatos_dezembro_2026/                     ← 1.200 contatos, 60 WAVs, 1.200 TXT/meta e carga Salesforce 600
├── kb_upgrade_planos/                          ← KB oficial (73 artigos) e motor de planos
├── kb_cajui_todos_os_clientes/                 ← Base completa de 168.547 clientes e CRM
├── kb_cajui_salesforce/                        ← Artefatos Salesforce (KB Cajuí Fibra)
├── powerbi/
│   ├── Cajui_CX_Quality_BI.pbip                ← Projeto oficial Power BI Desktop
│   ├── Cajui_CX_Quality_BI.Report/             ← Relatório (7 páginas, 88 visuais)
│   ├── Cajui_CX_Quality_BI.SemanticModel/      ← Modelo semântico Star Schema (8 tabelas, 10 rels, 61 medidas DAX)
│   ├── GUIA_POWERBI.md                         ← Guia técnico de modelagem e DAX
│   └── star_schema_csv/                        ← dCalendario, dColaboradores, dOperadores, dSemanas, fKPIs, fAtendimentos_Dez2026, fMonitoria_IA_Dez2026
└── cajui_fibra_fase1/cx-quality-analytics/
    ├── dashboard/                              ← portal_monitoria.html, okr.html, okr_modelo.html e notebooks/*.html
    ├── docs/                                   ← Trilha QA v3, KBs Fraude/Transferências, Manuais MD/HTML/PDF, Credenciais
    ├── src/                                    ← Backend Python, IA Híbrida, Batch IA, Analítica V12, Geradores e Conector PBI
    ├── eval_harness/                           ← Eval Harness independente (Golden 22, Dez/26 1.200, RAG 15, 6 baselines)
    └── notebooks/                              ← 01_Panorama_CX_Pareto_PDCA.ipynb, 02_DMAIC_BlackBelt_Reincidencia_Tecnica.ipynb e 03_MSA_Kappa_Eval_Harness_IA.ipynb
```

---

## 5. Governança, LGPD & Higiene do Repositório

- **Proteção de segredos e arquivos locais:** o [`.gitignore`](.gitignore) bloqueia automaticamente `ai_config.json`, `*.db`, `uploads_portal/`, `_tts_cache/`, `.env`, `*.log`, arquivos legados grandes regeneráveis (`cx.db`, `conversas_auditoria.csv`, `atendimentos.csv`) e `.zip` duplicados.
- **Conformidade sintética:** todos os nomes, CPFs (Módulo 11), e-mails, contratos, protocolos, áudios `.wav` e diálogos são **100% sintéticos**, sem dados pessoais reais.
