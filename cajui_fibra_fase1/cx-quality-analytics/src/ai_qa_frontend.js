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
  // Batch submission state (multiple audio/docs + Excel/CSV)
  batchBusy: false,
  batchProgressText: '',
  batchProgressPct: 0,
  batchSelectedFiles: [],
  batchResults: [],
  batchError: '',
  batchExpandedId: '',
};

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
    trash: `<svg ${s}><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/><path d="M10 11v6"/><path d="M14 11v6"/></svg>`,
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
  const isRed = bucket === 'red_critical' || n === 0 || Boolean(ncgCode);
  const isYel = !isRed && n < 80;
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

function downloadAiTelemetryCsv() {
  const tok = encodeURIComponent(state.token || localStorage.getItem('cajui_qa_token') || '');
  window.open(`/api/ai-qa/export-telemetry-csv?token=${tok}`, '_blank');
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

  // Friendly cold-start auto-refresh if backend daemon is still populating the 1,200 contacts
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

  const subTabs = [
    ['overview', `Visão Geral & 80/20 (${s.total_audited || 0})`],
    ['individual', '+ Gravação Individual (IA)'],
    ['batch', '+ Gravações em Lote (IA)'],
    ['queue', `Fila de Revisão Humana (${hyb.human_review_count})`],
    ['wavs', `Biblioteca (${s.wav_count || 60} Áudios .wav)`],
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
            Submeta uma <strong>gravação individual</strong> ou <strong>várias gravações em lote</strong> (.wav/.mp3/.docx/.md/.pdf ou planilha .xlsx/.csv). A Cajuí IA atribui nota (0–100), avalia tom de voz e resolutividade e gera relatório visual em PDF e Excel.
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
    <!-- Quick Entry Cards for Individual & Batch Recording Submission -->
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:12px;margin-bottom:14px">
      <div class="card" style="padding:14px 16px;border-left:4px solid #1F7A6E;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap">
        <div style="min-width:170px;flex:1">
          <div style="font-size:12.5px;font-weight:800;color:#113933;display:flex;align-items:center;gap:6px">${_aiQaIcon('mic', 15)} Gravação Individual (IA)</div>
          <div style="font-size:11.5px;color:#64748B;margin-top:2px">Envie 1 áudio (.wav/.mp3/.ogg/.m4a/.webm) ou 1 doc (.docx/.md/.pdf) e gere nota + PDF imediato.</div>
        </div>
        <button type="button" class="btn btn-sm btn-primary" onclick="switchAiQaSubTab('individual')">Enviar 1 Gravação</button>
      </div>
      <div class="card" style="padding:14px 16px;border-left:4px solid #D97706;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap">
        <div style="min-width:170px;flex:1">
          <div style="font-size:12.5px;font-weight:800;color:#113933;display:flex;align-items:center;gap:6px">${_aiQaIcon('layers', 15)} Gravações em Lote (IA)</div>
          <div style="font-size:11.5px;color:#64748B;margin-top:2px">Selecione vários áudios/docs de uma vez ou suba planilha .xlsx/.csv com fila e progresso.</div>
        </div>
        <button type="button" class="btn btn-sm" style="background:#D97706;color:#FFFFFF;font-weight:700" onclick="switchAiQaSubTab('batch')">Enviar em Lote</button>
      </div>
    </div>

    <!-- 80/20 Hybrid Governance Bar -->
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
      <!-- Voice Tone Distribution -->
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

      <!-- Resolutivity Distribution -->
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

    <div class="card" style="padding:16px;margin-bottom:14px">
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

    ${(() => {
      const obs = d.llm_observability || {};
      const totCalls = Number(obs.total_calls || 0);
      const llmCalls = Number(obs.llm_calls || 0);
      const toolCalls = Number(obs.tool_calls || 0);
      const errRate = Number(obs.error_rate_pct || 0);
      const errColor = errRate >= 10 ? '#C2412D' : (errRate > 0 ? '#B45309' : '#15803D');
      const byProv = obs.by_provider || [];
      return `
        <div class="card" style="padding:16px;border-left:4px solid #113933">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:12px">
            <div>
              <h3 style="font-size:13.5px;margin:0;color:#113933;display:flex;align-items:center;gap:6px">${_aiQaIcon('shield', 15)} Observabilidade, Custo &amp; Resiliência de LLM (Telemetria Real)</h3>
              <div style="font-size:11.5px;color:#64748B;margin-top:2px">Retries exponenciais com jitter (429/5xx), fallback automático para Layer 1 offline, tokens reais e custo estimado (US$ 1 = R$ ${Number(obs.usd_brl_rate || 5.8).toFixed(2).replace('.', ',')}).</div>
            </div>
            <button type="button" class="btn btn-sm btn-secondary" style="display:inline-flex;align-items:center;gap:5px;font-weight:700" onclick="downloadAiTelemetryCsv()">
              ${_aiQaIcon('download', 13)} Exportar Telemetria CSV (Power BI)
            </button>
          </div>
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(175px,1fr));gap:10px;margin-bottom:${byProv.length ? '12px' : '0'}">
            <div style="border:1px solid #DCE5E3;border-radius:10px;padding:11px 13px;background:#F8FAFC">
              <small style="color:#64748B;font-weight:700;text-transform:uppercase;font-size:10px">Custo Estimado</small>
              <div style="font-size:20px;font-weight:800;color:#113933;margin:2px 0">US$ ${Number(obs.total_cost_usd || 0).toFixed(4)}</div>
              <small style="color:#475569">R$ ${Number(obs.total_cost_brl || 0).toFixed(3).replace('.', ',')} · ${Number(obs.total_input_tokens || 0).toLocaleString('pt-BR')} in / ${Number(obs.total_output_tokens || 0).toLocaleString('pt-BR')} out</small>
            </div>
            <div style="border:1px solid #DCE5E3;border-radius:10px;padding:11px 13px;background:#F8FAFC">
              <small style="color:#64748B;font-weight:700;text-transform:uppercase;font-size:10px">Latência P95</small>
              <div style="font-size:20px;font-weight:800;color:#1F7A6E;margin:2px 0">${Number(obs.p95_latency_ms || 0).toFixed(0)} ms</div>
              <small style="color:#475569">P50: ${Number(obs.p50_latency_ms || 0).toFixed(0)} ms · Média: ${Number(obs.avg_latency_ms || 0).toFixed(0)} ms</small>
            </div>
            <div style="border:1px solid #DCE5E3;border-radius:10px;padding:11px 13px;background:#F8FAFC">
              <small style="color:#64748B;font-weight:700;text-transform:uppercase;font-size:10px">Taxa de Erro &amp; Fallbacks</small>
              <div style="font-size:20px;font-weight:800;color:${errColor};margin:2px 0">${errRate.toFixed(1).replace('.', ',')}%</div>
              <small style="color:#475569">${Number(obs.total_retries || 0)} retries · ${Number(obs.fallback_count || 0)} fallbacks offline</small>
            </div>
            <div style="border:1px solid #DCE5E3;border-radius:10px;padding:11px 13px;background:#F8FAFC">
              <small style="color:#64748B;font-weight:700;text-transform:uppercase;font-size:10px">Total de Chamadas</small>
              <div style="font-size:20px;font-weight:800;color:#113933;margin:2px 0">${totCalls}</div>
              <small style="color:#475569">${llmCalls} LLM/STT · ${toolCalls} Tools Coach</small>
            </div>
          </div>
          ${byProv.length ? `
            <div style="overflow-x:auto;border:1px solid #E2E8F0;border-radius:8px">
              <table style="width:100%;border-collapse:collapse;font-size:11.5px">
                <thead>
                  <tr style="background:#EEF4F2;color:#113933;text-align:left">
                    <th style="padding:7px 10px">Provedor / Modelo</th>
                    <th style="padding:7px 10px;text-align:right">Chamadas</th>
                    <th style="padding:7px 10px;text-align:right">Tokens</th>
                    <th style="padding:7px 10px;text-align:right">Retries</th>
                    <th style="padding:7px 10px;text-align:right">Erros / FB</th>
                    <th style="padding:7px 10px;text-align:right">Custo (US$)</th>
                    <th style="padding:7px 10px;text-align:right">Lat. Média</th>
                  </tr>
                </thead>
                <tbody>
                  ${byProv.slice(0, 6).map(p => `
                    <tr style="border-top:1px solid #E2E8F0">
                      <td style="padding:6px 10px"><strong>${_aiQaEsc(p.provider)}</strong>${p.model ? ` <span style="color:#64748B">· ${_aiQaEsc(p.model)}</span>` : ''}</td>
                      <td style="padding:6px 10px;text-align:right">${p.calls}</td>
                      <td style="padding:6px 10px;text-align:right">${Number(p.tokens || 0).toLocaleString('pt-BR')}</td>
                      <td style="padding:6px 10px;text-align:right">${p.retries}</td>
                      <td style="padding:6px 10px;text-align:right;color:${(p.errors || p.fallbacks) ? '#C2412D' : '#15803D'}">${p.errors} / ${p.fallbacks}</td>
                      <td style="padding:6px 10px;text-align:right">$${Number(p.cost_usd || 0).toFixed(4)}</td>
                      <td style="padding:6px 10px;text-align:right">${Number(p.avg_latency_ms || 0).toFixed(0)} ms</td>
                    </tr>
                  `).join('')}
                </tbody>
              </table>
            </div>
          ` : `<div style="font-size:11.5px;color:#64748B;margin-top:8px;padding:8px 11px;border-radius:8px;background:#F1F5F9">Chamadas ao vivo de STT, Copiloto, Auto-QA e Coach IA serão registradas automaticamente aqui em <code>llm_telemetry</code>.</div>`}
        </div>
      `;
    })()}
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
            <p style="font-size:12px;color:#64748B;margin:0">Envie <strong>1 gravação de voz/URA</strong> (<code>.wav</code>, <code>.mp3</code>, <code>.ogg</code>, <code>.m4a</code>, <code>.webm</code>) ou <strong>1 documento</strong> (<code>.docx</code>, <code>.md</code>, <code>.pdf</code>, <code>.txt</code>) — ou cole a transcrição abaixo.</p>
          </div>
          <button type="button" class="btn btn-sm btn-secondary" onclick="switchAiQaSubTab('batch')">Ir para Envio em Lote</button>
        </div>

        <div style="margin-bottom:10px;padding:12px;border:1.5px dashed #1F7A6E;border-radius:10px;background:#F0F7F5"
             ondragover="event.preventDefault();this.style.background='#DCECE9'"
             ondragleave="this.style.background='#F0F7F5'"
             ondrop="event.preventDefault();this.style.background='#F0F7F5';onAiQaIndDrop(event)">
          <label style="display:block;font-size:10.5px;font-weight:800;color:#113933;margin-bottom:6px;text-transform:uppercase">Arquivo de Áudio / URA ou Documento (1 arquivo)</label>
          <input id="aiQaIndFile" type="file" accept=".wav,.mp3,.ogg,.m4a,.webm,.txt,.md,.json,.docx,.pdf" onchange="onAiQaIndFileChange(this)" style="width:100%;font-size:12px">
          ${aiQaState.individualPreviewName ? `<div style="margin-top:7px;font-size:11.5px;color:#113933;font-weight:700">Selecionado: ${_aiQaEsc(aiQaState.individualPreviewName)}</div>` : ''}
          ${hasPrev ? `<audio controls src="${_aiQaEsc(aiQaState.individualPreviewUrl)}" style="width:100%;height:34px;margin-top:8px"></audio>` : ''}
        </div>

        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:8px;margin-bottom:10px">
          <div>
            <label style="display:block;font-size:10.5px;font-weight:700;color:#475569;margin-bottom:3px">MATRÍCULA OPERADOR</label>
            <input id="aiQaIndEmp" type="text" value="AG001" placeholder="Ex.: AG001" style="width:100%;padding:7px 9px;border:1px solid #CBD5E1;border-radius:8px;font-size:12px">
          </div>
          <div>
            <label style="display:block;font-size:10.5px;font-weight:700;color:#475569;margin-bottom:3px">CANAL</label>
            <select id="aiQaIndChannel" style="width:100%;padding:7px 9px;border:1px solid #CBD5E1;border-radius:8px;font-size:12px">
              <option value="Voz">Voz</option>
              <option value="URA / Simulação">URA / Simulação</option>
              <option value="WhatsApp">WhatsApp</option>
              <option value="Chat">Chat</option>
            </select>
          </div>
          <div>
            <label style="display:block;font-size:10.5px;font-weight:700;color:#475569;margin-bottom:3px">PROTOCOLO (OPCIONAL)</label>
            <input id="aiQaIndProtocol" type="text" placeholder="Auto se vazio" style="width:100%;padding:7px 9px;border:1px solid #CBD5E1;border-radius:8px;font-size:12px">
          </div>
        </div>

        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:8px;margin-bottom:10px">
          <div>
            <label style="display:block;font-size:10.5px;font-weight:700;color:#475569;margin-bottom:3px">PRODUTO / PLANO</label>
            <input id="aiQaIndProd" type="text" value="Cajuí Fibra 600 Mega" style="width:100%;padding:7px 9px;border:1px solid #CBD5E1;border-radius:8px;font-size:12px">
          </div>
          <div>
            <label style="display:block;font-size:10.5px;font-weight:700;color:#475569;margin-bottom:3px">MOTIVO / CONTEXTO</label>
            <input id="aiQaIndMotif" type="text" value="Simulação URA / Suporte Técnico" style="width:100%;padding:7px 9px;border:1px solid #CBD5E1;border-radius:8px;font-size:12px">
          </div>
        </div>

        <div style="margin-bottom:12px">
          <label style="display:block;font-size:10.5px;font-weight:700;color:#475569;margin-bottom:3px">OU COLE A TRANSCRIÇÃO / ROTEIRO DE URA (OPCIONAL)</label>
          <textarea id="aiQaIndTranscript" rows="4" placeholder="[00:02] Atendente: Atendimento Cajuí, bom dia! Em que posso te ajudar hoje?" style="width:100%;padding:8px 10px;border:1px solid #CBD5E1;border-radius:8px;font-size:12px;font-family:inherit"></textarea>
        </div>

        <button type="button" class="btn btn-primary btn-sm" style="width:100%;justify-content:center;padding:10px 14px;font-weight:800" onclick="submitAiQaIndividual()" ${aiQaState.individualBusy ? 'disabled' : ''}>
          ${aiQaState.individualBusy ? 'Analisando gravação com Cajuí IA...' : 'Avaliar Gravação Individual com IA'}
        </button>

        ${aiQaState.individualError ? `<div style="margin-top:10px;padding:10px 12px;border-radius:8px;background:#FEE2E2;color:#991B1B;border:1px solid #FCA5A5;font-size:12px;font-weight:600">${_aiQaEsc(aiQaState.individualError)}</div>` : ''}
      </div>

      <div class="card" style="padding:18px;border-top:4px solid #113933;display:flex;flex-direction:column;justify-content:center">
        ${res ? `
          <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px;flex-wrap:wrap;margin-bottom:10px">
            <div>
              <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
                <span style="font-size:11px;font-weight:700;color:#1F7A6E;text-transform:uppercase">${_aiQaEsc(res.audit_id)}</span>
                ${_aiQaScorePill(res.ai_score, res.ai_ncg_code, res.semaphore_bucket)}
              </div>
              <h3 style="margin:5px 0 0;color:#113933;font-size:15px">${_aiQaEsc(res.agent_name)} · ${_aiQaEsc(res.motif)}</h3>
              <div style="font-size:11.5px;color:#64748B">Arquivo: ${_aiQaEsc(res.source_filename || res.submotif || 'Gravação')} · Protocolo ${_aiQaEsc(res.protocol)}</div>
            </div>
            <div style="display:flex;gap:7px;flex-wrap:wrap">
              <button type="button" class="btn btn-sm btn-secondary" onclick="openAiQaReportHtml('${_aiQaEsc(res.audit_id)}')">${_aiQaIcon('external', 13)} Abrir Relatório</button>
              <button type="button" class="btn btn-sm btn-primary" onclick="downloadAiQaReportPdf('${_aiQaEsc(res.audit_id)}')">${_aiQaIcon('download', 13)} Baixar Relatório PDF</button>
            </div>
          </div>
          ${renderAiQaVisualReportInline(res)}
        ` : `
          <div style="text-align:center;padding:28px 14px;color:#64748B">
            <div style="display:inline-flex;padding:12px;border-radius:999px;background:#ECF7F5;color:#1F7A6E;margin-bottom:10px">${_aiQaIcon('sparkle', 24)}</div>
            <h4 style="margin:0 0 6px;color:#113933;font-size:14.5px">Relatório Visual da Cajuí IA</h4>
            <p style="font-size:12px;max-width:340px;margin:0 auto;line-height:1.5">
              Ao enviar 1 gravação ou documento ao lado, exibiremos imediatamente aqui a <strong>NOTA IA (0–100)</strong>, o <strong>Tom de Voz</strong> (sorriso, calma, sarcasmo, rispidez), os <strong>7 blocos analíticos</strong>, a transcrição protegida (LGPD) e o botão de <strong>PDF individual</strong>.
            </p>
          </div>
        `}
      </div>
    </div>
  `;
}

function renderAiQaBatchTab(d) {
  const qFiles = aiQaState.batchSelectedFiles || [];
  const results = aiQaState.batchResults || [];
  const rTotal = results.length;
  const rGrn = results.filter(x => x.semaphore_bucket === 'green_auto').length;
  const rYel = results.filter(x => x.semaphore_bucket === 'yellow_review').length;
  const rRed = results.filter(x => x.semaphore_bucket === 'red_critical').length;
  const rAvg = rTotal ? (results.reduce((a, b) => a + Number(b.ai_score || 0), 0) / rTotal).toFixed(1) : '0.0';

  return `
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(310px,1fr));gap:14px;margin-bottom:14px">
      <!-- CARD 1: MULTIPLE AUDIO / DOC RECORDINGS -->
      <div class="card" style="padding:18px;border-top:4px solid #D97706">
        <h3 style="font-size:15px;color:#113933;margin:0 0 4px;display:flex;align-items:center;gap:7px">${_aiQaIcon('layers', 16)} 1. Inserir Múltiplas Gravações em Lote (Áudios &amp; Docs)</h3>
        <p style="font-size:12px;color:#64748B;margin:0 0 12px">Selecione <strong>várias gravações de uma vez</strong> (<code>.wav</code>, <code>.mp3</code>, <code>.ogg</code>, <code>.m4a</code>, <code>.webm</code>) ou documentos (<code>.docx</code>, <code>.md</code>, <code>.pdf</code>, <code>.txt</code>). Se o nome do arquivo contiver matrícula (ex.: <code>AG001</code>) ou protocolo, a IA extrai automaticamente.</p>

        <div style="margin-bottom:10px;padding:12px;border:1.5px dashed #D97706;border-radius:10px;background:#FFFBEB"
             ondragover="event.preventDefault();this.style.background='#FEF3C7'"
             ondragleave="this.style.background='#FFFBEB'"
             ondrop="event.preventDefault();this.style.background='#FFFBEB';onAiQaBatchFilesSelected(event.dataTransfer.files)">
          <label style="display:block;font-size:10.5px;font-weight:800;color:#92400E;margin-bottom:6px;text-transform:uppercase">Arraste ou Selecione Múltiplos Arquivos</label>
          <input id="aiQaBatchAudioFiles" type="file" multiple accept=".wav,.mp3,.ogg,.m4a,.webm,.txt,.md,.json,.docx,.pdf" onchange="onAiQaBatchFilesSelected(this.files)" style="width:100%;font-size:12px">
          ${qFiles.length > 0 ? `
            <div style="margin-top:9px">
              <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:5px">
                <strong style="font-size:11.5px;color:#92400E">${qFiles.length} arquivo(s) na fila de envio</strong>
                <button type="button" class="btn btn-sm btn-secondary" style="padding:3px 8px;font-size:10.5px" onclick="clearAiQaBatchQueue()">Limpar seleção</button>
              </div>
              <div style="max-height:145px;overflow:auto;display:flex;flex-direction:column;gap:4px">
                ${qFiles.map(f => {
                  const ext = String(f.name || '').split('.').pop().toUpperCase();
                  return `
                    <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;padding:4px 8px;border-radius:6px;background:#FFFFFF;border:1px solid #FDE68A;font-size:11px">
                      <span style="display:flex;align-items:center;gap:6px;min-width:0;overflow:hidden">
                        <span style="padding:1px 5px;border-radius:4px;background:#113933;color:#fff;font-size:9.5px;font-weight:700;flex-shrink:0">${_aiQaEsc(ext)}</span>
                        <span style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:#1E293B;font-weight:600">${_aiQaEsc(f.name)}</span>
                      </span>
                      <span style="color:#64748B;white-space:nowrap;flex-shrink:0">${_aiQaFmtBytes(f.size)}</span>
                    </div>
                  `;
                }).join('')}
              </div>
            </div>
          ` : `<div style="margin-top:6px;font-size:11px;color:#92400E">Dica: segure Ctrl/Shift para escolher 2, 5, 10 ou mais gravações de uma vez.</div>`}
        </div>

        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px;margin-bottom:10px">
          <div>
            <label style="display:block;font-size:10.5px;font-weight:700;color:#475569;margin-bottom:3px">MATRÍCULA PADRÃO</label>
            <input id="aiQaBatchEmp" type="text" value="AG001" placeholder="Ex.: AG001" style="width:100%;padding:7px 9px;border:1px solid #CBD5E1;border-radius:8px;font-size:12px">
          </div>
          <div>
            <label style="display:block;font-size:10.5px;font-weight:700;color:#475569;margin-bottom:3px">PRODUTO PADRÃO</label>
            <input id="aiQaBatchProd" type="text" value="Cajuí Fibra 600 Mega" style="width:100%;padding:7px 9px;border:1px solid #CBD5E1;border-radius:8px;font-size:12px">
          </div>
        </div>
        <div style="margin-bottom:12px">
          <label style="display:block;font-size:10.5px;font-weight:700;color:#475569;margin-bottom:3px">MOTIVO PADRÃO</label>
          <input id="aiQaBatchMotif" type="text" value="Lote de Gravações / Simulação URA" style="width:100%;padding:7px 9px;border:1px solid #CBD5E1;border-radius:8px;font-size:12px">
        </div>

        <button type="button" class="btn btn-sm" style="width:100%;justify-content:center;padding:10px 14px;background:#D97706;color:#FFFFFF;font-weight:800" onclick="submitAiQaBatchFiles()" ${aiQaState.batchBusy ? 'disabled' : ''}>
          ${aiQaState.batchBusy ? 'Processando lote de gravações...' : 'Avaliar Todas as Gravações em Lote com IA'}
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
          <p style="font-size:12px;color:#64748B;margin:0 0 12px">Suba uma planilha <strong>.xlsx</strong> ou <strong>.csv</strong> contendo dezenas ou centenas de atendimentos. Cada linha gera uma monitoria individual completa com <strong>nota (0–100)</strong>, semáforo 80/20, tom de voz, 7 blocos e PDF individual.</p>
          <div style="padding:11px 13px;border-radius:9px;background:#F5F7F6;border:1px solid #DCE5E3;font-size:11.5px;color:#334155;margin-bottom:12px">
            <strong>Colunas aceitas:</strong> <code>protocolo</code>, <code>matricula</code>, <code>operador</code>, <code>canal</code>, <code>produto</code>, <code>motivo</code>, <code>cliente</code>, <code>data</code>, <code>hora</code>, <code>transcricao</code> (obrigatória).
          </div>
          <button type="button" class="btn btn-secondary btn-sm" style="margin-bottom:12px;display:inline-flex;align-items:center;gap:5px" onclick="downloadAiQaTemplate()">
            ${_aiQaIcon('download', 14)} Baixar Planilha Modelo (.xlsx)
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
      <div class="card" style="padding:16px;border:1.5px solid #1F7A6E">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:12px">
          <div>
            <h3 style="margin:0;color:#113933;font-size:15px">Resultado Consolidado do Lote (${rTotal} monitoria(s))</h3>
            <div style="font-size:11.5px;color:#64748B">Clique em "Abrir" em qualquer linha para ver o relatório visual completo ou baixe o PDF individual.</div>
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

        <div style="overflow-x:auto">
          <table style="width:100%;font-size:11.5px">
            <thead><tr><th>Arquivo / ID</th><th>Operador</th><th>Tom de Voz</th><th>Resolutividade</th><th>Semáforo</th><th>Nota IA</th><th>Relatório</th></tr></thead>
            <tbody>
              ${results.map(res => {
                const tm = _aiQaToneMeta(res.tone_label);
                const sm = _aiQaSemMeta(res.semaphore_bucket);
                const isOpen = aiQaState.batchExpandedId === res.audit_id;
                return `
                  <tr>
                    <td><strong>${_aiQaEsc(res.source_filename || res.submotif || res.audit_id)}</strong><br><small style="color:#64748B">${_aiQaEsc(res.audit_id)} · Prot. ${_aiQaEsc(res.protocol)}</small></td>
                    <td>${_aiQaEsc(res.agent_name)}<br><small style="color:#64748B">${_aiQaEsc(res.agent_employee_id)} · ${_aiQaEsc(res.motif)}</small></td>
                    <td><span style="padding:2px 7px;border-radius:999px;background:${tm.bg};color:${tm.fg};font-weight:700;font-size:10.5px">${_aiQaEsc(res.tone_label || '—')}</span></td>
                    <td>${_aiQaEsc(res.resolution_status || '—')}</td>
                    <td><span style="padding:2px 7px;border-radius:999px;background:${sm.bg};color:${sm.color};font-weight:700;font-size:10.5px">${_aiQaEsc(sm.short)}</span></td>
                    <td>${_aiQaScorePill(res.ai_score, res.ai_ncg_code, res.semaphore_bucket)}</td>
                    <td style="white-space:nowrap">
                      <button type="button" class="btn btn-sm btn-secondary" onclick="toggleAiQaBatchExpand('${_aiQaEsc(res.audit_id)}')">${isOpen ? 'Fechar' : 'Abrir'}</button>
                      <button type="button" class="btn btn-sm btn-secondary" onclick="openAiQaReportHtml('${_aiQaEsc(res.audit_id)}')">HTML</button>
                      <button type="button" class="btn btn-sm btn-primary" onclick="downloadAiQaReportPdf('${_aiQaEsc(res.audit_id)}')">PDF</button>
                    </td>
                  </tr>
                  ${isOpen ? `<tr><td colspan="7" style="background:#F8FAFC;padding:12px">${renderAiQaVisualReportInline(res)}</td></tr>` : ''}
                `;
              }).join('')}
            </tbody>
          </table>
        </div>
      </div>
    ` : ''}
  `;
}

function toggleAiQaBatchExpand(auditId) {
  aiQaState.batchExpandedId = aiQaState.batchExpandedId === auditId ? '' : auditId;
  renderAiQaView(true);
}

function onAiQaIndFileChange(input) {
  const f = input?.files?.[0] || null;
  _setAiQaIndDraftFile(f);
}

function onAiQaIndDrop(ev) {
  const f = ev?.dataTransfer?.files?.[0] || null;
  _setAiQaIndDraftFile(f);
}

function _setAiQaIndDraftFile(f) {
  if (aiQaState.individualPreviewUrl) {
    try { URL.revokeObjectURL(aiQaState.individualPreviewUrl); } catch {}
  }
  aiQaState.individualDraftFile = f;
  aiQaState.individualPreviewName = f ? `${f.name} (${_aiQaFmtBytes(f.size)})` : '';
  const isAudio = f && /\.(wav|mp3|ogg|m4a|webm)$/i.test(f.name);
  aiQaState.individualPreviewUrl = isAudio ? URL.createObjectURL(f) : '';
  renderAiQaView(true);
}

function onAiQaBatchFilesSelected(fileList) {
  const arr = Array.from(fileList || []);
  if (!arr.length) return;
  aiQaState.batchSelectedFiles = arr;
  aiQaState.batchError = '';
  renderAiQaView(true);
}

function clearAiQaBatchQueue() {
  aiQaState.batchSelectedFiles = [];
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
  const emp = (document.getElementById('aiQaIndEmp')?.value || 'AG001').trim();
  const chan = (document.getElementById('aiQaIndChannel')?.value || 'Voz').trim();
  const proto = (document.getElementById('aiQaIndProtocol')?.value || '').trim();
  const prod = (document.getElementById('aiQaIndProd')?.value || 'Cajuí Fibra 600 Mega').trim();
  const motif = (document.getElementById('aiQaIndMotif')?.value || 'Simulação URA').trim();
  const trOverride = (document.getElementById('aiQaIndTranscript')?.value || '').trim();

  if (!f && !trOverride) {
    aiQaState.individualError = 'Selecione 1 arquivo de áudio/documento (.wav, .mp3, .docx, .md, .pdf, .txt) ou cole a transcrição.';
    renderAiQaView(true);
    return;
  }
  if (f && f.size > 25 * 1024 * 1024) {
    aiQaState.individualError = `Arquivo muito grande (${_aiQaFmtBytes(f.size)}). Limite máximo: 25 MB por gravação (comprima para .mp3/.ogg se necessário).`;
    renderAiQaView(true);
    return;
  }

  aiQaState.individualBusy = true;
  aiQaState.individualError = '';
  renderAiQaView(true);
  try {
    const payloadFile = f
      ? {
          filename: f.name,
          content_base64: await _readFileAsBase64(f),
          agent_employee_id: emp,
          channel: chan,
          protocol: proto,
          product: prod,
          motif,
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
        };
    const resp = await apiRequest('/api/ai-qa/submit-batch', {
      method: 'POST',
      body: JSON.stringify({ files: [payloadFile], agent_employee_id: emp, channel: chan, product: prod, motif }),
    });
    aiQaState.individualResult = (resp.audits || [])[0] || null;
    if ((resp.errors || []).length) {
      aiQaState.individualError = resp.errors.map(e => `${e.filename}: ${e.error}`).join(' | ');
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
  const files = (aiQaState.batchSelectedFiles && aiQaState.batchSelectedFiles.length)
    ? aiQaState.batchSelectedFiles
    : Array.from(inputEl?.files || []);
  const emp = (document.getElementById('aiQaBatchEmp')?.value || 'AG001').trim();
  const prod = (document.getElementById('aiQaBatchProd')?.value || 'Cajuí Fibra 600 Mega').trim();
  const motif = (document.getElementById('aiQaBatchMotif')?.value || 'Lote de Gravações / Simulação URA').trim();

  if (!files.length) {
    aiQaState.batchError = 'Selecione ao menos 1 gravação ou documento para enviar em lote.';
    renderAiQaView(true);
    return;
  }

  aiQaState.batchBusy = true;
  aiQaState.batchError = '';
  aiQaState.batchResults = [];
  aiQaState.batchProgressPct = 5;
  aiQaState.batchProgressText = `Preparando ${files.length} arquivo(s)...`;
  renderAiQaView(true);

  const collected = [];
  const errs = [];
  try {
    // Upload 1-by-1 sequentially so large multi-WAV batches never hit body-size or timeout limits
    for (let i = 0; i < files.length; i++) {
      const f = files[i];
      aiQaState.batchProgressText = `Avaliando gravação ${i + 1} de ${files.length}: ${f.name}`;
      aiQaState.batchProgressPct = Math.max(8, Math.round((i / files.length) * 100));
      renderAiQaView(true);
      try {
        if (f.size > 25 * 1024 * 1024) {
          errs.push({ filename: f.name, error: `Excede o limite de 25 MB (${_aiQaFmtBytes(f.size)}).` });
          continue;
        }
        const b64 = await _readFileAsBase64(f);
        const resp = await apiRequest('/api/ai-qa/submit-batch', {
          method: 'POST',
          body: JSON.stringify({
            files: [{ filename: f.name, content_base64: b64, product: prod, motif }],
            agent_employee_id: emp,
            product: prod,
            motif,
          }),
        });
        if (Array.isArray(resp.audits)) collected.push(...resp.audits);
        if (Array.isArray(resp.errors)) errs.push(...resp.errors);
      } catch (fileErr) {
        errs.push({ filename: f.name, error: fileErr.message });
      }
      aiQaState.batchResults = [...collected];
    }
    aiQaState.batchProgressPct = 100;
    aiQaState.batchSelectedFiles = [];
    aiQaState.lastBatchMsg = `Lote concluído: ${collected.length} gravação(ões) avaliada(s) com nota, tom de voz e PDF individual.`;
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
    ['tom_de_voz', 'Tom de Voz & Prosódia', 'mic'],
    ['conducao', 'Condução', 'chat'],
    ['processos', 'Processos & Conformidade', 'list'],
    ['experiencia', 'Experiência do Cliente', 'star'],
    ['inteligencia_negocio', 'Inteligência de Negócio', 'chart'],
    ['resolutividade', 'Resolutividade', 'check'],
  ];
  const maskedTr = r.masked_transcript || r.transcript || '';

  return `
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px;margin-bottom:12px">
      <div style="padding:8px 10px;border-radius:8px;background:${tm.bg};border:1px solid #CBD5E1">
        <div style="font-size:10px;font-weight:700;color:#475569;text-transform:uppercase">Tom de Voz</div>
        <div style="font-size:12px;font-weight:800;color:${tm.fg}">${_aiQaEsc(r.tone_label || 'Calmo & Empático')}</div>
        <div style="font-size:10px;color:#475569">Score ${Number(r.tone_score || 0).toFixed(0)}/100</div>
      </div>
      <div style="padding:8px 10px;border-radius:8px;background:#F5F7F6;border:1px solid #DCE5E3">
        <div style="font-size:10px;font-weight:700;color:#475569;text-transform:uppercase">Sorriso na Voz</div>
        <div style="font-size:16px;font-weight:800;color:#113933">${Number(r.smile_in_voice_pct || 0).toFixed(0)}%</div>
        <div style="font-size:10px;color:#64748B">Calma: ${Number(r.calmness_score || 0).toFixed(0)}</div>
      </div>
      <div style="padding:8px 10px;border-radius:8px;background:#F5F7F6;border:1px solid #DCE5E3">
        <div style="font-size:10px;font-weight:700;color:#475569;text-transform:uppercase">Sarcasmo / Rispidez</div>
        <div style="font-size:15px;font-weight:800;color:${(Number(r.sarcasm_risk_pct||0) >= 40 || Number(r.rudeness_risk_pct||0) >= 40) ? '#C2412D' : '#15803D'}">${Number(r.sarcasm_risk_pct || 0).toFixed(0)}% / ${Number(r.rudeness_risk_pct || 0).toFixed(0)}%</div>
        <div style="font-size:10px;color:#64748B">Risco vocal</div>
      </div>
      <div style="padding:8px 10px;border-radius:8px;background:#F5F7F6;border:1px solid #DCE5E3">
        <div style="font-size:10px;font-weight:700;color:#475569;text-transform:uppercase">Duração / Silêncio</div>
        <div style="font-size:14px;font-weight:800;color:#113933">${_aiQaEsc(durTxt)} / ${_aiQaEsc(silTxt)}</div>
        <div style="font-size:10px;color:#64748B">${Number(r.silence_pct || 0).toFixed(1)}% · Abertura ${Number(r.opening_sec || 0).toFixed(1)}s</div>
      </div>
      <div style="padding:8px 10px;border-radius:8px;background:#F5F7F6;border:1px solid #DCE5E3">
        <div style="font-size:10px;font-weight:700;color:#475569;text-transform:uppercase">Resolutividade</div>
        <div style="font-size:11.5px;font-weight:800;color:#113933">${_aiQaEsc(r.resolution_status || '—')}</div>
        <div style="font-size:10px;color:#64748B">Índice ${Number(r.resolution_score || 0).toFixed(0)}/100</div>
      </div>
      <div style="padding:8px 10px;border-radius:8px;background:${sem.bg};border:1px solid ${sem.bd}">
        <div style="font-size:10px;font-weight:700;color:#475569;text-transform:uppercase">Nota IA</div>
        <div style="font-size:17px;font-weight:800;color:${sem.color}">${Number(r.ai_score || 0).toFixed(0)}</div>
        <div style="font-size:10px;color:${sem.color};font-weight:700">${_aiQaEsc(r.ai_ncg_code || 'Sem NCG')}</div>
      </div>
    </div>

    ${r.has_wav && r.media_url ? `<audio controls preload="none" src="${_aiQaEsc(r.media_url)}" style="width:100%;height:34px;margin-bottom:10px"></audio>` : ''}

    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:8px;margin-bottom:10px">
      ${blockDefs.map(([k, lbl, ico]) => `
        <div style="display:flex;gap:8px;padding:9px 11px;border-radius:9px;background:${k === 'tom_de_voz' ? '#ECF7F5' : '#F8FAFC'};border:1px solid ${k === 'tom_de_voz' ? '#8FCAC2' : '#DCE5E3'}">
          <div style="color:#1F7A6E;margin-top:2px">${_aiQaIcon(ico, 15)}</div>
          <div>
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

function renderAiQaWavLibraryTab(d) {
  const wavs = d.wav_library || [];
  return `
    <div class="card" style="padding:14px">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;flex-wrap:wrap;gap:8px">
        <h3 style="font-size:14px;margin:0;color:#113933">Biblioteca de ${wavs.length} Gravações .wav (DSP Acústico Real)</h3>
        <button type="button" class="btn btn-sm btn-secondary" onclick="downloadAiQaExcel()">${_aiQaIcon('download', 13)} Exportar Diagnóstico Excel</button>
      </div>
      <div style="overflow-x:auto">
        <table style="width:100%;font-size:11.5px">
          <thead><tr><th>ID / Protocolo</th><th>Operador</th><th>Tom de Voz</th><th>Silêncio</th><th>Resolutividade</th><th>Nota</th><th>Player</th><th>Relatório</th></tr></thead>
          <tbody>
            ${wavs.map(w => {
              const tm = _aiQaToneMeta(w.tone_label);
              return `
                <tr>
                  <td><strong>${_aiQaEsc(w.audit_id)}</strong><br><small style="color:#64748B">${_aiQaEsc(w.protocol)}</small></td>
                  <td>${_aiQaEsc(w.agent_name)}<br><small style="color:#64748B">${_aiQaEsc(w.motif)}</small></td>
                  <td><span style="padding:2px 7px;border-radius:999px;background:${tm.bg};color:${tm.fg};font-weight:700;font-size:10.5px">${_aiQaEsc(w.tone_label || '—')}</span></td>
                  <td>${_aiQaFmtSec(w.silence_sec)}<br><small style="color:#64748B">${Number(w.silence_pct||0).toFixed(1)}%</small></td>
                  <td>${_aiQaEsc(w.resolution_status || '—')}</td>
                  <td>${_aiQaScorePill(w.ai_score, w.ai_ncg_code, w.semaphore_bucket)}</td>
                  <td><audio controls preload="none" src="${_aiQaEsc(w.media_url)}" style="height:28px;width:180px"></audio></td>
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
