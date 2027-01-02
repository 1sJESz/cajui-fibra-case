# Progresso Atual · Projeto Cajuí Fibra & Cajuí Móvel (CX, Qualidade, BI & IA)

> **Status:** **Release `v1.0` Oficial Publicada!** *(próximas evoluções em `v2.0+`)*  
> **Última atualização:** 02/01/2027  
> **Autora:** Jesica Sousa (*CX & Quality Analytics · QA de IA*)  
> **Escopo:** Empresa 100% fictícia (**Cajuí Fibra & Cajuí Móvel**) com dados 100% sintéticos (LGPD).

## Links Oficiais Online & Deploy

| Recurso | Link |
|---|---|
| **Hub Online (GitHub Pages)** | https://1sjesz.github.io/cajui-fibra-case/ |
| **Repositório GitHub** | https://github.com/1sJESz/cajui-fibra-case |
| **Deploy 1-Clique do Portal QA + IA (Render)** | https://dashboard.render.com/blueprint/new?repo=https://github.com/1sJESz/cajui-fibra-case |
| **Portal Cajuí QA Ao Vivo (Render)** | https://cajui-fibra-qa.onrender.com |

---

## 1. O Que Já Foi Construído e Validado

### A. Governança, Estrutura Organizacional & Dados Brutos
- [x] **Documento institucional completo** ([cajui_fibra_empresa.html](cajui_fibra_empresa.html)) na identidade visual oficial (**Verde Cajuí**, fontes **Archivo Black** + **Montserrat**).
- [x] **Matriz completa de 650 colaboradores** ([dados_brutos/Matriz_Colaboradores_e_KPIs_Cajui.xlsx](dados_brutos/Matriz_Colaboradores_e_KPIs_Cajui.xlsx) e [funcionarios_cajui.xlsx](funcionarios_cajui.xlsx)) com CPFs sintéticos válidos no Módulo 11, matrículas únicas, hierarquia completa (Diretoria → Gerência → Coordenação → 14 Supervisores → 240 Operadores), tempo de empresa e turnos.
- [x] **240 operadores correlacionados 1:1** em 3 sites do Nordeste (**Fortaleza: 124 · Recife: 68 · Natal: 48**), com **exclusividade estrita de canal** (`0` sobreposição Voz × Chat) e **pausas NR-17 escalonadas (`10 + 20 + 10 = 40 min`)**.
- [x] **Histórico de 12 meses (Jan–Dez/2026) + 9 semanas (Nov/Dez)** recalibrado com **desafios reais de negócio** (*queda em Outubro → reação em Novembro → avanço em Dezembro, mantendo gaps claros para solução*):
  - `Nota QA`: Out `65,7` → Nov `71,6` → Dez `73,9` (meta `≥ 90`)
  - `CSAT`: Out `2,84` → Nov `3,12` → Dez `3,27` (meta `≥ 4,0`)
  - `Recontato 24h`: Out `7,94%` → Nov `6,81%` → Dez `6,09%` (meta `≤ 4,0%`)
  - `TMA`: Out `625s` → Nov `592s` → Dez `575s` (meta `≤ 540s`)
  - `TPH`: Out `3,35` → Nov `3,50` → Dez `3,58` (meta `≥ 4,0`)
  - `Escalonamento L2`: Out `11,4%` → Nov `9,9%` → Dez `9,0%` (meta `≤ 7,0%`)
  - **Correlações reais de Pearson:** `Rec24h × CSAT = -0,919`, `FCR × CSAT = +0,912`, `L2 × Rec24h = +0,991`, `TMA × TPH = -0,898`.

### B. Portal Cajuí QA & Analítica BI V12
- [x] **Backend modular Python 3.12 + SQLite** ([portal_monitoria_app.py](cajui_fibra_fase1/cx-quality-analytics/src/portal_monitoria_app.py)): `14` tabelas relacionais, `40` rotas REST (`/api/*`), RBAC de `5` perfis, senha única de ciência (`CJ-XXXX`) e trilha de auditoria.
- [x] **Frontend SPA responsivo** com barra superior estilo site (modos claro/escuro + barra translúcida), **Produtividade** separada da **Analítica**, perfil com avatar e controle sonoro/carregamento de áudio.
- [x] **12 fichas de monitoria** com **5 Pilares de Causa Raiz** obrigatórios nas fichas diagnósticas (FCR 24h, CSAT e Transferência) e blocos eliminatórios NCG (incluindo Fraude `KB-FRD`).
- [x] **Motor de IA Híbrida + RAG em memória** ([ai_engine.py](cajui_fibra_fase1/cx-quality-analytics/src/ai_engine.py)): conectado às **73 KBs oficiais**, etapa obrigatória de **revisão de transcrição antes da avaliação automática**, telemetria de silêncio, fila de sugestões aprovadas pela Analista e trava contra falsos positivos.
- [x] **Módulo de Calibração COPC** (Analista × Supervisores × Monitores × Cliente × IA) com anexo de áudio/chat, evidência CRM, classificação sistêmica, Match %, MAE, viés, Falsos 100 e agenda semanal.
- [x] **Analítica Operacional & Diagnóstico BI V12** ([analytics_v12.py](cajui_fibra_fase1/cx-quality-analytics/src/analytics_v12.py) e [analytics_frontend_v12.js](cajui_fibra_fase1/cx-quality-analytics/src/analytics_frontend_v12.js)):
  - 5 sub-abas segmentadas com **Zero Scroll Jump** e barra fixa de filtros ativos;
  - Matriz interativa **KPI × KPI** (240 operadores / 14 supervisores / 3 coordenações), **Pareto 80/20** dual-axis SVG, barras de Pearson, evolução semanal de calibração por supervisor, **Quartis BPO (`Q1`–`Q4`)**, **Tendência Linear (OLS)** e **Simulador de Esforço Mínimo Individual**;
  - **Card Verde Executivo de Diagnóstico** (5 públicos: Supervisor, Lote Coordenação, Coordenação, Qualidade e Diretoria) com **Print PNG via Canvas 2D** e disparo de e-mail.

### C. Power BI Desktop (`.pbip`) & Conector Bidirecional
- [x] **Projeto oficial Power BI Desktop** ([powerbi/Cajui_CX_Quality_BI.pbip](powerbi/Cajui_CX_Quality_BI.pbip)): Star Schema com `8` tabelas CSV (`4` dimensões + `4` fatos, incluindo `fAtendimentos_Dez2026.csv` e `fMonitoria_IA_Dez2026.csv`), `10` relacionamentos (`9` ativos + `1` inativo `rel_ai_to_atend` para evitar ambiguidade), `0` chaves órfãs, **`61` medidas DAX** em `6` pastas (incluindo Cobertura IA %, Semáforo, Abandonos `NCG-02`, Horas Salvas, Impacto em `pp` e Kappa MSA ao vivo), **`88` visuais em `7` páginas** e cultura `"en-US"` no Power Query M.
- [x] **Guia técnico de modelagem e DAX:** [powerbi/GUIA_POWERBI.md](powerbi/GUIA_POWERBI.md).
- [x] **Conector bidirecional ao vivo** ([powerbi_connector.py](cajui_fibra_fase1/cx-quality-analytics/src/powerbi_connector.py)): leitura ao vivo do Power BI na tela do monitor e na Analítica + *write-back* automático das notas do Portal para o CSV do Power BI.

### D. Atendimentos de Dezembro/2026 & Carga Real no Salesforce
- [x] **Base completa de 1.200 atendimentos correlacionados de Dez/2026** ([contatos_dezembro_2026/Base_Atendimentos_Dezembro_2026.xlsx](contatos_dezembro_2026/Base_Atendimentos_Dezembro_2026.xlsx), CSV principal e espelho em [powerbi/star_schema_csv/fAtendimentos_Dez2026.csv](powerbi/star_schema_csv/fAtendimentos_Dez2026.csv)):
  - **0 violações** de canal exclusivo, turno ou pausas NR-17 (`10+20+10`) em todos os `1.200` contatos;
  - **100 cadeias FCR completas (`230` contatos ligados)** entre 1ª, 2ª e 3ª chamada;
  - **Diversidade realista:** `436` Meta 100%, `286` Parcial 80%, **`116` casos de abandono transferido direto para pesquisa CSAT (nota 1)**, `114` outros NCGs (Fraude/religue >30d, RGC/Venda sem aceite, LGPD/Postura/Muda fake) e `248` causas dos pilares Cliente (incl. erro de escala 10→1), Ferramenta/Headset e Processo/Empresa;
  - **Classificação controlada no Salesforce:** `831` corretas · `190` incorretas/divergentes · `179` em branco;
  - **60 gravações reais em `.wav` neural PT-BR (`65,09 MB`)** + **1.200 transcrições `.txt`** + **1.200 sidecars `.meta.json`** integrados ao auto-preenchimento e ao lookup de FCR do Portal QA.
- [x] **Importação real no Salesforce (`Atendimento_KB__c`):** **`600` de `600` registros importados com `0` falhas** (Job `750fj0000138lkH`, `14/14` campos mapeados) no app **KB Cajuí Fibra**.

### E. Documentação Executiva & Técnica
- [x] **Documentação Executiva de BI & Qualidade (6 páginas A4):** [Documentacao_Executiva_BI_Cajui_QA.pdf](Documentacao_Executiva_BI_Cajui_QA.pdf)
- [x] **Manual Técnico de Arquitetura & Reconstrução em 8 Etapas (7 páginas A4):** [Manual_Tecnico_Arquitetura_Cajui_QA.pdf](Manual_Tecnico_Arquitetura_Cajui_QA.pdf) e [MANUAL_TECNICO_ARQUITETURA_CAJUI.md](cajui_fibra_fase1/cx-quality-analytics/docs/MANUAL_TECNICO_ARQUITETURA_CAJUI.md)

### F. Eval Harness de IA & Notebook 03 (MSA Kappa / Calibração COPC)
- [x] **Eval Harness independente de IA** ([eval_harness/](cajui_fibra_fase1/cx-quality-analytics/eval_harness/) · [README](cajui_fibra_fase1/cx-quality-analytics/eval_harness/README.md)) em Python 3.12 stdlib (zero dependências externas): `22` casos Golden & Adversarial (incl. 5 regras de calibração aprovadas + amostras reais `por_ficha/`), `1.200` contatos gabaritados de Dez/2026 e `15` consultas RAG contra `86` documentos oficiais, com relatório HTML offline na identidade Verde Cajuí, diff de baselines e `--fail-on-gate`.
- [x] **Correções comprovadas entre baselines (`offline_v1 → offline_v2` e `gemini_golden_v1 → gemini_golden_v2`):**
  - `RAG Retrieval` (IDF + stopwords PT-BR + boost de título): `Recall@1` **`0,800 → 1,000`** · `MRR` **`0,862 → 1,000`** (`KB-040` subiu de `#11 → #1`);
  - `Dez/2026 · engine-offline` (n=`1.200`): `Pass` **`36,3% → 98,4%`** · `Kappa` **`0,662 → 1,000`** · `MAE` **`13,05 → 1,65 pts`** · `Pilar` **`36,3% → 98,6%`**;
  - `Dez/2026 · batch` (n=`1.200`): `Exato NCG` **`93,9% → 100,0%`** após correção dos `14` rótulos `NCG-01 → NCG-08` (LGPD) nos CSVs e gerador;
  - `Golden · Gemini 3.5 Flash Lite` (n=`22`): `Pass` **`36,4% → 100,0%`** · `Kappa` **`0,805 → 1,000`** · `MAE` **`12,95 → 0,11 pts`** · `Falsos Zeros` **`22,2% → 0,0%`** · `Pilar` **`40,9% → 100,0%`**;
  - `Dez/2026 · Gemini 3.5 Flash Lite` (amostra estratificada n=`24`, `gemini_dec24_v1 → gemini_dec24_v2`): `Pass` **`66,7% → 91,7%`** · `Pilar` **`83,3% → 100,0%`** · `MAE` **`7,04 → 3,06 pts`** · `Bias` **`-6,62 → -2,15 pts`** · `Kappa` **`1,000`** · `F1 = 1,000` em todos os `7` códigos NCG (`NCG-02/03/06/07/08/09/11`) · `Guardrails` **`100,0%`**.
- [x] **Notebook 03 executado com saídas reais embarcadas:** [03_MSA_Kappa_Eval_Harness_IA.ipynb](cajui_fibra_fase1/cx-quality-analytics/notebooks/03_MSA_Kappa_Eval_Harness_IA.ipynb) (MSA / Gage R&R por atributos, Cohen's Kappa com IC 95% bootstrap, evolução `v1 → v2`, análise por cenário/NCG e RAG Retrieval).

---

## 2. Próximas Etapas (Backlog — O Que Ainda Falta para a Versão Final)

- [x] **Revalidação `gemini_dec24_v2`** (comparada contra `gemini_dec24_v1` com todos os Quality Gates `PASS`: `Pass 91,7%`, `Pilar 100,0%`, `MAE 3,06 pts`, `Kappa 1,000`).
- [x] **Upgrade do Power BI `.pbip` com Monitoria por IA & Contatos Dez/26** (`8` tabelas Star Schema, `10` relacionamentos, `61` medidas DAX, `7` páginas / `88` visuais, 0 erros de vínculo).
- [ ] **Auditorias práticas no Portal QA** sobre os novos contatos de Dez/2026 (Voz `.wav`, Chat, WhatsApp, Canais Críticos, cadeias FCR 1ª→2ª→3ª chamada e revisão de abandonos transferidos para pesquisa CSAT).
- [x] **Notebook 01 — Panorama CX, Pareto 80/20, PDCA (P3) & Bot Caju (P5)** ([01_Panorama_CX_Pareto_PDCA.ipynb](cajui_fibra_fase1/cx-quality-analytics/notebooks/01_Panorama_CX_Pareto_PDCA.ipynb) · [HTML](cajui_fibra_fase1/cx-quality-analytics/dashboard/notebooks/01_Panorama_CX_Pareto_PDCA.html)): `403.281` atendimentos, Top 4 Pareto = `77,7%`, PDCA P3 (`12.349 → 1.522/mês`, `-87,7%`, `p < 0,0001`), Bot Caju na massiva (`4,2%` vs `54,4%` URA) + 5W2H e `4` gráficos SVG.
- [x] **Notebook 02 — DMAIC / Lean Six Sigma Black Belt** ([02_DMAIC_BlackBelt_Reincidencia_Tecnica.ipynb](cajui_fibra_fase1/cx-quality-analytics/notebooks/02_DMAIC_BlackBelt_Reincidencia_Tecnica.ipynb) · [HTML](cajui_fibra_fase1/cx-quality-analytics/dashboard/notebooks/02_DMAIC_BlackBelt_Reincidencia_Tecnica.html)): `76.016` OS & `85.564` clientes, DPMO/Nível Sigma (`2,00σ–2,95σ`), VX-200 (`RR = 2,61x`, `p < 0,0001`), terceirizada (`RR = 1,54x`), Mossoró OLT (`26,6% → 51,9%`), Churn/MRR (`R$ 1,20M/mês`), `p-Chart` WhatsApp `04/08` (`9,42% → 4,08%`, `-56,7%`, `4` meses abaixo do LCL) e `5` gráficos SVG.
- [x] **Notebook 03 — MSA / Calibração COPC (`Kappa` + Eval Harness de IA)** em `cajui_fibra_fase1/cx-quality-analytics/notebooks/03_MSA_Kappa_Eval_Harness_IA.ipynb` ([HTML](cajui_fibra_fase1/cx-quality-analytics/dashboard/notebooks/03_MSA_Kappa_Eval_Harness_IA.html)).
- [x] **Captura de evidências visuais (`docs/img/`)** — infográfico mestre, 3 gráficos vetoriais SVG (Pareto, PDCA, VX-200 × Terceirizada) e 3 prints ao vivo sem marca d'água (`p-Chart` GitHub Pages, Portal Cajuí QA e Salesforce `Atendimentos da KB`).
- [ ] **Coach IA Cajuí** *(fase futura `v2.0` — já registrado no [ROADMAP.md](ROADMAP.md))*.
- [x] **`README.md` final `v1.0`** unificando os 5 pilares para publicação oficial no GitHub e LinkedIn + **Eval Harness HTML** no GitHub Pages (`dashboard/eval_harness_report.html`).

---

## 3. Higiene & Segurança do Repositório

- Chaves de API (`ai_config.json`), bancos locais (`*.db`), uploads de teste (`uploads_portal/`), cache temporário de TTS (`_tts_cache/`), variáveis de ambiente (`.env`), logs (`*.log`), arquivos legados >90 MB regeneráveis (`cx.db`, `conversas_auditoria.csv`, `atendimentos.csv`) e arquivos `.zip` duplicados são ignorados automaticamente pelo [`.gitignore`](.gitignore).
- Todos os nomes, CPFs, contratos, gravações e atendimentos deste repositório são **100% sintéticos**.
