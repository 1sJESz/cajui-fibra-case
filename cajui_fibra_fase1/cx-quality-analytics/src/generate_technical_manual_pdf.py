"""
Generates the Technical Architecture & Step-by-Step Rebuild Manual PDF in Cajuí Visual Identity:
  - HTML source : `docs/Manual_Tecnico_Arquitetura_Cajui_QA.html`
  - Final PDF   : `docs/Manual_Tecnico_Arquitetura_Cajui_QA.pdf`
  - Root mirror : `<workspace>/Manual_Tecnico_Arquitetura_Cajui_QA.pdf`
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
ROOT_DIR = SRC_DIR.parent
WORKSPACE_ROOT = ROOT_DIR.parent.parent
DOCS_DIR = ROOT_DIR / "docs"
OUT_HTML = DOCS_DIR / "Manual_Tecnico_Arquitetura_Cajui_QA.html"
OUT_PDF = DOCS_DIR / "Manual_Tecnico_Arquitetura_Cajui_QA.pdf"
ROOT_PDF_MIRROR = WORKSPACE_ROOT / "Manual_Tecnico_Arquitetura_Cajui_QA.pdf"

LOGO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 330 84" width="180" height="46" role="img" aria-label="Cajuí Fibra">
<g transform="translate(0 4)"><ellipse cx="30" cy="27" rx="21" ry="19" fill="#4FB3A9"/><path d="M41 12c5-4 11-3 13 1" fill="none" stroke="#4FB3A9" stroke-width="3" stroke-linecap="round"/>
<path d="M17 52c2-6 9-7 13-3 4-4 11-3 13 3 2 8-6 14-13 14s-15-6-13-14z" fill="#C9A27A"/></g>
<text x="66" y="56" font-family="Archivo Black, Arial Black, sans-serif" font-size="36" fill="#F1EEE8">cajuí</text>
<text x="194" y="56" font-family="Montserrat, Arial, sans-serif" font-weight="700" font-size="15" letter-spacing="4" fill="#4FB3A9">FIBRA</text></svg>"""

STACK_SVG = """<svg viewBox="0 0 760 190" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block">
  <defs>
    <marker id="a2" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#2E8C83"/>
    </marker>
  </defs>
  <rect x="8" y="14" width="175" height="160" rx="11" fill="#F2EFFD" stroke="#6D5BD0" stroke-width="1.8"/>
  <text x="95" y="36" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="10.5" font-weight="800" fill="#433199">FRONTEND SPA</text>
  <text x="95" y="56" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="8.8" fill="#334155">HTML5 + CSS3 + JS ES6</text>
  <text x="95" y="73" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="8.8" fill="#334155">SVGs BI Interativos</text>
  <text x="95" y="90" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="8.8" fill="#334155">Canvas 2D (Print PNG)</text>
  <text x="95" y="107" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="8.8" fill="#334155">Web Audio + Mic API</text>
  <text x="95" y="124" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="8.8" fill="#334155">Zero Scroll Jump</text>
  <text x="95" y="152" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="8" font-weight="700" fill="#6D5BD0">1 arquivo (522 KB)</text>

  <line x1="185" y1="94" x2="213" y2="94" stroke="#2E8C83" stroke-width="2" marker-end="url(#a2)"/>
  <text x="199" y="84" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="7.5" font-weight="700" fill="#133532">REST</text>

  <rect x="215" y="14" width="186" height="160" rx="11" fill="#133532" stroke="#4FB3A9" stroke-width="1.8"/>
  <text x="308" y="36" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="10.5" font-weight="800" fill="#8CEBE0">BACKEND PYTHON 3.12</text>
  <text x="308" y="56" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="8.8" fill="#E4F4F2">ThreadingHTTPServer :8500</text>
  <text x="308" y="73" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="8.8" fill="#E4F4F2">40 Rotas REST /api/*</text>
  <text x="308" y="90" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="8.8" fill="#E4F4F2">RBAC + SHA-256 + OTP</text>
  <text x="308" y="107" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="8.8" fill="#E4F4F2">analytics_v12 (OLS/Pareto)</text>
  <text x="308" y="124" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="8.8" fill="#E4F4F2">powerbi_connector (Sync)</text>
  <text x="308" y="152" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="8" font-weight="700" fill="#C9A27A">95% Python Stdlib</text>

  <line x1="403" y1="54" x2="432" y2="54" stroke="#2E8C83" stroke-width="2" marker-end="url(#a2)"/>
  <line x1="403" y1="94" x2="432" y2="94" stroke="#2E8C83" stroke-width="2" marker-end="url(#a2)"/>
  <line x1="403" y1="138" x2="432" y2="138" stroke="#2E8C83" stroke-width="2" marker-end="url(#a2)"/>

  <rect x="434" y="14" width="318" height="46" rx="9" fill="#EAF9F1" stroke="#1B8755" stroke-width="1.5"/>
  <text x="593" y="34" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="9.5" font-weight="800" fill="#145A3A">SQLITE (cajui_qa_portal.db · 14 Tabelas)</text>
  <text x="593" y="49" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="8.2" fill="#334155">users · evaluations (54 cols) · agent_kpis · calibrations · audit_logs</text>

  <rect x="434" y="70" width="318" height="46" rx="9" fill="#FBF7F2" stroke="#C9A27A" stroke-width="1.5"/>
  <text x="593" y="90" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="9.5" font-weight="800" fill="#7A4F22">POWER BI (.pbip) + EXCEL (.xlsx OOXML)</text>
  <text x="593" y="105" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="8.2" fill="#334155">Star Schema 6 CSVs · model.bim (34 DAX) · report.json (60 visuais)</text>

  <rect x="434" y="126" width="318" height="48" rx="9" fill="#EEF6FD" stroke="#3D85C6" stroke-width="1.5"/>
  <text x="593" y="146" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="9.5" font-weight="800" fill="#1D5B94">APIs DE IA HÍBRIDA (ai_engine.py · urllib)</text>
  <text x="593" y="161" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="8.2" fill="#334155">Google Gemini (STT+RAG) · Groq Whisper/Llama · Ollama Offline</text>
</svg>"""

HTML_DOC = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>Manual Técnico &amp; Arquitetura ("Por Debaixo dos Panos") — Cajuí QA &amp; BI</title>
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
    font-size: 8.6pt;
    line-height: 1.4;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  .page {{ page-break-after: always; }}
  .page:last-child {{ page-break-after: auto; }}
  code {{
    font-family: Consolas, 'Courier New', monospace;
    font-size: 7.9pt;
    background: #EDF4F3;
    color: #133532;
    padding: 1px 4px;
    border-radius: 4px;
  }}
  .cover {{
    background: linear-gradient(145deg, #102422 0%, #163633 55%, #1E4D47 100%);
    color: #FFFFFF;
    border-radius: 18px;
    padding: 34px 32px;
    height: 270mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .eyebrow {{
    font-size: 8.3pt;
    font-weight: 800;
    letter-spacing: 2.2px;
    text-transform: uppercase;
    color: #8CEBE0;
    margin-bottom: 10px;
  }}
  .cover h1 {{
    font-family: 'Archivo Black', Arial Black, sans-serif;
    font-size: 25.5pt;
    line-height: 1.12;
    margin-bottom: 14px;
    color: #FFFFFF;
  }}
  .cover .sub {{
    font-size: 10.5pt;
    color: #D2E8E5;
    max-width: 94%;
    line-height: 1.58;
  }}
  .pill-row {{ display: flex; flex-wrap: wrap; gap: 7px; margin-top: 20px; }}
  .pill {{
    background: rgba(79,179,169,0.20);
    border: 1px solid rgba(140,235,224,0.45);
    color: #E7FAF7;
    padding: 5px 11px;
    border-radius: 999px;
    font-size: 8.2pt;
    font-weight: 700;
  }}
  .pill.gold {{ background: rgba(201,162,122,0.22); border-color: #C9A27A; color: #F7E5D0; }}
  .cover-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 11px; margin: 24px 0; }}
  .cbox {{
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.16);
    border-radius: 12px;
    padding: 13px 15px;
  }}
  .cbox b {{ display: block; font-family: 'Archivo Black', sans-serif; font-size: 17.5pt; color: #8CEBE0; margin-bottom: 2px; }}
  .cbox span {{ font-size: 8.2pt; color: #CDE2DF; }}
  .cover-foot {{
    border-top: 1px solid rgba(255,255,255,0.18);
    padding-top: 14px;
    display: flex;
    justify-content: space-between;
    font-size: 8.3pt;
    color: #B7D3CF;
  }}

  .sec-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    border-bottom: 2.5px solid #2E8C83;
    padding-bottom: 5px;
    margin-bottom: 9px;
  }}
  .sec-header h2 {{ font-family: 'Archivo Black', sans-serif; font-size: 12.6pt; color: #133532; }}
  .sec-tag {{ font-size: 7.4pt; font-weight: 800; text-transform: uppercase; color: #2E8C83; letter-spacing: 1.1px; }}
  .badge {{
    display: inline-block;
    padding: 2px 7px;
    border-radius: 999px;
    font-size: 7.5pt;
    font-weight: 800;
    white-space: nowrap;
    flex-shrink: 0;
  }}
  .b-brand {{ background: #E4F4F2; color: #133532; }}
  .b-ok {{ background: #E4F6ED; color: #145A3A; }}
  .b-purple {{ background: #F2EFFD; color: #543EB8; }}
  .b-gold {{ background: #F7EFE6; color: #7A4F22; }}
  h3 {{ font-size: 9.5pt; font-weight: 800; color: #133532; margin: 8px 0 4px; }}
  p {{ margin-bottom: 6px; color: #263735; }}
  .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 9px; margin-bottom: 8px; }}
  .grid-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-bottom: 8px; }}
  .card {{
    background: #F6FAF9;
    border: 1px solid #D5E4E1;
    border-left: 4px solid #2E8C83;
    border-radius: 9px;
    padding: 8px 10px;
    break-inside: avoid;
  }}
  .card.purple {{ background: #F4F1FD; border-color: #D4CBF5; border-left-color: #6D5BD0; }}
  .card.gold {{ background: #FBF7F2; border-color: #E6D3BC; border-left-color: #C9A27A; }}
  .card.green {{ background: #ECF9F2; border-color: #B4E3C9; border-left-color: #1B8755; }}
  .card h4 {{ font-size: 8.8pt; font-weight: 800; color: #133532; margin-bottom: 3px; }}
  .card ul {{ padding-left: 14px; font-size: 8pt; color: #2E403E; }}
  .card li {{ margin-bottom: 2px; }}
  .step-box {{
    background: #FAFCFB;
    border: 1px solid #D5E4E1;
    border-left: 4px solid #2E8C83;
    border-radius: 8px;
    padding: 7px 10px;
    margin-bottom: 6.5px;
    break-inside: avoid;
  }}
  .step-box b {{ color: #133532; font-size: 8.7pt; }}
  .step-box p {{ margin: 2px 0 0; font-size: 8.1pt; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 7.9pt; margin-bottom: 8px; break-inside: avoid; }}
  th {{ background: #133532; color: #FFFFFF; text-align: left; padding: 4.5px 6.5px; font-weight: 700; }}
  td {{ padding: 4px 6.5px; border-bottom: 1px solid #DCE7E5; vertical-align: top; }}
  tr:nth-child(even) td {{ background: #F7FAF9; }}
  .callout {{
    background: #133532;
    color: #E7FAF7;
    border-radius: 9px;
    padding: 9px 12px;
    font-size: 8.3pt;
    margin-top: 6px;
    break-inside: avoid;
  }}
  .callout b {{ color: #8CEBE0; }}
  .callout code {{ background: rgba(255,255,255,0.14); color: #A8F5EC; }}
  .page-foot {{
    margin-top: 10px;
    padding-top: 5px;
    border-top: 1px solid #DCE5E3;
    display: flex;
    justify-content: space-between;
    font-size: 7.6pt;
    color: #6B7F7D;
  }}
</style>
</head>
<body>

<!-- ==================== PÁGINA 1: CAPA ==================== -->
<div class="page">
  <div class="cover">
    <div>
      {LOGO_SVG}
      <div style="margin-top:30px">
        <div class="eyebrow">Manual Técnico de Engenharia · Arquitetura "Por Debaixo dos Panos"</div>
        <h1>Como Funciona &amp; Como Reconstruir o Ecossistema Cajuí QA + BI</h1>
        <p class="sub">
          Guia técnico completo explicando a arquitetura real, linguagens, APIs de IA, banco de dados SQLite,
          40 rotas REST, fórmulas matemáticas (Pearson, OLS, Esforço Mínimo), integração bidirecional com
          <b>Power BI Desktop (.pbip)</b> e um <b>Playbook em 8 Etapas</b> para construir outro projeto completo do zero.
        </p>
        <div class="pill-row">
          <span class="pill">Python 3.12 (95% Stdlib)</span>
          <span class="pill">Vanilla JS ES6 + SVG + Canvas 2D</span>
          <span class="pill">SQLite · 14 Tabelas</span>
          <span class="pill">40 Rotas REST /api/*</span>
          <span class="pill">Gemini · Groq · Ollama RAG</span>
          <span class="pill gold">Power BI .pbip · OOXML .xlsx · Headless PDF</span>
        </div>
      </div>

      <div class="cover-grid">
        <div class="cbox"><b>~19k</b><span>Linhas de código modular (Python + JS + SQL + DAX + M)</span></div>
        <div class="cbox"><b>14 Tabelas</b><span>Banco relacional SQLite com RBAC, OTP e auditoria</span></div>
        <div class="cbox"><b>40 Rotas</b><span>API REST completa (GET · POST · PUT · DELETE)</span></div>
        <div class="cbox"><b>3 Motores IA</b><span>Google Gemini, Groq Whisper/Llama e Ollama local</span></div>
        <div class="cbox"><b>Zero Cloud</b><span>Roda 100% local a custo zero · sem frameworks pesados</span></div>
        <div class="cbox"><b>8 Etapas</b><span>Playbook replicável para qualquer setor (BPO/SaaS/Banco)</span></div>
      </div>
    </div>

    <div class="cover-foot">
      <div><b>Autora:</b> Jesica Sousa · Projeto Cajuí Fibra &amp; Cajuí Móvel</div>
      <div><b>Documento de Apoio Técnico</b> · V12 · 30/12/2026</div>
    </div>
  </div>
</div>

<!-- ==================== PÁGINA 2: ARQUITETURA & STACK ==================== -->
<div class="page">
  <div class="sec-header">
    <div>
      <div class="sec-tag">Capítulo 1 · Arquitetura Real &amp; Stack Tecnológica</div>
      <h2>Como o Projeto Roda por Debaixo dos Panos</h2>
    </div>
    <span class="badge b-brand">Arquitetura Local-First · Zero-Bloat</span>
  </div>

  <p>
    Em vez de depender de nuvem paga, containers complexos ou frameworks pesados (Django, React, Angular), o sistema adota uma
    arquitetura <b>Local-First em Python puro + SPA HTML/CSS/JS</b>. Um único processo Python (<code>ThreadingHTTPServer</code> na porta
    <code>8500</code>) serve o portal compilado, expõe 40 endpoints REST JSON, grava no SQLite, chama APIs de IA via HTTP nativo e conversa
    em mão dupla com os CSVs Star Schema do Power BI Desktop.
  </p>

  <div style="border:1px solid #DCE5E3;border-radius:11px;padding:8px;background:#FAFCFB;margin:7px 0 9px">
    {STACK_SVG}
  </div>

  <h3>Linguagens, Bibliotecas &amp; Ferramentas Utilizadas</h3>
  <table>
    <thead>
      <tr><th style="width:20%">Camada</th><th style="width:32%">Tecnologia / Biblioteca</th><th style="width:48%">Por que foi escolhida e o que executa</th></tr>
    </thead>
    <tbody>
      <tr><td><b>Backend &amp; API</b></td><td>Python 3.12 · <code>http.server</code>, <code>sqlite3</code>, <code>hashlib</code>, <code>secrets</code>, <code>smtplib</code></td><td>Servidor HTTP multithread nativo (zero <code>pip install</code>), sessões persistentes com token, hash SHA-256 + salt, OTP único e disparo SMTP opcional.</td></tr>
      <tr><td><b>Frontend SPA</b></td><td>HTML5 · CSS3 · JavaScript ES6 Vanilla · SVG · Canvas 2D · Web Audio API</td><td>Carregamento instantâneo (1 arquivo <code>portal_monitoria.html</code>), gráficos vetoriais sem Chart.js/CDN, Print PNG offline via Canvas, gravador de microfone e bipe sonoro.</td></tr>
      <tr><td><b>Dados &amp; Excel</b></td><td><code>csv</code> · <code>zipfile</code> (OOXML nativo) · <code>pandas</code></td><td>Gera planilhas <code>.xlsx</code> formatadas com filtros e congelamento <b>sem precisar de openpyxl</b>, além de CSVs <code>utf-8-sig</code> prontos para Excel PT-BR.</td></tr>
      <tr><td><b>Power BI</b></td><td>Power BI Project (<code>.pbip</code> v1.0) · TMSL <code>model.bim</code> · DAX · Power Query M</td><td>Modelo Star Schema gerado por código (6 tabelas, 34 medidas DAX, 60 visuais), usando cultura <code>"en-US"</code> no M para nunca quebrar decimais em Windows PT-BR.</td></tr>
      <tr><td><b>IA Híbrida</b></td><td><code>urllib.request</code> puro → Gemini API / Groq API / Ollama Local</td><td>Sem SDKs pesados ou conflitos de versão: chamadas REST JSON/multipart diretas para STT (áudio → texto) e RAG (Copiloto conectado às 73 KBs).</td></tr>
      <tr><td><b>PDF &amp; QA</b></td><td>Chrome/Edge Headless (<code>--print-to-pdf</code>) · <code>node --check</code> · <code>py_compile</code></td><td>Renderização vetorial A4 fiel ao CSS e validação automática de sintaxe JS/Python/DOM/Star Schema antes de cada entrega.</td></tr>
    </tbody>
  </table>

  <div class="callout">
    <b>Segurança &amp; Boas Práticas de Portfólio:</b> As chaves de API ficam isoladas em <code>data/ai_config.json</code> (listado no <code>.gitignore</code>),
    os uploads ficam em <code>data/uploads/</code> e todos os dados pessoais (650 CPFs Módulo 11, clientes e ligações) são 100% sintéticos conforme LGPD.
  </div>

  <div class="page-foot">
    <span>Manual Técnico &amp; Arquitetura · Cajuí QA &amp; BI</span>
    <span>Página 2 de 7</span>
  </div>
</div>

<!-- ==================== PÁGINA 3: MAPA DE MÓDULOS & APIS DE IA ==================== -->
<div class="page">
  <div class="sec-header">
    <div>
      <div class="sec-tag">Capítulo 2 · Mapa de Código &amp; Motor de IA Híbrida</div>
      <h2>Anatomia dos Arquivos-Fonte &amp; Integração com APIs de IA</h2>
    </div>
    <span class="badge b-purple">Código 100% Modular</span>
  </div>

  <h3>Inventário dos Módulos Principais (<code>cajui_fibra_fase1/cx-quality-analytics/src/</code>)</h3>
  <table>
    <thead>
      <tr><th>Arquivo</th><th>Linhas</th><th>Responsabilidade Técnica</th></tr>
    </thead>
    <tbody>
      <tr><td><code>portal_monitoria_app.py</code></td><td>4.335</td><td>Servidor HTTP porta 8500, DDL/seed do SQLite (14 tabelas), RBAC de 5 perfis, 40 rotas REST, workflow de monitoria, calibração e produtividade.</td></tr>
      <tr><td><code>gerar_portal_monitoria.py</code></td><td>5.958</td><td>Compilador de build do frontend: injeta CSS (Light/Dark + TranslucentTB), logo SVG e <code>analytics_frontend_v12.js</code> em <code>dashboard/portal_monitoria.html</code>.</td></tr>
      <tr><td><code>analytics_frontend_v12.js</code></td><td>1.883</td><td>Motor visual da Analítica BI V12: 5 sub-abas, preservação de scroll, Matriz KPI×KPI, Pareto Dual-Axis SVG, Barras de Calibração, Simulador What-If e Card Verde + Print PNG.</td></tr>
      <tr><td><code>ai_engine.py</code></td><td>1.119</td><td>Orquestrador de IA Híbrida (Gemini/Groq/Ollama), indexador RAG em memória (73 KBs + Fraude + Transferências + sugestões aprovadas), telemetria de silêncio e análise de ruído/áudio.</td></tr>
      <tr><td><code>analytics_v12.py</code></td><td>999</td><td>Motores estatísticos no servidor: normalização dos 5 Pilares, séries KPI MoM/WoW, calibração semanal, Regressão Linear (OLS), Esforço Mínimo Individual, planos de ação e envio SMTP.</td></tr>
      <tr><td><code>powerbi_connector.py</code></td><td>571</td><td>Ponte bidirecional com <code>powerbi/star_schema_csv/</code>: cache automático por <code>mtime</code>, sync p/ SQLite, write-back p/ CSV, validador de turno/pausas NR-17 e parser de nome de arquivo/<code>.meta.json</code>.</td></tr>
      <tr><td><code>generate_raw_master_workbooks.py</code></td><td>804</td><td>Pipeline ETL sintético: gera Excel matriz (5 abas) + 4 CSVs com 650 CPFs Módulo 11, pausas NR-17 <code>10+20+10</code>, exclusividade Voz×Chat e KPIs 12M + 9 semanas reconciliadas.</td></tr>
      <tr><td><code>generate_powerbi_project.py</code></td><td>965</td><td>Gerador programático do projeto Power BI Desktop (<code>.pbip</code>): CSVs Star Schema, <code>model.bim</code> (34 DAX), <code>report.json</code> (60 visuais) e <code>GUIA_POWERBI.md</code>.</td></tr>
    </tbody>
  </table>

  <h3>Como Funciona a IA Híbrida e o RAG em Memória (<code>ai_engine.py</code>)</h3>
  <table>
    <thead>
      <tr><th>Provedor</th><th>Endpoint REST Utilizado</th><th>Modelos</th><th>Fluxo Técnico</th></tr>
    </thead>
    <tbody>
      <tr><td><b>Google Gemini</b></td><td><code>POST /v1beta/models/{{model}}:generateContent</code></td><td><code>gemini-3.5-flash-lite</code></td><td>Envia áudio em <code>inline_data</code> (base64) para transcrição diarizada nativa <code>[MM:SS] Operador/Cliente</code> + análise estruturada JSON com RAG.</td></tr>
      <tr><td><b>Groq Cloud</b></td><td><code>POST /openai/v1/audio/transcriptions</code><br><code>POST /openai/v1/chat/completions</code></td><td><code>whisper-large-v3-turbo</code><br><code>llama-3.3-70b-versatile</code></td><td>Upload <code>multipart/form-data</code> p/ Whisper (&lt;1s) seguido de diarização e Copiloto RAG em Llama 3.3 70B.</td></tr>
      <tr><td><b>Ollama Local</b></td><td><code>POST http://127.0.0.1:11434/api/chat</code></td><td><code>qwen2.5:3b</code> + <code>faster-whisper</code></td><td>100% offline sem chave externa; ideal para ambientes restritos ou sem internet.</td></tr>
    </tbody>
  </table>

  <div class="grid-2">
    <div class="card purple">
      <h4>RAG em Memória sem Banco Vetorial Externo</h4>
      <ul>
        <li>Ao inicializar, <code>load_kb_rag_index()</code> indexa os <b>73 artigos oficiais</b> (<code>kbCajuiDados.json</code>), o motor de planos (<code>kbCajuiPlanos.js</code>) e as KBs de Fraude/Transferência.</li>
        <li>Cada pergunta ou transcrição é tokenizada e ranqueada por sobreposição de termos relevantes, injetando os <b>Top-5 artigos exatos</b> no prompt.</li>
        <li>Regras aprovadas na fila <code>ai_calibration_suggestions</code> entram automaticamente no prompt — a IA "aprende" com a Analista sem precisar de fine-tuning caro!</li>
      </ul>
    </div>
    <div class="card">
      <h4>Telemetria Determinística + Travas de Segurança IA</h4>
      <ul>
        <li><b>Silêncio (apenas Voz):</b> analisa <code>[MM:SS]</code> e detecta abertura tardia (<code>&gt;5s</code>, penalidade proporcional) e abandono (<code>&gt;60s</code> = NCG-02), ignorando canais digitais assíncronos.</li>
        <li><b>Revisão Antes da IA:</b> etapa dedicada permite corrigir/dividir falas de STT antes de acionar <code>/api/media/reanalyze</code>.</li>
        <li><b>Proteção Contra Falsos Positivos:</b> bloqueia códigos internos de KB na fala sugerida ao cliente e distingue retenção transparente de barreira RGC (NCG-09).</li>
      </ul>
    </div>
  </div>

  <div class="page-foot">
    <span>Manual Técnico &amp; Arquitetura · Cajuí QA &amp; BI</span>
    <span>Página 3 de 7</span>
  </div>
</div>

<!-- ==================== PÁGINA 4: BANCO DE DADOS & API REST ==================== -->
<div class="page">
  <div class="sec-header">
    <div>
      <div class="sec-tag">Capítulo 3 · Persistência Relacional &amp; Contratos REST</div>
      <h2>Banco de Dados SQLite (14 Tabelas) &amp; Catálogo de 40 Rotas API</h2>
    </div>
    <span class="badge b-ok">ACID · RBAC · Auditoria Total</span>
  </div>

  <h3>Esquema Completo do Banco SQLite (<code>data/cajui_qa_portal.db</code>)</h3>
  <table>
    <thead>
      <tr><th>Tabela</th><th>Cols</th><th>Registros</th><th>Papel no Ecossistema</th></tr>
    </thead>
    <tbody>
      <tr><td><code>evaluations</code></td><td>54</td><td>332</td><td>Tabela central de monitorias: contato, áudio/transcrição, respostas JSON, nota, NCG, 5 Pilares (ACR), snapshot KPIs, OTP de ciência e contestações.</td></tr>
      <tr><td><code>users</code></td><td>14</td><td>264</td><td>Usuários autenticáveis (<code>coordinator</code>, <code>qa_analyst</code>, <code>monitor</code>, <code>supervisor</code>, <code>agent</code>), senha SHA-256, avatar e preferências JSON.</td></tr>
      <tr><td><code>agent_kpis</code></td><td>14</td><td>240</td><td>KPIs vigentes dos 240 operadores sincronizados via Power BI Star Schema e recalculados dinamicamente após cada monitoria.</td></tr>
      <tr><td><code>calibration_sessions</code></td><td>32</td><td>8</td><td>Sessões COPC: modelo, gabarito QA, áudio/chat, evidência CRM, classificação sistêmica, modo cego, ata e plano de ação.</td></tr>
      <tr><td><code>calibration_scores</code></td><td>13</td><td>70</td><td>Avaliações individuais por participante (supervisores, monitores, cliente, IA) para cálculo de Match %, MAE, viés e Falsos 100.</td></tr>
      <tr><td><code>scorecards</code></td><td>9</td><td>12</td><td>Definição JSON das fichas (blocos eliminatórios NCG + critérios ponderados + suporte a <code>N/A</code>).</td></tr>
      <tr><td><code>audit_logs</code></td><td>7</td><td>94</td><td>Trilha completa de governança (ator, perfil, ação, alvo e detalhes — visível somente para Coordenação).</td></tr>
      <tr><td><code>sessions</code> / <code>user_sessions_log</code></td><td>4 / 4</td><td>1 / 18</td><td>Tokens persistentes (<code>X-Session-Token</code>) + tempo logado diário (heartbeat 30s) para a aba Produtividade.</td></tr>
      <tr><td><code>ai_calibration_suggestions</code></td><td>14</td><td>5</td><td>Sugestões/correções de regras da IA submetidas por monitores e aprovadas pela Qualidade/Coordenação.</td></tr>
      <tr><td><code>diagnostic_dispatches</code></td><td>12</td><td>1+</td><td>Histórico de diagnósticos disparados por e-mail (público, destinatário, assunto, corpo HTML/texto e status SMTP).</td></tr>
      <tr><td><code>calibration_schedule</code> / <code>portal_settings</code> / <code>transcript_feedback_logs</code></td><td>11 / 3 / 6</td><td>3 / 5 / 2</td><td>Agenda semanal de calibração, metas diárias (Voz 20 · Chat 30) / estilo da barra e log de melhorias de transcrição (STT).</td></tr>
    </tbody>
  </table>

  <h3>Catálogo das 40 Rotas REST JSON (<code>portal_monitoria_app.py</code>)</h3>
  <div class="grid-2">
    <div class="card">
      <h4>Autenticação, Perfil &amp; Sessão</h4>
      <ul>
        <li><code>POST /api/auth/login</code> · <code>POST /api/auth/logout</code> · <code>GET /api/auth/me</code></li>
        <li><code>GET/PUT /api/profile</code> · <code>POST /api/profile/avatar</code></li>
        <li><code>POST /api/session/heartbeat</code> (tempo logado a cada 30s)</li>
      </ul>
      <h4 style="margin-top:7px">Monitoria, Fichas &amp; Workflow</h4>
      <ul>
        <li><code>GET/POST/PUT/DELETE /api/scorecards</code></li>
        <li><code>GET /api/agents</code> · <code>GET/PUT /api/agents/&lt;id&gt;/kpis</code></li>
        <li><code>GET /api/fcr/lookup</code> (busca 2º contato FCR 24h)</li>
        <li><code>GET/POST/PUT/DELETE /api/evaluations</code> · <code>GET /api/evaluations/export</code></li>
        <li><code>POST /api/evaluations/&lt;id&gt;/(approve|dispute|close|adjudicate)</code></li>
      </ul>
    </div>
    <div class="card">
      <h4>Mídia, IA Híbrida &amp; Calibração COPC</h4>
      <ul>
        <li><code>POST /api/media/upload</code> (STT + metadados arquivo + NR-17)</li>
        <li><code>POST /api/media/reanalyze</code> · <code>POST /api/copilot</code></li>
        <li><code>GET/POST /api/ai/(status|config|test|calibrations)</code></li>
        <li><code>GET/POST /api/calibrations</code> · <code>POST /api/calibrations/&lt;id&gt;/(score|ai-score|update)</code></li>
        <li><code>POST /api/calibrations/upload-evidence</code> · <code>/api/calibrations/schedule</code></li>
      </ul>
      <h4 style="margin-top:7px">Analítica BI, Power BI &amp; Gestão</h4>
      <ul>
        <li><code>GET /api/analytics/operational</code> · <code>GET /api/analytics/operator/&lt;id&gt;</code></li>
        <li><code>POST /api/analytics/ai-insight</code> · <code>POST /api/analytics/dispatch-diagnostic</code></li>
        <li><code>GET /api/powerbi/status</code> · <code>POST /api/powerbi/sync</code></li>
        <li><code>GET /api/productivity</code> · <code>/api/users</code> · <code>/api/settings</code> · <code>/api/audit-logs</code></li>
      </ul>
    </div>
  </div>

  <div class="page-foot">
    <span>Manual Técnico &amp; Arquitetura · Cajuí QA &amp; BI</span>
    <span>Página 4 de 7</span>
  </div>
</div>

<!-- ==================== PÁGINA 5: MOTORES MATEMÁTICOS & ENGENHARIA BI ==================== -->
<div class="page">
  <div class="sec-header">
    <div>
      <div class="sec-tag">Capítulo 4 · Algoritmos, Estatística &amp; Engenharia BI</div>
      <h2>Como a Mágica Acontece: Fórmulas, Power BI &amp; Frontend</h2>
    </div>
    <span class="badge b-gold">Matemática Aplicada a CX</span>
  </div>

  <div class="grid-2">
    <div class="card">
      <h4>1. Correlação de Pearson (<i>r</i>) &amp; Quartis BPO</h4>
      <ul>
        <li><b>Pearson r:</b> mede direção e força linear entre pares de KPIs (ex.: <code>Rec24h × CSAT = -0,919</code>, <code>L2 × Rec24h = +0,991</code>), calculado dinamicamente sobre os 240 operadores sem bibliotecas externas.</li>
        <li><b>Índice Composto BPO (0–100):</b> <code>40% QA + 25% CSAT(norm) + 20% FCR(100 - Rec24h×10) + 15% TMA</code>. Ordena os 240 operadores e divide exatamente em <code>Q1</code> (Top 25%), <code>Q2</code>, <code>Q3</code> e <code>Q4</code> (Crítico 25%).</li>
      </ul>
    </div>
    <div class="card green">
      <h4>2. Tendência Linear (OLS) &amp; Esforço Mínimo</h4>
      <ul>
        <li><b>Regressão Linear Simples:</b> estima a inclinação <code>slope</code> sobre os últimos 4 meses/semanas e projeta o próximo ciclo (<code>forecast = último + slope</code>), classificando automaticamente em <b>Melhora 📈</b>, <b>Estável ➡️</b> ou <b>Queda 📉</b>.</li>
        <li><b>Esforço Mínimo por Integrante:</b> calcula o déficit total do time (<code>Gap × N</code>) e o distribui proporcionalmente ao déficit de cada operador abaixo da meta, exibindo o impacto exato (<code>+Δ/N</code>) na média da equipe.</li>
      </ul>
    </div>
    <div class="card purple">
      <h4>3. Geração Programática de Power BI (<code>.pbip</code>)</h4>
      <ul>
        <li>Usa o formato oficial v1.0 compatível com <b>qualquer Power BI Desktop</b> sem preview flags: <code>*.pbip</code> + <code>SemanticModel/definition.pbism</code> + <code>model.bim</code> (TMSL 1567) + <code>Report/definition.pbir</code> + <code>report.json</code>.</li>
        <li><b>Segredo crítico no Brasil:</b> nas queries M (<code>Csv.Document</code>), sempre passar <code>"en-US"</code> em <code>Table.TransformColumnTypes</code> para que <code>3.27</code> vire <code>3,27</code> no Windows PT-BR (e nunca <code>327</code>!).</li>
        <li>O parâmetro M <code>PastaDados</code> permite mover o projeto de máquina alterando 1 único caminho.</li>
      </ul>
    </div>
    <div class="card gold">
      <h4>4. UX de Alta Performance no Navegador</h4>
      <ul>
        <li><b>Zero Scroll Jump:</b> <code>renderAnalyticsView</code> nunca limpa o container durante o carregamento; exibe um selo flutuante e restaura <code>window.scrollY</code> via <code>requestAnimationFrame</code>.</li>
        <li><b>Print PNG sem Bibliotecas Externas:</b> desenha o Card Verde executivo em <code>&lt;canvas&gt;</code> 1280×860 via Canvas 2D nativo e dispara download imediato via <code>toDataURL('image/png')</code>.</li>
        <li><b>Planilha Excel sem openpyxl:</b> <code>write_xlsx_stdlib</code> monta o ZIP OOXML (<code>workbook.xml</code>, <code>styles.xml</code>, <code>sharedStrings.xml</code>, <code>sheet*.xml</code>) em segundos.</li>
      </ul>
    </div>
  </div>

  <h3>Como Funciona a Sincronização Bidirecional Power BI ↔ Portal (<code>powerbi_connector.py</code>)</h3>
  <table>
    <thead>
      <tr><th>Direção</th><th>Gatilho</th><th>O Que Acontece por Debaixo dos Panos</th></tr>
    </thead>
    <tbody>
      <tr><td><b>Power BI → Portal QA</b></td><td>Abertura de tela ou clique em <code>🟢 Power BI Sync</code></td><td>Lê os 6 CSVs em <code>powerbi/star_schema_csv/</code> (com cache inteligente por <code>mtime</code>), injeta Site/Regime/Canal Exclusivo/NR-17 em <code>/api/agents</code>, alimenta as séries de 12M e 9W na Analítica e atualiza <code>agent_kpis</code> no SQLite.</td></tr>
      <tr><td><b>Portal QA → Power BI</b></td><td>Salvar ou editar qualquer monitoria</td><td><code>recalculate_agent_live_qa_kpi()</code> recalcula a média QA do operador no SQLite e chama <code>push_portal_qa_to_powerbi_csv()</code>, atualizando <code>nota_qa</code>, <code>qtd_monitorias</code> e <code>ncg_zeramentos</code> em <code>fKPIs_Mensal_12M.csv</code>.</td></tr>
      <tr><td><b>Validação NR-17 + Arquivo</b></td><td>Upload de áudio ou chat (<code>/api/media/upload</code>)</td><td>Lê <code>YYYY-MM-DD_HHhMM_AGxxx_CLIxxxxxx_PROTOxxx_Canal</code> no nome do arquivo (ou <code>.meta.json</code>), carrega o operador e valida se a hora está dentro do turno e fora das 3 pausas NR-17 (<code>10+20+10</code>).</td></tr>
    </tbody>
  </table>

  <div class="page-foot">
    <span>Manual Técnico &amp; Arquitetura · Cajuí QA &amp; BI</span>
    <span>Página 5 de 7</span>
  </div>
</div>

<!-- ==================== PÁGINA 6: PLAYBOOK PASSO A PASSO (ETAPAS 1 A 5) ==================== -->
<div class="page">
  <div class="sec-header">
    <div>
      <div class="sec-tag">Capítulo 5 · Playbook Replicável (Parte 1 de 2)</div>
      <h2>Manual Passo a Passo: Como Criar Outro Projeto Igual do Zero</h2>
    </div>
    <span class="badge b-ok">Etapas 1 a 5 · Replicável p/ Qualquer Setor</span>
  </div>

  <p>
    Você pode usar exatamente este roteiro para construir um portfólio ou ferramenta interna equivalente para qualquer segmento
    (<b>Banco Digital, Saúde, E-commerce, Telecom, Energia ou SaaS</b>):
  </p>

  <div class="step-box">
    <b>Etapa 1 — Definir o Universo de Negócio, Regras e Identidade Visual</b>
    <p>Crie um documento institucional (<code>empresa.html</code>) definindo nome fictício, catálogo de produtos/planos, metas de KPIs (QA, CSAT, FCR, Recontato, TMA, TPH), organograma (Diretoria → Gerência → Coordenação → Supervisão → Operadores), turnos/pausas NR-17 e paleta de marca (2 cores principais + 2 fontes Google padronizadas). Estruture a Base de Conhecimento em JSON com artigos, regras regulatórias (LGPD/CDC/setor) e os 5 Pilares de Causa Raiz.</p>
  </div>

  <div class="step-box">
    <b>Etapa 2 — Construir o Gerador Determinístico de Dados Brutos Correlacionados</b>
    <p>Crie um script Python com semente fixa (<code>random.Random(seed)</code>) gerando: (a) Matriz completa de colaboradores com CPFs sintéticos válidos no Módulo 11, matrículas únicas e hierarquia; (b) Aba de operadores correlacionada 1:1 pela matrícula, com pausas NR-17 escalonadas em ondas (<code>10+20+10 = 40 min</code>) e exclusividade estrita de canal; (c) Histórico mensal (12M) e semanal gerado por equações matemáticas latentes — criando <b>desafios reais</b> (ex.: vale em Outubro → reação em Novembro → avanço em Dezembro) e correlações fortes (<code>Rec24h × CSAT &lt; -0,85</code>). Exporte em <code>.xlsx</code> + CSVs.</p>
  </div>

  <div class="step-box">
    <b>Etapa 3 — Gerar o Projeto Power BI Desktop (<code>.pbip</code>) em Star Schema</b>
    <p>Divida a base em Dimensões (<code>dCalendario</code>, <code>dSemanas</code>, <code>dColaboradores</code>, <code>dOperadores</code>) e Fatos enxutas (<code>fKPIs_Mensal</code>, <code>fKPIs_Semanal</code>). Escreva um script gerador que produza <code>*.pbip</code>, <code>SemanticModel/model.bim</code> (com parâmetro <code>PastaDados</code>, queries M usando cultura <code>"en-US"</code>, relacionamentos <code>1:*</code> e pasta <code>_Medidas_DAX</code>) e <code>Report/report.json</code> com 5 páginas visuais e tema corporativo. Valide via script que 100% das chaves são únicas e 100% dos visuais apontam para colunas/medidas existentes.</p>
  </div>

  <div class="step-box">
    <b>Etapa 4 — Estruturar o Servidor Backend Python + Banco SQLite + RBAC</b>
    <p>Implemente <code>init_database()</code> com todas as tabelas relacionais e popule o cadastro inicial a partir do CSV matriz. Suba um <code>ThreadingHTTPServer</code> servindo o HTML na raiz e rotas REST JSON em <code>/api/*</code>. Proteja cada rota com <code>_require_auth(ALLOWED_ROLES)</code> (separando Agente, Monitor, Supervisor, Analista e Coordenação), salve tokens em tabela <code>sessions</code> (sobrevive a reinícios), grave trilha em <code>audit_logs</code> e adicione um atalho <code>.bat</code> para subir o servidor em 1 clique.</p>
  </div>

  <div class="step-box">
    <b>Etapa 5 — Plugar a Camada de IA Híbrida (STT + RAG + Calibração Contínua)</b>
    <p>Crie <code>ai_engine.py</code> usando <code>urllib.request</code> puro para suportar múltiplos provedores (Gemini, Groq e Ollama) com chaves salvas apenas em <code>data/ai_config.json</code> (fora do Git). Construa o indexador RAG em memória lendo seu JSON de KB + artigos de fraude/transferência. Adicione uma etapa obrigatória de <b>Revisão de Transcrição</b> antes da avaliação automática e uma tabela <code>ai_calibration_suggestions</code> para que a equipe aprove novas regras que passam a instruir a IA imediatamente.</p>
  </div>

  <div class="page-foot">
    <span>Manual Técnico &amp; Arquitetura · Cajuí QA &amp; BI</span>
    <span>Página 6 de 7</span>
  </div>
</div>

<!-- ==================== PÁGINA 7: PLAYBOOK (ETAPAS 6 A 8) & CHECKLIST ==================== -->
<div class="page">
  <div class="sec-header">
    <div>
      <div class="sec-tag">Capítulo 5 · Playbook Replicável (Parte 2 de 2)</div>
      <h2>Frontend SPA, Conector BI, Homologação &amp; Checklist de Qualidade</h2>
    </div>
    <span class="badge b-brand">Etapas 6 a 8 · Do Código ao Portfólio</span>
  </div>

  <div class="step-box">
    <b>Etapa 6 — Construir o Frontend SPA Modular + Analítica BI Interativa</b>
    <p>Crie um gerador HTML (<code>gerar_portal_monitoria.py</code>) que injeta arquivos JS dedicados (ex.: <code>analytics_frontend_v12.js</code>) dentro de um HTML único. Padronize todas as cores e fontes em variáveis CSS (<code>:root</code> e <code>body.dark-mode</code>). Separe claramente <b>Analítica Operacional</b> (sub-abas sem salto de scroll, Matriz KPI×KPI, Pareto 80/20 SVG + tabela, Calibração Semanal, Simulador de Tendência/Esforço Mínimo e Card Verde com Print PNG + Disparo E-mail) de <b>Produtividade da Equipe</b> (escopo por cargo + heartbeat de tempo logado).</p>
  </div>

  <div class="step-box">
    <b>Etapa 7 — Ligar o Conector Bidirecional Power BI ↔ Portal</b>
    <p>Crie <code>powerbi_connector.py</code> para ler os CSVs do Star Schema com cache por data de modificação (<code>mtime</code>), enriquecer a tela do monitor com dados ao vivo (Site, Canal Exclusivo, Pausas NR-17, KPIs recentes), validar o horário do contato contra turno e pausas, alimentar as séries de 12M/9W na Analítica e escrever de volta (<i>write-back</i>) novas notas de monitoria para o CSV do Power BI.</p>
  </div>

  <div class="step-box">
    <b>Etapa 8 — Homologar Automaticamente, Proteger Segredos &amp; Documentar em PDF</b>
    <p>Antes de publicar ou apresentar o projeto, rode sempre a bateria de 5 testes automatizados abaixo, confira o <code>.gitignore</code> (nunca subir chaves API, uploads ou senhas) e gere tanto a <b>Documentação Executiva (negócio/metodologias)</b> quanto este <b>Manual Técnico</b> em PDF via Chrome/Edge Headless.</p>
  </div>

  <h3>Checklist Automatizado de Homologação (Copiar e Reutilizar em Qualquer Projeto)</h3>
  <table>
    <thead>
      <tr><th>#</th><th>Verificação Técnica</th><th>Comando / Critério de Aprovação</th></tr>
    </thead>
    <tbody>
      <tr><td><b>1</b></td><td>Compilação Python (Backend &amp; ETL)</td><td><code>python -m py_compile src/*.py</code> → exit code <code>0</code> em 100% dos módulos.</td></tr>
      <tr><td><b>2</b></td><td>Sintaxe JavaScript do Bundle Compilado</td><td>Extrair <code>&lt;script&gt;</code> do HTML gerado e rodar <code>node --check</code> → 0 erros de sintaxe.</td></tr>
      <tr><td><b>3</b></td><td>Auditoria CSS, Fontes &amp; Views</td><td>Verificar <code>0</code> variáveis CSS indefinidas, <code>0</code> views ausentes, fontes padronizadas e Dark Mode legível.</td></tr>
      <tr><td><b>4</b></td><td>Integridade Star Schema &amp; <code>.pbip</code></td><td>Verificar CPFs Módulo 11 únicos, <code>0</code> chaves órfãs, cultura <code>"en-US"</code> no M e 100% visuais resolvidos.</td></tr>
      <tr><td><b>5</b></td><td>Testes de Regras de Negócio &amp; NR-17</td><td>Confirmar <code>0</code> sobreposição Voz×Chat, 40 min de pausa (<code>10+20+10</code>), filtros BI e reconciliação semanal→mensal.</td></tr>
      <tr><td><b>6</b></td><td>Segurança &amp; LGPD para GitHub</td><td>Confirmar <code>.gitignore</code> bloqueando <code>ai_config.json</code>, <code>*.db</code> e <code>uploads/</code>; 100% dados sintéticos.</td></tr>
    </tbody>
  </table>

  <div class="callout">
    <b>Comandos Essenciais do Projeto Cajuí QA:</b><br>
    • Iniciar Portal: <code>python cajui_fibra_fase1/cx-quality-analytics/src/portal_monitoria_app.py --port 8500</code><br>
    • Recompilar Frontend: <code>python cajui_fibra_fase1/cx-quality-analytics/src/gerar_portal_monitoria.py</code><br>
    • Recriar Dados Brutos + Power BI: <code>generate_raw_master_workbooks.py</code> → <code>generate_powerbi_project.py</code><br>
    • Abrir Power BI Desktop: <code>powerbi/Cajui_CX_Quality_BI.pbip</code> → clicar em <b>Atualizar</b>.
  </div>

  <div class="page-foot">
    <span>Manual Técnico &amp; Arquitetura · Cajuí Fibra &amp; Cajuí Móvel · Desenvolvido por Jesica Sousa</span>
    <span>Página 7 de 7</span>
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
    file_url = OUT_HTML.resolve().as_uri()
    prof_dir = Path(tempfile.gettempdir()) / "cajui_manual_pdf_profile"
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
        print(f"Rendering Technical Manual PDF with {b.name} ...")
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if res.returncode == 0 and OUT_PDF.exists() and OUT_PDF.stat().st_size > 10000:
            break
        print(f"  {b.name} rc={res.returncode}: {res.stderr[:240]}")

    if not OUT_PDF.exists() or OUT_PDF.stat().st_size < 10000:
        sys.exit(1)

    ROOT_PDF_MIRROR.write_bytes(OUT_PDF.read_bytes())
    print(f"SUCCESS! Technical Manual PDF created ({OUT_PDF.stat().st_size / 1024:.1f} KB):")
    print(f"  - {OUT_PDF}")
    print(f"  - {ROOT_PDF_MIRROR}")


if __name__ == "__main__":
    main()
