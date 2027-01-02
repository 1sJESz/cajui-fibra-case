/* ==================== MONITORIA POR IA (CAJUI VOICE IA · 80% IA · 20% HUMANA) ==================== */
const aiQaState = {
  subTab: 'overview',
  data: null,
  loading: false,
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
  uploadBusy: false,
  uploadResult: null,
  uploadError: '',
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

function _aiQaSemMeta(bucket) {
  if (bucket === 'red_critical') return { label: 'Vermelho · Crítico / NCG', color: '#C2412D', bg: '#FEE2E2', bd: '#FCA5A5' };
  if (bucket === 'yellow_review') return { label: 'Amarelo · Revisão Rápida', color: '#B45309', bg: '#FEF3C7', bd: '#FCD34D' };
  return { label: 'Verde · Auto-Aprovada IA', color: '#15803D', bg: '#DCFCE7', bd: '#86EFAC' };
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
  qs.set('limit', '120');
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

  const d = aiQaState.data || { summary: {}, msa: {}, pillar_impact_pp: [], backlog_lss: [], by_scorecard: [], by_channel: [], by_tone: [], by_resolution: [], facets: {}, items: [], wav_library: [] };
  const s = d.summary || {};
  const sem = s.semaphore || {};
  const hyb = s.hybrid_80_20 || { auto_ia_count: sem.green_auto || 0, auto_ia_pct: 78.3, human_review_count: (sem.red_critical || 0) + (sem.yellow_review || 0), human_review_pct: 21.7 };
  const msa = d.msa || {};

  const subTabs = [
    ['overview', `Visão Geral & 80/20 (${s.total_audited || 0})`],
    ['upload', '+ Submeter Áudios / Docs / Lote'],
    ['queue', `Fila de Revisão Humana (${hyb.human_review_count})`],
    ['wavs', `Biblioteca (${s.wav_count || 60} Áudios .wav)`],
    ['msa', `MSA Kappa (${Number(msa.cohen_kappa || 0).toFixed(2)}) & Backlog`],
  ];

  const headerHtml = `
    <div class="card" style="background:linear-gradient(125deg,#0E2F2A 0%,#113933 52%,#1F7A6E 100%);color:#fff;border:0;margin-bottom:14px">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:14px;flex-wrap:wrap">
        <div>
          <span style="display:inline-flex;align-items:center;gap:6px;padding:4px 11px;border-radius:999px;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.22);font-size:10.5px;font-weight:700;letter-spacing:.07em;text-transform:uppercase">
            ${_aiQaIcon('mic', 12)} Cajuí Voice IA · Monitoria Híbrida (${hyb.auto_ia_pct}% IA · ${hyb.human_review_pct}% Humana)
          </span>
          <h2 style="font-size:22px;font-weight:800;color:#fff;margin:8px 0 4px;letter-spacing:-.02em">Monitoria por IA · Tom de Voz, Resolutividade &amp; 100% Cobertura</h2>
          <p style="font-size:12.5px;color:#D8EFEA;max-width:760px;margin:0;line-height:1.45">
            Envie simulações de URA, gravações (.wav/.mp3), documentos (.docx/.md/.pdf) ou planilhas em lote (.xlsx/.csv). A Cajuí IA atribui nota (0–100), avalia tom de voz e resolutividade e gera relatório visual individual em PDF e diagnóstico completo em Excel.
          </p>
        </div>
        <div style="display:flex;gap:7px;flex-wrap:wrap;align-items:center">
          <button type="button" class="btn btn-sm" style="background:#FFFFFF;color:#113933;font-weight:800;display:inline-flex;align-items:center;gap:5px" onclick="switchAiQaSubTab('upload')">
            ${_aiQaIcon('upload', 14)} + Submeter Áudios / Docs / Lote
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

    <div style="display:flex;gap:7px;flex-wrap:wrap;margin-bottom:14px">
      ${subTabs.map(([id, lbl]) => `
        <button type="button" class="btn btn-sm ${aiQaState.subTab === id ? 'btn-primary' : 'btn-secondary'}" onclick="switchAiQaSubTab('${id}')">${_aiQaEsc(lbl)}</button>
      `).join('')}
    </div>
  `;

  let bodyHtml = '';
  if (aiQaState.subTab === 'overview') bodyHtml = renderAiQaOverviewTab(d);
  else if (aiQaState.subTab === 'upload') bodyHtml = renderAiQaUploadTab(d);
  else if (aiQaState.subTab === 'queue') bodyHtml = renderAiQaQueueTab(d);
  else if (aiQaState.subTab === 'wavs') bodyHtml = renderAiQaWavLibraryTab(d);
  else bodyHtml = renderAiQaMsaTab(d);

  container.innerHTML = headerHtml + bodyHtml;
  if (preserveScroll) requestAnimationFrame(() => window.scrollTo(0, prevY));
}

function switchAiQaSubTab(tab) {
  aiQaState.subTab = tab;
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
    <!-- 80/20 Hybrid Governance Bar -->
    <div class="card" style="margin-bottom:14px;padding:15px 18px">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:8px">
        <div>
          <strong style="color:#113933;font-size:13.5px">Governança Híbrida · Trilha 80% Autônoma IA × 20% Revisão Humana</strong>
          <div style="font-size:11.5px;color:#64748B">100% dos desvios críticos (NCG, sarcasmo e rispidez) são roteados automaticamente para a fila humana.</div>
        </div>
        <div style="display:flex;gap:10px;font-size:11.5px;font-weight:700">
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

    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:14px;margin-bottom:14px">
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

    <div class="card" style="padding:16px">
      <h3 style="font-size:13.5px;margin:0 0 10px;color:#113933;display:flex;align-items:center;gap:6px">${_aiQaIcon('chart', 15)} Roteamento Automático por Ficha Oficial (12 Fichas)</h3>
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px">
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

function renderAiQaUploadTab(d) {
  const results = Array.isArray(aiQaState.uploadResults) ? aiQaState.uploadResults : (aiQaState.uploadResult ? [aiQaState.uploadResult] : []);
  return `
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:14px;margin-bottom:14px">
      <!-- PANEL 1: URA / AUDIOS / DOCS (SINGLE OR MULTIPLE) -->
      <div class="card" style="padding:18px;border-top:4px solid #1F7A6E">
        <h3 style="font-size:15px;color:#113933;margin:0 0 4px;display:flex;align-items:center;gap:7px">${_aiQaIcon('mic', 16)} 1. Simulações de URA, Áudios &amp; Documentos</h3>
        <p style="font-size:12px;color:#64748B;margin:0 0 12px">Envie <strong>1 ou vários arquivos de uma vez</strong>: <code>.wav</code>, <code>.mp3</code>, <code>.ogg</code>, <code>.m4a</code>, <code>.webm</code>, <code>.docx</code>, <code>.md</code>, <code>.pdf</code> ou <code>.txt</code>. A Cajuí IA sintetiza cada contato com <strong>nota (0–100)</strong>, tom de voz, resolutividade e PDF individual.</p>

        <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:10px">
          <div>
            <label style="display:block;font-size:10.5px;font-weight:700;color:#475569;margin-bottom:3px">MATRÍCULA OPERADOR</label>
            <input id="aiQaUploadEmp" type="text" value="AG001" placeholder="Ex.: AG001" style="width:100%;padding:7px 9px;border:1px solid #CBD5E1;border-radius:8px;font-size:12px">
          </div>
          <div>
            <label style="display:block;font-size:10.5px;font-weight:700;color:#475569;margin-bottom:3px">PRODUTO / PLANO</label>
            <input id="aiQaUploadProd" type="text" value="Cajuí Fibra 600 Mega" style="width:100%;padding:7px 9px;border:1px solid #CBD5E1;border-radius:8px;font-size:12px">
          </div>
        </div>
        <div style="margin-bottom:10px">
          <label style="display:block;font-size:10.5px;font-weight:700;color:#475569;margin-bottom:3px">MOTIVO / CONTEXTO (OPCIONAL)</label>
          <input id="aiQaUploadMotif" type="text" value="Simulação URA / Suporte Técnico" style="width:100%;padding:7px 9px;border:1px solid #CBD5E1;border-radius:8px;font-size:12px">
        </div>
        <div style="margin-bottom:10px">
          <label style="display:block;font-size:10.5px;font-weight:700;color:#475569;margin-bottom:3px">ARQUIVOS (SELECIONE 1 OU MÚLTIPLOS)</label>
          <input id="aiQaUploadFile" type="file" multiple accept=".wav,.mp3,.ogg,.m4a,.webm,.txt,.md,.json,.docx,.pdf" style="width:100%;font-size:12px;padding:9px;border:1.5px dashed #1F7A6E;border-radius:9px;background:#F0F7F5">
        </div>
        <div style="margin-bottom:12px">
          <label style="display:block;font-size:10.5px;font-weight:700;color:#475569;margin-bottom:3px">OU COLE UMA TRANSCRIÇÃO / ROTEIRO DE URA</label>
          <textarea id="aiQaUploadTranscript" rows="3" placeholder="[00:02] Atendente: Atendimento Cajuí, bom dia! Em que posso te ajudar hoje?" style="width:100%;padding:8px 10px;border:1px solid #CBD5E1;border-radius:8px;font-size:12px;font-family:inherit"></textarea>
        </div>
        <button type="button" class="btn btn-primary btn-sm" style="width:100%;justify-content:center" onclick="submitAiQaAudioUpload()" ${aiQaState.uploadBusy ? 'disabled' : ''}>
          ${aiQaState.uploadBusy ? 'Sintetizando e avaliando com Cajuí IA...' : 'Sintetizar &amp; Avaliar com Cajuí IA'}
        </button>
      </div>

      <!-- PANEL 2: BATCH SPREADSHEET (.XLSX / .CSV) -->
      <div class="card" style="padding:18px;border-top:4px solid #113933;display:flex;flex-direction:column;justify-content:space-between">
        <div>
          <h3 style="font-size:15px;color:#113933;margin:0 0 4px;display:flex;align-items:center;gap:7px">${_aiQaIcon('list', 16)} 2. Submissão em Lote via Excel / CSV</h3>
          <p style="font-size:12px;color:#64748B;margin:0 0 12px">Suba uma planilha <strong>.xlsx</strong> ou <strong>.csv</strong> contendo dezenas ou centenas de atendimentos. Cada linha gera uma monitoria individual completa com <strong>nota (0–100)</strong>, semáforo 80/20, tom de voz, 7 blocos e PDF pronto para download.</p>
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
        <button type="button" class="btn btn-sm" style="width:100%;justify-content:center;background:#113933;color:#FFFFFF;font-weight:700" onclick="submitAiQaBatchSheet()" ${aiQaState.uploadBusy ? 'disabled' : ''}>
          ${aiQaState.uploadBusy ? 'Processando lote...' : 'Processar Lote com Cajuí IA'}
        </button>
      </div>
    </div>

    ${aiQaState.uploadError ? `<div class="card" style="margin-bottom:14px;padding:11px 14px;background:#FEE2E2;color:#991B1B;border:1px solid #FCA5A5;font-size:12px;font-weight:600">${_aiQaEsc(aiQaState.uploadError)}</div>` : ''}

    ${results.length > 0 ? `
      <div style="margin-bottom:8px;font-size:13px;font-weight:800;color:#113933">${results.length} monitoria(s) sintetizada(s) nesta submissão:</div>
      ${results.map(res => `
        <div class="card" style="padding:16px;border:1.5px solid #1F7A6E;margin-bottom:12px">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px">
            <div>
              <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
                <span style="font-size:11px;font-weight:700;color:#1F7A6E;text-transform:uppercase">${_aiQaEsc(res.audit_id)}</span>
                ${_aiQaScorePill(res.ai_score, res.ai_ncg_code, res.semaphore_bucket)}
              </div>
              <h3 style="margin:4px 0 0;color:#113933;font-size:15px">${_aiQaEsc(res.agent_name)} · ${_aiQaEsc(res.motif)}</h3>
            </div>
            <div style="display:flex;gap:7px">
              <button type="button" class="btn btn-sm btn-secondary" onclick="openAiQaReportHtml('${_aiQaEsc(res.audit_id)}')">${_aiQaIcon('external', 13)} Abrir Relatório</button>
              <button type="button" class="btn btn-sm btn-primary" onclick="downloadAiQaReportPdf('${_aiQaEsc(res.audit_id)}')">${_aiQaIcon('download', 13)} Baixar PDF</button>
            </div>
          </div>
          ${renderAiQaVisualReportInline(res)}
        </div>
      `).join('')}
    ` : ''}
  `;
}

async function _readFileAsBase64(file) {
  return new Promise((resolve, reject) => {
    const rd = new FileReader();
    rd.onload = () => resolve(String(rd.result || '').split(',')[1] || '');
    rd.onerror = reject;
    rd.readAsDataURL(file);
  });
}

async function submitAiQaAudioUpload() {
  const fileEl = document.getElementById('aiQaUploadFile');
  const emp = (document.getElementById('aiQaUploadEmp')?.value || 'AG001').trim();
  const prod = (document.getElementById('aiQaUploadProd')?.value || 'Cajuí Fibra').trim();
  const motif = (document.getElementById('aiQaUploadMotif')?.value || 'Simulação URA').trim();
  const trOverride = (document.getElementById('aiQaUploadTranscript')?.value || '').trim();
  const fileList = [...(fileEl?.files || [])];

  if (!fileList.length && !trOverride) {
    aiQaState.uploadError = 'Selecione ao menos um arquivo (.wav, .mp3, .docx, .md, .pdf, .txt) ou cole uma transcrição.';
    renderAiQaView(true);
    return;
  }

  aiQaState.uploadBusy = true;
  aiQaState.uploadError = '';
  aiQaState.uploadResults = [];
  renderAiQaView(true);
  try {
    const filesPayload = [];
    if (fileList.length) {
      for (const f of fileList) {
        filesPayload.push({
          filename: f.name,
          content_base64: await _readFileAsBase64(f),
          agent_employee_id: emp,
          product: prod,
          motif,
          transcript_override: fileList.length === 1 ? trOverride : '',
        });
      }
    } else {
      filesPayload.push({ filename: 'simulacao_ura.txt', transcript_override: trOverride, agent_employee_id: emp, product: prod, motif });
    }
    const resp = await apiRequest('/api/ai-qa/submit-batch', {
      method: 'POST',
      body: JSON.stringify({ files: filesPayload, agent_employee_id: emp, product: prod, motif }),
    });
    aiQaState.uploadResults = resp.audits || [];
    if ((resp.errors || []).length) {
      aiQaState.uploadError = `Alguns arquivos tiveram aviso: ${resp.errors.map(e => `${e.filename}: ${e.error}`).join(' | ')}`;
    }
    await fetchAiQaDashboard();
  } catch (err) {
    aiQaState.uploadError = `Falha ao processar submissão: ${err.message}`;
  } finally {
    aiQaState.uploadBusy = false;
    renderAiQaView(true);
  }
}

async function submitAiQaBatchSheet() {
  const sheetEl = document.getElementById('aiQaBatchSheet');
  const file = sheetEl?.files?.[0];
  if (!file) {
    aiQaState.uploadError = 'Selecione uma planilha .xlsx ou .csv para processar em lote.';
    renderAiQaView(true);
    return;
  }
  aiQaState.uploadBusy = true;
  aiQaState.uploadError = '';
  aiQaState.uploadResults = [];
  renderAiQaView(true);
  try {
    const b64 = await _readFileAsBase64(file);
    const resp = await apiRequest('/api/ai-qa/submit-batch', {
      method: 'POST',
      body: JSON.stringify({ files: [{ filename: file.name, content_base64: b64 }] }),
    });
    aiQaState.uploadResults = (resp.audits || []).slice(0, 15);
    aiQaState.lastBatchMsg = `Lote processado: ${resp.total_created} monitoria(s) avaliada(s) com nota, tom de voz e PDF individual.`;
    if ((resp.errors || []).length) {
      aiQaState.uploadError = resp.errors.map(e => `${e.filename}: ${e.error}`).join(' | ');
    }
    await fetchAiQaDashboard();
  } catch (err) {
    aiQaState.uploadError = `Falha no lote: ${err.message}`;
  } finally {
    aiQaState.uploadBusy = false;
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

    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:8px;margin-bottom:10px">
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
              const sem = _aiQaSemMeta(w.semaphore_bucket);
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
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:14px">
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
