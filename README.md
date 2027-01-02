# Cajuí Fibra & Cajuí Móvel · Ecossistema de CX, Qualidade, BI & QA de IA (`v1.0`)

[![Release v1.0](https://img.shields.io/badge/release-v1.0_oficial-1F7A6E?style=flat-square)](https://github.com/1sJESz/cajui-fibra-case)
[![Portal Ao Vivo](https://img.shields.io/badge/portal_ao_vivo-Render-32A89C?style=flat-square)](https://cajui-fibra-qa.onrender.com)
[![Hub Online](https://img.shields.io/badge/hub_online-GitHub_Pages-11302A?style=flat-square)](https://1sjesz.github.io/cajui-fibra-case/)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square)](https://www.python.org/)
[![Power BI Star Schema](https://img.shields.io/badge/Power_BI-61_DAX_%C2%B7_88_visuais-E8924C?style=flat-square)](powerbi/Cajui_CX_Quality_BI.pbip)
[![Dados Sintéticos LGPD](https://img.shields.io/badge/LGPD-100%25_sint%C3%A9tico-1B8755?style=flat-square)](#governan%C3%A7a-lgpd--seguran%C3%A7a)

> **Portfólio profissional de Jesica Sousa** — *CX & Quality Analytics · QA de IA*  
> Case completo ponta a ponta de uma operação de telecomunicações fictícia (**Cajuí Fibra & Cajuí Móvel**): governança de pessoas e NR-17, base de conhecimento guiada no **Salesforce**, **Power BI Desktop (`.pbip`)** bidirecional, **3 notebooks estatísticos (LSS / DMAIC Black Belt / MSA Kappa)**, **Portal Cajuí QA full-stack online** com **IA Híbrida + RAG**, **Monitoria por IA em lote (`1.200` auditorias + `60` áudios `.wav`)** e **Eval Harness independente** com calibração comprovada.

![Plano Mestre — Projeto Cajuí QA + BI + IA](docs/img/00_plano_mestre_cajui_qa.png)

---

## Links Ao Vivo (Explore em 1 Clique)

| Entrega | Acesso Direto |
|---|---|
| **Hub Público (GitHub Pages)** | https://1sjesz.github.io/cajui-fibra-case/ |
| **Portal Cajuí QA Ao Vivo (Render)** | https://cajui-fibra-qa.onrender.com |
| **Eval Harness de IA (Dashboard HTML)** | https://1sjesz.github.io/cajui-fibra-case/cajui_fibra_fase1/cx-quality-analytics/dashboard/eval_harness_report.html |
| **Notebook 01 · Panorama CX, Pareto & PDCA** | [HTML Online](https://1sjesz.github.io/cajui-fibra-case/cajui_fibra_fase1/cx-quality-analytics/dashboard/notebooks/01_Panorama_CX_Pareto_PDCA.html) · [`.ipynb`](cajui_fibra_fase1/cx-quality-analytics/notebooks/01_Panorama_CX_Pareto_PDCA.ipynb) |
| **Notebook 02 · DMAIC Black Belt & `p-Chart`** | [HTML Online](https://1sjesz.github.io/cajui-fibra-case/cajui_fibra_fase1/cx-quality-analytics/dashboard/notebooks/02_DMAIC_BlackBelt_Reincidencia_Tecnica.html) · [`.ipynb`](cajui_fibra_fase1/cx-quality-analytics/notebooks/02_DMAIC_BlackBelt_Reincidencia_Tecnica.ipynb) |
| **Notebook 03 · MSA Kappa & Eval Harness** | [HTML Online](https://1sjesz.github.io/cajui-fibra-case/cajui_fibra_fase1/cx-quality-analytics/dashboard/notebooks/03_MSA_Kappa_Eval_Harness_IA.html) · [`.ipynb`](cajui_fibra_fase1/cx-quality-analytics/notebooks/03_MSA_Kappa_Eval_Harness_IA.ipynb) |
| **Painel Interativo de OKRs 2026** | https://1sjesz.github.io/cajui-fibra-case/cajui_fibra_fase1/cx-quality-analytics/dashboard/okr.html |
| **Documentação Executiva (6 págs A4)** | [PDF](Documentacao_Executiva_BI_Cajui_QA.pdf) · [Web](https://1sjesz.github.io/cajui-fibra-case/cajui_fibra_fase1/cx-quality-analytics/docs/Documentacao_Executiva_BI_Cajui_QA.html) |
| **Manual Técnico de Arquitetura (7 págs A4)** | [PDF](Manual_Tecnico_Arquitetura_Cajui_QA.pdf) · [Web](https://1sjesz.github.io/cajui-fibra-case/cajui_fibra_fase1/cx-quality-analytics/docs/Manual_Tecnico_Arquitetura_Cajui_QA.html) |
| **Deploy 1-Clique no Render (Blueprint)** | https://dashboard.render.com/blueprint/new?repo=https://github.com/1sJESz/cajui-fibra-case |

---

## O Problema de Negócio

A **Cajuí Fibra & Cajuí Móvel** opera nos **9 estados do Nordeste** (`22` cidades · `148.245` clientes ativos / `168.547` na base total · `650` colaboradores sendo `600` próprios + `50` técnicos terceirizados). Em novembro/2026 a central recebeu **`110.096` contatos** (`95.034` humanos), mas a monitoria manual cobria apenas **`0,9%`** do volume L1 (`2` analistas, `2` monitores de chat/digital e `1` monitor de voz).

**A solução combina três frentes integradas:** **prevenção na ponta** (KB guiada no Salesforce), **produtividade analítica** (Power BI `.pbip` + Notebooks LSS/DMAIC) e **escala com confiabilidade auditável** (Portal Cajuí QA + Monitoria IA Híbrida + Eval Harness COPC).

| Código | Desvio / Gargalo Mapeado | Evidência Estatística & Entrega Conectada |
|---|---|---|
| **P1** | Reincidência técnica: **ONT Velox VX-200** + terceirizada (**Fibra Rápida Serviços**) | `RR = 2,61x` (VX-200) e `1,54x` (terceirizada), `p < 0,0001` — **Notebook 02** |
| **P2** | Visitas improdutivas (*Cliente ausente*) | Confirmação WhatsApp (`04/08`): `9,42% → 4,08%` (**`-56,7%`**), `4` meses abaixo do LCL — **`p-Chart`** |
| **P3** | Pico de *"Fatura não chegou"* pós-migração (`02/03`) | Correção WhatsApp (`13/04`): `12.349 → 1.522/mês` (**`-87,7%`**, `~1.114 h/mês` salvas) — **PDCA** |
| **P4** | Saturação de OLT em **Mossoró (RN)** | OS *"sem defeito encontrado"*: `26,6% → 51,9%` (`z = 20,95`, `p < 0,0001`) — **Ishikawa + 5 Porquês** |
| **P5** | Assistente virtual **Caju** (Blip) cego em quedas massivas | Contenção digital `4,2%` vs `54,4%` URA (`p < 0,0001`) — **5W2H + Ficha `SC-AI-QA`** |
| **P6** | Diagnóstico remoto falho gerando despacho evitável | `30,79%` de reparos sem defeito (`2,00σ`) → **KB guiada no Salesforce (`73` artigos)** |
| **P7** | Baixa cobertura humana (`0,9%`) & calibração de avaliadores | **Auto-QA `100%` (`1.200` contatos)** · **`Kappa = 0,895` (SQLite) / `1,000` (Eval Harness)** |
| **P8** | Churn técnico & perda de receita recorrente | VX-200 `19,1%` vs Nexon N2 `12,0%` (`RR = 1,60x`) · **MRR perdido `R$ 1,20M/mês`** — `SC-COMMERCIAL` |
| **P9** | **Agentes Pessoais de IA** tentando alterar contas sem OTP | Ficha **`SC-AI-CLIENT`** (*"Sem código, sem alteração na conta"*) |

---

## Arquitetura dos 5 Pilares

```mermaid
flowchart LR
    A["1. Dados & NR-17\n650 colabs · 240 ops\n1.200 contatos + 60 WAVs"] --> B["2. Estatística LSS\nNotebooks 01 / 02 / 03\nPDCA · DMAIC · MSA Kappa"]
    A --> C["3. Power BI (.pbip)\n8 tabelas · 10 rels\n61 DAX · 88 visuais"]
    A --> D["4. Salesforce Cloud\nKB Cajuí (73 artigos)\n600/600 Atendimento_KB__c"]
    A --> E["5. Portal QA + IA (Render)\nPython + SQLite + RAG\n1.200 auditorias + Eval Harness"]
    E <-->|"Sync bidirecional\n& write-back ao vivo"| C
    E --> B
```

### Pilar 1 — Governança, NR-17 & Dados Brutos Correlacionados
- **Quadro oficial:** `650` colaboradores (`funcionarios_cajui.xlsx/.csv` e `dados_brutos/Matriz_Colaboradores_e_KPIs_Cajui.xlsx`) com CPFs sintéticos válidos no Módulo 11 e hierarquia completa.
- **240 operadores correlacionados 1:1** (`Fortaleza: 124 · Recife: 68 · Natal: 48`) com **`0` violações** de exclusividade de canal (Voz × Chat) ou pausas NR-17 (`10 + 20 + 10 = 40 min`).
- **Base de Dezembro/2026 (`contatos_dezembro_2026/`):** `1.200` contatos reais correlacionados, `100` cadeias FCR (`230` contatos ligados), `116` abandonos transferidos direto para pesquisa CSAT (`NCG-02`), classificação Salesforce controlada (`831` ok / `190` divergentes / `179` em branco), `1.200` `.txt` + `.meta.json` e **`60` gravações neurais `.wav` PT-BR (`65,09 MB`)**.

### Pilar 2 — Análises Estatísticas (`notebooks/` + HTML no GitHub Pages)

| Notebook | Escopo & Dados | Principais Resultados Verificados |
|---|---|---|
| **[01 · Panorama CX, Pareto & PDCA](cajui_fibra_fase1/cx-quality-analytics/notebooks/01_Panorama_CX_Pareto_PDCA.ipynb)** | `403.281` contatos (Jan–Nov/26) + 240 ops (Out→Nov→Dez) | Top 4 Pareto = **`77,7%`** · PDCA P3 **`-87,7%`** (`~1.114 h/mês`) · Massiva P5 **`4,2%` vs `54,4%`** · `4` gráficos SVG |
| **[02 · DMAIC Black Belt](cajui_fibra_fase1/cx-quality-analytics/notebooks/02_DMAIC_BlackBelt_Reincidencia_Tecnica.ipynb)** | `76.016` OS & `85.564` clientes | VX-200 **`RR = 2,61x`** · Terceirizada **`RR = 1,54x`** · Mossoró OLT **`26,6% → 51,9%`** · Churn/MRR **`R$ 1,20M/mês`** · `p-Chart` P2 **`-56,7%`** (`~1.605` OS evitadas / **`R$ 136,4k`**) · `5` gráficos SVG |
| **[03 · MSA Kappa & Eval Harness](cajui_fibra_fase1/cx-quality-analytics/notebooks/03_MSA_Kappa_Eval_Harness_IA.ipynb)** | `6` baselines (`Golden n=22`, `Dez/26 n=1.200`, `RAG n=15/86`) | **RAG `Recall@1` `0,800 → 1,000` / `MRR` `0,862 → 1,000`** · **Gemini Golden `Pass` `36,4% → 100%` / `Kappa = 1,000`** · **Gemini Dez/26 `n=24` `Pass` `66,7% → 91,7%` / `Pilar = 100%` / `F1 = 1,000` nos `7` NCGs** |

### Pilar 3 — Power BI Desktop (`.pbip`) & OKRs
- **[`powerbi/Cajui_CX_Quality_BI.pbip`](powerbi/Cajui_CX_Quality_BI.pbip):** Star Schema com **`8` tabelas** (`dCalendario`, `dSemanas`, `dColaboradores`, `dOperadores`, `fKPIs_Mensal_12M`, `fKPIs_Semanal_NovDez`, `fAtendimentos_Dez2026`, `fMonitoria_IA_Dez2026`), **`10` relacionamentos** (`9` ativos + `1` inativo `rel_ai_to_atend`), **`0` chaves órfãs**, **`61` medidas DAX em `6` pastas** e **`88` visuais em `7` páginas** (cultura `"en-US"` no Power Query M).
- Conector bidirecional ao vivo (`powerbi_connector.py`) preservando *write-backs* das avaliações do portal (`156` operadores atualizados ao vivo).

### Pilar 4 — Salesforce Service Cloud (`KB Cajuí Fibra`)
- App customizado com **`73` artigos oficiais** (`kb_upgrade_planos/`), além de `KB_FRAUDE_CAJUI.md` e `KB_TRANSFERENCIAS_CAJUI.md`.
- Motor transparente de planos (`500M/700M/1G/1,5G` + Cajuí Móvel), `168.547` clientes em Static Resources e carga real via Data Import Wizard: **`600 / 600` registros importados em `Atendimento_KB__c` com `0` falhas** (Job `750fj0000138lkH`).

### Pilar 5 — Portal Cajuí QA (Render), Monitoria por IA & Eval Harness
- **Portal full-stack** (`Python 3.12 + SQLite`, `14` tabelas, `40+` rotas REST, RBAC `5` perfis, `12` fichas, 5 Pilares obrigatórios, Calibração COPC, Analítica BI V12 com Matriz KPI×KPI, Pareto 80/20, Quartis `Q1–Q4`, OLS e Card Verde PNG).
- **Monitoria por IA (Auto-QA):** `1.200` auditorias (`230` 🔴 / `645` 🟡 / `325` 🟢), detector dedicado `NCG-02` (`116` abandonos para pesquisa CSAT), `+78,2h/mês` salvas e **Biblioteca dos `60` áudios `.wav`** com streaming HTTP `Range 206` + download.
- **Eval Harness independente (`eval_harness/`):** stdlib Python pura, zero dependências externas, Quality Gates COPC (`--fail-on-gate`), `6` baselines versionados e [dashboard HTML online](https://1sjesz.github.io/cajui-fibra-case/cajui_fibra_fase1/cx-quality-analytics/dashboard/eval_harness_report.html).

---

## Vitrine Visual (`docs/img/`)

| Pareto 80/20 (Notebook 01) | PDCA P3 Faturas · `-87,7%` (Notebook 01) |
|---|---|
| ![Pareto 80/20](docs/img/02_pareto_8020_nb01.svg) | ![PDCA P3](docs/img/03_pdca_faturas_nb01.svg) |

| Interação ONT VX-200 × Terceirizada (Notebook 02) | Carta de Controle `p-Chart` no GitHub Pages (Notebook 02) |
|---|---|
| ![VX-200 vs Terceirizada](docs/img/04b_vx200_terceirizada_nb02.svg) | ![p-Chart no GitHub Pages](docs/img/04_notebook02_dmaic_pchart.png) |

| Portal Cajuí QA (Monitoria + IA + BI V12) | Salesforce · App `KB Cajuí Fibra` (`600/600` importados) |
|---|---|
| ![Portal Cajuí QA](docs/img/05_portal_cajui_qa.png) | ![Salesforce Atendimentos da KB](docs/img/06_salesforce_kb_atendimentos.png) |

---

## Como Executar Localmente & na Nuvem

### 1. Portal Cajuí QA (local em 1 clique ou terminal)
```powershell
# Opção A: duplo clique em Abrir_Portal_Monitoria.bat (abre em http://127.0.0.1:8500)
# Opção B: via Python 3.12
python cajui_fibra_fase1/cx-quality-analytics/src/portal_monitoria_app.py --port 8500
```
- **Login de demonstração (100% sintético):** `jesica.sousa@cajuifibra.com.br` (ou matrícula `QA01`) · Senha: `cajui2026`
- **IA Híbrida opcional:** copie `config.example.env` para `.env` e defina `AI_PROVIDER` (`gemini`, `groq` ou `ollama`) + sua chave (`GEMINI_API_KEY` / `GROQ_API_KEY`).

### 2. Power BI Desktop (`.pbip`)
1. Abra [`powerbi/Cajui_CX_Quality_BI.pbip`](powerbi/Cajui_CX_Quality_BI.pbip) no Power BI Desktop.
2. Clique em **Atualizar (Refresh)** para carregar os `8` CSVs de `powerbi/star_schema_csv/`. Detalhes em [`powerbi/GUIA_POWERBI.md`](powerbi/GUIA_POWERBI.md).

### 3. Eval Harness de IA (zero dependências externas)
```powershell
python cajui_fibra_fase1/cx-quality-analytics/eval_harness/run_eval.py `
  --mode compare-offline --suite all --compare-baseline offline_v2 --fail-on-gate
```

### 4. Reconstruir Notebooks 01, 02 e HTMLs
```powershell
python cajui_fibra_fase1/cx-quality-analytics/src/build_statistical_notebooks.py
```

---

## Roadmap Futuro (`v2.0+`)

- [ ] **Coach IA Cajuí (`v2.0`):** assistente inteligente de coaching 1:1 para operadores e supervisores conectado ao histórico MoM/WoW, Pareto 80/20, Esforço Mínimo Individual e roleplay guiado.
- [ ] **CI/CD no GitHub Actions (`v2.x`):** rodar `eval_harness/run_eval.py --fail-on-gate` automaticamente em cada commit/PR para impedir regressões de prompt/RAG.
- [ ] **Persistência em nuvem (`v2.x`):** suporte opcional a **PostgreSQL / Supabase** no Render para estado persistente além do seed automático.

---

## Estrutura Principal do Repositório

```text
cajui-fibra-case/
├── README.md                                   ← Esta capa executiva (v1.0)
├── index.html                                  ← Hub online (GitHub Pages)
├── VISAO_GERAL_E_ROADMAP_PROJETO_CAJUI.md      ← Resumo consolidado (passado + futuro)
├── docs/img/                                   ← Vitrine visual (PNGs e SVGs vetoriais)
├── powerbi/                                    ← Cajui_CX_Quality_BI.pbip (8 tabelas, 61 DAX, 88 visuais)
├── dados_brutos/                               ← Matriz 650 colabs, 240 ops e KPIs 12M + semanal
├── contatos_dezembro_2026/                     ← 1.200 contatos, 60 WAVs, 1.200 TXT/meta e carga SF 600
├── kb_upgrade_planos/                          ← KB oficial (73 artigos) e motor de planos
├── kb_cajui_todos_os_clientes/                 ← Base completa de 168.547 clientes e CRM
└── cajui_fibra_fase1/cx-quality-analytics/
    ├── dashboard/                              ← portal_monitoria.html, okr.html, eval_harness_report.html, notebooks/*.html
    ├── notebooks/                              ← Notebooks 01, 02 e 03 executados
    ├── eval_harness/                           ← Eval Harness independente + 6 baselines versionados
    ├── docs/                                   ← Trilha QA v3, KBs Fraude/Transferências, Manuais PDF/HTML/MD
    └── src/                                    ← Backend Python, IA Híbrida, Batch IA, BI V12, Conector PBI, Geradores
```

---

## Governança, LGPD & Segurança

- Todas as pessoas, CPFs (Módulo 11), e-mails, contratos, protocolos, áudios `.wav` e diálogos deste repositório são **100% sintéticos**.
- Credenciais (`ai_config.json`, `.env`), bancos locais (`*.db`), uploads de teste (`uploads_portal/`), caches (`_tts_cache/`) e arquivos legados >90 MB são protegidos automaticamente pelo [`.gitignore`](.gitignore).
