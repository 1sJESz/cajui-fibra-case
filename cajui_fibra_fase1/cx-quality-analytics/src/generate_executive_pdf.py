"""
Generates the Executive Portfolio PDF Document in Cajuí Brand Identity:
  - HTML source: `docs/Documentacao_Executiva_BI_Cajui_QA.html`
  - Final PDF  : `docs/Documentacao_Executiva_BI_Cajui_QA.pdf` (also mirrored to workspace root `Documentacao_Executiva_BI_Cajui_QA.pdf`)

Covers:
  1. Executive Overview & Cajuí QA + Power BI Star Schema Bidirectional Architecture
  2. Proven Methodologies Applied (Scrum for CX/QA, COPC IRR, Lean Six Sigma DMAIC/PDCA, NR-17)
  3. Complete Functional Catalog of Analítica Operacional & Diagnóstico BI Interativo (all 5 sub-tabs & portal modules)
  4. Real 2026 Operational Challenges (Oct -> Nov -> Dec) & Pearson KPI Correlations
  5. End-to-End QA Validation & Homologation Report + Roadmap (December Contacts -> Salesforce -> Coach IA)
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
ROOT_DIR = SRC_DIR.parent
WORKSPACE_ROOT = ROOT_DIR.parent.parent
DOCS_DIR = ROOT_DIR / "docs"
OUT_HTML = DOCS_DIR / "Documentacao_Executiva_BI_Cajui_QA.html"
OUT_PDF = DOCS_DIR / "Documentacao_Executiva_BI_Cajui_QA.pdf"
ROOT_PDF_MIRROR = WORKSPACE_ROOT / "Documentacao_Executiva_BI_Cajui_QA.pdf"

LOGO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 330 84" width="185" height="47" role="img" aria-label="Cajuí Fibra">
<g transform="translate(0 4)"><ellipse cx="30" cy="27" rx="21" ry="19" fill="#4FB3A9"/><path d="M41 12c5-4 11-3 13 1" fill="none" stroke="#4FB3A9" stroke-width="3" stroke-linecap="round"/>
<path d="M17 52c2-6 9-7 13-3 4-4 11-3 13 3 2 8-6 14-13 14s-15-6-13-14z" fill="#C9A27A"/></g>
<text x="66" y="56" font-family="Archivo Black, Arial Black, sans-serif" font-size="36" fill="#F1EEE8">cajuí</text>
<text x="194" y="56" font-family="Montserrat, Arial, sans-serif" font-weight="700" font-size="15" letter-spacing="4" fill="#4FB3A9">FIBRA</text></svg>"""

ARCH_SVG = """<svg viewBox="0 0 760 205" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block">
  <defs>
    <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#2E8C83"/>
    </marker>
  </defs>
  <rect x="8" y="20" width="168" height="156" rx="12" fill="#EAF9F1" stroke="#2E8C83" stroke-width="1.8"/>
  <text x="92" y="45" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="11" font-weight="800" fill="#133532">1. DADOS BRUTOS</text>
  <text x="92" y="68" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="9.5" fill="#334155">Matriz 650 Colab. (CPF)</text>
  <text x="92" y="86" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="9.5" fill="#334155">240 Ops · Pausas NR-17</text>
  <text x="92" y="104" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="9.5" fill="#334155">KPIs 12 Meses (2.556)</text>
  <text x="92" y="122" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="9.5" fill="#334155">9 Sem. Nov/Dez (2.160)</text>
  <text x="92" y="148" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="8.5" font-weight="700" fill="#1B8755">0 Sobreposição Voz×Chat</text>

  <line x1="178" y1="98" x2="206" y2="98" stroke="#2E8C83" stroke-width="2" marker-end="url(#arr)"/>

  <rect x="208" y="20" width="170" height="156" rx="12" fill="#133532" stroke="#4FB3A9" stroke-width="1.8"/>
  <text x="293" y="45" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="11" font-weight="800" fill="#8CEBE0">2. POWER BI (.PBIP)</text>
  <text x="293" y="68" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="9.5" fill="#E4F4F2">Star Schema (6 Tabelas)</text>
  <text x="293" y="86" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="9.5" fill="#E4F4F2">dColab · dOps · dCal</text>
  <text x="293" y="104" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="9.5" fill="#E4F4F2">dSem · f12M · fSemanal</text>
  <text x="293" y="122" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="9.5" fill="#E4F4F2">34 Medidas DAX · 5 Págs</text>
  <text x="293" y="148" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="8.5" font-weight="700" fill="#C9A27A">60 Visuais Validados</text>

  <line x1="380" y1="86" x2="408" y2="86" stroke="#2E8C83" stroke-width="2" marker-end="url(#arr)"/>
  <line x1="408" y1="112" x2="380" y2="112" stroke="#2E8C83" stroke-width="2" marker-end="url(#arr)"/>
  <text x="394" y="76" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="7.5" font-weight="700" fill="#133532">Sync</text>
  <text x="394" y="126" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="7.5" font-weight="700" fill="#133532">Write</text>

  <rect x="410" y="20" width="170" height="156" rx="12" fill="#FFFFFF" stroke="#2E8C83" stroke-width="1.8"/>
  <text x="495" y="45" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="11" font-weight="800" fill="#133532">3. PORTAL CAJUÍ QA</text>
  <text x="495" y="68" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="9.5" fill="#334155">SQLite (332 Monitorias)</text>
  <text x="495" y="86" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="9.5" fill="#334155">Analítica BI V12 (5 Abas)</text>
  <text x="495" y="104" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="9.5" fill="#334155">Calibração COPC Semanal</text>
  <text x="495" y="122" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="9.5" fill="#334155">Simulador Esforço Mínimo</text>
  <text x="495" y="148" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="8.5" font-weight="700" fill="#6D5BD0">STT + RAG KB (73 artigos)</text>

  <line x1="582" y1="98" x2="608" y2="98" stroke="#2E8C83" stroke-width="2" marker-end="url(#arr)"/>

  <rect x="610" y="20" width="142" height="156" rx="12" fill="#F7EFE6" stroke="#C9A27A" stroke-width="1.8"/>
  <text x="681" y="45" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="11" font-weight="800" fill="#5A3E22">4. AÇÃO &amp; GESTÃO</text>
  <text x="681" y="68" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="9.5" fill="#334155">Card Verde Executivo</text>
  <text x="681" y="86" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="9.5" fill="#334155">Print PNG Alta Def.</text>
  <text x="681" y="104" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="9.5" fill="#334155">Disparo E-mail Lote</text>
  <text x="681" y="122" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="9.5" fill="#334155">Planos COPC/BPO</text>
  <text x="681" y="148" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="8.5" font-weight="700" fill="#8C5E30">Diretoria · Coord · Sup</text>
</svg>"""

HTML_DOC = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>Documentação Executiva · Analítico Operacional &amp; Diagnóstico BI Interativo — Cajuí QA</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=Montserrat:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
  @page {{
    size: A4;
    margin: 11mm 13mm 11mm 13mm;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: 'Montserrat', 'Segoe UI', Arial, sans-serif;
    color: #1B2827;
    background: #FFFFFF;
    font-size: 8.8pt;
    line-height: 1.42;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  .page {{ page-break-after: always; }}
  .page:last-child {{ page-break-after: auto; }}
  .cover {{
    background: linear-gradient(145deg, #102422 0%, #193D38 60%, #245B54 100%);
    color: #FFFFFF;
    border-radius: 18px;
    padding: 34px 32px;
    height: 270mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .eyebrow {{
    font-size: 8.5pt;
    font-weight: 800;
    letter-spacing: 2.2px;
    text-transform: uppercase;
    color: #8CEBE0;
    margin-bottom: 10px;
  }}
  .cover h1 {{
    font-family: 'Archivo Black', Arial Black, sans-serif;
    font-size: 27pt;
    line-height: 1.12;
    letter-spacing: 0.3px;
    margin-bottom: 14px;
    color: #FFFFFF;
  }}
  .cover .sub {{
    font-size: 11pt;
    color: #D2E8E5;
    max-width: 92%;
    line-height: 1.6;
  }}
  .pill-row {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 22px; }}
  .pill {{
    background: rgba(79,179,169,0.20);
    border: 1px solid rgba(140,235,224,0.45);
    color: #E7FAF7;
    padding: 5px 12px;
    border-radius: 999px;
    font-size: 8.5pt;
    font-weight: 700;
  }}
  .pill.gold {{ background: rgba(201,162,122,0.22); border-color: #C9A27A; color: #F7E5D0; }}
  .cover-stats {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    margin: 26px 0;
  }}
  .cstat {{
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.16);
    border-radius: 12px;
    padding: 14px 16px;
  }}
  .cstat b {{
    display: block;
    font-family: 'Archivo Black', sans-serif;
    font-size: 19pt;
    color: #8CEBE0;
    margin-bottom: 2px;
  }}
  .cstat span {{ font-size: 8.5pt; color: #CDE2DF; }}
  .cover-footer {{
    border-top: 1px solid rgba(255,255,255,0.18);
    padding-top: 16px;
    display: flex;
    justify-content: space-between;
    font-size: 8.5pt;
    color: #B7D3CF;
  }}

  /* Content pages */
  .sec-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    border-bottom: 2.5px solid #2E8C83;
    padding-bottom: 6px;
    margin-bottom: 10px;
  }}
  .sec-header h2 {{
    font-family: 'Archivo Black', sans-serif;
    font-size: 13pt;
    color: #133532;
    letter-spacing: 0.1px;
  }}
  .sec-header .badge {{ white-space: nowrap; flex-shrink: 0; }}
  .sec-tag {{
    font-size: 7.5pt;
    font-weight: 800;
    text-transform: uppercase;
    color: #2E8C83;
    letter-spacing: 1.1px;
  }}
  h3 {{
    font-size: 9.8pt;
    font-weight: 800;
    color: #133532;
    margin: 9px 0 5px;
  }}
  p {{ margin-bottom: 6px; color: #263735; }}
  .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 9px; margin-bottom: 9px; }}
  .grid-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 9px; margin-bottom: 9px; }}
  .card {{
    background: #F6FAF9;
    border: 1px solid #D5E4E1;
    border-left: 4px solid #2E8C83;
    border-radius: 9px;
    padding: 8px 11px;
    break-inside: avoid;
  }}
  .card.gold {{ background: #FBF7F2; border-color: #E6D3BC; border-left-color: #C9A27A; }}
  .card.green {{ background: #ECF9F2; border-color: #B4E3C9; border-left-color: #1B8755; }}
  .card.purple {{ background: #F4F1FD; border-color: #D4CBF5; border-left-color: #6D5BD0; }}
  .card.red {{ background: #FDF1F1; border-color: #F2C5C5; border-left-color: #C83A3A; }}
  .card h4 {{ font-size: 9pt; font-weight: 800; color: #133532; margin-bottom: 3px; }}
  .card ul {{ padding-left: 14px; font-size: 8.2pt; color: #2E403E; }}
  .card li {{ margin-bottom: 2px; }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 8.1pt;
    margin-bottom: 9px;
    break-inside: avoid;
  }}
  th {{
    background: #133532;
    color: #FFFFFF;
    text-align: left;
    padding: 5px 7px;
    font-weight: 700;
  }}
  td {{
    padding: 4.5px 7px;
    border-bottom: 1px solid #DCE7E5;
    vertical-align: top;
  }}
  tr:nth-child(even) td {{ background: #F7FAF9; }}
  .badge {{
    display: inline-block;
    padding: 2px 7px;
    border-radius: 999px;
    font-size: 7.8pt;
    font-weight: 800;
  }}
  .b-ok {{ background: #E4F6ED; color: #145A3A; }}
  .b-warn {{ background: #FEF4E1; color: #9A5E08; }}
  .b-bad {{ background: #FDEBEB; color: #A92222; }}
  .b-brand {{ background: #E4F4F2; color: #133532; }}
  .callout {{
    background: #133532;
    color: #E7FAF7;
    border-radius: 10px;
    padding: 11px 14px;
    font-size: 9pt;
    margin-top: 8px;
    break-inside: avoid;
  }}
  .callout b {{ color: #8CEBE0; }}
  .page-foot {{
    margin-top: 12px;
    padding-top: 6px;
    border-top: 1px solid #DCE5E3;
    display: flex;
    justify-content: space-between;
    font-size: 7.8pt;
    color: #6B7F7D;
  }}
</style>
</head>
<body>

<!-- ==================== PÁGINA 1: CAPA EXECUTIVA ==================== -->
<div class="page">
  <div class="cover">
    <div>
      {LOGO_SVG}
      <div style="margin-top:34px">
        <div class="eyebrow">Documentação Executiva &amp; Engenharia de Qualidade CX · Portfólio Oficial</div>
        <h1>Analítico Operacional &amp; Diagnóstico BI Interativo</h1>
        <p class="sub">
          Arquitetura ponta a ponta do ecossistema <b>Cajuí QA &amp; Power BI</b> unindo gestão de monitoria humana,
          IA híbrida (STT + RAG), governança COPC, metodologias ágeis (<b>Scrum</b>) e excelência operacional
          (<b>Lean Six Sigma · DMAIC · PDCA · NR-17</b>).
        </p>
        <div class="pill-row">
          <span class="pill">Scrum para CX &amp; QA</span>
          <span class="pill">COPC CX Standard (IRR)</span>
          <span class="pill">Lean Six Sigma · DMAIC &amp; PDCA</span>
          <span class="pill">Power BI Star Schema (.pbip)</span>
          <span class="pill gold">NR-17 Anexo II · 100% LGPD Sintético</span>
        </div>
      </div>

      <div class="cover-stats">
        <div class="cstat"><b>650</b><span>Colaboradores na Matriz (600 próprios + 50 terceirizados)</span></div>
        <div class="cstat"><b>240</b><span>Operadores L1/L2/L3 (0 sobreposição Voz × Chat)</span></div>
        <div class="cstat"><b>332</b><span>Monitorias auditadas com 14/14 supervisores cobertos</span></div>
        <div class="cstat"><b>12M + 9S</b><span>Série histórica completa (Jan–Dez/26 + Semanal Nov/Dez)</span></div>
        <div class="cstat"><b>34 DAX</b><span>Medidas organizadas + 60 visuais em 5 páginas Power BI</span></div>
        <div class="cstat"><b>5 Sub-Abas</b><span>BI V12 interativo, Zero Scroll Jump, PNG &amp; E-mail</span></div>
      </div>
    </div>

    <div class="cover-footer">
      <div><b>Autora &amp; Analista de Qualidade CX:</b> Jesica Sousa · Projeto Cajuí Fibra &amp; Cajuí Móvel</div>
      <div><b>Versão:</b> V12 Executive BI · 30/12/2026</div>
    </div>
  </div>
</div>

<!-- ==================== PÁGINA 2: ARQUITETURA & STAR SCHEMA ==================== -->
<div class="page">
  <div class="sec-header">
    <div>
      <div class="sec-tag">Seção 1 · Arquitetura de Dados &amp; Integração</div>
      <h2>Ecossistema Bidirecional Power BI ↔ Portal Cajuí QA</h2>
    </div>
    <span class="badge b-brand">Modelo Cajuí · Fonte Única da Verdade</span>
  </div>

  <p>
    O ecossistema Cajuí elimina o clássico descompasso entre planilhas isoladas de BI e a ferramenta de monitoria da operação.
    A mesma base dimensional em <b>Star Schema</b> alimenta tanto o projeto <b>Power BI Desktop (<code>Cajui_CX_Quality_BI.pbip</code>)</b>
    quanto a <b>Gestão de Monitoria (<code>http://127.0.0.1:8500/</code>)</b> em mão dupla: toda atualização no Power BI reflete na
    tela do monitor e na Analítica, e cada monitoria finalizada no portal realiza <i>write-back</i> automático para os CSVs do Star Schema.
  </p>

  <div style="border:1px solid #DCE5E3;border-radius:12px;padding:10px;background:#FAFCFB;margin:10px 0 12px">
    {ARCH_SVG}
  </div>

  <h3>Modelagem Dimensional Star Schema (Power BI Desktop · 0 Chaves Órfãs)</h3>
  <table>
    <thead>
      <tr><th>Tabela</th><th>Papel BI</th><th>Registros</th><th>Chave</th><th>Conteúdo e Regras de Negócio</th></tr>
    </thead>
    <tbody>
      <tr><td><b>dColaboradores</b></td><td>Dimensão</td><td>650</td><td><code>matricula</code></td><td>Quadro completo (CPFs sintéticos válidos Módulo 11, e-mail, supervisor, coordenador, gerente, diretor, tempo de casa, horários e site).</td></tr>
      <tr><td><b>dOperadores</b></td><td>Dimensão</td><td>240</td><td><code>matricula</code></td><td>Operadores L1/L2/L3 correlacionados 1:1 · Hora de log média, pausas NR-17 (<code>10+20+10 = 40 min</code>), Site NE, Regime e <b>canal exclusivo</b>.</td></tr>
      <tr><td><b>dCalendario</b></td><td>Dimensão</td><td>12</td><td><code>ano_mes</code></td><td>Meses Jan/26 a Dez/26 com marcos reais do case (VX-200, Cajuí Móvel, Mossoró, WhatsApp confirmação, KB Salesforce).</td></tr>
      <tr><td><b>dSemanas</b></td><td>Dimensão</td><td>9</td><td><code>semana_codigo</code></td><td>4 semanas de Nov/26 (01/11–30/11) + 5 semanas de Dez/26 (01/12–30/12, com Sem 5 parcial).</td></tr>
      <tr><td><b>fKPIs_Mensal_12M</b></td><td>Fato</td><td>2.556</td><td><code>matricula+ano_mes</code></td><td>Série de 12 meses respeitando a <code>data_admissao</code> real de cada operador e todos os KPIs correlacionados matematicamente.</td></tr>
      <tr><td><b>fKPIs_Semanal_NovDez</b></td><td>Fato</td><td>2.160</td><td><code>matricula+semana</code></td><td>Série semanal reconciliada com o fechamento mensal de Novembro e Dezembro (diferença máxima CSAT &lt; 0,01).</td></tr>
      <tr><td><b>_Medidas_DAX</b></td><td>Catálogo</td><td>34 medidas</td><td>—</td><td>4 pastas: <i>01. Headcount &amp; Escala</i>, <i>02. KPIs 12 Meses</i>, <i>03. KPIs Semanais Nov-Dez</i>, <i>04. Metas &amp; Quartis BPO</i>.</td></tr>
    </tbody>
  </table>

  <div class="callout">
    <b>Preparação para Carga de Contatos &amp; Salesforce:</b> O módulo de upload já interpreta metadados no nome do arquivo
    (ex.: <code>2026-12-15_10h24_AG001_CLI004812_PROTO202612159912_Voz.wav</code>) e arquivos <code>.meta.json</code>,
    validando automaticamente se o horário do contato respeita o turno e não colide com as 3 pausas NR-17 do operador.
  </div>

  <div class="page-foot">
    <span>Cajuí Fibra &amp; Cajuí Móvel · Documentação Executiva BI &amp; QA</span>
    <span>Página 2 de 6</span>
  </div>
</div>

<!-- ==================== PÁGINA 3: METODOLOGIAS (SCRUM, COPC, DMAIC/PDCA, NR-17) ==================== -->
<div class="page">
  <div class="sec-header">
    <div>
      <div class="sec-tag">Seção 2 · Governança &amp; Frameworks de Mercado</div>
      <h2>Modelo Cajuí: Scrum, COPC, Lean Six Sigma &amp; NR-17</h2>
    </div>
    <span class="badge b-ok">Frameworks Validados em BPO/CX</span>
  </div>

  <p>
    Cada tela e métrica do Analítico Operacional foi desenhada sobre metodologias reconhecidas em operações de atendimento
    de alto desempenho, conectando diagnóstico estatístico a rituais ágeis de execução semanal.
  </p>

  <div class="grid-2">
    <div class="card">
      <h4>1. Scrum Aplicado a Qualidade &amp; CX (Ciclo Semanal)</h4>
      <ul>
        <li><b>Product Backlog QA:</b> Priorizado por impacto no Pareto 80/20 e desvios regulatórios (inclui o futuro <i>Coach IA</i> registrado no roadmap).</li>
        <li><b>Sprint Planning (Segunda):</b> Seleção dos operadores <b>Quartil Q4</b> na fila "Quem Monitorar Agora" + definição da meta de esforço mínimo por equipe.</li>
        <li><b>Daily CX (15 min):</b> Acompanhamento ao vivo dos alertas de NCG, tendência semanal (<code>📈/➡️/📉</code>) e produtividade dos monitores.</li>
        <li><b>Sprint Review (Sexta):</b> Envio do <b>Card Verde Executivo</b> (Diretoria rápido, Coordenação tático e lote individual por Supervisor via e-mail/PNG).</li>
        <li><b>Sprint Retrospective:</b> Revisão da curva semanal de calibração e atualização das regras na KB Salesforce / Calibração de IA.</li>
      </ul>
    </div>

    <div class="card purple">
      <h4>2. COPC CX Standard (Calibração &amp; IRR)</h4>
      <ul>
        <li><b>Inter-Rater Reliability (IRR):</b> Meta oficial de <b>Match Geral ≥ 85%</b> (tolerância ±5 pts) e <b>Match Crítico NCG ≥ 95%</b>.</li>
        <li><b>6 Modelos de Calibração:</b> Analista × Supervisores, Analista × Monitores, Monitor × Supervisores, Monitor × Cliente/BPO, Monitor × IA e <b>Contra-Monitoria Nota 100</b>.</li>
        <li><b>Combate ao Halo Effect:</b> Auditoria reversa de notas 95–100 para erradicar <i>Falsos 100</i> e mapear viés <i>Mão Leve (Leniente)</i> vs <i>Mão Pesada (Rigoroso)</i>.</li>
        <li><b>Comparativo Semanal:</b> Gráfico de barras agrupadas (Sem 1 a Sem 4) comparando a evolução de calibração de cada um dos 14 supervisores.</li>
      </ul>
    </div>

    <div class="card green">
      <h4>3. Lean Six Sigma · DMAIC &amp; PDCA</h4>
      <ul>
        <li><b>Define &amp; Measure:</b> 6 KPIs executivos com evolução 12M/9W e gaps objetivos frente às metas corporativas.</li>
        <li><b>Analyze:</b> <b>Gráfico de Pareto 80/20 Real</b> (barras + curva acumulada + corte 80%), <b>Matriz KPI × KPI configurável</b>, <b>Correlação Pearson r</b> e <b>5 Pilares de Causa Raiz</b> (<i>Comportamento, Conhecimento, Processo, Ferramenta, Cliente</i>).</li>
        <li><b>Improve:</b> <b>Motor de Tendência Linear (OLS)</b> + <b>Simulador What-If &amp; Esforço Mínimo</b> + biblioteca de Planos de Ação Comprovados (Side-by-Side 30 min, Drill IXC/Zabbix 15 min, Mentoria P2P com Top Q1).</li>
        <li><b>Control:</b> Monitoramento semana a semana das curvas WoW e revalidação de cobertura 14/14 supervisores.</li>
      </ul>
    </div>

    <div class="card gold">
      <h4>4. Governança Operacional NR-17 &amp; Canal Exclusivo</h4>
      <ul>
        <li><b>NR-17 Anexo II (100% conformidade):</b> Jornada de 6h20 (escala 6x1) com exatamente <b>40 minutos de pausas obrigatórias</b> (Pausa 1: 10 min + Lanche/Almoço: 20 min + Pausa 2: 10 min), escalonadas em 4 ondas por supervisão.</li>
        <li><b>Exclusividade Estrita de Canal:</b> <code>0</code> sobreposições entre Voz e Digital — Voz 0800 (119 ops), WhatsApp (56), Chat (24), E-mail (4), Backoffice L2 (30) e Canais Críticos L3 Ouvidoria (7).</li>
        <li><b>Distribuição Multi-Site Crível:</b> Matriz Fortaleza (124 ops), Hub Recife (68 ops) e Hub Natal/RN (48 ops) em regimes Presencial, Híbrido 3x2 e Home Office.</li>
      </ul>
    </div>
  </div>

  <h3>Ciclo Semanal Integrado (Scrum + COPC + PDCA na Rotina da Analista)</h3>
  <table>
    <thead>
      <tr><th>Dia / Ritual</th><th>Metodologia</th><th>Tela Utilizada no Portal Cajuí QA</th><th>Entregável Gerado</th></tr>
    </thead>
    <tbody>
      <tr><td><b>Segunda · Planning</b></td><td>Scrum + BPO Quartis</td><td>Analítica → Aba 3 (Quartis Q1–Q4 &amp; Simulador Esforço Mínimo)</td><td>Fila prioritária Q4 + meta mínima por integrante</td></tr>
      <tr><td><b>Terça/Quarta · Execução</b></td><td>Lean QA + RAG IA</td><td>Monitoria → Nova Monitoria (Perfil Power BI + NR-17 + STT/IA)</td><td>Monitorias auditadas com write-back ao Power BI</td></tr>
      <tr><td><b>Quinta · Calibração</b></td><td>COPC IRR</td><td>Calibração QA + Analítica → Aba 4 (Barras Semanais)</td><td>Match semanal por supervisor + ata de alinhamento</td></tr>
      <tr><td><b>Sexta · Review &amp; Retro</b></td><td>Scrum + PDCA</td><td>Analítica → Aba 2 (Pareto/Matriz) + Aba 5 (Card Verde)</td><td>Print PNG + disparo de e-mails por público</td></tr>
    </tbody>
  </table>

  <div class="page-foot">
    <span>Cajuí Fibra &amp; Cajuí Móvel · Documentação Executiva BI &amp; QA</span>
    <span>Página 3 de 6</span>
  </div>
</div>

<!-- ==================== PÁGINA 4: CATÁLOGO DE FUNCIONALIDADES ==================== -->
<div class="page">
  <div class="sec-header">
    <div>
      <div class="sec-tag">Seção 3 · Catálogo Funcional Completo</div>
      <h2>Funcionalidades do Analítico Operacional &amp; Portal QA</h2>
    </div>
    <span class="badge b-brand">5 Sub-Abas BI + 6 Módulos Operacionais</span>
  </div>

  <h3>A. As 5 Sub-Abas do Analítico Operacional &amp; Diagnóstico (BI Interativo V12)</h3>
  <table>
    <thead>
      <tr><th style="width:22%">Sub-Aba BI</th><th style="width:48%">Recursos e Interatividade</th><th style="width:30%">Valor para Decisão</th></tr>
    </thead>
    <tbody>
      <tr>
        <td><b>1. Visão Geral &amp; KPIs MoM</b></td>
        <td>6 cards executivos de KPIs com curva MoM e delta; Diagnóstico Inteligente por Ficha (clique abre Top 3 Erros + Pilar + Insight IA); Ofensores por Gerência/Coordenação/14 Supervisões; 4 Pizzas clicáveis; Cobertura 14/14; 5 Pilares limpos separados de Fraude/NCG.</td>
        <td>Diagnóstico em 10 segundos sem poluição visual e com filtros combinados (Coord, Sup, Site, Modalidade, KPI, Canal, Ficha, Pilar).</td>
      </tr>
      <tr>
        <td><b>2. Matriz KPI×KPI, Pareto &amp; Correlações</b></td>
        <td><b>Matriz KPI × KPI configurável</b> (qualquer par X × Y, presets, visão Operador 240 / Supervisão 14 / Coordenação, 4 quadrantes clicáveis); <b>Gráfico de Pareto 80/20 Real</b> (barras + curva % + corte 80% + tabela completa embaixo); <b>Correlação Visual Pearson r</b> sincronizada com a Matriz; Ofensores por KPI.</td>
        <td>Identifica exatamente os 20% de critérios que causam 80% dos erros e desconexões entre Nota QA e CSAT/Recontato.</td>
      </tr>
      <tr>
        <td><b>3. Quartis, Evolução &amp; Tendência</b></td>
        <td>Quartis BPO (Q1–Q4) com filtros locais + botão <code>✕</code>; Séries oficiais Power BI de <b>12 Meses</b> e <b>9 Semanas Nov/Dez</b> alternáveis entre todos os 6 KPIs; Tabelas por Site e Modalidade; <b>Motor de Tendência Linear</b> e <b>Simulador What-If / Esforço Mínimo Individual</b>.</td>
        <td>Responde quem está subindo ou caindo, quanto o time recupera ao melhorar um KPI e qual o esforço mínimo de cada operador.</td>
      </tr>
      <tr>
        <td><b>4. Insights de Calibração</b></td>
        <td>KPIs COPC + narrativa automática + Insight IA profundo; <b>Gráfico de Barras Agrupadas Semana × Semana por Supervisor</b> (S1–S4 vs meta 85%); filtro rápido (Todos / Calibrados / Prioridade); Ranking de viés e Critérios de Maior Divergência.</td>
        <td>Direciona coaching de liderança e elimina distorções na régua entre supervisores e qualidade.</td>
      </tr>
      <tr>
        <td><b>5. Diagnóstico Verde &amp; Disparo</b></td>
        <td>Card Verde Executivo com 5 públicos (<b>Supervisor individual</b>, <b>Lote 1-a-1 p/ Coordenação</b>, <b>Coordenação</b>, <b>Qualidade</b> e <b>Diretoria rápido</b>); Pontos fortes × Melhorias; Planos de Ação Comprovados; <b>Botão Print PNG (1280×860)</b>; <b>Disparo de E-mail</b> + histórico persistido.</td>
        <td>Transforma análise em ação imediata pronta para WhatsApp, Teams, e-mail e apresentação executiva.</td>
      </tr>
    </tbody>
  </table>

  <h3>B. Demais Módulos Integrados do Portal Cajuí QA</h3>
  <div class="grid-2">
    <div class="card">
      <h4>Nova Monitoria &amp; Histórico (Fluxo em 4 Etapas)</h4>
      <ul>
        <li>11 fichas ativas (Voz, Chat, FCR 24h, CSAT, Comercial/Móvel, Fraude, Transferência, VOC/Ouvidoria, QA de IA, Agente Pessoal de IA, Excepcionais).</li>
        <li>Faixa <b>Power BI Ao Vivo</b> ao selecionar operador (Site, Canal Exclusivo, Log, Pausas NR-17 40m, KPIs da semana) + alerta de horário fora do turno/pausa.</li>
        <li>Etapa dedicada de <b>Revisão de Transcrição</b> antes da análise IA, telemetria de silêncio (Voz), Copiloto RAG (73 KBs) e ciência do agente com senha única.</li>
      </ul>
    </div>
    <div class="card">
      <h4>Calibração QA, Produtividade &amp; Gestão (RBAC)</h4>
      <ul>
        <li><b>Central de Calibração:</b> Salas cegas com áudio/chat, evidência sistêmica CRM, heatmap item a item, Contra-Monitoria Nota 100 e agenda semanal.</li>
        <li><b>Produtividade (separada da Analítica):</b> Escopo por cargo (Monitor vê a si; Analista vê a si + Monitores + Supervisores; Coordenação vê todos), tempo logado automático e atingimento de meta diária.</li>
        <li><b>Gestão &amp; UX:</b> Editor de fichas, usuários, fila de aprovação de sugestões da IA, barra TranslucentTB responsiva, Dark Mode e <b>Zero Scroll Jump</b>.</li>
      </ul>
    </div>
  </div>

  <div class="page-foot">
    <span>Cajuí Fibra &amp; Cajuí Móvel · Documentação Executiva BI &amp; QA</span>
    <span>Página 4 de 6</span>
  </div>
</div>

<!-- ==================== PÁGINA 5: CENÁRIO DE DESAFIOS 2026 & CORRELAÇÕES ==================== -->
<div class="page">
  <div class="sec-header">
    <div>
      <div class="sec-tag">Seção 4 · Cenário de Desafios Operacionais 2026</div>
      <h2>Curva de Recuperação (Out → Nov → Dez) &amp; Correlações</h2>
    </div>
    <span class="badge b-bad">Desafios Reais p/ Planos de Ação</span>
  </div>

  <p>
    Para tornar o case analítico verdadeiramente desafiador e aderente à realidade de operações Telecom/BPO em expansão acelerada,
    a base histórica foi calibrada com um <b>vale operacional em Outubro/2026</b> (pico de 119,8k contatos + turmas novas sem calibração),
    seguido de <b>reação consistente em Novembro</b> (implantação da KB Salesforce e Portal QA) e <b>avanço gradual em Dezembro</b> —
    mantendo gaps expressivos frente às metas corporativas para orientar os próximos ciclos de melhoria.
  </p>

  <h3>Evolução dos 6 KPIs Principais (Outubro → Novembro → Dezembro/2026 vs Meta)</h3>
  <table>
    <thead>
      <tr><th>KPI Oficial</th><th>Meta</th><th>Out/26 (Vale)</th><th>Nov/26 (Reação)</th><th>Dez/26 (Atual)</th><th>Evolução Out→Dez</th><th>Gap Atual vs Meta</th><th>Status</th></tr>
    </thead>
    <tbody>
      <tr><td><b>Nota Média QA</b></td><td>≥ 90,0</td><td>65,7</td><td>71,6</td><td><b>73,9</b></td><td>+8,2 pts 📈</td><td>-16,1 pts</td><td><span class="badge b-bad">Desafio Alto</span></td></tr>
      <tr><td><b>CSAT (1 a 5)</b></td><td>≥ 4,00</td><td>2,84</td><td>3,12</td><td><b>3,27</b></td><td>+0,43 pts 📈</td><td>-0,73 pts</td><td><span class="badge b-bad">Desafio Alto</span></td></tr>
      <tr><td><b>Recontato 24h</b></td><td>≤ 4,0%</td><td>7,94%</td><td>6,81%</td><td><b>6,09%</b></td><td>-1,85 pp 📈</td><td>+2,09 pp</td><td><span class="badge b-bad">Crítico FCR</span></td></tr>
      <tr><td><b>TMA (segundos)</b></td><td>≤ 540s</td><td>625s</td><td>592s</td><td><b>575s</b></td><td>-50s 📈</td><td>+35s</td><td><span class="badge b-warn">Acima Teto</span></td></tr>
      <tr><td><b>TPH (contatos/h)</b></td><td>≥ 4,00</td><td>3,35</td><td>3,50</td><td><b>3,58</b></td><td>+0,23/h 📈</td><td>-0,42/h</td><td><span class="badge b-warn">Abaixo Meta</span></td></tr>
      <tr><td><b>Escalonamento L2</b></td><td>≤ 7,0%</td><td>11,4%</td><td>9,9%</td><td><b>9,0%</b></td><td>-2,4 pp 📈</td><td>+2,0 pp</td><td><span class="badge b-bad">Acima Teto</span></td></tr>
    </tbody>
  </table>

  <h3>Correlações Estatísticas Reais (Pearson r · Base 12 Meses · 2.556 Registros)</h3>
  <table>
    <thead>
      <tr><th>Par de KPIs Analisado</th><th>Pearson r</th><th>Força</th><th>Implicação Gerencial no Case Cajuí</th></tr>
    </thead>
    <tbody>
      <tr><td><b>Escalonamento L2 × Recontato 24h (L1)</b></td><td><b>+0,991</b></td><td><span class="badge b-bad">Muito Forte (+)</span></td><td>Transferir sem diagnóstico completo em IXC/Zabbix dispara retorno em &lt;24h.</td></tr>
      <tr><td><b>CSAT × NPS</b></td><td><b>+0,951</b></td><td><span class="badge b-ok">Muito Forte (+)</span></td><td>Cada +0,30 no CSAT transacional eleva o NPS operacional em ~18 pontos.</td></tr>
      <tr><td><b>Recontato 24h × CSAT</b></td><td><b>-0,919</b></td><td><span class="badge b-bad">Muito Forte (-)</span></td><td>Principal alavanca de CX: reduzir recontato 24h é o caminho mais rápido para CSAT ≥ 4,0.</td></tr>
      <tr><td><b>FCR × CSAT</b></td><td><b>+0,912</b></td><td><span class="badge b-ok">Muito Forte (+)</span></td><td>Resolução definitiva no 1º contato sustenta satisfação e reduz custos de volume.</td></tr>
      <tr><td><b>TMA × TPH</b></td><td><b>-0,898</b></td><td><span class="badge b-warn">Forte (-)</span></td><td>Eliminar silêncios (&gt;30s) e padronizar consulta à KB eleva produtividade sem perder QA.</td></tr>
      <tr><td><b>Nota QA × CSAT</b></td><td><b>+0,588</b></td><td><span class="badge b-brand">Moderada/Forte (+)</span></td><td>Mostra impacto positivo da qualidade e revela o quadrante de "Desconexão Ficha" p/ calibração.</td></tr>
    </tbody>
  </table>

  <div class="grid-3">
    <div class="card green">
      <h4>Site Matriz Fortaleza (124 ops)</h4>
      <p style="font-size:8.6pt;margin:0">Melhor ritmo de recuperação pós-KB; serve de laboratório de boas práticas Q1 e mentoria P2P.</p>
    </div>
    <div class="card gold">
      <h4>Site Hub Recife (68 ops)</h4>
      <p style="font-size:8.6pt;margin:0">Maior pressão em <b>TMA</b> e Retenção; prioridade em navegação assistida de tela e roleplay comercial.</p>
    </div>
    <div class="card red">
      <h4>Site Hub Natal / RN (48 ops)</h4>
      <p style="font-size:8.6pt;margin:0">Maior pressão em <b>Recontato 24h</b> (efeito Mossoró/OLT); prioridade em drill técnico IXC/Zabbix.</p>
    </div>
  </div>

  <div class="page-foot">
    <span>Cajuí Fibra &amp; Cajuí Móvel · Documentação Executiva BI &amp; QA</span>
    <span>Página 5 de 6</span>
  </div>
</div>

<!-- ==================== PÁGINA 6: HOMOLOGAÇÃO QA & PRÓXIMOS PASSOS ==================== -->
<div class="page">
  <div class="sec-header">
    <div>
      <div class="sec-tag">Seção 5 · Relatório de Homologação &amp; Roadmap</div>
      <h2>Validação End-to-End de Funcionalidades, Layout &amp; UI</h2>
    </div>
    <span class="badge b-ok">100% Homologado · 0 Erros</span>
  </div>

  <p>
    Todas as camadas do sistema (Banco SQLite, Conector Power BI Star Schema, APIs REST, JavaScript do Portal, Variáveis CSS,
    Tipografia e Responsividade) passaram por auditoria automatizada de qualidade antes desta entrega:
  </p>

  <table>
    <thead>
      <tr><th>Domínio Auditado</th><th>Verificações Realizadas</th><th>Resultado</th></tr>
    </thead>
    <tbody>
      <tr><td><b>Sintaxe &amp; Integridade JS</b></td><td><code>node --check</code> sobre o bundle completo de <code>444,6 KB</code> de JavaScript embutido + <code>analytics_frontend_v12.js</code>; validação de 100% dos handlers <code>onclick</code> e 14/14 seções <code>view-*</code>.</td><td><span class="badge b-ok">PASS (0 erros)</span></td></tr>
      <tr><td><b>CSS, Margens &amp; Fontes</b></td><td>Padronização estrita em <b>Archivo Black</b> (títulos/KPIs) + <b>Montserrat</b> (interface); correção das variáveis indefinidas <code>--bg</code> e <code>--bg-card</code>; contraste total em Light Mode e Dark Mode; colapso responsivo de grids <code>&lt;960px</code> e tabelas alinhadas.</td><td><span class="badge b-ok">PASS (Corrigido)</span></td></tr>
      <tr><td><b>Analítica BI V12 (5 Sub-Abas)</b></td><td>Zero Scroll Jump preservado em cliques/filtros; 6 KPIs MoM Out→Nov→Dez reais; Matriz KPI×KPI com 240 ops / 14 sups / 3 coords; Pareto 80/20 SVG + tabela completa; Calibração semanal 14 sups; Tendência OLS + Simulador Esforço Mínimo; Card Verde + PNG + Disparo E-mail.</td><td><span class="badge b-ok">PASS (100%)</span></td></tr>
      <tr><td><b>Power BI Desktop (.pbip)</b></td><td>Validação de 6 arquivos JSON do projeto, 6 tabelas Star Schema, 5 relacionamentos (0 chaves órfãs, 100% PK únicas), cultura <code>en-US</code> nas queries M, 34 medidas DAX e 60/60 visuais resolvidos.</td><td><span class="badge b-ok">PASS (60/60)</span></td></tr>
      <tr><td><b>Dados Brutos &amp; NR-17</b></td><td>650/650 CPFs válidos (Módulo 11) e únicos; 240/240 operadores correlacionados 1:1; 100% conformes à NR-17 (40 min = 10+20+10); 0 sobreposições Voz × Chat; reconciliação semanal Nov/Dez (&lt;0,01).</td><td><span class="badge b-ok">PASS (100%)</span></td></tr>
      <tr><td><b>Calibração, Produtividade &amp; RBAC</b></td><td>8 sessões de calibração (18 avaliadores, 30 candidatos Nota 100, agenda semanal); Produtividade isolada por perfil (Coordenação 24, Analista 18, Supervisor 1, Monitor 1); parser de metadados de arquivo + validador de turno/pausa NR-17.</td><td><span class="badge b-ok">PASS (100%)</span></td></tr>
    </tbody>
  </table>

  <h3>Próximas Fases do Roadmap Cajuí</h3>
  <div class="grid-3">
    <div class="card">
      <h4>Fase Imediata · Contatos Dezembro</h4>
      <p style="font-size:8.6pt;margin:0">Gerar os contatos completos do mês de Dezembro/2026 (todos os canais e motivos), casando rigorosamente cliente real, operador exclusivo, turno e fora das pausas NR-17, com nome de arquivo estruturado + <code>.meta.json</code>.</p>
    </div>
    <div class="card gold">
      <h4>Fase Seguinte · Carga Salesforce</h4>
      <p style="font-size:8.6pt;margin:0">Integrar e carregar os contatos e atendimentos gerados no <b>Salesforce Service Cloud</b> conectados à base de 168.547 clientes e aos 73 artigos da KB oficial.</p>
    </div>
    <div class="card purple">
      <h4>Backlog Futuro · Coach IA Cajuí</h4>
      <p style="font-size:8.6pt;margin:0">Implementar o <b>Coach IA</b> personalizado conectado às tendências individuais, Pareto 80/20, esforço mínimo e trilhas interativas de roleplay 1:1 (registrado em <code>ROADMAP.md</code>).</p>
    </div>
  </div>

  <div class="callout" style="margin-top:14px">
    <b>Nota de Governança &amp; Portfólio:</b> A Cajuí Fibra &amp; Cajuí Móvel é uma empresa 100% fictícia criada para portfólio técnico de
    CX, Qualidade e Analytics. Todos os nomes, CPFs, clientes, gravações e métricas são sintéticos (conformidade total com a LGPD).
  </div>

  <div class="page-foot">
    <span>Cajuí Fibra &amp; Cajuí Móvel · Desenvolvido por Jesica Sousa</span>
    <span>Página 6 de 6</span>
  </div>
</div>

</body>
</html>
"""


def main() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(HTML_DOC, encoding="utf-8")
    print(f"HTML written: {OUT_HTML}")

    chrome_candidates = [
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    ]
    browser = next((p for p in chrome_candidates if p.exists()), None)
    if not browser:
        print("ERROR: No Chromium/Edge browser found for PDF printing!")
        sys.exit(1)

    file_url = OUT_HTML.resolve().as_uri()
    import tempfile
    prof_dir = Path(tempfile.gettempdir()) / "cajui_pdf_profile"
    prof_dir.mkdir(parents=True, exist_ok=True)
    for b in chrome_candidates:
        if not b.exists():
            continue
        cmd = [
            str(b),
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--no-first-run",
            f"--user-data-dir={prof_dir}",
            "--no-pdf-header-footer",
            f"--print-to-pdf={OUT_PDF}",
            file_url,
        ]
        print(f"Rendering PDF with {b.name} ...")
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if res.returncode == 0 and OUT_PDF.exists() and OUT_PDF.stat().st_size > 10000:
            break
        print(f"  {b.name} rc={res.returncode}: {res.stderr[:300]}")
    if not OUT_PDF.exists() or OUT_PDF.stat().st_size < 10000:
        sys.exit(1)

    # Mirror PDF to workspace root for super easy access!
    ROOT_PDF_MIRROR.write_bytes(OUT_PDF.read_bytes())
    print(f"SUCCESS! PDF created ({OUT_PDF.stat().st_size / 1024:.1f} KB):")
    print(f"  - {OUT_PDF}")
    print(f"  - {ROOT_PDF_MIRROR}")


if __name__ == "__main__":
    main()
