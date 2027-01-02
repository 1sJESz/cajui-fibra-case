/* ==================== MONITORIA POR IA (CAJUI VOICE IA · 80% IA · 20% HUMANA) ==================== */
const aiQaState = {
  subTab: 'overview',
  data: null,
  loading: false,
  hydrateTimer: null,
  filters: {
    semaphore: '',
    channel: '',
    sector: '',
    scorecard: '',
    review_status: '',
    tone_label: '',
    resolution_status: '',
    routing_lane: '',
    only_wav: false,
    search: '',
  },
  wavSearch: '',
  wavScenario: '',
  libFilter: 'all',
  libSearch: '',
  expandedId: '',
  runningBatch: false,
  lastBatchMsg: '',
  // Individual submission state
  individualBusy: false,
  individualResult: null,
  individualError: '',
  individualPreviewUrl: '',
  individualPreviewName: '',
  individualDraftFile: null,
  // Batch submission state (smart sidecar pairing + streaming binary upload + Excel/CSV)
  batchBusy: false,
  batchProgressText: '',
  batchProgressPct: 0,
  batchSelectedFiles: [],
  batchPairedItems: [],
  batchResults: [],
  batchError: '',
  batchExpandedId: '',
};

const _AI_QA_SCORECARDS = [
  ['', 'Detecção Automática pela IA (Recomendado)'],
  ['SC-VOICE', 'SC-VOICE · Atendimento Voz'],
  ['SC-CHAT', 'SC-CHAT · Atendimento Digital / Chat / WhatsApp'],
  ['SC-FCR24', 'SC-FCR24 · FCR 24h / Rechamada'],
  ['SC-CSAT', 'SC-CSAT · Pesquisa de Satisfação CSAT'],
  ['SC-TRANSFER', 'SC-TRANSFER · Transferência & Escalonamento'],
  ['SC-COMMERCIAL', 'SC-COMMERCIAL · Comercial, Retenção & Upgrade'],
  ['SC-FRAUD', 'SC-FRAUD · Fraude & Religue Indevido'],
  ['SC-BACKOFFICE', 'SC-BACKOFFICE · Backoffice L2'],
  ['SC-CRITICAL', 'SC-CRITICAL · Ouvidoria & Canais Críticos L3'],
  ['SC-AI-QA', 'SC-AI-QA · Assistente Virtual Caju'],
  ['SC-AI-CLIENT', 'SC-AI-CLIENT · Agente Pessoal de IA'],
];

function _aiQaEsc(v) {
  return escapeHtml(String(v == null ? '' : v));
}

function _aiQaIcon(name, size = 15) {
  const s = `width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" style="flex-shrink:0"`;
  const map = {
    mic: `<svg ${s}><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="23"/><line x1="8" y1="23" x2="16" y2="23"/></svg>`,
    file: `<svg ${s}><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="8" y1="13" x2="16" y2="13"/><line x1="8" y1="17" x2="13" y2="17"/></svg>`,
    download: `<svg ${s}><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>`,
    upload: `<svg ${s}><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>`,
    layers: `<svg ${s}><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>`,
    check: `<svg ${s}><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>`,
    chat: `<svg ${s}><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>`,
    list: `<svg ${s}><rect x="4" y="3" width="16" height="18" rx="2"/><line x1="9" y1="8" x2="15" y2="8"/><line x1="9" y1="12" x2="15" y2="12"/><line x1="9" y1="16" x2="13" y2="16"/></svg>`,
    star: `<svg ${s}><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>`,
    chart: `<svg ${s}><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>`,
    shield: `<svg ${s}><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>`,
    refresh: `<svg ${s}><polyline points="23 4 23 10 17 10"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/></svg>`,
    sparkle: `<svg ${s}><path d="M12 3l1.9 5.8L20 10.7l-6.1 1.9L12 18.4l-1.9-5.8L4 10.7l6.1-1.9L12 3z"/></svg>`,
    external: `<svg ${s}><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/></svg>`,
  };
  return map[name] || map.file;
}

function _aiQaFmtBytes(n) {
  const b = Number(n || 0);
  if (b >= 1048576) return `${(b / 1048576).toFixed(2)} MB`;
  if (b >= 1024) return `${(b / 1024).toFixed(1)} KB`;
  return `${b} B`;
}

function _aiQaSemMeta(bucket) {
  if (bucket === 'red_critical') return { label: 'Vermelho · Crítico / NCG', short: 'Vermelho', color: '#C2412D', bg: '#FEE2E2', bd: '#FCA5A5' };
  if (bucket === 'yellow_review') return { label: 'Amarelo · Revisão Rápida', short: 'Amarelo', color: '#B45309', bg: '#FEF3C7', bd: '#FCD34D' };
  return { label: 'Verde · Auto-Aprovada IA', short: 'Verde', color: '#15803D', bg: '#DCFCE7', bd: '#86EFAC' };
}

function _aiQaToneMeta(tone) {
  const t = String(tone || '');
  if (t.includes('Sorriso')) return { fg: '#14532D', bg: '#DCFCE7', bar: '#15803D' };
  if (t.includes('Calmo')) return { fg: '#115E59', bg: '#CCFBF1', bar: '#1F7A6E' };
  if (t.includes('Neutro')) return { fg: '#334155', bg: '#E2E8F0', bar: '#64748B' };
  if (t.includes('Impaciente')) return { fg: '#92400E', bg: '#FEF3C7', bar: '#D97706' };
  if (t.includes('Sarcástico')) return { fg: '#9A3412', bg: '#FFEDD5', bar: '#EA580C' };
  return { fg: '#991B1B', bg: '#FEE2E2', bar: '#C2412D' };
}

function _aiQaRevBadge(status) {
  const m = {
    auto_approved: ['Auto-Aprovada (80% IA)', '#DCFCE7', '#14532D'],
    pending_review: ['Fila Humana (20%)', '#FEF3C7', '#92400E'],
    approved: ['Aprovada (Humana)', '#DCECE9', '#113933'],
    adjusted: ['Ajustada (Analista)', '#E2E8F0', '#1E293B'],
    rejected: ['Rejeitada', '#FEE2E2', '#991B1B'],
  }[status] || [status || '—', '#E5E7EB', '#374151'];
  return `<span style="display:inline-flex;align-items:center;padding:3px 9px;border-radius:999px;font-size:10.5px;font-weight:700;background:${m[1]};color:${m[2]};white-space:nowrap">${_aiQaEsc(m[0])}</span>`;
}

function _aiQaFmtSec(sec) {
  const n = Math.max(0, Math.round(Number(sec || 0)));
  const m = Math.floor(n / 60);
  const s = n % 60;
  return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
}

function _aiQaReportUrl(auditId, ext) {
  const tok = encodeURIComponent(state.token || localStorage.getItem('cajui_qa_token') || '');
  return `/api/ai-qa/audit/${encodeURIComponent(auditId)}/report.${ext}?token=${tok}`;
}

function _aiQaTemplateUrl() {
  const tok = encodeURIComponent(state.token || localStorage.getItem('cajui_qa_token') || '');
  return `/api/ai-qa/template-xlsx?token=${tok}`;
}

function downloadAiQaTemplate() {
  window.open(_aiQaTemplateUrl(), '_blank');
}

function _aiQaScorePill(score, ncgCode, bucket) {
  const n = Number(score == null ? 0 : score);
  if (ncgCode === 'FORA-CTX') {
    return `<span style="display:inline-flex;align-items:center;gap:4px;padding:4px 10px;border-radius:999px;background:#FEF3C7;color:#92400E;border:1px solid #F59E0B;font-size:11.5px;font-weight:800;white-space:nowrap">NOTA IA: N/A · FORA-CTX</span>`;
  }
  const isRed = bucket === 'red_critical' || Boolean(ncgCode && String(ncgCode).startsWith('NCG-'));
  const isYel = !isRed && (bucket === 'yellow_review' || n < 80);
  const bg = isRed ? '#FEE2E2' : (isYel ? '#FEF3C7' : '#DCFCE7');
  const fg = isRed ? '#991B1B' : (isYel ? '#92400E' : '#14532D');
  const bd = isRed ? '#FCA5A5' : (isYel ? '#FCD34D' : '#86EFAC');
  return `<span style="display:inline-flex;align-items:center;gap:4px;padding:4px 10px;border-radius:999px;background:${bg};color:${fg};border:1px solid ${bd};font-size:11.5px;font-weight:800;white-space:nowrap">NOTA IA: ${n.toFixed(0)} / 100${ncgCode ? ' · ' + _aiQaEsc(ncgCode) : ''}</span>`;
}

function _aiQaExcelUrl() {
  const tok = encodeURIComponent(state.token || localStorage.getItem('cajui_qa_token') || '');
  return `/api/ai-qa/export-xlsx?token=${tok}`;
}

function downloadAiQaExcel() {
  window.open(_aiQaExcelUrl(), '_blank');
}

function openAiQaReportHtml(auditId) {
  window.open(_aiQaReportUrl(auditId, 'html'), '_blank');
}

function downloadAiQaReportPdf(auditId) {
  const a = document.createElement('a');
  a.href = _aiQaReportUrl(auditId, 'pdf');
  a.download = `Relatorio_Cajui_Voice_IA_${auditId}.pdf`;
  document.body.appendChild(a);
  a.click();
  a.remove();
}

function openAiQaMode(mode) {
  const target = mode === 'upload' ? 'individual' : (mode || 'overview');
  aiQaState.subTab = target;
  const el = document.getElementById('view-ai-qa');
  if (el && !el.classList.contains('hidden')) {
    renderAiQaView(false);
  } else if (typeof navigateTo === 'function') {
    navigateTo('ai-qa');
  }
}

/* ==================== SMART SIDECAR PAIRING & FILENAME PARSER ==================== */

function _aiQaStem(filename) {
  return String(filename || '').replace(/\.meta\.json$/i, '').replace(/\.[^.]+$/, '').trim().toLowerCase();
}

function _aiQaIsAudio(filename) {
  return /\.(wav|mp3|ogg|m4a|webm)$/i.test(String(filename || ''));
}

function _aiQaIsSidecar(filename) {
  return /\.(meta\.json|json|txt|md)$/i.test(String(filename || ''));
}

function _aiQaParseNameTokens(filename) {
  const stem = _aiQaStem(filename);
  const empM = stem.match(/(?:^|[^a-z0-9])(ag\d{3}|sup\d{2}|mon\d{2})(?:[^a-z0-9]|$)/i);
  const protoM = stem.match(/(?:prt|prot)[-_]?(\d{8,14})/i) || stem.match(/(?:^|\D)(\d{10,14})(?:\D|$)/);
  let dateStr = '';
  let rest = stem;
  const dIso = rest.match(/(202\d-\d{2}-\d{2})/);
  const dBr = rest.match(/(\d{2})[-_.](\d{2})[-_.](202\d)/);
  const dCmp = rest.match(/(?:^|\D)(202\d)(0[1-9]|1[0-2])([0-2]\d|3[01])(?:\D|$)/);
  if (dIso) { dateStr = dIso[1]; rest = rest.replace(dIso[1], ' '); }
  else if (dBr) { dateStr = `${dBr[3]}-${dBr[2]}-${dBr[1]}`; rest = rest.replace(dBr[0], ' '); }
  else if (dCmp) { dateStr = `${dCmp[1]}-${dCmp[2]}-${dCmp[3]}`; rest = rest.replace(dCmp[0], ' '); }
  const tM = dateStr ? rest.match(/(?:^|\D)([01]\d|2[0-3])[hH:_-]([0-5]\d)(?:\D|$)/) : null;
  const timeStr = tM ? `${tM[1]}:${tM[2]}` : '';
  const sufM = stem.match(/[-_]((?:rec|ch|p|v|id)?\d{1,4}|[a-z]\d{1,2})$/i);
  return {
    emp: empM ? empM[1].toUpperCase() : '',
    protocol: protoM ? protoM[1] : '',
    dateTime: dateStr ? (timeStr ? `${dateStr} ${timeStr}` : dateStr) : '',
    suffix: (sufM && sufM[1] !== (protoM ? protoM[1] : '')) ? sufM[1].toUpperCase() : '',
  };
}

function _aiQaPairBatchFiles(fileList) {
  const arr = Array.from(fileList || []);
  const audios = arr.filter(f => _aiQaIsAudio(f.name));
  const sidecars = arr.filter(f => _aiQaIsSidecar(f.name));
  const others = arr.filter(f => !_aiQaIsAudio(f.name) && !_aiQaIsSidecar(f.name));
  const usedSidecars = new Set();

  const items = [];
  for (const af of audios) {
    const astem = _aiQaStem(af.name);
    const match = sidecars.find(sf => !usedSidecars.has(sf.name) && _aiQaStem(sf.name) === astem);
    if (match) usedSidecars.add(match.name);
    items.push({
      kind: 'audio',
      file: af,
      sidecar: match || null,
      tokens: _aiQaParseNameTokens(af.name),
    });
  }
  for (const sf of sidecars) {
    if (!usedSidecars.has(sf.name)) {
      items.push({ kind: 'doc', file: sf, sidecar: null, tokens: _aiQaParseNameTokens(sf.name) });
    }
  }
  for (const ofile of others) {
    items.push({
      kind: /\.(xlsx|csv)$/i.test(ofile.name) ? 'sheet' : 'doc',
      file: ofile,
      sidecar: null,
      tokens: _aiQaParseNameTokens(ofile.name),
    });
  }
  return items;
}

async function _uploadAudioStream(file, metaObj) {
  const tok = state.token || localStorage.getItem('cajui_qa_token') || '';
  const resp = await fetch('/api/ai-qa/upload-stream', {
    method: 'POST',
    headers: {
      'X-Session-Token': tok,
      'Content-Type': 'application/octet-stream',
      'X-File-Name': encodeURIComponent(file.name),
      'X-Meta-Json': encodeURIComponent(JSON.stringify(metaObj || {})),
    },
    body: file,
  });
  let data = {};
  try {
    data = await resp.json();
  } catch {
    data = { error: `HTTP ${resp.status}` };
  }
  if (!resp.ok || data.error) {
    throw new Error(data.error || `Falha HTTP ${resp.status}`);
  }
  return data.audit;
}

async function _readTextSafe(file) {
  return new Promise((resolve) => {
    const rd = new FileReader();
    rd.onload = () => resolve(String(rd.result || ''));
    rd.onerror = () => resolve('');
    rd.readAsText(file, 'utf-8');
  });
}

async function fetchAiQaDashboard() {
  const f = aiQaState.filters;
  const qs = new URLSearchParams();
  if (f.semaphore) qs.set('semaphore', f.semaphore);
  if (f.channel) qs.set('channel', f.channel);
  if (f.sector) qs.set('sector', f.sector);
  if (f.scorecard) qs.set('scorecard', f.scorecard);
  if (f.review_status) qs.set('review_status', f.review_status);
  if (f.tone_label) qs.set('tone_label', f.tone_label);
  if (f.resolution_status) qs.set('resolution_status', f.resolution_status);
  if (f.routing_lane) qs.set('routing_lane', f.routing_lane);
  if (f.only_wav) qs.set('only_wav', '1');
  if (f.search.trim()) qs.set('search', f.search.trim());
  qs.set('limit', '60');
  aiQaState.data = await apiRequest(`/api/ai-qa/dashboard?${qs.toString()}`);
}

async function renderAiQaView(preserveScroll = false) {
  const container = document.getElementById('view-ai-qa');
  if (!container) return;
  const prevY = preserveScroll ? window.scrollY : 0;

  if (!aiQaState.data && !aiQaState.loading) {
    container.innerHTML = `<div class="card" style="padding:36px;text-align:center"><div class="wave-bars" style="justify-content:center;margin-bottom:12px"><span></span><span></span><span></span><span></span><span></span></div><strong>Carregando Cajuí Voice IA (1.200 contatos · Modelo Híbrido 80/20)...</strong></div>`;
    aiQaState.loading = true;
    try {
      await fetchAiQaDashboard();
    } catch (err) {
      container.innerHTML = `<div class="card" style="color:#C2412D">Erro ao carregar Cajuí Voice IA: ${_aiQaEsc(err.message)}</div>`;
      aiQaState.loading = false;
      return;
    }
    aiQaState.loading = false;
  }

  const d = aiQaState.data || { summary: {}, msa: {}, pillar_impact_pp: [], backlog_lss: [], by_scorecard: [], by_channel: [], by_tone: [], by_resolution: [], facets: {}, items: [], wav_library: [], hydrating: false };
  const s = d.summary || {};
  const sem = s.semaphore || {};
  const hyb = s.hybrid_80_20 || { auto_ia_count: sem.green_auto || 0, auto_ia_pct: 78.3, human_review_count: (sem.red_critical || 0) + (sem.yellow_review || 0), human_review_pct: 21.7 };
  const msa = d.msa || {};

  if (d.hydrating && (s.total_audited || 0) === 0 && !aiQaState.hydrateTimer) {
    aiQaState.hydrateTimer = setTimeout(async () => {
      aiQaState.hydrateTimer = null;
      try {
        await fetchAiQaDashboard();
        renderAiQaView(true);
      } catch {}
    }, 4000);
  }

  const activeTab = aiQaState.subTab === 'upload' ? 'individual' : aiQaState.subTab;
  aiQaState.subTab = activeTab;

  const libTotal = Number(s.library_total_count || s.wav_count || 60);
  const upCnt = Number(s.uploaded_count || 0);
  const libTabLabel = upCnt > 0
    ? `Biblioteca (${libTotal} Mídias · +${upCnt} Novas)`
    : `Biblioteca (${s.wav_count || 60} Áudios .wav)`;

  const subTabs = [
    ['overview', `Visão Geral & 80/20 (${s.total_audited || 0})`],
    ['individual', '+ Gravação Individual (IA)'],
    ['batch', '+ Gravações em Lote (IA)'],
    ['queue', `Fila de Revisão Humana (${hyb.human_review_count})`],
    ['wavs', libTabLabel],
    ['msa', `MSA Kappa (${Number(msa.cohen_kappa || 0).toFixed(2)}) & Backlog`],
  ];

  const headerHtml = `
    <div class="card" style="background:linear-gradient(125deg,#0E2F2A 0%,#113933 52%,#1F7A6E 100%);color:#fff;border:0;margin-bottom:14px">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:14px;flex-wrap:wrap">
        <div style="min-width:260px;flex:1">
          <span style="display:inline-flex;align-items:center;gap:6px;padding:4px 11px;border-radius:999px;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.22);font-size:10.5px;font-weight:700;letter-spacing:.07em;text-transform:uppercase">
            ${_aiQaIcon('mic', 12)} Cajuí Voice IA · Monitoria Híbrida (${hyb.auto_ia_pct}% IA · ${hyb.human_review_pct}% Humana)
          </span>
          <h2 style="font-size:22px;font-weight:800;color:#fff;margin:8px 0 4px;letter-spacing:-.02em">Monitoria por IA · Tom de Voz, Resolutividade &amp; 100% Cobertura</h2>
          <p style="font-size:12.5px;color:#D8EFEA;max-width:740px;margin:0;line-height:1.45">
            Submeta <strong>gravações de até 250 MB em streaming</strong>, pareie automaticamente com metadados (<code>.txt/.md/.json</code>) ou envie planilhas <code>.xlsx/.csv</code>. A IA identifica operador, data/hora, produto, motivo e ficha automaticamente.
          </p>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
          <button type="button" id="btnAiQaIndividual" class="btn btn-sm" style="background:#FFFFFF;color:#113933;font-weight:800;display:inline-flex;align-items:center;gap:6px;box-shadow:0 2px 8px rgba(0,0,0,.14)" onclick="switchAiQaSubTab('individual')">
            ${_aiQaIcon('mic', 14)} + Gravação Individual (IA)
          </button>
          <button type="button" id="btnAiQaBatch" class="btn btn-sm" style="background:#D97706;color:#FFFFFF;font-weight:800;border:1px solid rgba(255,255,255,.28);display:inline-flex;align-items:center;gap:6px;box-shadow:0 2px 8px rgba(0,0,0,.16)" onclick="switchAiQaSubTab('batch')">
            ${_aiQaIcon('upload', 14)} + Gravações em Lote (IA)
          </button>
          <button type="button" class="btn btn-sm" style="background:#15803D;color:#FFFFFF;font-weight:700;border:1px solid rgba(255,255,255,.25);display:inline-flex;align-items:center;gap:5px" onclick="downloadAiQaExcel()">
            ${_aiQaIcon('download', 14)} Excel (.xlsx)
          </button>
          <button type="button" class="btn btn-sm" style="background:rgba(255,255,255,.15);color:#fff;border:1px solid rgba(255,255,255,.32);display:inline-flex;align-items:center;gap:5px" onclick="downloadAiQaCsv()">
            ${_aiQaIcon('download', 14)} CSV Power BI
          </button>
          <button type="button" class="btn btn-sm" style="background:rgba(255,255,255,.12);color:#fff;border:1px solid rgba(255,255,255,.25);display:inline-flex;align-items:center;gap:5px" onclick="triggerAiQaBatch(false)" ${aiQaState.runningBatch ? 'disabled' : ''}>
            ${_aiQaIcon('refresh', 14)} ${aiQaState.runningBatch ? 'Avaliando...' : 'Reavaliar Lote com IA'}
          </button>
        </div>
      </div>
      ${aiQaState.lastBatchMsg ? `<div style="margin-top:10px;padding:8px 12px;border-radius:9px;background:rgba(255,255,255,.15);font-size:12px;font-weight:600">${_aiQaEsc(aiQaState.lastBatchMsg)}</div>` : ''}
    </div>

    ${d.hydrating && (s.total_audited || 0) === 0 ? `
      <div class="card" style="margin-bottom:14px;padding:16px 20px;background:#ECF7F5;border:1px solid #8FCAC2;display:flex;align-items:center;gap:12px">
        <div class="wave-bars"><span></span><span></span><span></span><span></span><span></span></div>
        <div>
          <strong style="color:#113933;font-size:13px">Sincronizando base de 1.200 contatos em segundo plano...</strong>
          <div style="font-size:11.5px;color:#475569">Você já pode usar os botões <strong>+ Gravação Individual (IA)</strong> e <strong>+ Gravações em Lote (IA)</strong> acima imediatamente!</div>
        </div>
      </div>
    ` : ''}

    <div style="display:flex;gap:7px;flex-wrap:wrap;margin-bottom:14px">
      ${subTabs.map(([id, lbl]) => `
        <button type="button" class="btn btn-sm ${activeTab === id ? 'btn-primary' : 'btn-secondary'}" onclick="switchAiQaSubTab('${id}')">${_aiQaEsc(lbl)}</button>
      `).join('')}
    </div>
  `;

  let bodyHtml = '';
  if (activeTab === 'overview') bodyHtml = renderAiQaOverviewTab(d);
  else if (activeTab === 'individual') bodyHtml = renderAiQaIndividualTab(d);
  else if (activeTab === 'batch') bodyHtml = renderAiQaBatchTab(d);
  else if (activeTab === 'queue') bodyHtml = renderAiQaQueueTab(d);
  else if (activeTab === 'wavs') bodyHtml = renderAiQaWavLibraryTab(d);
  else bodyHtml = renderAiQaMsaTab(d);

  container.innerHTML = headerHtml + bodyHtml;
  if (preserveScroll) requestAnimationFrame(() => window.scrollTo(0, prevY));
}

function switchAiQaSubTab(tab) {
  aiQaState.subTab = tab === 'upload' ? 'individual' : tab;
  renderAiQaView(true);
}

function filterAiQaByTone(toneLabel) {
  aiQaState.filters.tone_label = toneLabel;
  aiQaState.subTab = 'queue';
  fetchAiQaDashboard().then(() => renderAiQaView(false));
}

function filterAiQaBySem(sem) {
  aiQaState.filters.semaphore = sem;
  aiQaState.subTab = 'queue';
  fetchAiQaDashboard().then(() => renderAiQaView(false));
}

function renderAiQaOverviewTab(d) {
  const s = d.summary || {};
  const sem = s.semaphore || {};
  const hyb = s.hybrid_80_20 || { auto_ia_count: sem.green_auto || 0, auto_ia_pct: 78.3, human_review_count: (sem.red_critical || 0) + (sem.yellow_review || 0), human_review_pct: 21.7 };
  const total = s.total_audited || 1;
  const scRows = d.by_scorecard || [];
  const toneRows = d.by_tone || [];
  const resRows = d.by_resolution || [];
  const maxSc = Math.max(1, ...scRows.map(x => x.count));
  const maxTone = Math.max(1, ...toneRows.map(x => x.count));
  const maxRes = Math.max(1, ...resRows.map(x => x.count));
  const redPct = ((sem.red_critical || 0) * 100 / total).toFixed(1);
  const yelPct = ((sem.yellow_review || 0) * 100 / total).toFixed(1);
  const grnPct = ((sem.green_auto || 0) * 100 / total).toFixed(1);

  return `
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:12px;margin-bottom:14px">
      <div class="card" style="padding:14px 16px;border-left:4px solid #1F7A6E;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap">
        <div style="min-width:170px;flex:1">
          <div style="font-size:12.5px;font-weight:800;color:#113933;display:flex;align-items:center;gap:6px">${_aiQaIcon('mic', 15)} Gravação Individual (IA)</div>
          <div style="font-size:11.5px;color:#64748B;margin-top:2px">Streaming até 250 MB (áudio) ou doc (<code>.docx/.md/.pdf</code>) com nota, player e PDF imediato.</div>
        </div>
        <button type="button" class="btn btn-sm btn-primary" onclick="switchAiQaSubTab('individual')">Enviar 1 Gravação</button>
      </div>
      <div class="card" style="padding:14px 16px;border-left:4px solid #D97706;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap">
        <div style="min-width:170px;flex:1">
          <div style="font-size:12.5px;font-weight:800;color:#113933;display:flex;align-items:center;gap:6px">${_aiQaIcon('layers', 15)} Gravações em Lote (IA)</div>
          <div style="font-size:11.5px;color:#64748B;margin-top:2px">Múltiplos áudios + metadados (<code>.txt/.md/.json</code>) com pareamento automático ou planilha <code>.xlsx/.csv</code>.</div>
        </div>
        <button type="button" class="btn btn-sm" style="background:#D97706;color:#FFFFFF;font-weight:700" onclick="switchAiQaSubTab('batch')">Enviar em Lote</button>
      </div>
    </div>

    <div class="card" style="margin-bottom:14px;padding:15px 18px">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:8px">
        <div>
          <strong style="color:#113933;font-size:13.5px">Governança Híbrida · Trilha 80% Autônoma IA × 20% Revisão Humana</strong>
          <div style="font-size:11.5px;color:#64748B">100% dos desvios críticos (NCG, sarcasmo e rispidez) são roteados automaticamente para a fila humana.</div>
        </div>
        <div style="display:flex;gap:10px;font-size:11.5px;font-weight:700;flex-wrap:wrap">
          <span style="color:#15803D">Verde (IA): ${hyb.auto_ia_count} (${hyb.auto_ia_pct}%)</span>
          <span style="color:#B45309">Amarelo: ${sem.yellow_review || 0} (${yelPct}%)</span>
          <span style="color:#C2412D">Vermelho: ${sem.red_critical || 0} (${redPct}%)</span>
        </div>
      </div>
      <div style="display:flex;height:18px;border-radius:999px;overflow:hidden;border:1px solid #DCE5E3">
        <div style="width:${grnPct}%;background:#15803D;cursor:pointer" title="Verde (Auto IA): ${grnPct}%" onclick="filterAiQaBySem('green_auto')"></div>
        <div style="width:${yelPct}%;background:#D97706;cursor:pointer" title="Amarelo (Revisão Rápida): ${yelPct}%" onclick="filterAiQaBySem('yellow_review')"></div>
        <div style="width:${redPct}%;background:#C2412D;cursor:pointer" title="Vermelho (Crítico / NCG): ${redPct}%" onclick="filterAiQaBySem('red_critical')"></div>
      </div>
    </div>

    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(175px,1fr));gap:12px;margin-bottom:14px">
      <div class="card" style="padding:14px;border-top:3px solid #1F7A6E">
        <small style="color:#64748B;font-weight:700;text-transform:uppercase;font-size:10px">Cobertura Operacional</small>
        <div style="font-size:23px;font-weight:800;color:#113933;margin:3px 0">0,9% → 100%</div>
        <small style="color:#64748B">${s.total_audited || 0} contatos · +${s.hours_saved_month || 0}h/mês</small>
      </div>
      <div class="card" style="padding:14px;border-top:3px solid #15803D;cursor:pointer" onclick="filterAiQaBySem('green_auto')">
        <small style="color:#14532D;font-weight:700;text-transform:uppercase;font-size:10px">Verde · Autônomo IA</small>
        <div style="font-size:23px;font-weight:800;color:#15803D;margin:3px 0">${sem.green_auto || 0}</div>
        <small style="color:#64748B">${grnPct}% · Auto-aprovadas</small>
      </div>
      <div class="card" style="padding:14px;border-top:3px solid #D97706;cursor:pointer" onclick="filterAiQaBySem('yellow_review')">
        <small style="color:#92400E;font-weight:700;text-transform:uppercase;font-size:10px">Amarelo · Revisão Rápida</small>
        <div style="font-size:23px;font-weight:800;color:#B45309;margin:3px 0">${sem.yellow_review || 0}</div>
        <small style="color:#64748B">${yelPct}% · Dúvida / silêncio</small>
      </div>
      <div class="card" style="padding:14px;border-top:3px solid #C2412D;cursor:pointer" onclick="filterAiQaBySem('red_critical')">
        <small style="color:#991B1B;font-weight:700;text-transform:uppercase;font-size:10px">Vermelho · Crítico / NCG</small>
        <div style="font-size:23px;font-weight:800;color:#C2412D;margin:3px 0">${sem.red_critical || 0}</div>
        <small style="color:#64748B">${redPct}% · Revisão obrigatória</small>
      </div>
      <div class="card" style="padding:14px;border-top:3px solid #113933">
        <small style="color:#64748B;font-weight:700;text-transform:uppercase;font-size:10px">Score Tom de Voz</small>
        <div style="font-size:23px;font-weight:800;color:#113933;margin:3px 0">${Number(s.avg_tone_score || 0).toFixed(1)}<span style="font-size:12px;font-weight:600;color:#64748B">/100</span></div>
        <small style="color:#64748B">Sorriso na voz: ${Number(s.avg_smile_pct || 0).toFixed(1)}%</small>
      </div>
      <div class="card" style="padding:14px;border-top:3px solid #1F7A6E">
        <small style="color:#64748B;font-weight:700;text-transform:uppercase;font-size:10px">Índice Resolutividade</small>
        <div style="font-size:23px;font-weight:800;color:#1F7A6E;margin:3px 0">${Number(s.avg_resolution_score || 0).toFixed(1)}<span style="font-size:12px;font-weight:600;color:#64748B">/100</span></div>
        <small style="color:#64748B">Silêncio médio: ${Number(s.avg_silence_pct || 0).toFixed(1)}%</small>
      </div>
    </div>

    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(310px,1fr));gap:14px;margin-bottom:14px">
      <div class="card" style="padding:16px">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px">
          <h3 style="font-size:13.5px;margin:0;color:#113933;display:flex;align-items:center;gap:6px">${_aiQaIcon('mic', 15)} Distribuição de Tom de Voz (clique p/ filtrar)</h3>
        </div>
        ${toneRows.map(t => {
          const tm = _aiQaToneMeta(t.tone_label);
          const w = Math.max(4, Math.round((t.count / maxTone) * 100));
          return `
            <div style="margin-bottom:9px;cursor:pointer" onclick="filterAiQaByTone('${_aiQaEsc(t.tone_label)}')">
              <div style="display:flex;justify-content:space-between;font-size:11.5px;margin-bottom:3px">
                <strong style="color:#1E293B">${_aiQaEsc(t.tone_label)}</strong>
                <span style="color:#64748B">${t.count} (${t.pct}%) · Nota ${t.avg_ai_score} · NCG ${t.ncg_rate_pct}%</span>
              </div>
              <div style="height:8px;border-radius:999px;background:#EEF2F1;overflow:hidden">
                <div style="width:${w}%;height:100%;background:${tm.bar};border-radius:999px"></div>
              </div>
            </div>
          `;
        }).join('')}
      </div>

      <div class="card" style="padding:16px">
        <h3 style="font-size:13.5px;margin:0 0 10px;color:#113933;display:flex;align-items:center;gap:6px">${_aiQaIcon('check', 15)} Distribuição de Resolutividade (FCR 24h)</h3>
        ${resRows.map(r => {
          const w = Math.max(4, Math.round((r.count / maxRes) * 100));
          const col = r.resolution_status.includes('1º Contato') ? '#15803D' : (r.resolution_status.includes('Abandonado') || r.resolution_status.includes('Não Resolvido') ? '#C2412D' : '#1F7A6E');
          return `
            <div style="margin-bottom:9px">
              <div style="display:flex;justify-content:space-between;font-size:11.5px;margin-bottom:3px">
                <strong style="color:#1E293B">${_aiQaEsc(r.resolution_status)}</strong>
                <span style="color:#64748B">${r.count} (${r.pct}%) · Índice ${r.avg_score}</span>
              </div>
              <div style="height:8px;border-radius:999px;background:#EEF2F1;overflow:hidden">
                <div style="width:${w}%;height:100%;background:${col};border-radius:999px"></div>
              </div>
            </div>
          `;
        }).join('')}
      </div>
    </div>

    <div class="card" style="padding:16px">
      <h3 style="font-size:13.5px;margin:0 0 10px;color:#113933;display:flex;align-items:center;gap:6px">${_aiQaIcon('chart', 15)} Roteamento Automático por Ficha Oficial (12 Fichas)</h3>
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:10px">
        ${scRows.map(r => {
          const w = Math.max(4, Math.round((r.count / maxSc) * 100));
          return `
            <div style="border:1px solid #DCE5E3;border-radius:9px;padding:9px 11px;background:#F8FAFC">
              <div style="display:flex;justify-content:space-between;font-size:11.5px;margin-bottom:4px">
                <strong style="color:#113933">${_aiQaEsc(r.scorecard_id)}</strong>
                <span style="color:#64748B">${r.count} · Nota ${r.avg_score} · NCG ${r.ncg_count}</span>
              </div>
              <div style="font-size:10.5px;color:#475569;margin-bottom:4px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${_aiQaEsc(r.name)}</div>
              <div style="height:6px;border-radius:999px;background:#E2E8F0;overflow:hidden">
                <div style="width:${w}%;height:100%;background:#1F7A6E"></div>
              </div>
            </div>
          `;
        }).join('')}
      </div>
    </div>
  `;
}

function renderAiQaIndividualTab(d) {
  const res = aiQaState.individualResult;
  const hasPrev = Boolean(aiQaState.individualPreviewUrl);
  return `
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(310px,1fr));gap:14px;margin-bottom:14px">
      <div class="card" style="padding:18px;border-top:4px solid #1F7A6E">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;flex-wrap:wrap;margin-bottom:10px">
          <div>
            <h3 style="font-size:15.5px;color:#113933;margin:0 0 3px;display:flex;align-items:center;gap:7px">${_aiQaIcon('mic', 16)} Submeter Gravação Individual (IA)</h3>
            <p style="font-size:12px;color:#64748B;margin:0">Streaming binário direto (até <strong>250 MB</strong>): envie 1 áudio (<code>.wav/.mp3/.ogg/.m4a/.webm</code>) ou 1 doc (<code>.docx/.md/.pdf/.txt</code>).</p>
          </div>
          <button type="button" class="btn btn-sm btn-secondary" onclick="switchAiQaSubTab('batch')">Ir para Lote</button>
        </div>

        <div style="margin-bottom:10px;padding:12px;border:1.5px dashed #1F7A6E;border-radius:10px;background:#F0F7F5"
             ondragover="event.preventDefault();this.style.background='#DCECE9'"
             ondragleave="this.style.background='#F0F7F5'"
             ondrop="event.preventDefault();this.style.background='#F0F7F5';onAiQaIndDrop(event)">
          <label style="display:block;font-size:10.5px;font-weight:800;color:#113933;margin-bottom:6px;text-transform:uppercase">Arquivo de Áudio / URA ou Documento (até 250 MB)</label>
          <input id="aiQaIndFile" type="file" accept=".wav,.mp3,.ogg,.m4a,.webm,.txt,.md,.json,.docx,.pdf" onchange="onAiQaIndFileChange(this)" style="width:100%;font-size:12px">
          ${aiQaState.individualPreviewName ? `<div style="margin-top:7px;font-size:11.5px;color:#113933;font-weight:700">Selecionado: ${_aiQaEsc(aiQaState.individualPreviewName)}</div>` : ''}
          ${hasPrev ? `<audio controls preload="metadata" src="${_aiQaEsc(aiQaState.individualPreviewUrl)}" style="width:100%;height:34px;margin-top:8px"></audio>` : ''}
        </div>

        <div style="margin-bottom:10px">
          <label style="display:block;font-size:10.5px;font-weight:700;color:#475569;margin-bottom:3px">FICHA DE AVALIAÇÃO (OPCIONAL)</label>
          <select id="aiQaIndScorecard" style="width:100%;padding:7px 9px;border:1px solid #CBD5E1;border-radius:8px;font-size:12px">
            ${_AI_QA_SCORECARDS.map(([id, lbl]) => `<option value="${_aiQaEsc(id)}">${_aiQaEsc(lbl)}</option>`).join('')}
          </select>
        </div>

        <details style="margin-bottom:10px;padding:8px 10px;border:1px solid #DCE5E3;border-radius:8px;background:#F8FAFC">
          <summary style="cursor:pointer;font-size:11.5px;font-weight:700;color:#113933">Campos opcionais (preencher somente se não estiver no nome do arquivo)</summary>
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px;margin-top:9px">
            <div><label style="display:block;font-size:10px;font-weight:700;color:#475569;margin-bottom:2px">MATRÍCULA</label><input id="aiQaIndEmp" type="text" placeholder="Auto do arquivo" style="width:100%;padding:6px 8px;border:1px solid #CBD5E1;border-radius:7px;font-size:12px"></div>
            <div><label style="display:block;font-size:10px;font-weight:700;color:#475569;margin-bottom:2px">CANAL</label><select id="aiQaIndChannel" style="width:100%;padding:6px 8px;border:1px solid #CBD5E1;border-radius:7px;font-size:12px"><option value="">Auto</option><option value="Voz">Voz</option><option value="URA / Simulação">URA / Simulação</option><option value="WhatsApp">WhatsApp</option><option value="Chat">Chat</option></select></div>
            <div><label style="display:block;font-size:10px;font-weight:700;color:#475569;margin-bottom:2px">PROTOCOLO</label><input id="aiQaIndProtocol" type="text" placeholder="Auto" style="width:100%;padding:6px 8px;border:1px solid #CBD5E1;border-radius:7px;font-size:12px"></div>
            <div><label style="display:block;font-size:10px;font-weight:700;color:#475569;margin-bottom:2px">PRODUTO</label><input id="aiQaIndProd" type="text" placeholder="Auto pela IA" style="width:100%;padding:6px 8px;border:1px solid #CBD5E1;border-radius:7px;font-size:12px"></div>
            <div><label style="display:block;font-size:10px;font-weight:700;color:#475569;margin-bottom:2px">MOTIVO</label><input id="aiQaIndMotif" type="text" placeholder="Auto pela IA" style="width:100%;padding:6px 8px;border:1px solid #CBD5E1;border-radius:7px;font-size:12px"></div>
          </div>
        </details>

        <div style="margin-bottom:12px">
          <label style="display:block;font-size:10.5px;font-weight:700;color:#475569;margin-bottom:3px">OU COLE A TRANSCRIÇÃO / ROTEIRO (OPCIONAL)</label>
          <textarea id="aiQaIndTranscript" rows="3" placeholder="[00:02] Atendente: Atendimento Cajuí, bom dia! Em que posso te ajudar hoje?" style="width:100%;padding:8px 10px;border:1px solid #CBD5E1;border-radius:8px;font-size:12px;font-family:inherit"></textarea>
        </div>

        <button type="button" class="btn btn-primary btn-sm" style="width:100%;justify-content:center;padding:10px 14px;font-weight:800" onclick="submitAiQaIndividual()" ${aiQaState.individualBusy ? 'disabled' : ''}>
          ${aiQaState.individualBusy ? 'Enviando e analisando com Cajuí IA...' : 'Avaliar Gravação Individual com IA'}
        </button>

        ${aiQaState.individualError ? `<div style="margin-top:10px;padding:10px 12px;border-radius:8px;background:#FEE2E2;color:#991B1B;border:1px solid #FCA5A5;font-size:12px;font-weight:600">${_aiQaEsc(aiQaState.individualError)}</div>` : ''}
      </div>

      <div class="card" style="padding:18px;border-top:4px solid #113933;display:flex;flex-direction:column;justify-content:center;min-width:0;overflow:hidden">
        ${res ? `
          <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px;flex-wrap:wrap;margin-bottom:10px">
            <div style="min-width:0">
              <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
                <span style="font-size:11px;font-weight:700;color:#1F7A6E;text-transform:uppercase">${_aiQaEsc(res.audit_id)}</span>
                ${_aiQaScorePill(res.ai_score, res.ai_ncg_code, res.semaphore_bucket)}
              </div>
              <h3 style="margin:5px 0 0;color:#113933;font-size:15px">${_aiQaEsc(res.agent_name)} · ${_aiQaEsc(res.motif)}</h3>
              <div style="font-size:11.5px;color:#64748B">Arquivo: ${_aiQaEsc(res.source_filename || res.submotif || 'Gravação')} · ${_aiQaEsc(res.product)} · Prot. ${_aiQaEsc(res.protocol)}</div>
            </div>
            <div style="display:flex;gap:7px;flex-wrap:wrap">
              <button type="button" class="btn btn-sm btn-secondary" onclick="openAiQaReportHtml('${_aiQaEsc(res.audit_id)}')">${_aiQaIcon('external', 13)} Abrir Relatório</button>
              <button type="button" class="btn btn-sm btn-primary" onclick="downloadAiQaReportPdf('${_aiQaEsc(res.audit_id)}')">${_aiQaIcon('download', 13)} Baixar PDF</button>
            </div>
          </div>
          ${renderAiQaVisualReportInline(res)}
        ` : `
          <div style="text-align:center;padding:28px 14px;color:#64748B">
            <div style="display:inline-flex;padding:12px;border-radius:999px;background:#ECF7F5;color:#1F7A6E;margin-bottom:10px">${_aiQaIcon('sparkle', 24)}</div>
            <h4 style="margin:0 0 6px;color:#113933;font-size:14.5px">Relatório Visual da Cajuí IA</h4>
            <p style="font-size:12px;max-width:340px;margin:0 auto;line-height:1.5">
              Suporte completo para gravações grandes (ex.: <strong>70 MB</strong> em streaming). Exibiremos player real, <strong>NOTA IA (0–100)</strong>, Tom de Voz, 7 blocos analíticos, transcrição LGPD e <strong>PDF individual</strong>.
            </p>
          </div>
        `}
      </div>
    </div>
  `;
}

function renderAiQaBatchTab(d) {
  const pairs = aiQaState.batchPairedItems || [];
  const results = aiQaState.batchResults || [];
  const rTotal = results.length;
  const rGrn = results.filter(x => x.semaphore_bucket === 'green_auto').length;
  const rYel = results.filter(x => x.semaphore_bucket === 'yellow_review').length;
  const rRed = results.filter(x => x.semaphore_bucket === 'red_critical').length;
  const rAvg = rTotal ? (results.reduce((a, b) => a + Number(b.ai_score || 0), 0) / rTotal).toFixed(1) : '0.0';
  const selectedDetail = aiQaState.batchExpandedId ? results.find(x => x.audit_id === aiQaState.batchExpandedId) : null;

  return `
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(310px,1fr));gap:14px;margin-bottom:14px">
      <!-- CARD 1: MULTIPLE AUDIO / SIDECAR METADATA / DOCS -->
      <div class="card" style="padding:18px;border-top:4px solid #D97706">
        <h3 style="font-size:15px;color:#113933;margin:0 0 4px;display:flex;align-items:center;gap:7px">${_aiQaIcon('layers', 16)} 1. Lote de Gravações + Metadados (até 250 MB/áudio)</h3>
        <p style="font-size:12px;color:#64748B;margin:0 0 11px">
          Envie <strong>vários áudios de operadores diferentes</strong> de uma vez (<code>.wav/.mp3/.ogg/.m4a/.webm</code>) junto com seus metadados/transcrições (<code>.txt/.md/.json</code>). A IA lê <strong>matrícula, data/hora, protocolo e sufixo</strong> do nome do arquivo e faz o <strong>pareamento automático</strong> pelo mesmo nome-base!
        </p>

        <div style="margin-bottom:10px;padding:12px;border:1.5px dashed #D97706;border-radius:10px;background:#FFFBEB"
             ondragover="event.preventDefault();this.style.background='#FEF3C7'"
             ondragleave="this.style.background='#FFFBEB'"
             ondrop="event.preventDefault();this.style.background='#FFFBEB';onAiQaBatchFilesSelected(event.dataTransfer.files)">
          <label style="display:block;font-size:10.5px;font-weight:800;color:#92400E;margin-bottom:6px;text-transform:uppercase">Arraste ou Selecione Áudios + Metadados (.txt / .md / .json) + Docs</label>
          <input id="aiQaBatchAudioFiles" type="file" multiple accept=".wav,.mp3,.ogg,.m4a,.webm,.txt,.md,.json,.docx,.pdf,.csv,.xlsx" onchange="onAiQaBatchFilesSelected(this.files)" style="width:100%;font-size:12px">
          ${pairs.length > 0 ? `
            <div style="margin-top:9px">
              <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:5px">
                <strong style="font-size:11.5px;color:#92400E">${pairs.length} item(ns) prontos (pareamento automático)</strong>
                <button type="button" class="btn btn-sm btn-secondary" style="padding:3px 8px;font-size:10.5px" onclick="clearAiQaBatchQueue()">Limpar</button>
              </div>
              <div style="max-height:175px;overflow:auto;border:1px solid #FDE68A;border-radius:7px;background:#FFFFFF">
                <table style="width:100%;font-size:10.5px;border-collapse:collapse">
                  <thead><tr style="background:#FEF3C7;color:#92400E">
                    <th style="padding:5px 7px;text-align:left">Arquivo</th>
                    <th style="padding:5px 7px;text-align:left">Metadado</th>
                    <th style="padding:5px 7px;text-align:left">Matrícula</th>
                    <th style="padding:5px 7px;text-align:left">Data/Hora</th>
                    <th style="padding:5px 7px;text-align:right">Tam.</th>
                  </tr></thead>
                  <tbody>
                    ${pairs.map(it => `
                      <tr style="border-top:1px solid #FEF3C7">
                        <td style="padding:4px 7px;max-width:170px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap" title="${_aiQaEsc(it.file.name)}"><strong>${_aiQaEsc(it.file.name)}</strong>${it.tokens.suffix ? ` <small style="color:#64748B">(${_aiQaEsc(it.tokens.suffix)})</small>` : ''}</td>
                        <td style="padding:4px 7px;color:${it.sidecar ? '#15803D' : '#64748B'};font-weight:${it.sidecar ? '700' : '400'}">${it.sidecar ? _aiQaEsc(it.sidecar.name) : '—'}</td>
                        <td style="padding:4px 7px;font-weight:700;color:${it.tokens.emp ? '#113933' : '#B45309'}">${_aiQaEsc(it.tokens.emp || 'Auto/NA')}</td>
                        <td style="padding:4px 7px;color:#475569">${_aiQaEsc(it.tokens.dateTime || '—')}</td>
                        <td style="padding:4px 7px;text-align:right;color:#64748B;white-space:nowrap">${_aiQaFmtBytes(it.file.size)}</td>
                      </tr>
                    `).join('')}
                  </tbody>
                </table>
              </div>
            </div>
          ` : `<div style="margin-top:6px;font-size:11px;color:#92400E">Ex.: <code>2026-12-10_14h22_AG019_90472342823_REC01.wav</code> + <code>2026-12-10_14h22_AG019_90472342823_REC01.txt</code> (pareados automaticamente).</div>`}
        </div>

        <details style="margin-bottom:12px;padding:8px 10px;border:1px solid #DCE5E3;border-radius:8px;background:#F8FAFC">
          <summary style="cursor:pointer;font-size:11.5px;font-weight:700;color:#113933">Opções Opcionais (Ficha de Avaliação &amp; Fallbacks — em branco = IA identifica sozinha)</summary>
          <div style="margin-top:8px;display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:8px">
            <div style="grid-column:1 / -1">
              <label style="display:block;font-size:10px;font-weight:700;color:#475569;margin-bottom:2px">TIPO DE FICHA DE AVALIAÇÃO</label>
              <select id="aiQaBatchScorecard" style="width:100%;padding:6px 8px;border:1px solid #CBD5E1;border-radius:7px;font-size:12px">
                ${_AI_QA_SCORECARDS.map(([id, lbl]) => `<option value="${_aiQaEsc(id)}">${_aiQaEsc(lbl)}</option>`).join('')}
              </select>
            </div>
            <div><label style="display:block;font-size:10px;font-weight:700;color:#475569;margin-bottom:2px">MATRÍCULA (FALLBACK)</label><input id="aiQaBatchEmp" type="text" placeholder="Deixe vazio" style="width:100%;padding:6px 8px;border:1px solid #CBD5E1;border-radius:7px;font-size:12px"></div>
            <div><label style="display:block;font-size:10px;font-weight:700;color:#475569;margin-bottom:2px">PRODUTO (FALLBACK)</label><input id="aiQaBatchProd" type="text" placeholder="Auto pela IA" style="width:100%;padding:6px 8px;border:1px solid #CBD5E1;border-radius:7px;font-size:12px"></div>
            <div><label style="display:block;font-size:10px;font-weight:700;color:#475569;margin-bottom:2px">MOTIVO (FALLBACK)</label><input id="aiQaBatchMotif" type="text" placeholder="Auto pela IA" style="width:100%;padding:6px 8px;border:1px solid #CBD5E1;border-radius:7px;font-size:12px"></div>
          </div>
        </details>

        <button type="button" class="btn btn-sm" style="width:100%;justify-content:center;padding:10px 14px;background:#D97706;color:#FFFFFF;font-weight:800" onclick="submitAiQaBatchFiles()" ${aiQaState.batchBusy ? 'disabled' : ''}>
          ${aiQaState.batchBusy ? 'Processando lote em streaming...' : 'Avaliar Todas as Gravações em Lote com IA'}
        </button>

        ${aiQaState.batchBusy ? `
          <div style="margin-top:10px;padding:10px 12px;border-radius:8px;background:#ECF7F5;border:1px solid #8FCAC2">
            <div style="display:flex;align-items:center;gap:10px;margin-bottom:6px">
              <div class="wave-bars"><span></span><span></span><span></span><span></span><span></span></div>
              <strong style="font-size:11.5px;color:#113933">${_aiQaEsc(aiQaState.batchProgressText || 'Processando...')}</strong>
            </div>
            <div style="height:8px;border-radius:999px;background:#DCE5E3;overflow:hidden">
              <div style="width:${aiQaState.batchProgressPct || 10}%;height:100%;background:#1F7A6E;transition:width .25s ease"></div>
            </div>
          </div>
        ` : ''}
      </div>

      <!-- CARD 2: BATCH SPREADSHEET (.XLSX / .CSV) -->
      <div class="card" style="padding:18px;border-top:4px solid #113933;display:flex;flex-direction:column;justify-content:space-between">
        <div>
          <h3 style="font-size:15px;color:#113933;margin:0 0 4px;display:flex;align-items:center;gap:7px">${_aiQaIcon('list', 16)} 2. Inserir Lote via Planilha (.xlsx / .csv)</h3>
          <p style="font-size:12px;color:#64748B;margin:0 0 12px">Suba uma planilha <strong>.xlsx</strong> ou <strong>.csv</strong> contendo dezenas ou centenas de atendimentos de operadores diferentes. Cada linha gera nota (0–100), semáforo 80/20, tom de voz, 7 blocos e PDF individual.</p>
          <div style="padding:11px 13px;border-radius:9px;background:#F5F7F6;border:1px solid #DCE5E3;font-size:11.5px;color:#334155;margin-bottom:12px">
            <strong>Colunas aceitas:</strong> <code>protocolo</code>, <code>matricula</code>, <code>operador</code>, <code>canal</code>, <code>produto</code>, <code>motivo</code>, <code>cliente</code>, <code>data</code>, <code>hora</code>, <code>transcricao</code> (obrigatória).
          </div>
          <button type="button" class="btn btn-secondary btn-sm" style="margin-bottom:12px;display:inline-flex;align-items:center;gap:5px" onclick="downloadAiQaTemplate()">
            ${_aiQaIcon('download', 14)} Baixar Planilha Exemplo (10 Contatos .xlsx)
          </button>
          <div style="margin-bottom:12px">
            <label style="display:block;font-size:10.5px;font-weight:700;color:#475569;margin-bottom:3px">ARQUIVO EM LOTE (.XLSX OU .CSV)</label>
            <input id="aiQaBatchSheet" type="file" accept=".xlsx,.csv" style="width:100%;font-size:12px;padding:9px;border:1.5px dashed #113933;border-radius:9px;background:#F5F7F6">
          </div>
        </div>
        <button type="button" class="btn btn-sm" style="width:100%;justify-content:center;padding:10px 14px;background:#113933;color:#FFFFFF;font-weight:800" onclick="submitAiQaBatchSheet()" ${aiQaState.batchBusy ? 'disabled' : ''}>
          ${aiQaState.batchBusy ? 'Processando planilha...' : 'Processar Planilha em Lote com IA'}
        </button>
      </div>
    </div>

    ${aiQaState.batchError ? `<div class="card" style="margin-bottom:14px;padding:11px 14px;background:#FEE2E2;color:#991B1B;border:1px solid #FCA5A5;font-size:12px;font-weight:600">${_aiQaEsc(aiQaState.batchError)}</div>` : ''}

    ${rTotal > 0 ? `
      <div class="card" style="padding:16px;border:1.5px solid #1F7A6E;margin-bottom:14px">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:12px">
          <div>
            <h3 style="margin:0;color:#113933;font-size:15px">Resultado Consolidado do Lote (${rTotal} monitoria(s))</h3>
            <div style="font-size:11.5px;color:#64748B">Clique em <strong>Abrir</strong> em qualquer linha para inspecionar o relatório visual completo abaixo (com player de áudio e 7 blocos).</div>
          </div>
          <button type="button" class="btn btn-sm" style="background:#15803D;color:#fff;font-weight:700;display:inline-flex;align-items:center;gap:5px" onclick="downloadAiQaExcel()">${_aiQaIcon('download', 13)} Baixar Excel Consolidado (.xlsx)</button>
        </div>

        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px;margin-bottom:12px">
          <div style="padding:9px 11px;border-radius:8px;background:#F5F7F6;border:1px solid #DCE5E3"><small style="font-size:10px;color:#64748B;font-weight:700">TOTAL AVALIADAS</small><div style="font-size:20px;font-weight:800;color:#113933">${rTotal}</div></div>
          <div style="padding:9px 11px;border-radius:8px;background:#ECF7F5;border:1px solid #8FCAC2"><small style="font-size:10px;color:#113933;font-weight:700">MÉDIA NOTA IA</small><div style="font-size:20px;font-weight:800;color:#1F7A6E">${rAvg}</div></div>
          <div style="padding:9px 11px;border-radius:8px;background:#DCFCE7;border:1px solid #86EFAC"><small style="font-size:10px;color:#14532D;font-weight:700">VERDE (AUTO IA)</small><div style="font-size:20px;font-weight:800;color:#15803D">${rGrn}</div></div>
          <div style="padding:9px 11px;border-radius:8px;background:#FEF3C7;border:1px solid #FCD34D"><small style="font-size:10px;color:#92400E;font-weight:700">AMARELO (REVISÃO)</small><div style="font-size:20px;font-weight:800;color:#B45309">${rYel}</div></div>
          <div style="padding:9px 11px;border-radius:8px;background:#FEE2E2;border:1px solid #FCA5A5"><small style="font-size:10px;color:#991B1B;font-weight:700">VERMELHO (NCG)</small><div style="font-size:20px;font-weight:800;color:#C2412D">${rRed}</div></div>
        </div>

        <div style="overflow-x:auto;max-width:100%">
          <table style="width:100%;font-size:11.5px;table-layout:fixed;word-break:break-word">
            <thead><tr><th style="width:21%">Arquivo / ID</th><th style="width:16%">Operador</th><th style="width:17%">Produto / Ficha</th><th style="width:13%">Tom de Voz</th><th style="width:10%">Semáforo</th><th style="width:8%">Nota IA</th><th style="width:15%">Relatório</th></tr></thead>
            <tbody>
              ${results.map(res => {
                const tm = _aiQaToneMeta(res.tone_label);
                const sm = _aiQaSemMeta(res.semaphore_bucket);
                const isOpen = aiQaState.batchExpandedId === res.audit_id;
                return `
                  <tr style="${isOpen ? 'background:#ECF7F5' : ''}">
                    <td><strong>${_aiQaEsc(res.source_filename || res.submotif || res.audit_id)}</strong><br><small style="color:#64748B">${_aiQaEsc(res.audit_id)} · Prot. ${_aiQaEsc(res.protocol)}</small></td>
                    <td>${_aiQaEsc(res.agent_name)}<br><small style="color:#64748B">${_aiQaEsc(res.agent_employee_id)} · ${_aiQaEsc(res.contact_date || '')} ${_aiQaEsc(res.contact_time || '')}</small></td>
                    <td>${_aiQaEsc(res.product || '—')}<br><small style="color:#64748B">${_aiQaEsc(res.routed_scorecard_id || '')} · ${_aiQaEsc(res.motif || '')}</small></td>
                    <td><span style="padding:2px 7px;border-radius:999px;background:${tm.bg};color:${tm.fg};font-weight:700;font-size:10.5px">${_aiQaEsc(res.tone_label || '—')}</span></td>
                    <td><span style="padding:2px 7px;border-radius:999px;background:${sm.bg};color:${sm.color};font-weight:700;font-size:10.5px">${_aiQaEsc(sm.short)}</span></td>
                    <td>${_aiQaScorePill(res.ai_score, res.ai_ncg_code, res.semaphore_bucket)}</td>
                    <td style="white-space:nowrap">
                      <button type="button" class="btn btn-sm ${isOpen ? 'btn-primary' : 'btn-secondary'}" onclick="toggleAiQaBatchExpand('${_aiQaEsc(res.audit_id)}')">${isOpen ? 'Fechar' : 'Abrir'}</button>
                      <button type="button" class="btn btn-sm btn-secondary" onclick="openAiQaReportHtml('${_aiQaEsc(res.audit_id)}')">HTML</button>
                      <button type="button" class="btn btn-sm btn-primary" onclick="downloadAiQaReportPdf('${_aiQaEsc(res.audit_id)}')">PDF</button>
                    </td>
                  </tr>
                `;
              }).join('')}
            </tbody>
          </table>
        </div>
      </div>

      ${selectedDetail ? `
        <div id="aiQaBatchDetailPanel" class="card" style="padding:18px;border:2px solid #113933;max-width:100%;box-sizing:border-box;overflow-wrap:anywhere">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px">
            <div>
              <span style="font-size:11px;font-weight:700;color:#1F7A6E;text-transform:uppercase">${_aiQaEsc(selectedDetail.audit_id)} · ${_aiQaEsc(selectedDetail.routed_scorecard_id || '')}</span>
              <h3 style="margin:2px 0 0;font-size:15.5px;color:#113933">${_aiQaEsc(selectedDetail.agent_name)} (${_aiQaEsc(selectedDetail.agent_employee_id)}) — ${_aiQaEsc(selectedDetail.motif)}</h3>
              <div style="font-size:11.5px;color:#64748B">${_aiQaEsc(selectedDetail.source_filename || '')} · ${_aiQaEsc(selectedDetail.product)} · Prot. ${_aiQaEsc(selectedDetail.protocol)}</div>
            </div>
            <div style="display:flex;gap:7px;flex-wrap:wrap">
              <button type="button" class="btn btn-sm btn-secondary" onclick="openAiQaReportHtml('${_aiQaEsc(selectedDetail.audit_id)}')">${_aiQaIcon('external', 13)} Abrir Relatório</button>
              <button type="button" class="btn btn-sm btn-primary" onclick="downloadAiQaReportPdf('${_aiQaEsc(selectedDetail.audit_id)}')">${_aiQaIcon('download', 13)} Baixar PDF</button>
              <button type="button" class="btn btn-sm btn-secondary" onclick="toggleAiQaBatchExpand('${_aiQaEsc(selectedDetail.audit_id)}')">Fechar</button>
            </div>
          </div>
          ${renderAiQaVisualReportInline(selectedDetail)}
        </div>
      ` : ''}
    ` : ''}
  `;
}

function toggleAiQaBatchExpand(auditId) {
  aiQaState.batchExpandedId = aiQaState.batchExpandedId === auditId ? '' : auditId;
  renderAiQaView(true);
  if (aiQaState.batchExpandedId) {
    setTimeout(() => document.getElementById('aiQaBatchDetailPanel')?.scrollIntoView({ behavior: 'smooth', block: 'nearest' }), 60);
  }
}

function onAiQaIndFileChange(input) {
  _setAiQaIndDraftFile(input?.files?.[0] || null);
}

function onAiQaIndDrop(ev) {
  _setAiQaIndDraftFile(ev?.dataTransfer?.files?.[0] || null);
}

function _setAiQaIndDraftFile(f) {
  if (aiQaState.individualPreviewUrl) {
    try { URL.revokeObjectURL(aiQaState.individualPreviewUrl); } catch {}
  }
  aiQaState.individualDraftFile = f;
  aiQaState.individualPreviewName = f ? `${f.name} (${_aiQaFmtBytes(f.size)})` : '';
  const isAudio = f && _aiQaIsAudio(f.name);
  aiQaState.individualPreviewUrl = isAudio ? URL.createObjectURL(f) : '';
  renderAiQaView(true);
}

function onAiQaBatchFilesSelected(fileList) {
  const arr = Array.from(fileList || []);
  if (!arr.length) return;
  aiQaState.batchSelectedFiles = arr;
  aiQaState.batchPairedItems = _aiQaPairBatchFiles(arr);
  aiQaState.batchError = '';
  renderAiQaView(true);
}

function clearAiQaBatchQueue() {
  aiQaState.batchSelectedFiles = [];
  aiQaState.batchPairedItems = [];
  aiQaState.batchError = '';
  const el = document.getElementById('aiQaBatchAudioFiles');
  if (el) el.value = '';
  renderAiQaView(true);
}

async function _readFileAsBase64(file) {
  return new Promise((resolve, reject) => {
    const rd = new FileReader();
    rd.onload = () => resolve(String(rd.result || '').split(',')[1] || '');
    rd.onerror = reject;
    rd.readAsDataURL(file);
  });
}

async function submitAiQaIndividual() {
  const fileEl = document.getElementById('aiQaIndFile');
  const f = aiQaState.individualDraftFile || fileEl?.files?.[0] || null;
  const emp = (document.getElementById('aiQaIndEmp')?.value || '').trim();
  const chan = (document.getElementById('aiQaIndChannel')?.value || '').trim();
  const proto = (document.getElementById('aiQaIndProtocol')?.value || '').trim();
  const prod = (document.getElementById('aiQaIndProd')?.value || '').trim();
  const motif = (document.getElementById('aiQaIndMotif')?.value || '').trim();
  const scId = (document.getElementById('aiQaIndScorecard')?.value || '').trim();
  const trOverride = (document.getElementById('aiQaIndTranscript')?.value || '').trim();

  if (!f && !trOverride) {
    aiQaState.individualError = 'Selecione 1 arquivo de áudio/documento (.wav, .mp3, .docx, .md, .pdf, .txt) ou cole a transcrição.';
    renderAiQaView(true);
    return;
  }

  aiQaState.individualBusy = true;
  aiQaState.individualError = '';
  renderAiQaView(true);
  try {
    if (f && _aiQaIsAudio(f.name)) {
      // Raw binary streaming upload (supports up to 250 MB WAVs with zero base64 bloat!)
      const aud = await _uploadAudioStream(f, {
        agent_employee_id: emp,
        channel: chan,
        protocol: proto,
        product: prod,
        motif,
        scorecard_id: scId,
        transcript_override: trOverride,
      });
      aiQaState.individualResult = aud;
    } else {
      const payloadFile = f
        ? {
            filename: f.name,
            content_base64: await _readFileAsBase64(f),
            agent_employee_id: emp,
            channel: chan,
            protocol: proto,
            product: prod,
            motif,
            scorecard_id: scId,
            transcript_override: trOverride,
          }
        : {
            filename: 'simulacao_individual.txt',
            transcript_override: trOverride,
            agent_employee_id: emp,
            channel: chan,
            protocol: proto,
            product: prod,
            motif,
            scorecard_id: scId,
          };
      const resp = await apiRequest('/api/ai-qa/submit-batch', {
        method: 'POST',
        body: JSON.stringify({ files: [payloadFile], agent_employee_id: emp, channel: chan, product: prod, motif, scorecard_id: scId }),
      });
      aiQaState.individualResult = (resp.audits || [])[0] || null;
      if ((resp.errors || []).length) {
        aiQaState.individualError = resp.errors.map(e => `${e.filename}: ${e.error}`).join(' | ');
      }
    }
    aiQaState.individualDraftFile = null;
    await fetchAiQaDashboard();
  } catch (err) {
    aiQaState.individualError = `Falha ao avaliar gravação: ${err.message}`;
  } finally {
    aiQaState.individualBusy = false;
    renderAiQaView(true);
  }
}

async function submitAiQaBatchFiles() {
  const inputEl = document.getElementById('aiQaBatchAudioFiles');
  const pairs = (aiQaState.batchPairedItems && aiQaState.batchPairedItems.length)
    ? aiQaState.batchPairedItems
    : _aiQaPairBatchFiles(inputEl?.files || []);
  const emp = (document.getElementById('aiQaBatchEmp')?.value || '').trim();
  const prod = (document.getElementById('aiQaBatchProd')?.value || '').trim();
  const motif = (document.getElementById('aiQaBatchMotif')?.value || '').trim();
  const scId = (document.getElementById('aiQaBatchScorecard')?.value || '').trim();

  if (!pairs.length) {
    aiQaState.batchError = 'Selecione ao menos 1 gravação, metadado (.txt/.md/.json), documento ou planilha.';
    renderAiQaView(true);
    return;
  }

  aiQaState.batchBusy = true;
  aiQaState.batchError = '';
  aiQaState.batchResults = [];
  aiQaState.batchExpandedId = '';
  aiQaState.batchProgressPct = 5;
  aiQaState.batchProgressText = `Preparando ${pairs.length} item(ns)...`;
  renderAiQaView(true);

  const collected = [];
  const errs = [];
  try {
    for (let i = 0; i < pairs.length; i++) {
      const it = pairs[i];
      aiQaState.batchProgressText = `Avaliando ${i + 1} de ${pairs.length}: ${it.file.name}${it.sidecar ? ` + ${it.sidecar.name}` : ''}`;
      aiQaState.batchProgressPct = Math.max(8, Math.round((i / pairs.length) * 100));
      renderAiQaView(true);
      try {
        if (it.kind === 'audio') {
          let sidecarText = '';
          if (it.sidecar) sidecarText = await _readTextSafe(it.sidecar);
          const aud = await _uploadAudioStream(it.file, {
            agent_employee_id: emp,
            product: prod,
            motif,
            scorecard_id: scId,
            sidecar_filename: it.sidecar ? it.sidecar.name : '',
            sidecar_text: sidecarText,
          });
          collected.push(aud);
        } else {
          const b64 = await _readFileAsBase64(it.file);
          const resp = await apiRequest('/api/ai-qa/submit-batch', {
            method: 'POST',
            body: JSON.stringify({
              files: [{ filename: it.file.name, content_base64: b64, agent_employee_id: emp, product: prod, motif, scorecard_id: scId }],
              agent_employee_id: emp,
              product: prod,
              motif,
              scorecard_id: scId,
            }),
          });
          if (Array.isArray(resp.audits)) collected.push(...resp.audits);
          if (Array.isArray(resp.errors)) errs.push(...resp.errors);
        }
      } catch (fileErr) {
        errs.push({ filename: it.file.name, error: fileErr.message });
      }
      aiQaState.batchResults = [...collected];
    }
    aiQaState.batchProgressPct = 100;
    aiQaState.batchSelectedFiles = [];
    aiQaState.batchPairedItems = [];
    if (collected.length) aiQaState.batchExpandedId = collected[0].audit_id;
    aiQaState.lastBatchMsg = `Lote concluído: ${collected.length} monitoria(s) avaliada(s) com nota, tom de voz, player e PDF individual.`;
    if (errs.length) {
      aiQaState.batchError = `Avisos em ${errs.length} arquivo(s): ${errs.map(e => `${e.filename}: ${e.error}`).join(' | ')}`;
    }
    await fetchAiQaDashboard();
  } finally {
    aiQaState.batchBusy = false;
    aiQaState.batchProgressText = '';
    renderAiQaView(true);
  }
}

async function submitAiQaBatchSheet() {
  const sheetEl = document.getElementById('aiQaBatchSheet');
  const file = sheetEl?.files?.[0];
  if (!file) {
    aiQaState.batchError = 'Selecione uma planilha .xlsx ou .csv para processar em lote.';
    renderAiQaView(true);
    return;
  }
  aiQaState.batchBusy = true;
  aiQaState.batchError = '';
  aiQaState.batchResults = [];
  aiQaState.batchExpandedId = '';
  aiQaState.batchProgressPct = 35;
  aiQaState.batchProgressText = `Processando planilha ${file.name}...`;
  renderAiQaView(true);
  try {
    const b64 = await _readFileAsBase64(file);
    const resp = await apiRequest('/api/ai-qa/submit-batch', {
      method: 'POST',
      body: JSON.stringify({ files: [{ filename: file.name, content_base64: b64 }] }),
    });
    aiQaState.batchResults = resp.audits || [];
    if (aiQaState.batchResults.length) aiQaState.batchExpandedId = aiQaState.batchResults[0].audit_id;
    aiQaState.batchProgressPct = 100;
    aiQaState.lastBatchMsg = `Planilha processada: ${resp.total_created} monitoria(s) avaliada(s) com nota, tom de voz e PDF individual.`;
    if ((resp.errors || []).length) {
      aiQaState.batchError = resp.errors.map(e => `${e.filename}: ${e.error}`).join(' | ');
    }
    await fetchAiQaDashboard();
  } catch (err) {
    aiQaState.batchError = `Falha na planilha: ${err.message}`;
  } finally {
    aiQaState.batchBusy = false;
    aiQaState.batchProgressText = '';
    renderAiQaView(true);
  }
}

function renderAiQaVisualReportInline(r) {
  const secs = r.report_sections || {};
  const ac = r.acoustics || {};
  const sem = _aiQaSemMeta(r.semaphore_bucket);
  const tm = _aiQaToneMeta(r.tone_label);
  const durTxt = ac.duration_mmss || _aiQaFmtSec(r.duration_sec);
  const silTxt = ac.silence_mmss || _aiQaFmtSec(r.silence_sec);
  const blockDefs = [
    ['resumo', 'Resumo', 'file'],
    ['voc', 'VOC · Voz do Cliente', 'shield'],
    ['tom_de_voz', 'Tom de Voz & Prosódia', 'mic'],
    ['conducao', 'Condução', 'chat'],
    ['processos', 'Processos & Conformidade', 'list'],
    ['experiencia', 'Experiência do Cliente', 'star'],
    ['inteligencia_negocio', 'Inteligência de Negócio', 'chart'],
    ['resolutividade', 'Resolutividade', 'check'],
  ];
  const audioHealth = String(ac.audio_health || 'Limpo');
  const noiseDet = Boolean(ac.noise_detected || (audioHealth && audioHealth !== 'Limpo'));
  const alertsList = Array.isArray(r.ai_alerts) ? r.ai_alerts : [];
  const kbsList = Array.isArray(secs._kb_citations) ? secs._kb_citations : [];
  const vocSent = String(secs._voc_sentiment || (r.ai_ncg_code === 'FORA-CTX' ? 'N/A' : 'Analisado'));
  const isOutOfCtx = r.ai_ncg_code === 'FORA-CTX';
  const maskedTr = r.masked_transcript || r.transcript || '';

  return `
    <div style="width:100%;max-width:100%;box-sizing:border-box;overflow-wrap:anywhere">
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px;margin-bottom:10px">
        <div style="padding:8px 10px;border-radius:8px;background:${tm.bg};border:1px solid #CBD5E1;min-width:0">
          <div style="font-size:10px;font-weight:700;color:#475569;text-transform:uppercase">Tom de Voz</div>
          <div style="font-size:12px;font-weight:800;color:${tm.fg}">${_aiQaEsc(r.tone_label || 'Calmo & Empático')}</div>
          <div style="font-size:10px;color:#475569">Score ${Number(r.tone_score || 0).toFixed(0)}/100</div>
        </div>
        <div style="padding:8px 10px;border-radius:8px;background:${noiseDet ? '#FEF3C7' : '#F5F7F6'};border:1px solid ${noiseDet ? '#F59E0B' : '#DCE5E3'};min-width:0">
          <div style="font-size:10px;font-weight:700;color:${noiseDet ? '#92400E' : '#475569'};text-transform:uppercase">Áudio / Ruído</div>
          <div style="font-size:11.5px;font-weight:800;color:${noiseDet ? '#B45309' : '#15803D'}">${_aiQaEsc(audioHealth)}</div>
          <div style="font-size:10px;color:#64748B">${ac.snr_p90_p10_db ? `SNR ${ac.snr_p90_p10_db} dB` : `Nível ${_aiQaEsc(ac.noise_level_label || 'Baixo')}`}</div>
        </div>
        <div style="padding:8px 10px;border-radius:8px;background:#F5F7F6;border:1px solid #DCE5E3;min-width:0">
          <div style="font-size:10px;font-weight:700;color:#475569;text-transform:uppercase">Sorriso / Calma</div>
          <div style="font-size:15px;font-weight:800;color:#113933">${Number(r.smile_in_voice_pct || 0).toFixed(0)}% / ${Number(r.calmness_score || 0).toFixed(0)}</div>
          <div style="font-size:10px;color:#64748B">Sarc. ${Number(r.sarcasm_risk_pct || 0).toFixed(0)}% · Risp. ${Number(r.rudeness_risk_pct || 0).toFixed(0)}%</div>
        </div>
        <div style="padding:8px 10px;border-radius:8px;background:#F5F7F6;border:1px solid #DCE5E3;min-width:0">
          <div style="font-size:10px;font-weight:700;color:#475569;text-transform:uppercase">Duração / Silêncio</div>
          <div style="font-size:14px;font-weight:800;color:#113933">${_aiQaEsc(durTxt)} / ${_aiQaEsc(silTxt)}</div>
          <div style="font-size:10px;color:#64748B">${Number(r.silence_pct || 0).toFixed(1)}% · Abertura ${Number(r.opening_sec || 0).toFixed(1)}s</div>
        </div>
        <div style="padding:8px 10px;border-radius:8px;background:#F5F7F6;border:1px solid #DCE5E3;min-width:0">
          <div style="font-size:10px;font-weight:700;color:#475569;text-transform:uppercase">VOC / Desfecho</div>
          <div style="font-size:11px;font-weight:800;color:#113933">${_aiQaEsc(vocSent)}</div>
          <div style="font-size:10px;color:#64748B">${_aiQaEsc(r.resolution_status || '—')}</div>
        </div>
        <div style="padding:8px 10px;border-radius:8px;background:${isOutOfCtx ? '#FEF3C7' : sem.bg};border:1px solid ${isOutOfCtx ? '#F59E0B' : sem.bd};min-width:0">
          <div style="font-size:10px;font-weight:700;color:#475569;text-transform:uppercase">Nota IA</div>
          <div style="font-size:17px;font-weight:800;color:${isOutOfCtx ? '#B45309' : sem.color}">${isOutOfCtx ? 'N/A' : Number(r.ai_score || 0).toFixed(0)}</div>
          <div style="font-size:10px;color:${isOutOfCtx ? '#B45309' : sem.color};font-weight:700">${_aiQaEsc(isOutOfCtx ? 'Fora de Contexto' : (r.ai_ncg_code || 'Sem NCG'))}</div>
        </div>
      </div>

      ${(alertsList.length || kbsList.length) ? `
        <div style="margin-bottom:10px;padding:8px 11px;border-radius:8px;background:${alertsList.some(a => String(a.ncg_code||'').startsWith('NCG-')) ? '#FEE2E2' : '#ECF7F5'};border:1px solid ${alertsList.some(a => String(a.ncg_code||'').startsWith('NCG-')) ? '#FCA5A5' : '#8FCAC2'};font-size:11px;display:flex;flex-wrap:wrap;gap:6px;align-items:center">
          ${alertsList.map(a => {
            const code = String(a.ncg_code || 'ALERTA');
            const pBg = code.startsWith('NCG-') ? '#C2412D' : (code === 'FCR-24H' ? '#1F7A6E' : '#D97706');
            return `<span style="padding:2px 8px;border-radius:999px;background:${pBg};color:#fff;font-weight:700">${_aiQaEsc(code)}: ${_aiQaEsc(a.title || '')}</span>`;
          }).join('')}
          ${kbsList.length ? `<span style="padding:2px 8px;border-radius:999px;background:#113933;color:#fff;font-weight:700">KBs: ${_aiQaEsc(kbsList.join(', '))}</span>` : ''}
        </div>
      ` : ''}

      ${r.has_wav && r.media_url ? `<audio controls preload="metadata" src="${_aiQaEsc(r.media_url)}" style="width:100%;max-width:100%;height:36px;margin-bottom:10px"></audio>` : ''}

      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:8px;margin-bottom:10px">
        ${blockDefs.map(([k, lbl, ico]) => `
          <div style="display:flex;gap:8px;padding:9px 11px;border-radius:9px;background:${(k === 'tom_de_voz' || k === 'voc') ? '#ECF7F5' : '#F8FAFC'};border:1px solid ${(k === 'tom_de_voz' || k === 'voc') ? '#8FCAC2' : '#DCE5E3'};min-width:0;max-width:100%;box-sizing:border-box;overflow-wrap:anywhere">
            <div style="color:#1F7A6E;margin-top:2px;flex-shrink:0">${_aiQaIcon(ico, 15)}</div>
            <div style="min-width:0;flex:1">
              <div style="font-size:11px;font-weight:800;color:#113933;margin-bottom:2px">${lbl}</div>
              <div style="font-size:11.5px;color:#334155;line-height:1.42">${_aiQaEsc(secs[k] || r.ai_cause_comment || '—')}</div>
            </div>
          </div>
        `).join('')}
      </div>

      <details style="margin-top:6px">
        <summary style="cursor:pointer;font-size:11.5px;font-weight:700;color:#113933;display:flex;align-items:center;gap:5px">${_aiQaIcon('shield', 13)} Ver Transcrição Mascarada (Proteção LGPD · *****)</summary>
        <pre style="white-space:pre-wrap;font-size:11px;background:#F5F7F6;border:1px solid #DCE5E3;border-radius:8px;padding:10px;margin-top:6px;max-height:240px;overflow:auto;font-family:inherit;line-height:1.48">${_aiQaEsc(maskedTr)}</pre>
      </details>
    </div>
  `;
}

function renderAiQaQueueTab(d) {
  const f = aiQaState.filters;
  const fac = d.facets || {};
  const items = d.items || [];
  return `
    <div class="card" style="padding:14px;margin-bottom:14px">
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:8px;align-items:end">
        <div>
          <label style="font-size:10px;font-weight:700;color:#64748B">SEMÁFORO</label>
          <select style="width:100%;padding:6px 8px;border:1px solid #CBD5E1;border-radius:7px;font-size:12px" onchange="updateAiQaFilter('semaphore', this.value)">
            <option value="">Todos</option>
            <option value="red_critical" ${f.semaphore==='red_critical'?'selected':''}>Vermelho (NCG)</option>
            <option value="yellow_review" ${f.semaphore==='yellow_review'?'selected':''}>Amarelo (Revisão)</option>
            <option value="green_auto" ${f.semaphore==='green_auto'?'selected':''}>Verde (80% IA)</option>
          </select>
        </div>
        <div>
          <label style="font-size:10px;font-weight:700;color:#64748B">TOM DE VOZ</label>
          <select style="width:100%;padding:6px 8px;border:1px solid #CBD5E1;border-radius:7px;font-size:12px" onchange="updateAiQaFilter('tone_label', this.value)">
            <option value="">Todos os tons</option>
            ${(fac.tones || []).map(t => `<option value="${_aiQaEsc(t)}" ${f.tone_label===t?'selected':''}>${_aiQaEsc(t)}</option>`).join('')}
          </select>
        </div>
        <div>
          <label style="font-size:10px;font-weight:700;color:#64748B">RESOLUTIVIDADE</label>
          <select style="width:100%;padding:6px 8px;border:1px solid #CBD5E1;border-radius:7px;font-size:12px" onchange="updateAiQaFilter('resolution_status', this.value)">
            <option value="">Todas</option>
            ${(fac.resolutions || []).map(rs => `<option value="${_aiQaEsc(rs)}" ${f.resolution_status===rs?'selected':''}>${_aiQaEsc(rs)}</option>`).join('')}
          </select>
        </div>
        <div>
          <label style="font-size:10px;font-weight:700;color:#64748B">FICHA</label>
          <select style="width:100%;padding:6px 8px;border:1px solid #CBD5E1;border-radius:7px;font-size:12px" onchange="updateAiQaFilter('scorecard', this.value)">
            <option value="">Todas</option>
            ${(fac.scorecards || []).map(sc => `<option value="${_aiQaEsc(sc)}" ${f.scorecard===sc?'selected':''}>${_aiQaEsc(sc)}</option>`).join('')}
          </select>
        </div>
        <div>
          <label style="font-size:10px;font-weight:700;color:#64748B">BUSCA</label>
          <input type="text" value="${_aiQaEsc(f.search)}" placeholder="Protocolo, operador, tom..." style="width:100%;padding:6px 8px;border:1px solid #CBD5E1;border-radius:7px;font-size:12px" onkeydown="if(event.key==='Enter') updateAiQaFilter('search', this.value)">
        </div>
        <div style="display:flex;gap:6px;align-items:center">
          <label style="font-size:11.5px;display:inline-flex;gap:4px;align-items:center;cursor:pointer"><input type="checkbox" ${f.only_wav?'checked':''} onchange="updateAiQaFilter('only_wav', this.checked)"> .wav</label>
          <button type="button" class="btn btn-sm btn-secondary" onclick="clearAiQaFilters()">Limpar</button>
        </div>
      </div>
    </div>

    <div style="display:flex;flex-direction:column;gap:9px">
      ${items.length === 0 ? `<div class="card" style="padding:24px;text-align:center;color:#64748B">Nenhum registro encontrado para os filtros atuais.</div>` : items.map(r => {
        const sem = _aiQaSemMeta(r.semaphore_bucket);
        const tm = _aiQaToneMeta(r.tone_label);
        const expanded = aiQaState.expandedId === r.audit_id;
        return `
          <div class="card" style="padding:12px 14px;border-left:4px solid ${sem.color}">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap">
              <div style="min-width:220px;flex:1">
                <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin-bottom:3px">
                  <strong style="color:#113933;font-size:12.5px">${_aiQaEsc(r.audit_id)}</strong>
                  <span style="font-size:10.5px;padding:2px 8px;border-radius:999px;background:${sem.bg};color:${sem.color};font-weight:700">${_aiQaEsc(sem.label)}</span>
                  <span style="font-size:10.5px;padding:2px 8px;border-radius:999px;background:${tm.bg};color:${tm.fg};font-weight:700">${_aiQaEsc(r.tone_label || 'Neutro')}</span>
                  ${_aiQaRevBadge(r.review_status)}
                  ${r.has_wav ? `<span style="font-size:10px;padding:2px 7px;border-radius:999px;background:#113933;color:#fff;font-weight:700">WAV</span>` : ''}
                </div>
                <div style="font-size:11.5px;color:#475569">
                  <strong>${_aiQaEsc(r.agent_name)}</strong> (${_aiQaEsc(r.agent_employee_id)}) · ${_aiQaEsc(r.channel)} · ${_aiQaEsc(r.motif)} · Protocolo ${_aiQaEsc(r.protocol)} · Silêncio ${Number(r.silence_pct||0).toFixed(1)}%
                </div>
              </div>
              <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap">
                ${_aiQaScorePill(r.ai_score, r.ai_ncg_code, r.semaphore_bucket)}
                <button type="button" class="btn btn-sm btn-secondary" onclick="openAiQaReportHtml('${_aiQaEsc(r.audit_id)}')">HTML</button>
                <button type="button" class="btn btn-sm btn-secondary" onclick="downloadAiQaReportPdf('${_aiQaEsc(r.audit_id)}')">PDF</button>
                <button type="button" class="btn btn-sm ${expanded ? 'btn-primary' : 'btn-secondary'}" onclick="toggleAiQaExpand('${_aiQaEsc(r.audit_id)}')">${expanded ? 'Fechar' : 'Abrir Relatório'}</button>
              </div>
            </div>
            ${expanded ? `
              <div style="margin-top:12px;padding-top:12px;border-top:1px solid #DCE5E3">
                ${renderAiQaVisualReportInline(r)}
                <div style="margin-top:10px;padding:10px 12px;border-radius:9px;background:#F0F7F5;border:1px solid #C6DFDA;display:flex;gap:8px;align-items:center;flex-wrap:wrap">
                  <strong style="font-size:11.5px;color:#113933">Revisão Humana:</strong>
                  <input id="aiQaNote_${_aiQaEsc(r.audit_id)}" type="text" placeholder="Observação da Analista..." value="${_aiQaEsc(r.human_notes || '')}" style="flex:1;min-width:180px;padding:6px 9px;border:1px solid #CBD5E1;border-radius:7px;font-size:12px">
                  <button type="button" class="btn btn-sm btn-primary" onclick="submitAiQaReview('${_aiQaEsc(r.audit_id)}','approve',false)">Aprovar Rascunho IA</button>
                  <button type="button" class="btn btn-sm btn-secondary" onclick="submitAiQaReview('${_aiQaEsc(r.audit_id)}','approve',true)">Aprovar &amp; Promover</button>
                </div>
              </div>
            ` : ''}
          </div>
        `;
      }).join('')}
    </div>
  `;
}

function setAiQaLibFilter(val) {
  aiQaState.libFilter = val || 'all';
  renderAiQaView(true);
}

function setAiQaLibSearch(val) {
  aiQaState.libSearch = String(val || '');
  renderAiQaView(true);
}

function renderAiQaWavLibraryTab(d) {
  const s = d.summary || {};
  const allLib = d.library_items || d.wav_library || [];
  const upCnt = Number(s.uploaded_count || allLib.filter(x => x.is_uploaded).length);
  const audioCnt = Number(s.wav_count || allLib.filter(x => x.has_wav).length);
  const docCnt = Number(s.uploaded_other_count || allLib.filter(x => !x.has_wav).length);
  const curFilter = aiQaState.libFilter || 'all';
  const q = String(aiQaState.libSearch || '').trim().toLowerCase();

  const filtered = allLib.filter(w => {
    if (curFilter === 'uploaded' && !w.is_uploaded) return false;
    if (curFilter === 'audio' && !w.has_wav) return false;
    if (curFilter === 'docs' && w.has_wav) return false;
    if (q) {
      const hay = `${w.audit_id || ''} ${w.protocol || ''} ${w.agent_employee_id || ''} ${w.agent_name || ''} ${w.motif || ''} ${w.submotif || ''} ${w.source_format || ''}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });

  const chips = [
    ['all', `Todas (${allLib.length})`],
    ['uploaded', `Novas Submissões (${upCnt})`],
    ['audio', `Áudios .wav/.mp3 (${audioCnt})`],
    ['docs', `Docs & Planilhas (${docCnt})`],
  ];

  return `
    <div class="card" style="padding:14px">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;flex-wrap:wrap;gap:8px">
        <div>
          <h3 style="font-size:14px;margin:0;color:#113933">Biblioteca de Mídias &amp; Submissões (${allLib.length} itens · ${upCnt} novas submissões)</h3>
          <div style="font-size:11px;color:#64748B;margin-top:2px">Novas submissões (.wav, .mp3, .ogg, .m4a, .webm, .docx, .pdf, .xlsx, .csv, .md, .txt) aparecem primeiro no topo.</div>
        </div>
        <button type="button" class="btn btn-sm btn-secondary" onclick="downloadAiQaExcel()">${_aiQaIcon('download', 13)} Exportar Diagnóstico Excel</button>
      </div>
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:10px">
        <div style="display:flex;gap:6px;flex-wrap:wrap">
          ${chips.map(([id, lbl]) => {
            const act = curFilter === id;
            return `<button type="button" class="btn btn-sm" style="padding:4px 10px;font-size:11px;font-weight:700;background:${act ? '#113933' : '#F5F7F6'};color:${act ? '#FFFFFF' : '#113933'};border:1px solid ${act ? '#113933' : '#DCE5E3'}" onclick="setAiQaLibFilter('${id}')">${_aiQaEsc(lbl)}</button>`;
          }).join('')}
        </div>
        <input type="text" value="${_aiQaEsc(aiQaState.libSearch || '')}" placeholder="Buscar arquivo, protocolo, matrícula..." style="min-width:220px;padding:6px 9px;border:1px solid #CBD5E1;border-radius:7px;font-size:11.5px" onkeydown="if(event.key==='Enter') setAiQaLibSearch(this.value)" onchange="setAiQaLibSearch(this.value)">
      </div>
      <div style="overflow-x:auto">
        <table style="width:100%;font-size:11.5px">
          <thead><tr><th>ID / Origem / Protocolo</th><th>Operador</th><th>Tom de Voz</th><th>Silêncio</th><th>Resolutividade</th><th>Nota</th><th>Mídia / Player</th><th>Relatório</th></tr></thead>
          <tbody>
            ${filtered.length === 0 ? `<tr><td colspan="8" style="text-align:center;padding:22px;color:#64748B">Nenhum item encontrado para o filtro selecionado.</td></tr>` : filtered.map(w => {
              const tm = _aiQaToneMeta(w.tone_label);
              const fmt = String(w.source_format || (w.has_wav ? 'WAV' : 'TEXTO'));
              const originPill = w.is_uploaded
                ? `<span style="display:inline-flex;align-items:center;padding:1px 6px;border-radius:999px;background:#1F7A6E;color:#FFFFFF;font-size:9.5px;font-weight:800;margin-right:4px">NOVO · ${_aiQaEsc(fmt)}</span>`
                : `<span style="display:inline-flex;align-items:center;padding:1px 6px;border-radius:999px;background:#E2E8F0;color:#475569;font-size:9.5px;font-weight:700;margin-right:4px">Seed Dez/26 · ${_aiQaEsc(fmt)}</span>`;
              const isSheet = fmt === 'XLSX' || fmt === 'CSV';
              const mediaCell = (w.has_wav && w.media_url)
                ? `<audio controls preload="metadata" src="${_aiQaEsc(w.media_url)}" style="height:28px;width:180px"></audio>`
                : `<span style="display:inline-flex;align-items:center;gap:4px;padding:4px 9px;border-radius:7px;background:#F5F7F6;border:1px solid #DCE5E3;color:#113933;font-size:10.5px;font-weight:700">${_aiQaIcon(isSheet ? 'layers' : 'file', 12)} ${isSheet ? 'Planilha' : 'Documento'} ${_aiQaEsc(fmt)}</span>`;
              return `
                <tr style="${w.is_uploaded ? 'background:#F0F7F5' : ''}">
                  <td>${originPill}<br><strong>${_aiQaEsc(w.audit_id)}</strong><br><small style="color:#64748B">${_aiQaEsc(w.protocol)}</small></td>
                  <td>${_aiQaEsc(w.agent_name)}<br><small style="color:#64748B">${_aiQaEsc(w.motif)}</small></td>
                  <td><span style="padding:2px 7px;border-radius:999px;background:${tm.bg};color:${tm.fg};font-weight:700;font-size:10.5px">${_aiQaEsc(w.tone_label || '—')}</span></td>
                  <td>${_aiQaFmtSec(w.silence_sec)}<br><small style="color:#64748B">${Number(w.silence_pct||0).toFixed(1)}%</small></td>
                  <td>${_aiQaEsc(w.resolution_status || '—')}</td>
                  <td>${_aiQaScorePill(w.ai_score, w.ai_ncg_code, w.semaphore_bucket)}</td>
                  <td>${mediaCell}</td>
                  <td style="white-space:nowrap">
                    <button type="button" class="btn btn-sm btn-secondary" onclick="openAiQaReportHtml('${_aiQaEsc(w.audit_id)}')">HTML</button>
                    <button type="button" class="btn btn-sm btn-primary" onclick="downloadAiQaReportPdf('${_aiQaEsc(w.audit_id)}')">PDF</button>
                  </td>
                </tr>
              `;
            }).join('')}
          </tbody>
        </table>
      </div>
    </div>
  `;
}

function renderAiQaMsaTab(d) {
  const msa = d.msa || {};
  const pp = d.pillar_impact_pp || [];
  const backlog = d.backlog_lss || [];
  return `
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(165px,1fr));gap:12px;margin-bottom:14px">
      <div class="card" style="padding:14px;border-top:3px solid #15803D"><small style="color:#64748B;font-weight:700">COHEN KAPPA</small><div style="font-size:26px;font-weight:800;color:#15803D">${Number(msa.cohen_kappa||0).toFixed(3)}</div><small>Meta COPC ≥ 0,80</small></div>
      <div class="card" style="padding:14px"><small style="color:#64748B;font-weight:700">MATCH EXATO NCG</small><div style="font-size:26px;font-weight:800;color:#113933">${Number(msa.exact_match_pct||0).toFixed(1)}%</div><small>${msa.reviewed_count||0} revisões</small></div>
      <div class="card" style="padding:14px"><small style="color:#64748B;font-weight:700">F1-SCORE NCG</small><div style="font-size:26px;font-weight:800;color:#1F7A6E">${Number(msa.f1_ncg||0).toFixed(3)}</div><small>P=${msa.precision_ncg} · R=${msa.recall_ncg}</small></div>
      <div class="card" style="padding:14px"><small style="color:#64748B;font-weight:700">MAE (ERRO MÉDIO)</small><div style="font-size:26px;font-weight:800;color:#113933">${Number(msa.mae_score||0).toFixed(2)}</div><small>pontos vs Analista</small></div>
    </div>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(310px,1fr));gap:14px">
      <div class="card" style="padding:14px">
        <h3 style="font-size:13.5px;color:#113933;margin:0 0 8px">Impacto por Pilar (p.p.)</h3>
        <table style="width:100%;font-size:11.5px"><thead><tr><th>Indicador</th><th>Pilar</th><th>Casos</th><th>p.p.</th></tr></thead>
        <tbody>${pp.map(x => `<tr><td>${_aiQaEsc(x.indicator)}</td><td>${_aiQaEsc(x.pillar)}</td><td>${x.cases}</td><td><strong>${x.impact_pp} p.p.</strong></td></tr>`).join('')}</tbody></table>
      </div>
      <div class="card" style="padding:14px">
        <h3 style="font-size:13.5px;color:#113933;margin:0 0 8px">Backlog Priorizado de Ação</h3>
        <table style="width:100%;font-size:11.5px"><thead><tr><th>Prioridade</th><th>Motivo</th><th>Casos</th><th>% NCG</th></tr></thead>
        <tbody>${backlog.slice(0, 10).map(b => `<tr><td><strong>${_aiQaEsc(b.priority)}</strong></td><td>${_aiQaEsc(b.motif)}</td><td>${b.cases}</td><td>${b.ncg_rate_pct}%</td></tr>`).join('')}</tbody></table>
      </div>
    </div>
  `;
}

async function updateAiQaFilter(key, val) {
  aiQaState.filters[key] = val;
  await fetchAiQaDashboard();
  renderAiQaView(true);
}

async function clearAiQaFilters() {
  aiQaState.filters = { semaphore: '', channel: '', sector: '', scorecard: '', review_status: '', tone_label: '', resolution_status: '', routing_lane: '', only_wav: false, search: '' };
  await fetchAiQaDashboard();
  renderAiQaView(true);
}

function toggleAiQaExpand(auditId) {
  aiQaState.expandedId = aiQaState.expandedId === auditId ? '' : auditId;
  renderAiQaView(true);
}

async function triggerAiQaBatch(useLlm) {
  aiQaState.runningBatch = true;
  aiQaState.lastBatchMsg = 'Reavaliando 1.200 contatos com análise acústica, tom de voz e nota (0–100)...';
  renderAiQaView(true);
  try {
    const res = await apiRequest('/api/ai-qa/run-batch', { method: 'POST', body: JSON.stringify({ use_llm: Boolean(useLlm), llm_limit: 12 }) });
    aiQaState.lastBatchMsg = `Concluído: ${res.processed} contatos reavaliados em ${res.elapsed_ms} ms com nota, tom de voz e resolutividade atualizados.`;
    await fetchAiQaDashboard();
  } catch (err) {
    aiQaState.lastBatchMsg = `Erro: ${err.message}`;
  } finally {
    aiQaState.runningBatch = false;
    renderAiQaView(true);
  }
}

async function submitAiQaReview(auditId, action, promote) {
  const notes = (document.getElementById(`aiQaNote_${auditId}`)?.value || '').trim();
  try {
    await apiRequest('/api/ai-qa/review', {
      method: 'POST',
      body: JSON.stringify({ audit_id: auditId, action, promote_to_evaluation: promote, human_notes: notes }),
    });
    await fetchAiQaDashboard();
    renderAiQaView(true);
  } catch (err) {
    alert(`Erro ao registrar revisão: ${err.message}`);
  }
}

function downloadAiQaCsv() {
  const tok = encodeURIComponent(state.token || localStorage.getItem('cajui_qa_token') || '');
  window.open(`/api/ai-qa/export-csv?token=${tok}`, '_blank');
}
