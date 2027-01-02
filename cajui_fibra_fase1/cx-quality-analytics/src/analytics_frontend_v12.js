/* ==================== BI EXECUTIVO V13.2 · MONOCHROME SVG ICON SYSTEM ==================== */
const BI_ICONS = {
  sparkle: '<path d="M12 3l1.7 5.1L19 10l-5.3 1.9L12 17l-1.7-5.1L5 10l5.3-1.9L12 3z"/><path d="M19 16l.8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8L19 16z"/>',
  target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5" fill="currentColor" stroke="none"/>',
  trendUp: '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>',
  trendDown: '<polyline points="22 17 13.5 8.5 8.5 13.5 2 7"/><polyline points="16 17 22 17 22 11"/>',
  swap: '<path d="M7 16V4m0 0L3 8m4-4l4 4"/><path d="M17 8v12m0 0l4-4m-4 4l-4-4"/>',
  users: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
  clock: '<circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15.5 14"/>',
  layers: '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/>',
  alert: '<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>',
  network: '<rect x="9" y="2" width="6" height="5" rx="1"/><rect x="2" y="17" width="6" height="5" rx="1"/><rect x="16" y="17" width="6" height="5" rx="1"/><path d="M5 17v-3a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v3"/><line x1="12" y1="7" x2="12" y2="12"/>',
  wifi: '<path d="M5 12.55a11 11 0 0 1 14.08 0"/><path d="M1.42 9a16 16 0 0 1 21.16 0"/><path d="M8.53 16.11a6 6 0 0 1 6.95 0"/><line x1="12" y1="20" x2="12.01" y2="20"/>',
  scale: '<path d="M12 3v18"/><path d="M5 7h14"/><path d="M6 7l-3 7h6l-3-7z"/><path d="M18 7l-3 7h6l-3-7z"/><path d="M8 21h8"/>',
  wrench: '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>',
  check: '<polyline points="20 6 9 17 4 12"/>',
  download: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/>',
  fileText: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="8" y1="13" x2="16" y2="13"/><line x1="8" y1="17" x2="13" y2="17"/>',
  mail: '<path d="M4 4h16a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z"/><polyline points="22 6 12 13 2 6"/>',
  sliders: '<line x1="4" y1="21" x2="4" y2="14"/><line x1="4" y1="10" x2="4" y2="3"/><line x1="12" y1="21" x2="12" y2="12"/><line x1="12" y1="8" x2="12" y2="3"/><line x1="20" y1="21" x2="20" y2="16"/><line x1="20" y1="12" x2="20" y2="3"/>',
  search: '<circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>',
  edit: '<path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.12 2.12 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/>',
  refresh: '<polyline points="23 4 23 10 17 10"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/>',
  x: '<line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>',
  award: '<circle cx="12" cy="8" r="6"/><path d="M15.477 12.89L17 22l-5-3-5 3 1.523-9.11"/>',
  briefcase: '<rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2"/>',
  barChart: '<line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/>',
  info: '<circle cx="12" cy="12" r="9"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/>',
  shield: '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
  grid: '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
};

function biIcon(name, size = 15, extraStyle = '') {
  const path = BI_ICONS[name] || BI_ICONS.info;
  return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" style="display:inline-block;vertical-align:-0.16em;flex-shrink:0;${extraStyle}">${path}</svg>`;
}

function biCircleIcon(name, tone = 'brand', size = 38) {
  return `<span class="cx-circle-ic tone-${tone}" style="width:${size}px;height:${size}px">${biIcon(name, Math.round(size * 0.5))}</span>`;
}

/* ==================== V12 EXECUTIVE BI ANALYTICS ENGINE (ZERO-JUMP SCROLL · SUB-TABS · PARETO · KPI×KPI · TREND/EFFORT · GREEN DIAGNOSTIC) ==================== */

const BI_KPI_CONFIG = {
  qa_score:          { label: 'Nota QA',          short: 'QA',     unit: 'pts', target: 90,  higherBetter: true,  min: 0,   max: 100, step: 2,   decimals: 1, sliderMin: 2,   sliderMax: 30,  sliderDef: 10  },
  csat:              { label: 'CSAT (1 a 5)',     short: 'CSAT',   unit: '',    target: 4.0, higherBetter: true,  min: 1.5, max: 5.0, step: 0.1, decimals: 2, sliderMin: 0.1, sliderMax: 1.5, sliderDef: 0.5 },
  recontact_24h_pct: { label: 'Recontato 24h',    short: 'Rec24h', unit: '%',   target: 4.0, higherBetter: false, min: 0,   max: 14,  step: 0.5, decimals: 1, sliderMin: 0.5, sliderMax: 6.0, sliderDef: 2.0 },
  tma_sec:           { label: 'TMA (seg)',        short: 'TMA',    unit: 's',   target: 540, higherBetter: false, min: 280, max: 760, step: 15,  decimals: 0, sliderMin: 15,  sliderMax: 150, sliderDef: 45  },
  tph:               { label: 'TPH (Cont./h)',    short: 'TPH',    unit: '/h',  target: 4.0, higherBetter: true,  min: 1.5, max: 6.5, step: 0.2, decimals: 2, sliderMin: 0.2, sliderMax: 1.5, sliderDef: 0.5 },
  l2_escalation_pct: { label: 'Escalonamento L2', short: 'Esc.L2', unit: '%',   target: 7.0, higherBetter: false, min: 0,   max: 18,  step: 0.5, decimals: 1, sliderMin: 0.5, sliderMax: 6.0, sliderDef: 2.0 },
};

const BI_KPI_FILTER_LABELS = {
  qa_low: 'QA < 90',
  csat_low: 'CSAT < 4,0',
  rec24_high: 'Recontato 24h > 4%',
  tma_high: 'TMA > 540s',
  tph_low: 'TPH < 4,0',
  l2_high: 'Escalonamento L2 > 7%',
  all_on_target: 'Todos KPIs na Meta',
};

function fmtKpiVal(kKey, val) {
  if (val === null || val === undefined || Number.isNaN(Number(val))) return '—';
  const cfg = BI_KPI_CONFIG[kKey] || { decimals: 1, unit: '' };
  const s = Number(val).toFixed(cfg.decimals).replace('.', ',');
  return cfg.unit === 'pts' ? s : `${s}${cfg.unit}`;
}

function getCurrentScrollY() {
  return window.scrollY || document.documentElement.scrollTop || 0;
}

function restoreScrollY(y) {
  requestAnimationFrame(() => {
    window.scrollTo({ top: y, behavior: 'instant' });
    setTimeout(() => window.scrollTo({ top: y, behavior: 'instant' }), 20);
  });
}

function showBiUpdatingBadge(on) {
  let el = document.getElementById('biUpdatingPill');
  if (!el) {
    el = document.createElement('div');
    el.id = 'biUpdatingPill';
    el.className = 'bi-updating-pill';
    el.textContent = '↻ Atualizando BI sem perder sua posição...';
    document.body.appendChild(el);
  }
  el.style.display = on ? 'block' : 'none';
}

function setAnalyticsTab(tab) {
  state.analyticsTab = tab;
  hidePbiTooltip();
  if (state.lastAnalyticsData) {
    const sy = getCurrentScrollY();
    renderAnalyticsFromCache(state.lastAnalyticsData);
    // Keep near top of sub-tabs only if user was way below the new tab height
    requestAnimationFrame(() => {
      const maxY = Math.max(0, document.documentElement.scrollHeight - window.innerHeight);
      window.scrollTo({ top: Math.min(sy, maxY), behavior: 'instant' });
    });
  } else {
    renderAnalyticsView({ preserveScroll: true });
  }
}

function updateAnalyticsFilter(key, val) {
  state.analyticsFilters[key] = val;
  hidePbiTooltip();
  renderAnalyticsView({ preserveScroll: true });
}

function toggleAnalyticsCrossFilter(key, val) {
  state.analyticsFilters[key] = (state.analyticsFilters[key] === val) ? '' : val;
  hidePbiTooltip();
  renderAnalyticsView({ preserveScroll: true });
}

function clearAnalyticsFilters() {
  state.analyticsFilters = { coordination: '', supervisor: '', site: '', modality: '', channel: '', product: '', scorecard_id: '', pillar: '', kpi_filter: '', above_target_only: '', ncg_only: '', quartile: '' };
  state.analyticsMatrix.quadrant = '';
  state.analyticsScFilter = '';
  hidePbiTooltip();
  renderAnalyticsView({ preserveScroll: true });
}

async function syncPowerBiNow() {
  const btn = document.getElementById('syncPowerBiBtn');
  if (btn) { btn.disabled = true; btn.textContent = 'Sincronizando Power BI...'; }
  try {
    const res = await apiRequest('/api/powerbi/sync', { method: 'POST', body: '{}' });
    if (res.ok) {
      playNotificationBeep('upload_done');
      showToast(`Power BI sincronizado: ${res.synced_operators} operadores atualizados (${res.counts.mensal_12m} linhas 12M + ${res.counts.semanal_nov_dez} semanais)!`);
      await renderAnalyticsView({ preserveScroll: true });
    } else {
      showToast(res.error || 'Falha ao sincronizar Power BI.', true);
    }
  } catch (err) {
    showToast('Erro na sincronização Power BI: ' + err.message, true);
  } finally {
    if (btn) { btn.disabled = false; btn.textContent = 'Sincronizar Power BI'; }
  }
}

function updateMatrixConfig(prop, val) {
  state.analyticsMatrix[prop] = val;
  if (prop === 'xKey' || prop === 'yKey' || prop === 'level') state.analyticsMatrix.quadrant = '';
  hidePbiTooltip();
  const sy = getCurrentScrollY();
  if (state.lastAnalyticsData) {
    renderAnalyticsFromCache(state.lastAnalyticsData);
    restoreScrollY(sy);
  }
}

function applyMatrixPreset(xKey, yKey) {
  state.analyticsMatrix.xKey = xKey;
  state.analyticsMatrix.yKey = yKey;
  state.analyticsMatrix.quadrant = '';
  if (state.analyticsTab !== 'matrix_pareto' && state.analyticsTab !== 'all') {
    state.analyticsTab = 'matrix_pareto';
  }
  const sy = getCurrentScrollY();
  if (state.lastAnalyticsData) {
    renderAnalyticsFromCache(state.lastAnalyticsData);
    restoreScrollY(sy);
  }
}

function updateEvoKpi(kpiKey) {
  state.analyticsEvoKpi = kpiKey;
  const sy = getCurrentScrollY();
  if (state.lastAnalyticsData) {
    renderAnalyticsFromCache(state.lastAnalyticsData);
    restoreScrollY(sy);
  }
}

function updateCalFilter(val) {
  state.analyticsCalFilter = val;
  const sy = getCurrentScrollY();
  if (state.lastAnalyticsData) {
    renderAnalyticsFromCache(state.lastAnalyticsData);
    restoreScrollY(sy);
  }
}

function updateScLocalFilter(val) {
  state.analyticsScFilter = val;
  const sy = getCurrentScrollY();
  if (state.lastAnalyticsData) {
    renderAnalyticsFromCache(state.lastAnalyticsData);
    restoreScrollY(sy);
  }
}

function updateSimConfig(prop, val) {
  if (prop === 'kpi') {
    state.analyticsSim.kpi = val;
    const cfg = BI_KPI_CONFIG[val] || BI_KPI_CONFIG.qa_score;
    state.analyticsSim.lift = cfg.sliderDef;
  } else if (prop === 'lift') {
    state.analyticsSim.lift = Number(val);
  } else {
    state.analyticsSim[prop] = val;
    if (prop === 'supervisor') state.analyticsSim.targetOp = '__Q4__';
  }
  const sy = getCurrentScrollY();
  if (state.lastAnalyticsData) {
    renderAnalyticsFromCache(state.lastAnalyticsData);
    restoreScrollY(sy);
  }
}

function updateDiagConfig(prop, val) {
  state.analyticsDiag[prop] = val;
  const sy = getCurrentScrollY();
  if (state.lastAnalyticsData) {
    renderAnalyticsFromCache(state.lastAnalyticsData);
    restoreScrollY(sy);
  }
}

function setKpiStripPeriod(mode) {
  state.analyticsKpiPeriod = mode;
  const sy = getCurrentScrollY();
  if (state.lastAnalyticsData) {
    renderAnalyticsFromCache(state.lastAnalyticsData);
    restoreScrollY(sy);
  }
}

/* ---------- 1. EXECUTIVE KPI AREA SPARKLINE SVG (MoM / WoW · INTERACTIVE) ---------- */
function renderKpiSparklineSvg(series, color = '#1F7A6E', kKey = 'qa_score', targetVal = null) {
  if (!series || !series.length) return '';
  const w = 260, h = 66, padL = 16, padR = 16, padT = 10, padB = 20;
  const cw = w - padL - padR, ch = h - padT - padB;
  const vals = series.map(s => Number(s.value));
  const rawMin = Math.min(...vals);
  const rawMax = Math.max(...vals);
  const padVal = Math.max(0.15, (rawMax - rawMin) * 0.22);
  const mn = rawMin - padVal;
  const mx = rawMax + padVal;
  const span = Math.max(0.01, mx - mn);
  const pts = series.map((s, i) => {
    const x = padL + (i / Math.max(1, series.length - 1)) * cw;
    const y = padT + ch - ((Number(s.value) - mn) / span) * ch;
    return { x, y, ...s };
  });
  const baseLineY = padT + ch;
  const poly = pts.map(p => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(' ');
  const area = `${pts[0].x.toFixed(1)},${baseLineY.toFixed(1)} ${poly} ${pts[pts.length - 1].x.toFixed(1)},${baseLineY.toFixed(1)}`;
  const cfg = BI_KPI_CONFIG[kKey] || { label: kKey, higherBetter: true };
  let targetLine = '';
  if (targetVal !== null && Number(targetVal) >= mn && Number(targetVal) <= mx) {
    const ty = padT + ch - ((Number(targetVal) - mn) / span) * ch;
    targetLine = `<line x1="${padL}" y1="${ty.toFixed(1)}" x2="${w - padR}" y2="${ty.toFixed(1)}" stroke="#15803D" stroke-width="1" stroke-dasharray="3 3" opacity="0.55"></line>`;
  }
  const dots = pts.map((p, idx) => {
    const isLast = idx === pts.length - 1;
    const gapNum = targetVal !== null ? (Number(p.value) - Number(targetVal)) : 0;
    const gapStr = targetVal !== null ? `<br>vs Meta: <b>${gapNum >= 0 ? '+' : ''}${fmtKpiVal(kKey, gapNum)}</b>` : '';
    const tip = `<strong>${escapeHtml(p.label)}</strong>${escapeHtml(cfg.label)}: <b>${fmtKpiVal(kKey, p.value)}</b>${gapStr}`;
    return `<g>
      <circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="10" fill="transparent" style="cursor:crosshair" onmousemove="showPbiTooltip(event,'${tip.replace(/'/g, "\\'")}')" onmouseleave="hidePbiTooltip()"></circle>
      <circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="${isLast ? '4.4' : '3.3'}" fill="${color}" stroke="#FFFFFF" stroke-width="1.6" style="pointer-events:none"></circle>
    </g>`;
  }).join('');
  return `<svg viewBox="0 0 ${w} ${h}" style="width:100%;height:66px;display:block;overflow:visible">
    <line x1="${padL}" y1="${baseLineY.toFixed(1)}" x2="${w - padR}" y2="${baseLineY.toFixed(1)}" stroke="#E2E8F0" stroke-width="1"></line>
    ${targetLine}
    <polygon points="${area}" fill="${color}" fill-opacity="0.11"></polygon>
    <polyline fill="none" stroke="${color}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" points="${poly}"></polyline>
    ${dots}
    ${pts.map(p => `<text x="${p.x.toFixed(1)}" y="${h - 4}" text-anchor="middle" font-size="9.5" font-weight="600" fill="#64748B">${escapeHtml(String(p.label))}</text>`).join('')}
  </svg>`;
}

/* ---------- 2. REAL DUAL-AXIS PARETO 80/20 CHART (VERTICAL BARS + CUMULATIVE % LINE) ---------- */
function renderRealParetoSvg(pareto) {
  if (!pareto || !pareto.length) {
    return '<div style="padding:28px;text-align:center;color:var(--text-muted);font-size:12px">Nenhum desvio registrado neste filtro para o Gráfico de Pareto 80/20.</div>';
  }
  const items = pareto.slice(0, 10);
  const w = 780, h = 290, padL = 44, padR = 46, padT = 26, padB = 72;
  const cw = w - padL - padR, ch = h - padT - padB;
  const maxCnt = Math.max(2, ...items.map(i => Number(i.count || 0)));
  const stepX = cw / Math.max(1, items.length);
  const barW = Math.min(46, Math.max(18, stepX * 0.56));
  const y80 = padT + ch - 0.8 * ch;

  const gridY = [0, 25, 50, 75, 100].map(pct => {
    const y = padT + ch - (pct / 100) * ch;
    const cntLbl = Math.round((pct / 100) * maxCnt);
    return `<line x1="${padL}" y1="${y.toFixed(1)}" x2="${w - padR}" y2="${y.toFixed(1)}" stroke="var(--border)" stroke-dasharray="2 3" opacity="0.65"></line>
      <text x="${padL - 6}" y="${(y + 3).toFixed(1)}" text-anchor="end" font-size="9.5" fill="var(--text-muted)">${cntLbl}</text>
      <text x="${w - padR + 6}" y="${(y + 3).toFixed(1)}" text-anchor="start" font-size="9.5" fill="#6D5BD0">${pct}%</text>`;
  }).join('');

  const cumPts = [];
  const barsSvg = items.map((it, idx) => {
    const cx = padL + stepX * idx + stepX / 2;
    const bh = Math.max(6, (Number(it.count) / maxCnt) * ch);
    const by = padT + ch - bh;
    const cy = padT + ch - (Math.min(100, Number(it.cumulative_pct)) / 100) * ch;
    cumPts.push({ cx, cy, it, idx });
    const col = it.is_vital_80 ? '#C83A3A' : '#2E8C83';
    const tip = `<strong>#${idx + 1} · ${escapeHtml(it.criterion)}</strong>Ocorrências: <b>${it.count}</b> (${it.pct}% do total)<br>Acumulado Pareto: <b>${it.cumulative_pct}%</b> ${it.is_vital_80 ? '· <span style="color:#FCA5A5">Zona Vital 80/20</span>' : ''}<br>Pilar: <b>${escapeHtml(it.pillar || '—')}</b> · Ficha: <b>${escapeHtml(it.scorecard_id || '—')}</b><br><span style="color:#A8F5EC">Clique para filtrar esta ficha</span>`;
    const shortX = `#${idx + 1} ${(it.short_label || it.criterion).replace(/^\[[^\]]+\]\s*/, '').slice(0, 14)}`;
    return `<g style="cursor:pointer" onclick="toggleAnalyticsCrossFilter('scorecard_id','${escapeHtml(it.scorecard_id || '').replace(/'/g, "\\'")}')" onmousemove="showPbiTooltip(event,'${tip.replace(/'/g, "\\'")}')" onmouseleave="hidePbiTooltip()">
      <rect x="${(cx - barW / 2).toFixed(1)}" y="${by.toFixed(1)}" width="${barW.toFixed(1)}" height="${bh.toFixed(1)}" rx="6" fill="${col}" opacity="0.86"></rect>
      <text x="${cx.toFixed(1)}" y="${(by - 5).toFixed(1)}" text-anchor="middle" font-size="10" font-weight="800" fill="${col}">${it.count}</text>
      <text x="${cx.toFixed(1)}" y="${(padT + ch + 14).toFixed(1)}" text-anchor="end" font-size="9.2" font-weight="600" fill="var(--text-muted)" transform="rotate(-24 ${cx.toFixed(1)} ${(padT + ch + 14).toFixed(1)})">${escapeHtml(shortX)}</text>
    </g>`;
  }).join('');

  const lineStr = cumPts.map(p => `${p.cx.toFixed(1)},${p.cy.toFixed(1)}`).join(' ');
  const dotsSvg = cumPts.map(p => {
    const tip = `<strong>Acumulado até #${p.idx + 1}: ${p.it.cumulative_pct}%</strong>${escapeHtml(p.it.criterion)}<br>Volume: <b>${p.it.count}x</b> (${p.it.pct}%)`;
    return `<g onmousemove="showPbiTooltip(event,'${tip.replace(/'/g, "\\'")}')" onmouseleave="hidePbiTooltip()" style="cursor:pointer">
      <circle cx="${p.cx.toFixed(1)}" cy="${p.cy.toFixed(1)}" r="4.6" fill="#6D5BD0" stroke="#fff" stroke-width="2"></circle>
      <text x="${p.cx.toFixed(1)}" y="${(p.cy - 8).toFixed(1)}" text-anchor="middle" font-size="8.8" font-weight="700" fill="#6D5BD0">${p.it.cumulative_pct}%</text>
    </g>`;
  }).join('');

  return `<svg viewBox="0 0 ${w} ${h}" style="width:100%;height:auto;display:block">
    ${gridY}
    <line x1="${padL}" y1="${y80.toFixed(1)}" x2="${w - padR}" y2="${y80.toFixed(1)}" stroke="#C83A3A" stroke-width="1.6" stroke-dasharray="6 4"></line>
    <text x="${padL + 6}" y="${(y80 - 5).toFixed(1)}" font-size="9.5" font-weight="800" fill="#C83A3A">Corte Pareto 80% (Poucos Vitais)</text>
    ${barsSvg}
    ${cumPts.length > 1 ? `<polyline fill="none" stroke="#6D5BD0" stroke-width="2.5" points="${lineStr}"></polyline>` : ''}
    ${dotsSvg}
    <text x="12" y="${padT + ch / 2}" text-anchor="middle" font-size="9.5" font-weight="700" fill="var(--text-muted)" transform="rotate(-90 12 ${padT + ch / 2})">Ocorrências</text>
    <text x="${w - 10}" y="${padT + ch / 2}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#6D5BD0" transform="rotate(90 ${w - 10} ${padT + ch / 2})">% Acumulado</text>
  </svg>
  <div class="bi-legend-bar">
    <span class="bi-legend-item"><span class="bi-legend-dot" style="background:#C83A3A"></span>Barra Vermelha: Poucos Vitais (concentram até 80% dos erros)</span>
    <span class="bi-legend-item"><span class="bi-legend-dot" style="background:#2E8C83"></span>Barra Verde: Demais desvios (&gt;80%)</span>
    <span class="bi-legend-item"><span class="bi-legend-dot" style="background:#6D5BD0"></span>Linha Roxa: Curva % Acumulada</span>
  </div>`;
}

/* ---------- 3. CONFIGURABLE KPI × KPI INTERACTIVE DIAGNOSTIC MATRIX ---------- */
function classifyMatrixQuadrant(entity, xKey, yKey) {
  const xc = BI_KPI_CONFIG[xKey] || BI_KPI_CONFIG.qa_score;
  const yc = BI_KPI_CONFIG[yKey] || BI_KPI_CONFIG.csat;
  const xv = Number(entity[xKey]);
  const yv = Number(entity[yKey]);
  const xGood = xc.higherBetter ? (xv >= xc.target) : (xv <= xc.target);
  const yGood = yc.higherBetter ? (yv >= yc.target) : (yv <= yc.target);
  if (xGood && yGood) return 'star';
  if (xGood && !yGood) return 'disconnect';
  if (!xGood && yGood) return 'risk';
  return 'critical';
}

function renderConfigurableMatrixBlock(data) {
  const mx = state.analyticsMatrix || { xKey: 'qa_score', yKey: 'csat', level: 'operator', quadrant: '' };
  const flt = state.analyticsFilters || {};
  const fo = data.filter_options || {};
  const xc = BI_KPI_CONFIG[mx.xKey] || BI_KPI_CONFIG.qa_score;
  const yc = BI_KPI_CONFIG[mx.yKey] || BI_KPI_CONFIG.csat;

  const rawEntities = mx.level === 'supervisor'
    ? (data.matrix_supervisors || [])
    : (mx.level === 'coordination' ? (data.matrix_coordinations || []) : (data.scatter_agents || []));

  const qCounts = { star: 0, disconnect: 0, risk: 0, critical: 0 };
  const enriched = rawEntities.map(e => {
    const q = classifyMatrixQuadrant(e, mx.xKey, mx.yKey);
    qCounts[q] += 1;
    return { ...e, _q: q };
  });
  const shown = mx.quadrant ? enriched.filter(e => e._q === mx.quadrant) : enriched;

  const w = 600, h = 265, padL = 48, padR = 20, padT = 18, padB = 38;
  const cw = w - padL - padR, ch = h - padT - padB;
  const xs = enriched.map(e => Number(e[mx.xKey]));
  const ys = enriched.map(e => Number(e[mx.yKey]));
  const xMin = Math.min(xc.min, xs.length ? Math.floor(Math.min(...xs)) : xc.min);
  const xMax = Math.max(xc.max, xs.length ? Math.ceil(Math.max(...xs)) : xc.max);
  const yMin = Math.min(yc.min, ys.length ? Math.floor(Math.min(...ys) * 10) / 10 : yc.min);
  const yMax = Math.max(yc.max, ys.length ? Math.ceil(Math.max(...ys) * 10) / 10 : yc.max);

  const sx = v => padL + ((Math.max(xMin, Math.min(xMax, Number(v))) - xMin) / Math.max(0.01, xMax - xMin)) * cw;
  const sy = v => padT + ch - ((Math.max(yMin, Math.min(yMax, Number(v))) - yMin) / Math.max(0.01, yMax - yMin)) * ch;
  const tx = sx(xc.target), ty = sy(yc.target);
  const qColors = { star: '#1B8755', disconnect: '#D4A017', risk: '#3D85C6', critical: '#C83A3A' };

  const xRuleGood = xc.higherBetter ? `≥${xc.target}${xc.unit === 'pts' ? '' : xc.unit}` : `≤${xc.target}${xc.unit === 'pts' ? '' : xc.unit}`;
  const xRuleBad  = xc.higherBetter ? `<${xc.target}${xc.unit === 'pts' ? '' : xc.unit}` : `>${xc.target}${xc.unit === 'pts' ? '' : xc.unit}`;
  const yRuleGood = yc.higherBetter ? `≥${yc.target}${yc.unit === 'pts' ? '' : yc.unit}` : `≤${yc.target}${yc.unit === 'pts' ? '' : yc.unit}`;
  const yRuleBad  = yc.higherBetter ? `<${yc.target}${yc.unit === 'pts' ? '' : yc.unit}` : `>${yc.target}${yc.unit === 'pts' ? '' : yc.unit}`;

  const qMeta = {
    star:       { title: ` Referência (${xc.short}${xRuleGood} · ${yc.short}${yRuleGood})`, bg: 'var(--success-bg)', col: 'var(--success)', desc: 'Na meta em ambos os KPIs — usar como benchmark.' },
    disconnect: { title: `Desconexão (${xc.short}${xRuleGood} · ${yc.short}${yRuleBad})`,   bg: 'var(--warning-bg)', col: 'var(--warning)', desc: `${xc.short} na meta, mas ${yc.short} fora — revisar critério/ficha.` },
    risk:       { title: `Risco Processo (${xc.short}${xRuleBad} · ${yc.short}${yRuleGood})`, bg: 'var(--brand-tint)', col: 'var(--brand-dark)', desc: `${yc.short} bom, mas ${xc.short} fora — risco de aderência.` },
    critical:   { title: `Crítico (${xc.short}${xRuleBad} · ${yc.short}${yRuleBad})`,       bg: 'var(--danger-bg)',  col: 'var(--danger)',  desc: 'Prioridade imediata de monitoria e plano de ação.' },
  };

  const dots = shown.map(a => {
    const cx = sx(a[mx.xKey]), cy = sy(a[mx.yKey]);
    const col = qColors[a._q] || '#2E8C83';
    const rDot = mx.level === 'operator' ? 4.8 : 7.5;
    const tip = `<strong>${escapeHtml(a.agent_name)}${a.headcount ? ` (${a.headcount} ops)` : ` (${escapeHtml(a.employee_id)})`}</strong>`
      + (a.supervisor && mx.level === 'operator' ? `Supervisor: ${escapeHtml(a.supervisor)}<br>` : '')
      + `${escapeHtml(xc.label)}: <b>${fmtKpiVal(mx.xKey, a[mx.xKey])}</b> · ${escapeHtml(yc.label)}: <b>${fmtKpiVal(mx.yKey, a[mx.yKey])}</b><br>`
      + `QA: <b>${a.qa_score}</b> · CSAT: <b>${a.csat}</b> · Rec24h: <b>${a.recontact_24h_pct}%</b> · TMA: <b>${a.tma_sec}s</b><br>`
      + `<span style="color:#A8F5EC">${mx.level === 'operator' ? 'Clique para abrir Raio-X do operador' : 'Clique para filtrar esta equipe (sem subir a página)'}</span>`;
    const onClickAttr = mx.level === 'operator'
      ? `onclick="openOperatorEvolutionModal('${escapeHtml(a.employee_id)}')"`
      : (mx.level === 'supervisor'
        ? `onclick="toggleAnalyticsCrossFilter('supervisor','${escapeHtml(a.agent_name).replace(/'/g, "\\'")}')"`
        : `onclick="toggleAnalyticsCrossFilter('coordination','${escapeHtml(a.agent_name).replace(/'/g, "\\'")}')"` );
    return `<circle class="pbi-scatter-dot" cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${rDot}" fill="${col}" stroke="#fff" stroke-width="1" opacity="0.82" ${onClickAttr} onmousemove="showPbiTooltip(event,'${tip.replace(/'/g, "\\'")}')" onmouseleave="hidePbiTooltip()"></circle>`;
  }).join('');

  const xTicks = [0, 0.25, 0.5, 0.75, 1].map(f => xMin + f * (xMax - xMin));
  const yTicks = [0, 0.25, 0.5, 0.75, 1].map(f => yMin + f * (yMax - yMin));
  const lvlLbl = mx.level === 'supervisor' ? 'supervisões' : (mx.level === 'coordination' ? 'coordenações' : 'operadores');
  const kpiOpts = Object.entries(BI_KPI_CONFIG).map(([k, c]) => ({ k, label: c.label }));
  const hasLocalReset = Boolean(mx.quadrant || flt.supervisor || flt.coordination || flt.quartile || flt.kpi_filter);

  return `<div class="card">
    <div class="card-header">
      <div>
        <h2>Matriz Diagnóstica Interativa KPI × KPI (${escapeHtml(xc.short)} × ${escapeHtml(yc.short)} · ${shown.length}/${enriched.length} ${lvlLbl})</h2>
        <span style="font-size:12px;color:var(--text-muted)">Compare qualquer par de KPIs por Operador, Supervisão ou Coordenação. Clique nos quadrantes ou bolhas para filtrar <b>sem voltar ao topo</b>.</span>
      </div>
      ${hasLocalReset ? `<button type="button" class="btn btn-sm btn-danger" onclick="state.analyticsMatrix.quadrant='';clearAnalyticsFilters()">× Limpar Filtros</button>` : '<span class="badge badge-voice">Scatter KPI × KPI</span>'}
    </div>

    <div class="bi-inline-filters">
      <label>Eixo X:</label>
      <select onchange="updateMatrixConfig('xKey',this.value)">${kpiOpts.map(o => `<option value="${o.k}" ${mx.xKey === o.k ? 'selected' : ''}>${escapeHtml(o.label)}</option>`).join('')}</select>
      <label>Eixo Y:</label>
      <select onchange="updateMatrixConfig('yKey',this.value)">${kpiOpts.map(o => `<option value="${o.k}" ${mx.yKey === o.k ? 'selected' : ''}>${escapeHtml(o.label)}</option>`).join('')}</select>
      <label>Visão:</label>
      <select onchange="updateMatrixConfig('level',this.value)">
        <option value="operator" ${mx.level === 'operator' ? 'selected' : ''}>Por Operador (${(data.scatter_agents || []).length})</option>
        <option value="supervisor" ${mx.level === 'supervisor' ? 'selected' : ''}>Por Supervisão (${(data.matrix_supervisors || []).length})</option>
        <option value="coordination" ${mx.level === 'coordination' ? 'selected' : ''}>Por Coordenação (${(data.matrix_coordinations || []).length})</option>
      </select>
      <select onchange="updateAnalyticsFilter('coordination',this.value)"><option value="">Todas Coordenações</option>${(fo.coordinations || []).map(c => `<option value="${escapeHtml(c)}" ${flt.coordination === c ? 'selected' : ''}>${escapeHtml(c)}</option>`).join('')}</select>
      <select onchange="updateAnalyticsFilter('supervisor',this.value)"><option value="">Todas Supervisões</option>${(fo.supervisors || []).map(s => `<option value="${escapeHtml(s)}" ${flt.supervisor === s ? 'selected' : ''}>${escapeHtml(s)}</option>`).join('')}</select>
      ${mx.quadrant ? `<button type="button" class="btn btn-sm btn-danger" onclick="updateMatrixConfig('quadrant','')">× Sair Quadrante</button>` : ''}
    </div>

    <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px">
      <span style="font-size:11px;font-weight:700;color:var(--text-muted);align-self:center">Presets rápidos:</span>
      ${[
        ['qa_score', 'csat', 'QA × CSAT'],
        ['tma_sec', 'csat', 'TMA × CSAT'],
        ['qa_score', 'recontact_24h_pct', 'QA × Recontato 24h'],
        ['tma_sec', 'recontact_24h_pct', 'TMA × Recontato 24h'],
        ['l2_escalation_pct', 'recontact_24h_pct', 'Esc. L2 × Recontato 24h'],
      ].map(([kx, ky, lbl]) => `<button type="button" class="btn btn-sm ${mx.xKey === kx && mx.yKey === ky ? '' : 'btn-ghost'}" onclick="applyMatrixPreset('${kx}','${ky}')">${lbl}</button>`).join('')}
    </div>

    <svg viewBox="0 0 ${w} ${h}" style="width:100%;height:auto;display:block">
      <line x1="${tx.toFixed(1)}" y1="${padT}" x2="${tx.toFixed(1)}" y2="${padT + ch}" stroke="#1B8755" stroke-width="1.5" stroke-dasharray="5 3"></line>
      <line x1="${padL}" y1="${ty.toFixed(1)}" x2="${padL + cw}" y2="${ty.toFixed(1)}" stroke="#1B8755" stroke-width="1.5" stroke-dasharray="5 3"></line>
      <text x="${(tx + 4).toFixed(1)}" y="${padT + 11}" font-size="9" font-weight="700" fill="#1B8755">Meta ${xc.short}: ${xc.target}</text>
      <text x="${padL + 4}" y="${Math.max(padT + 12, ty - 5).toFixed(1)}" font-size="9" font-weight="700" fill="#1B8755">Meta ${yc.short}: ${yc.target}</text>
      <line x1="${padL}" y1="${padT + ch}" x2="${padL + cw}" y2="${padT + ch}" stroke="var(--border)"></line>
      <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${padT + ch}" stroke="var(--border)"></line>
      ${xTicks.map(x => `<text x="${sx(x).toFixed(1)}" y="${h - 17}" text-anchor="middle" font-size="9.5" fill="var(--text-muted)">${Number(x).toFixed(xc.decimals)}</text>`).join('')}
      ${yTicks.map(y => `<text x="${padL - 7}" y="${(sy(y) + 3).toFixed(1)}" text-anchor="end" font-size="9.5" fill="var(--text-muted)">${Number(y).toFixed(yc.decimals)}</text>`).join('')}
      <text x="${padL + cw / 2}" y="${h - 3}" text-anchor="middle" font-size="10" font-weight="700" fill="var(--text-muted)">${escapeHtml(xc.label)} (Meta ${xRuleGood})</text>
      <text x="13" y="${padT + ch / 2}" text-anchor="middle" font-size="10" font-weight="700" fill="var(--text-muted)" transform="rotate(-90 13 ${padT + ch / 2})">${escapeHtml(yc.label)} (Meta ${yRuleGood})</text>
      ${dots}
    </svg>

    <div class="quad-grid" style="margin-top:10px">
      ${['star', 'disconnect', 'risk', 'critical'].map(qk => {
        const qm = qMeta[qk];
        const isSel = mx.quadrant === qk;
        return `<div class="quad-box clickable ${isSel ? 'active-quad' : ''}" style="background:${qm.bg}" onclick="updateMatrixConfig('quadrant','${isSel ? '' : qk}')" title="${escapeHtml(qm.desc)}">
          <small style="color:${qm.col}">${escapeHtml(qm.title)}</small>
          <b>${qCounts[qk]}</b>
          <div style="font-size:10px;color:var(--text-muted);margin-top:2px">${isSel ? ' Filtrado (clique p/ sair)' : 'Clique p/ filtrar'}</div>
        </div>`;
      }).join('')}
    </div>
  </div>`;
}

/* ---------- 4. CRITICAL CORRELATION TABLE (9 PAIRS) + INTERACTIVE HYPOTHESES PANEL (VALID VS DISCARDED) ---------- */
function ensureAnalyticsCurated() {
  if (!state.analyticsCurated) {
    state.analyticsCurated = { headlineByScope: {}, hypOverrides: {}, extraInsights: [], aiHistory: [] };
  }
  return state.analyticsCurated;
}

function setHypothesisOverride(hypId, field, value) {
  const cur = ensureAnalyticsCurated();
  if (!cur.hypOverrides[hypId]) cur.hypOverrides[hypId] = {};
  cur.hypOverrides[hypId][field] = value;
  const sy = getCurrentScrollY();
  if (state.lastAnalyticsData) {
    renderAnalyticsFromCache(state.lastAnalyticsData);
    restoreScrollY(sy);
  }
}

function addCustomDiagnosticInsight(textFromAi = '') {
  const cur = ensureAnalyticsCurated();
  const inp = document.getElementById('customInsightInput');
  const txt = (textFromAi || (inp ? inp.value : '') || '').trim();
  if (!txt) { showToast('Digite ou selecione um insight para incluir no diagnóstico.', true); return; }
  if (!cur.extraInsights.includes(txt)) cur.extraInsights.push(txt);
  if (inp && !textFromAi) inp.value = '';
  showToast(' Insight incluído no Diagnóstico Oficial, Print PNG e E-mail!');
  const sy = getCurrentScrollY();
  if (state.lastAnalyticsData) {
    renderAnalyticsFromCache(state.lastAnalyticsData);
    restoreScrollY(sy);
  }
}

function removeCustomDiagnosticInsight(idx) {
  const cur = ensureAnalyticsCurated();
  cur.extraInsights.splice(idx, 1);
  const sy = getCurrentScrollY();
  if (state.lastAnalyticsData) {
    renderAnalyticsFromCache(state.lastAnalyticsData);
    restoreScrollY(sy);
  }
}

function selectScorecardMaster(scId) {
  state.analyticsSelectedSc = scId;
  const sy = getCurrentScrollY();
  if (state.lastAnalyticsData) {
    renderAnalyticsFromCache(state.lastAnalyticsData);
    restoreScrollY(sy);
  }
}

function getEffectiveHypotheses(data) {
  const cur = ensureAnalyticsCurated();
  const raw = (data?.kpi_correlations?.hypotheses) || [];
  return raw.map(h => {
    const ov = cur.hypOverrides[h.id] || {};
    const effStatus = ov.status || h.status;
    const stLabels = { valid: 'Confirmada (Válida)', partial: 'Parcial (Segmentada)', discarded: 'Refutada (Descartada)' };
    return {
      ...h,
      status: effStatus,
      status_label: stLabels[effStatus] || h.status_label,
      evidence: ov.evidence !== undefined ? ov.evidence : h.evidence,
      include: ov.include !== undefined ? ov.include : (effStatus !== 'discarded'),
      edited: Boolean(ov.status || ov.evidence !== undefined),
    };
  });
}

function renderCorrelationBarsHtml(corr) {
  const pairs = corr.pairs || [];
  const hyps = getEffectiveHypotheses(state.lastAnalyticsData || { kpi_correlations: corr });
  const corrCtx = pairs.map(p => `${p.pair}: r=${p.r} (${p.strength})`).join(' | ');
  const corrFallback = pairs.map(p => `• ${p.pair} (r=${p.r !== null ? (p.r >= 0 ? '+' + p.r.toFixed(2) : p.r.toFixed(2)) : '—'}): ${p.note}`).join('\n');
  const corrYes = pairs.filter(p => p.correlated).length;
  const corrNo = pairs.length - corrYes;

  return `<div class="card">
    <div class="card-header">
      <div>
        <h2>Tabela Crítica de Correlações KPI × KPI (Pearson r · ${corr.sample_size || 0} operadores)</h2>
        <span style="font-size:12px;color:var(--text-muted)">Separa o que <b>está correlacionado (${corrYes})</b> do que <b>não tem correlação relevante (${corrNo})</b>. Clique em qualquer linha para plotar na Matriz KPI × KPI acima.</span>
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap">
        <button type="button" class="btn btn-ai btn-sm" onclick="openAnalyticsAiAssistantModal('test_hypothesis','Correlações KPI × KPI e Hipóteses','${escapeHtml(corrCtx).replace(/'/g, "\\'")}')">Avaliar com IA</button>
        <button type="button" class="btn btn-ai btn-sm" id="corrAiBtn" onclick="requestLiveAiAnalyticsInsight('corrAiBody','corrAiBtn','Correlação de KPIs × Qualidade','${escapeHtml(corrCtx).replace(/'/g, "\\'")}','${escapeHtml(corrFallback).replace(/'/g, "\\'")}')">Insight Rápido</button>
      </div>
    </div>
    <div id="corrAiBody" style="padding:10px 13px;border-radius:10px;background:var(--ai-bg);border:1px solid rgba(109,91,208,.28);font-size:12px;margin-bottom:12px;white-space:pre-line">${escapeHtml(corrFallback)}</div>

    <div style="overflow-x:auto;margin-bottom:16px">
      <table>
        <thead>
          <tr><th>Par de KPIs</th><th style="width:150px">Força Linear (-1 a +1)</th><th>r</th><th>Status</th><th>Leitura Crítica de Operação (BPO)</th></tr>
        </thead>
        <tbody>
          ${pairs.map(p => {
            const rv = p.r === null ? 0 : Number(p.r);
            const pct = Math.min(50, Math.abs(rv) * 50);
            const left = rv >= 0 ? 50 : (50 - pct);
            const col = p.correlated ? (rv >= 0 ? '#1B8755' : '#C83A3A') : '#94A3B8';
            const stBadge = p.correlated
              ? `<span class="badge ${Math.abs(rv) >= 0.5 ? 'badge-success' : 'badge-warning'}">${escapeHtml(p.strength)}</span>`
              : `<span class="badge" style="background:#EEF2F6;color:#475569">Sem Correlação</span>`;
            const xk = p.x_key || 'qa_score';
            const yk = p.y_key || 'csat';
            return `<tr style="cursor:pointer" onclick="applyMatrixPreset('${xk}','${yk}')" title="Clique para plotar ${escapeHtml(p.pair)} na Matriz acima">
              <td><b>${escapeHtml(p.pair)}</b><br><small style="color:var(--text-muted)">Esperado: ${escapeHtml(p.expected || '—')}</small></td>
              <td>
                <div style="position:relative;height:14px;background:var(--card-bg);border-radius:99px;border:1px solid var(--border);overflow:hidden">
                  <div style="position:absolute;left:50%;top:0;bottom:0;width:1.5px;background:var(--text-muted);opacity:.45"></div>
                  <div style="position:absolute;left:${left.toFixed(1)}%;width:${Math.max(2, pct).toFixed(1)}%;top:2px;bottom:2px;border-radius:99px;background:${col}"></div>
                </div>
              </td>
              <td><span class="badge" style="background:${col}1A;color:${col};font-weight:800">${p.r === null ? '—' : (rv >= 0 ? '+' : '') + rv.toFixed(2)}</span></td>
              <td>${stBadge}</td>
              <td style="font-size:11.8px;line-height:1.42">${escapeHtml(p.note)}</td>
            </tr>`;
          }).join('')}
        </tbody>
      </table>
    </div>

    <div style="border-top:1.5px dashed var(--border);padding-top:14px">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px">
        <div>
          <h3 style="font-size:14px;color:#113933">Hipóteses Testadas × Descartadas (Curadoria Editável da Analista)</h3>
          <span style="font-size:11.5px;color:var(--text-muted)">Altere o status (Válida / Parcial / Descartada) ou desmarque o que não deve entrar no Diagnóstico Verde, PNG e E-mail.</span>
        </div>
        <span class="badge badge-success">${hyps.filter(h => h.include).length} incluídas no diagnóstico</span>
      </div>
      <div class="bi-hyp-grid">
        ${hyps.map(h => {
          const bCls = h.status === 'valid' ? 'badge-success' : (h.status === 'partial' ? 'badge-warning' : '');
          return `<div class="bi-hyp-card st-${h.status} ${h.include ? '' : 'excluded'}">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap">
              <strong style="color:#113933">${escapeHtml(h.id)} · ${escapeHtml(h.title)}</strong>
              <span class="badge ${bCls}">${escapeHtml(h.status_label)}</span>
            </div>
            <div style="font-size:11.5px;color:var(--text-muted)"><i>"${escapeHtml(h.hypothesis)}"</i></div>
            <div style="font-size:11.8px;line-height:1.42"><b>Evidência:</b> ${escapeHtml(h.evidence)}</div>
            <div style="font-size:11.5px;color:#145A3A"><b>Implicação:</b> ${escapeHtml(h.implication)}</div>
            <div style="display:flex;gap:5px;flex-wrap:wrap;align-items:center;margin-top:auto;padding-top:4px;border-top:1px dashed var(--border)">
              <select style="padding:3px 7px;border-radius:7px;border:1px solid var(--border);font-size:11px;font-weight:700" onchange="setHypothesisOverride('${h.id}','status',this.value)">
                <option value="valid" ${h.status === 'valid' ? 'selected' : ''}> Válida</option>
                <option value="partial" ${h.status === 'partial' ? 'selected' : ''}>Parcial</option>
                <option value="discarded" ${h.status === 'discarded' ? 'selected' : ''}>× Descartada</option>
              </select>
              <label style="display:inline-flex;align-items:center;gap:4px;font-size:11px;font-weight:700;cursor:pointer;margin-left:auto">
                <input type="checkbox" ${h.include ? 'checked' : ''} onchange="setHypothesisOverride('${h.id}','include',this.checked)"> Incluir no envio
              </label>
            </div>
          </div>`;
        }).join('')}
      </div>
    </div>
  </div>`;
}

/* ---------- 4B. MASTER-DETAIL Diagnóstico SCORECARD STUDIO (CLEAN, READABLE, ZERO CLUTTER) ---------- */
function renderMasterDetailScorecardStudio(data) {
  const scDiagsAll = data.scorecard_diagnostics || [];
  const flt = state.analyticsFilters || {};
  const scDiags = state.analyticsScFilter ? scDiagsAll.filter(x => x.scorecard_id === state.analyticsScFilter) : scDiagsAll;
  if (!scDiags.length) {
    return `<div class="card"><div class="card-header"><h2>Diagnóstico Inteligente por Ficha</h2></div><p style="font-size:12.5px;color:var(--text-muted)">Nenhuma ficha encontrada neste filtro.</p></div>`;
  }
  const activeScId = (state.analyticsSelectedSc && scDiags.some(x => x.scorecard_id === state.analyticsSelectedSc))
    ? state.analyticsSelectedSc
    : scDiags[0].scorecard_id;
  const sc = scDiags.find(x => x.scorecard_id === activeScId) || scDiags[0];
  const stCol = sc.avg_score >= 90 ? '#1B8755' : (sc.avg_score >= 70 ? '#C98A1C' : '#C83A3A');
  const stBadge = sc.avg_score >= 90 ? 'badge-success' : (sc.avg_score >= 70 ? 'badge-warning' : 'badge-danger');
  const scCtx = `Ficha: ${sc.scorecard_name} | ${sc.count} monitorias | Média QA ${sc.avg_score} | Impacto -${sc.impact_pp || 0} p.p. | NCG ${sc.zeroed_pct}% | Pilar: ${sc.dominant_pillar} | Top 3: ${(sc.top3_errors || []).map(e => `${e.criterion} (${e.count}x)`).join('; ')}`;

  return `<div class="card">
    <div class="card-header">
      <div>
        <h2>Estúdio de Diagnóstico por Ficha (Leitura Executiva)</h2>
        <span style="font-size:12px;color:var(--text-muted)">Selecione uma ficha à esquerda para visualizar o dossiê completo: impacto em p.p., Top 3 erros sem corte, ofensores, defensores e ação recomendada.</span>
      </div>
      <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
        <select onchange="updateScLocalFilter(this.value)" style="padding:6px 10px;border-radius:9px;border:1px solid var(--border);font-size:12px;font-weight:600">
          <option value="">Todas as Fichas (${scDiagsAll.length})</option>
          ${scDiagsAll.map(x => `<option value="${escapeHtml(x.scorecard_id)}" ${state.analyticsScFilter === x.scorecard_id ? 'selected' : ''}>${escapeHtml(x.scorecard_name)}</option>`).join('')}
        </select>
        ${state.analyticsScFilter ? `<button type="button" class="btn btn-sm btn-danger" onclick="updateScLocalFilter('')">×</button>` : ''}
      </div>
    </div>

    <div class="bi-sc-layout">
      <div class="bi-sc-list">
        ${scDiags.map(x => {
          const xc = x.avg_score >= 90 ? '#1B8755' : (x.avg_score >= 70 ? '#C98A1C' : '#C83A3A');
          const isAct = x.scorecard_id === sc.scorecard_id;
          return `<div class="bi-sc-item ${isAct ? 'active' : ''}" style="border-left:5px solid ${xc}" onclick="selectScorecardMaster('${escapeHtml(x.scorecard_id)}')">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:6px">
              <span class="badge" style="font-size:10px">${escapeHtml(x.scorecard_id)}</span>
              <span style="font-size:11px;font-weight:800;color:${xc}">QA ${x.avg_score}</span>
            </div>
            <div style="font-weight:700;font-size:12.5px;line-height:1.3">${escapeHtml(x.scorecard_name)}</div>
            <div style="font-size:10.8px;color:var(--text-muted);display:flex;justify-content:space-between">
              <span>${x.count} mon. · NCG ${x.zeroed_pct}%</span>
              <b style="color:${(x.impact_pp || 0) >= 2 ? '#C83A3A' : 'var(--text-muted)'}">-${Number(x.impact_pp || 0).toFixed(2)} p.p.</b>
            </div>
          </div>`;
        }).join('')}
      </div>

      <div class="bi-sc-dossier">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap;margin-bottom:12px">
          <div>
            <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin-bottom:4px">
              <span class="badge">${escapeHtml(sc.scorecard_id)}</span>
              <span class="badge ${stBadge}">QA ${sc.avg_score}</span>
              <span class="badge badge-danger">Impacto -${Number(sc.impact_pp || 0).toFixed(2)} p.p.</span>
              <span class="badge">${sc.count} monitorias · NCG ${sc.zeroed_pct}%</span>
            </div>
            <h3 style="font-family:'Archivo Black',sans-serif;font-size:17px;color:var(--brand-dark);margin:0">${escapeHtml(sc.scorecard_name)}</h3>
          </div>
          <div style="display:flex;gap:6px;flex-wrap:wrap">
            <button type="button" class="btn btn-ai btn-sm" onclick="openAnalyticsAiAssistantModal('deepen_dmaic','Ficha ${escapeHtml(sc.scorecard_name)}','${escapeHtml(scCtx).replace(/'/g, "\\'")}')">Aprofundar com IA</button>
            <button type="button" class="btn btn-secondary btn-sm" onclick="toggleAnalyticsCrossFilter('scorecard_id','${escapeHtml(sc.scorecard_id)}')">${flt.scorecard_id === sc.scorecard_id ? '× Remover Filtro' : 'Filtrar Painel'}</button>
            <button type="button" class="btn btn-sm btn-ghost" onclick="openScorecardDiagnosticModal('${escapeHtml(sc.scorecard_id)}')">Expandir Modal</button>
          </div>
        </div>

        <div class="bi-takeaway-banner" style="padding:11px 15px;margin-bottom:12px">
          <small>Síntese Executiva da Ficha</small>
          <p>${escapeHtml(sc.auto_insight || '')}</p>
        </div>

        <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:12px">
          <div style="padding:9px 11px;border-radius:10px;background:#FFF6F6;border:1px solid #F5C2C2;font-size:11.8px"><b style="color:#A92222;display:block;font-size:10.5px;text-transform:uppercase">Problema</b>${escapeHtml(sc.dmaic_summary?.problem || '—')}</div>
          <div style="padding:9px 11px;border-radius:10px;background:#FEF9E7;border:1px solid #F5DDA0;font-size:11.8px"><b style="color:#9A6700;display:block;font-size:10.5px;text-transform:uppercase">Causa Raiz Dominante</b>${escapeHtml(sc.dmaic_summary?.cause || sc.dominant_pillar)}</div>
          <div style="padding:9px 11px;border-radius:10px;background:#EAF9F1;border:1px solid #A7DFC0;font-size:11.8px"><b style="color:#145A3A;display:block;font-size:10.5px;text-transform:uppercase">Ação Imediata</b>${escapeHtml(sc.dmaic_summary?.action || 'Coaching focal')}</div>
        </div>

        <div class="grid-2" style="gap:12px">
          <div>
            <b style="font-size:12px;color:#A92222;display:block;margin-bottom:6px">Top 3 Erros Recorrentes (Texto Completo)</b>
            ${(sc.top3_errors && sc.top3_errors.length) ? sc.top3_errors.map((e, i) => `
              <div style="padding:8px 10px;border-radius:9px;background:var(--surface-bg);border:1px solid var(--border);margin-bottom:6px;font-size:11.8px">
                <div style="display:flex;justify-content:space-between;gap:8px;margin-bottom:3px"><b>#${i + 1} · ${e.count} ocorrência(s)</b><span class="badge badge-danger">${e.pct}%</span></div>
                <div style="line-height:1.4">${escapeHtml(e.criterion)}</div>
              </div>`).join('') : '<p style="font-size:12px;color:var(--success)"> Nenhum erro recorrente registrado nesta ficha.</p>'}
          </div>
          <div>
            <b style="font-size:12px;color:#113933;display:block;margin-bottom:6px">Distribuição por Pilar Oficial</b>
            ${(sc.pillar_breakdown || []).slice(0, 5).map(p => `
              <div style="margin-bottom:6px">
                <div style="display:flex;justify-content:space-between;font-size:11.5px;margin-bottom:2px"><span>${escapeHtml(p.pillar)}</span><b>${p.count} (${p.pct}%)</b></div>
                <div style="height:8px;border-radius:99px;background:var(--surface-bg);overflow:hidden;border:1px solid var(--border)">
                  <div style="height:100%;width:${Math.max(3, p.pct)}%;background:${String(p.pillar).includes('Sem Desvio') ? '#1B8755' : stCol};border-radius:99px"></div>
                </div>
              </div>`).join('')}
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:10px">
              <div style="padding:8px 10px;border-radius:9px;background:#FFF6F6;border:1px solid #F5C2C2;font-size:11.2px">
                <b style="color:#A92222;display:block;margin-bottom:3px">Ofensores</b>
                ${(sc.top_offending_agents || []).map(a => `<div>• ${escapeHtml(a.name)} (${a.count})</div>`).join('') || '—'}
              </div>
              <div style="padding:8px 10px;border-radius:9px;background:#EAF9F1;border:1px solid #A7DFC0;font-size:11.2px">
                <b style="color:#145A3A;display:block;margin-bottom:3px">Defensores (≥90)</b>
                ${(sc.top_defenders || []).map(a => `<div>• ${escapeHtml(a.name)} (${a.count})</div>`).join('') || '—'}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>`;
}

/* ---------- 5. EVOLUTION SVG FOR ANY KPI (QA, CSAT, REC24H, TMA, TPH, L2) ---------- */
function renderKpiEvolutionSvg(series, kKey = 'qa_score', accentColor = '#2E8C83') {
  if (!series || !series.length) return '<div style="padding:18px;text-align:center;color:var(--text-muted);font-size:12px">Sem dados no período.</div>';
  const cfg = BI_KPI_CONFIG[kKey] || BI_KPI_CONFIG.qa_score;
  const w = 480, h = 175, padL = 42, padR = 24, padT = 22, padB = 30;
  const cw = w - padL - padR, ch = h - padT - padB;
  const vals = series.map(x => Number(x.value ?? x.avg_score ?? 0));
  const yMin = Math.min(cfg.min, ...vals, cfg.target) * 0.92;
  const yMax = Math.max(cfg.max, ...vals, cfg.target) * 1.04;
  const sy = v => padT + ch - ((Number(v) - yMin) / Math.max(0.01, yMax - yMin)) * ch;
  const metaY = sy(cfg.target);
  const stepX = cw / Math.max(1, series.length);
  const barW = Math.min(42, Math.max(16, stepX * 0.44));
  const pts = [];

  const bars = series.map((pt, i) => {
    const cx = padL + stepX * i + stepX / 2;
    const v = Number(pt.value ?? pt.avg_score ?? 0);
    const by = sy(v);
    const bh = Math.max(6, (padT + ch) - by);
    const isGood = cfg.higherBetter ? (v >= cfg.target) : (v <= cfg.target);
    const col = isGood ? '#1B8755' : '#C83A3A';
    pts.push(`${cx.toFixed(1)},${by.toFixed(1)}`);
    const tip = `<strong>${escapeHtml(pt.label)}</strong>${escapeHtml(cfg.label)}: <b>${fmtKpiVal(kKey, v)}</b><br>Meta: <b>${cfg.higherBetter ? '≥' : '≤'} ${fmtKpiVal(kKey, cfg.target)}</b>${pt.count ? `<br>Base: <b>${pt.count}</b>` : ''}`;
    return `<g onmousemove="showPbiTooltip(event,'${tip.replace(/'/g, "\\'")}')" onmouseleave="hidePbiTooltip()" style="cursor:pointer">
      <rect x="${(cx - barW / 2).toFixed(1)}" y="${by.toFixed(1)}" width="${barW.toFixed(1)}" height="${bh.toFixed(1)}" rx="6" fill="${col}" opacity="0.26"></rect>
      <circle cx="${cx.toFixed(1)}" cy="${by.toFixed(1)}" r="4.8" fill="${col}" stroke="#fff" stroke-width="2"></circle>
      <text x="${cx.toFixed(1)}" y="${(by - 8).toFixed(1)}" text-anchor="middle" font-size="10" font-weight="800" fill="${col}">${fmtKpiVal(kKey, v)}</text>
      <text x="${cx.toFixed(1)}" y="${h - 10}" text-anchor="middle" font-size="10" font-weight="600" fill="var(--text-muted)">${escapeHtml(pt.label)}</text>
    </g>`;
  }).join('');

  return `<svg viewBox="0 0 ${w} ${h}" style="width:100%;height:auto;display:block">
    <line x1="${padL}" y1="${metaY.toFixed(1)}" x2="${w - padR}" y2="${metaY.toFixed(1)}" stroke="#1B8755" stroke-width="1.4" stroke-dasharray="5 3"></line>
    <text x="${padL - 5}" y="${(metaY + 3).toFixed(1)}" text-anchor="end" font-size="8.8" font-weight="700" fill="#1B8755">${fmtKpiVal(kKey, cfg.target)}</text>
    ${pts.length > 1 ? `<polyline fill="none" stroke="${accentColor}" stroke-width="2.4" points="${pts.join(' ')}"></polyline>` : ''}
    ${bars}
  </svg>`;
}

/* ---------- 6. WEEKLY CALIBRATION GROUPED BAR CHART PER SUPERVISOR ---------- */
function renderCalibrationWeeklyBarChartSvg(supRows) {
  if (!supRows || !supRows.length) {
    return '<div style="padding:24px;text-align:center;color:var(--text-muted);font-size:12px">Sem dados semanais de calibração para exibir.</div>';
  }
  const w = 860, h = 290, padL = 42, padR = 20, padT = 28, padB = 76;
  const cw = w - padL - padR, ch = h - padT - padB;
  const stepX = cw / supRows.length;
  const wkKeys = ['S1', 'S2', 'S3', 'S4'];
  const wkCols = { S1: '#94A3B8', S2: '#3D85C6', S3: '#6D5BD0', S4: '#1B8755' };
  const wkLbls = { S1: 'Sem 1', S2: 'Sem 2', S3: 'Sem 3', S4: 'Sem 4' };
  const subW = Math.min(11, Math.max(5, (stepX * 0.72) / 4));
  const y85 = padT + ch - 0.85 * ch;

  const grid = [0, 25, 50, 75, 100].map(v => {
    const y = padT + ch - (v / 100) * ch;
    return `<line x1="${padL}" y1="${y.toFixed(1)}" x2="${w - padR}" y2="${y.toFixed(1)}" stroke="var(--border)" stroke-dasharray="2 3" opacity="0.65"></line>
      <text x="${padL - 6}" y="${(y + 3).toFixed(1)}" text-anchor="end" font-size="9.5" fill="var(--text-muted)">${v}%</text>`;
  }).join('');

  const groups = supRows.map((s, idx) => {
    const gx = padL + idx * stepX + stepX / 2;
    const totalW = subW * 4 + 3;
    const startX = gx - totalW / 2;
    const bars = wkKeys.map((wk, wi) => {
      const val = s.weeks[wk];
      if (val === null || val === undefined) return '';
      const bh = Math.max(4, (Number(val) / 100) * ch);
      const bx = startX + wi * (subW + 1);
      const by = padT + ch - bh;
      const tip = `<strong>${escapeHtml(s.supervisor)} · ${wkLbls[wk]}</strong>Match na semana: <b>${val}%</b><br>Match Geral: <b>${s.overall_match_pct}%</b> · Viés: <b>${s.avg_delta > 0 ? '+' : ''}${s.avg_delta} pts</b><br>Tendência: <b>${s.trend.icon} ${escapeHtml(s.trend.label)}</b>`;
      return `<rect x="${bx.toFixed(1)}" y="${by.toFixed(1)}" width="${subW.toFixed(1)}" height="${bh.toFixed(1)}" rx="3" fill="${wkCols[wk]}" style="cursor:pointer" onmousemove="showPbiTooltip(event,'${tip.replace(/'/g, "\\'")}')" onmouseleave="hidePbiTooltip()"></rect>`;
    }).join('');
    return `<g>
      ${bars}
      <text x="${gx.toFixed(1)}" y="${(padT + ch + 13).toFixed(1)}" text-anchor="end" font-size="9.2" font-weight="700" fill="var(--text-main)" transform="rotate(-28 ${gx.toFixed(1)} ${(padT + ch + 13).toFixed(1)})">${escapeHtml(s.short_name)}</text>
    </g>`;
  }).join('');

  return `<svg viewBox="0 0 ${w} ${h}" style="width:100%;height:auto;display:block">
    ${grid}
    <line x1="${padL}" y1="${y85.toFixed(1)}" x2="${w - padR}" y2="${y85.toFixed(1)}" stroke="#1B8755" stroke-width="1.6" stroke-dasharray="6 4"></line>
    <text x="${padL + 6}" y="${(y85 - 5).toFixed(1)}" font-size="9.5" font-weight="800" fill="#1B8755">Meta COPC ≥ 85%</text>
    ${groups}
  </svg>
  <div class="bi-legend-bar">
    ${wkKeys.map(wk => `<span class="bi-legend-item"><span class="bi-legend-dot" style="background:${wkCols[wk]}"></span>${wkLbls[wk]}</span>`).join('')}
    <span style="margin-left:auto;font-size:11px">Passe o mouse em cada barra para ver Match %, Viés e Tendência semanal</span>
  </div>`;
}

/* ---------- 7. DYNAMIC TREND & "WHAT-IF" MINIMUM INDIVIDUAL EFFORT SIMULATOR ---------- */
function renderTrendAndEffortBlock(data) {
  const te = data.trend_and_effort || { teams: [], summary: {} };
  const teams = te.teams || [];
  if (!teams.length) return '';

  const sim = state.analyticsSim || { supervisor: '', kpi: 'qa_score', targetOp: '__Q4__', lift: 10 };
  const selSup = sim.supervisor && teams.some(t => t.supervisor === sim.supervisor)
    ? sim.supervisor
    : (state.analyticsFilters.supervisor && teams.some(t => t.supervisor === state.analyticsFilters.supervisor) ? state.analyticsFilters.supervisor : teams[0].supervisor);
  const team = teams.find(t => t.supervisor === selSup) || teams[0];
  const kKey = BI_KPI_CONFIG[sim.kpi] ? sim.kpi : 'qa_score';
  const cfg = BI_KPI_CONFIG[kKey];
  const members = team.members || [];
  const n = members.length || 1;
  const curAvg = members.reduce((acc, m) => acc + Number(m[kKey] || 0), 0) / n;

  // Apply dynamic What-If simulation to chosen operator or all Q4 operators in team
  const liftVal = Number(sim.lift || cfg.sliderDef);
  let affectedCount = 0;
  const simMembers = members.map(m => {
    const v = Number(m[kKey] || 0);
    const isTarget = sim.targetOp === '__Q4__' ? (m.bpo_quartile === 'Q4') : (sim.targetOp === '__BELOW__' ? (cfg.higherBetter ? v < cfg.target : v > cfg.target) : (m.employee_id === sim.targetOp));
    let newV = v;
    if (isTarget) {
      affectedCount += 1;
      newV = cfg.higherBetter ? Math.min(cfg.max, v + liftVal) : Math.max(cfg.min, v - liftVal);
    }
    return { ...m, _simVal: newV, _deltaIndiv: newV - v, _affected: isTarget };
  });
  const newAvg = simMembers.reduce((acc, m) => acc + m._simVal, 0) / n;
  const teamRecovery = newAvg - curAvg;
  const gapBefore = cfg.higherBetter ? Math.max(0, cfg.target - curAvg) : Math.max(0, curAvg - cfg.target);
  const gapAfter = cfg.higherBetter ? Math.max(0, cfg.target - newAvg) : Math.max(0, newAvg - cfg.target);
  const pctGapClosed = gapBefore > 0.001 ? Math.min(100, Math.round(((gapBefore - gapAfter) / gapBefore) * 100)) : 100;

  return `<div class="card">
    <div class="card-header">
      <div>
        <h2>Motor de Tendência Dinâmico &amp; Simulador de Recuperação / Esforço Mínimo por Integrante</h2>
        <span style="font-size:12px;color:var(--text-muted)">Calcula automaticamente quem tende a melhorar ou piorar (regressão linear), simula o impacto no time ao melhorar um KPI e calcula o <b>esforço mínimo individual</b> de cada integrante.</span>
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap">
        <span class="badge badge-success">${te.summary.improving_teams || 0} equipes subindo</span>
        <span class="badge badge-warning">${te.summary.stable_teams || 0} estáveis</span>
        <span class="badge badge-danger">${te.summary.declining_teams || 0} em queda</span>
      </div>
    </div>

    <!-- TEAM TREND OVERVIEW CARDS -->
    <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(195px,1fr));gap:8px;margin-bottom:14px">
      ${teams.map(t => {
        const isSel = t.supervisor === team.supervisor;
        const tr = t.trend_mom || {};
        const col = tr.direction === 'improving' ? 'var(--success)' : (tr.direction === 'declining' ? 'var(--danger)' : 'var(--warning)');
        return `<div onclick="updateSimConfig('supervisor','${escapeHtml(t.supervisor).replace(/'/g, "\\'")}')" style="cursor:pointer;padding:9px 11px;border-radius:11px;border:1.5px solid ${isSel ? 'var(--brand-dark)' : 'var(--border)'};background:${isSel ? 'var(--brand-tint)' : 'var(--surface-bg)'}">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:4px">
            <b style="font-size:12px">${escapeHtml(t.short_name)}</b>
            <span style="font-size:11px;font-weight:800;color:${col}">${tr.icon} ${tr.slope >= 0 ? '+' : ''}${tr.slope}</span>
          </div>
          <div style="font-size:11px;color:var(--text-muted);margin-top:3px">QA <b>${t.avg_qa}</b> · CSAT <b>${t.avg_csat}</b> · ${t.q4_count} Q4</div>
          <div style="font-size:10.5px;font-weight:700;color:${col}">${escapeHtml(tr.label)} ${tr.forecast ? `· Proj: ${Math.max(0, Math.min(100, Math.round(tr.forecast)))}` : ''}</div>
        </div>`;
      }).join('')}
    </div>

    <!-- INTERACTIVE WHAT-IF SIMULATOR -->
    <div class="sim-box">
      <div class="bi-inline-filters" style="background:var(--card-bg);margin-bottom:12px">
        <label>Equipe:</label>
        <select onchange="updateSimConfig('supervisor',this.value)">${teams.map(t => `<option value="${escapeHtml(t.supervisor)}" ${t.supervisor === team.supervisor ? 'selected' : ''}>${escapeHtml(t.short_name)} (QA ${t.avg_qa} · ${t.trend_mom.icon})</option>`).join('')}</select>
        <label>KPI:</label>
        <select onchange="updateSimConfig('kpi',this.value)">
          ${['qa_score', 'csat', 'recontact_24h_pct', 'tma_sec'].map(k => `<option value="${k}" ${kKey === k ? 'selected' : ''}>${escapeHtml(BI_KPI_CONFIG[k].label)}</option>`).join('')}
        </select>
        <label>Simular em:</label>
        <select onchange="updateSimConfig('targetOp',this.value)">
          <option value="__Q4__" ${sim.targetOp === '__Q4__' ? 'selected' : ''}>Todos os Q4 da equipe (${members.filter(m => m.bpo_quartile === 'Q4').length} ops)</option>
          <option value="__BELOW__" ${sim.targetOp === '__BELOW__' ? 'selected' : ''}>Todos fora da meta deste KPI</option>
          ${members.map(m => `<option value="${escapeHtml(m.employee_id)}" ${sim.targetOp === m.employee_id ? 'selected' : ''}>${escapeHtml(m.agent_name)} (${fmtKpiVal(kKey, m[kKey])})</option>`).join('')}
        </select>
        <label>Melhoria:</label>
        <input type="range" min="${cfg.sliderMin}" max="${cfg.sliderMax}" step="${cfg.step}" value="${liftVal}" oninput="updateSimConfig('lift',this.value)" style="width:120px;accent-color:var(--brand-dark)">
        <span class="badge badge-voice">${cfg.higherBetter ? '+' : '-'}${fmtKpiVal(kKey, liftVal)}</span>
      </div>

      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(175px,1fr));gap:10px;margin-bottom:12px">
        <div style="background:var(--card-bg);padding:11px 13px;border-radius:11px;border:1px solid var(--border)">
          <small style="font-size:10.5px;color:var(--text-muted);font-weight:700">EQUIPE ATUAL (${escapeHtml(cfg.short)})</small>
          <div style="font-family:'Archivo Black',sans-serif;font-size:21px;margin-top:2px">${fmtKpiVal(kKey, curAvg)}</div>
          <small style="color:var(--text-muted)">Meta: ${cfg.higherBetter ? '≥' : '≤'} ${fmtKpiVal(kKey, cfg.target)} · ${team.headcount} integrantes</small>
        </div>
        <div style="background:var(--card-bg);padding:11px 13px;border-radius:11px;border:1.5px solid var(--success)">
          <small style="font-size:10.5px;color:var(--success);font-weight:700">PROJEÇÃO COM MELHORIA</small>
          <div style="font-family:'Archivo Black',sans-serif;font-size:21px;color:var(--success);margin-top:2px">${fmtKpiVal(kKey, newAvg)}</div>
          <small style="color:var(--success);font-weight:700">Recuperação do time: ${teamRecovery >= 0 ? '+' : ''}${fmtKpiVal(kKey, teamRecovery)} (${affectedCount} op.)</small>
        </div>
        <div style="background:var(--card-bg);padding:11px 13px;border-radius:11px;border:1px solid var(--border)">
          <small style="font-size:10.5px;color:var(--text-muted);font-weight:700">FECHAMENTO DO GAP DA META</small>
          <div style="font-family:'Archivo Black',sans-serif;font-size:21px;color:${pctGapClosed >= 100 ? 'var(--success)' : 'var(--brand-dark)'};margin-top:2px">${pctGapClosed}%</div>
          <small style="color:var(--text-muted)">${gapAfter <= 0.01 ? ' Equipe bate a meta!' : `Ainda faltam ${fmtKpiVal(kKey, gapAfter)} p/ meta`}</small>
        </div>
        <div style="background:var(--card-bg);padding:11px 13px;border-radius:11px;border:1px solid var(--border)">
          <small style="font-size:10.5px;color:var(--text-muted);font-weight:700">TENDÊNCIA DA EQUIPE</small>
          <div style="font-weight:800;font-size:14px;margin-top:4px;color:${team.trend_mom.direction === 'improving' ? 'var(--success)' : (team.trend_mom.direction === 'declining' ? 'var(--danger)' : 'var(--warning)')}">${team.trend_mom.icon} ${escapeHtml(team.trend_mom.label)}</div>
          <small style="color:var(--text-muted)">Inclinação MoM: ${team.trend_mom.slope >= 0 ? '+' : ''}${team.trend_mom.slope} pts/mês</small>
        </div>
      </div>

      <h3 style="font-size:13px;margin-bottom:6px">Esforço Mínimo Individual por Integrante · Equipe ${escapeHtml(team.supervisor)} (${escapeHtml(cfg.label)})</h3>
      <div style="max-height:270px;overflow-y:auto;background:var(--card-bg);border-radius:11px;border:1px solid var(--border)">
        <table>
          <thead><tr><th>Integrante (clique p/ Raio-X)</th><th>Q</th><th>Tendência</th><th>Atual (${escapeHtml(cfg.short)})</th><th>Esforço Mínimo Necessário</th><th>Meta Individual</th><th>Impacto no Time</th><th>Simulação</th></tr></thead>
          <tbody>
            ${simMembers.map(m => {
              const ef = (m.min_effort && m.min_effort[kKey]) || { effort: 0, target_individual: m[kKey], team_lift: 0, status: '—' };
              const tr = m.trend || { icon: '→', label: 'Estável', direction: 'stable' };
              const efTxt = Number(ef.effort) > 0 ? `${cfg.higherBetter ? '+' : '-'}${fmtKpiVal(kKey, ef.effort)}` : 'Manter padrão';
              return `<tr style="cursor:pointer;${m._affected ? 'background:var(--brand-tint)' : ''}" onclick="openOperatorEvolutionModal('${escapeHtml(m.employee_id)}')">
                <td><b style="color:var(--brand-dark)">${escapeHtml(m.agent_name)}</b><br><small style="color:var(--text-muted)">${escapeHtml(m.top_error.slice(0, 44))}</small></td>
                <td><span class="badge ${m.bpo_quartile === 'Q1' ? 'badge-success' : (m.bpo_quartile === 'Q4' ? 'badge-danger' : 'badge-warning')}">${m.bpo_quartile}</span></td>
                <td><span class="badge ${tr.direction === 'improving' ? 'badge-success' : (tr.direction === 'declining' ? 'badge-danger' : '')}">${tr.icon} ${escapeHtml(tr.label.replace('Tendência de ', ''))}</span></td>
                <td><b>${fmtKpiVal(kKey, m[kKey])}</b></td>
                <td><span class="badge ${Number(ef.effort) > 0 ? 'badge-danger' : 'badge-success'}">${efTxt}</span></td>
                <td><b>${fmtKpiVal(kKey, ef.target_individual)}</b></td>
                <td style="font-weight:700;color:var(--brand-dark)">${Number(ef.team_lift) !== 0 ? `${ef.team_lift > 0 ? '+' : ''}${ef.team_lift}` : '—'}</td>
                <td>${m._affected ? `<span class="badge badge-voice">→ ${fmtKpiVal(kKey, m._simVal)}</span>` : '<small style="color:var(--text-muted)">—</small>'}</td>
              </tr>`;
            }).join('')}
          </tbody>
        </table>
      </div>
    </div>
  </div>`;
}

/* ---------- 8. CONSULTING-GRADE EXECUTIVE DIAGNOSTIC STUDIO (WHITE CANVAS · 5 CHAPTERS · ZERO EMOJIS) ---------- */
function setDiagStep(step) {
  if (!state.analyticsDiag) state.analyticsDiag = {};
  state.analyticsDiag.diagStep = step;
  const sy = getCurrentScrollY();
  if (state.lastAnalyticsData) {
    renderAnalyticsFromCache(state.lastAnalyticsData);
    restoreScrollY(Math.min(sy, 220));
  }
}

function setDiagWfSource(src) {
  if (!state.analyticsDiag) state.analyticsDiag = {};
  state.analyticsDiag.wfSource = src;
  const sy = getCurrentScrollY();
  if (state.lastAnalyticsData) {
    renderAnalyticsFromCache(state.lastAnalyticsData);
    restoreScrollY(sy);
  }
}

function toggleDiagHeadlineEdit() {
  if (!state.analyticsDiag) state.analyticsDiag = {};
  state.analyticsDiag.editingHeadline = !state.analyticsDiag.editingHeadline;
  const sy = getCurrentScrollY();
  if (state.lastAnalyticsData) {
    renderAnalyticsFromCache(state.lastAnalyticsData);
    restoreScrollY(sy);
  }
}

function getActiveDiagScopeData(data) {
  const hub = data.diagnostic_hub || {};
  const dg = state.analyticsDiag || { audience: 'supervisor_single', coordination: '', supervisor: '' };
  const aud = dg.audience || 'supervisor_single';
  const supDiags = hub.by_supervisor || [];
  const coordVal = dg.coordination || state.analyticsFilters.coordination || '';
  const filteredSups = coordVal ? supDiags.filter(s => s.coordination === coordVal) : supDiags;
  const selSup = (dg.supervisor && filteredSups.some(s => s.supervisor === dg.supervisor))
    ? dg.supervisor
    : (state.analyticsFilters.supervisor && filteredSups.some(s => s.supervisor === state.analyticsFilters.supervisor)
      ? state.analyticsFilters.supervisor
      : (filteredSups[0]?.supervisor || ''));
  const activeSup = filteredSups.find(s => s.supervisor === selSup) || supDiags[0] || null;

  if (aud === 'directorate') {
    const de = hub.diretoria_exec || {};
    return { aud, scopeKey: 'directorate', title: 'Visão Executiva', accent: 'Diretoria CX', subtitle: 'Panorama consolidado, evolução MoM/WoW, impacto em p.p., fila prioritária e decisões imediatas', obj: de, coordVal, selSup, filteredSups, activeSup };
  }
  if (aud === 'quality') {
    const qe = hub.quality_exec || {};
    return { aud, scopeKey: 'quality', title: 'Diagnóstico Técnico', accent: 'Qualidade & Calibração', subtitle: 'Estratificação IA × Humana, lacunas de escuta no público Q3/Q4 e consistência da régua', obj: qe, coordVal, selSup, filteredSups, activeSup };
  }
  if (aud === 'coordination') {
    const ck = (coordVal && (hub.by_coordination || {})[coordVal]) ? coordVal : '__ALL__';
    const co = (hub.by_coordination || {})[ck] || {};
    return { aud, scopeKey: `coord_${ck}`, title: 'Diagnóstico Tático', accent: co.label || 'Operação Geral', subtitle: 'Peso em p.p. por supervisão e operador, migração de quartis, fila da semana e plano 5W2H', obj: co, coordVal, selSup, filteredSups, activeSup };
  }
  const sd = activeSup || {};
  return { aud, scopeKey: `sup_${sd.supervisor || 'all'}`, title: 'Diagnóstico Individual', accent: sd.supervisor || 'Supervisão', subtitle: `${sd.sector || 'Atendimento'} · ${sd.coordination || ''} · ${sd.email || ''}`, obj: sd, coordVal, selSup, filteredSups, activeSup };
}

function _cxDeltaPill(txt, isGood, labelPrefix) {
  if (!txt) return '';
  return `<span class="cx-delta-pill ${isGood ? 'good' : 'bad'}">${labelPrefix ? `<span style="opacity:.72;font-weight:600">${labelPrefix}</span> ` : ''}${escapeHtml(txt)}</span>`;
}

function _cxHeatBg(val, maxVal, tone = 'rose') {
  const ratio = Math.max(0.08, Math.min(1, Number(val || 0) / Math.max(1, maxVal || 100)));
  if (tone === 'rose') {
    const alpha = (0.10 + ratio * 0.72).toFixed(2);
    return `background:rgba(194,65,45,${alpha});color:${ratio > 0.52 ? '#ffffff' : '#6E1F13'};font-weight:700`;
  }
  if (tone === 'amber') {
    const alpha = (0.12 + ratio * 0.65).toFixed(2);
    return `background:rgba(217,119,6,${alpha});color:${ratio > 0.58 ? '#ffffff' : '#6E3208'};font-weight:700`;
  }
  const alpha = (0.12 + ratio * 0.68).toFixed(2);
  return `background:rgba(22,128,74,${alpha});color:${ratio > 0.55 ? '#ffffff' : '#0E4D2C'};font-weight:700`;
}

function renderExecKpiGrid(kpis7) {
  return `<div class="cx-kpi-grid">${(kpis7 || []).map(k => {
    const statusLbl = k.ok ? 'Na meta' : 'Abaixo';
    const momCls = (k.mom_good !== undefined ? k.mom_good : k.ok) ? 'pos' : 'neg';
    const wowCls = (k.wow_good !== undefined ? k.wow_good : k.ok) ? 'pos' : 'neg';
    return `<div class="cx-kpi-card ${k.ok ? 'is-ok' : 'is-alert'}">
      <div class="cx-kpi-head-row">
        <span class="cx-kpi-label">${escapeHtml(k.label)}</span>
        <span class="cx-kpi-status ${k.ok ? 'ok' : 'bad'}">${statusLbl}</span>
      </div>
      <div class="cx-kpi-value ${k.ok ? 'ok' : 'bad'}">${escapeHtml(k.value)}</div>
      <div class="cx-kpi-foot">
        <span class="cx-kpi-meta-txt">Meta ${escapeHtml(k.target)}</span>
        <span class="cx-kpi-inline-deltas">
          <b class="${momCls}">MoM ${escapeHtml(k.delta_mom || k.gap || '—')}</b>
          ${k.delta_wow ? `<span class="cx-sep">·</span><b class="${wowCls}">WoW ${escapeHtml(k.delta_wow)}</b>` : ''}
        </span>
      </div>
    </div>`;
  }).join('')}</div>`;
}

/* Paired Bar Evolution Chart (MoM + WoW with rounded delta pills below) */
function renderPairedEvolutionSvg(evo, curQa) {
  const mom = (evo && evo.mom_series && evo.mom_series.length) ? evo.mom_series : [
    { label: 'Set', value: Math.max(40, Number(curQa || 80) - 3.2) },
    { label: 'Out', value: Math.max(40, Number(curQa || 80) - 1.9) },
    { label: 'Nov', value: Math.max(40, Number(curQa || 80) - 0.8) },
    { label: 'Dez', value: Number(curQa || 80) },
  ];
  const wow = (evo && evo.wow_series && evo.wow_series.length) ? evo.wow_series : [
    { label: 'S1', value: Math.max(40, Number(curQa || 80) - 1.6) },
    { label: 'S2', value: Math.max(40, Number(curQa || 80) - 0.9) },
    { label: 'S3', value: Math.max(40, Number(curQa || 80) - 0.3) },
    { label: 'S4', value: Number(curQa || 80) },
  ];

  const drawBars = (series, accentColor, label) => {
    const w = 360, h = 166, padL = 14, padR = 14, padT = 24, padB = 38;
    const ch = h - padT - padB;
    const vals = series.map(s => Number(s.value || 0));
    const mn = Math.max(0, Math.min(...vals) - 6);
    const mx = Math.max(...vals, 90) + 4;
    const span = Math.max(6, mx - mn);
    const step = (w - padL - padR) / Math.max(1, series.length);
    const bw = Math.min(36, step * 0.56);
    const lastIdx = series.length - 1;
    const delta = series.length >= 2 ? (vals[lastIdx] - vals[lastIdx - 1]) : 0;
    const deltaTotal = series.length >= 2 ? (vals[lastIdx] - vals[0]) : 0;

    const bars = series.map((s, i) => {
      const v = Number(s.value || 0);
      const bh = Math.max(12, ((v - mn) / span) * ch);
      const x = padL + step * i + (step - bw) / 2;
      const y = padT + ch - bh;
      const fill = i === lastIdx ? accentColor : '#9BB5B0';
      return `<g>
        <rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${bw.toFixed(1)}" height="${bh.toFixed(1)}" rx="5" fill="${fill}"></rect>
        <text x="${(x + bw / 2).toFixed(1)}" y="${(y - 6).toFixed(1)}" text-anchor="middle" font-size="11" font-weight="700" fill="${i === lastIdx ? '#0F2421' : '#526764'}">${v.toFixed(1).replace('.', ',')}</text>
        <text x="${(x + bw / 2).toFixed(1)}" y="${h - 14}" text-anchor="middle" font-size="9.8" font-weight="600" fill="#526764">${escapeHtml(String(s.label))}</text>
      </g>`;
    }).join('');
    return `<div style="flex:1;min-width:210px">
      <div style="font-size:11.5px;font-weight:700;color:#113933;margin-bottom:2px;display:flex;justify-content:space-between;align-items:center">
        <span>${label}</span>
        <span class="cx-delta-pill ${delta >= 0 ? 'good' : 'bad'}">${delta >= 0 ? '+' : ''}${delta.toFixed(1).replace('.', ',')} pts</span>
      </div>
      <svg viewBox="0 0 ${w} ${h}" style="width:100%;height:auto;display:block">
        <line x1="${padL}" y1="${padT + ch}" x2="${w - padR}" y2="${padT + ch}" stroke="#CBD5E1" stroke-width="1.2"></line>
        ${bars}
      </svg>
      <div style="margin-top:4px;text-align:center">
        <span class="cx-evo-pill ${deltaTotal >= 0 ? 'good' : 'bad'}">Variação no período: ${deltaTotal >= 0 ? '+' : ''}${deltaTotal.toFixed(1).replace('.', ',')} pts</span>
      </div>
    </div>`;
  };

  return `<div style="display:flex;gap:16px;flex-wrap:wrap;align-items:stretch">
    ${drawBars(mom, '#113933', 'Mês a Mês (QA)')}
    ${drawBars(wow, '#1F7A6E', 'Semana a Semana (QA)')}
  </div>`;
}

/* 4x4 Quartile Transition Heatmap + 4 Macro Movement Cards + Stacked Bars */
function renderQuartileMigrationBlock(mig) {
  if (!mig || !mig.matrix) return '';
  const qs = ['Q1', 'Q2', 'Q3', 'Q4'];
  const mat = mig.matrix;
  const maxOff = Math.max(1, ...qs.flatMap(r => qs.filter(c => c !== r).map(c => Number(mat[r]?.[c] || 0))));

  const cellStyle = (ri, ci, val) => {
    if (ri === ci) return 'background:#64787D;color:#FFFFFF;font-weight:800';
    if (ci < ri) {
      const a = (0.24 + (val / maxOff) * 0.56).toFixed(2);
      return `background:rgba(22,128,74,${a});color:${val / maxOff > 0.55 ? '#FFFFFF' : '#0E4D2C'};font-weight:800`;
    }
    const a = (0.20 + (val / maxOff) * 0.62).toFixed(2);
    return `background:rgba(194,65,45,${a});color:${val / maxOff > 0.52 ? '#FFFFFF' : '#7A2316'};font-weight:800`;
  };

  const coordBars = (mig.by_coordination || []).map(c => {
    const t = Math.max(1, c.hc);
    const p1 = (100 * c.kept_q1q2 / t).toFixed(1);
    const p2 = (100 * c.improved_to_q1q2 / t).toFixed(1);
    const p3 = (100 * c.dropped_to_q3q4 / t).toFixed(1);
    const p4 = (100 * c.persistent_q3q4 / t).toFixed(1);
    const bal = c.net_balance;
    return `<div class="cx-stack-row">
      <div class="cx-stack-lbl" title="${escapeHtml(c.coordination)}">${escapeHtml(c.coordination.split(' ').slice(0, 2).join(' '))} <span>(${c.hc})</span></div>
      <div class="cx-stack-track">
        ${c.kept_q1q2 ? `<div style="width:${p1}%;background:#113933" title="Manteve Q1/Q2: ${c.kept_q1q2}">${c.kept_q1q2}</div>` : ''}
        ${c.improved_to_q1q2 ? `<div style="width:${p2}%;background:#15803D" title="Subiu p/ Q1/Q2: ${c.improved_to_q1q2}">${c.improved_to_q1q2}</div>` : ''}
        ${c.dropped_to_q3q4 ? `<div style="width:${p3}%;background:#C2412D" title="Caiu p/ Q3/Q4: ${c.dropped_to_q3q4}">${c.dropped_to_q3q4}</div>` : ''}
        ${c.persistent_q3q4 ? `<div style="width:${p4}%;background:#D97706" title="Persistente Q3/Q4: ${c.persistent_q3q4}">${c.persistent_q3q4}</div>` : ''}
      </div>
      <span class="cx-saldo-pill ${bal >= 0 ? 'good' : 'bad'}">Saldo ${bal >= 0 ? '+' : ''}${bal}</span>
    </div>`;
  }).join('');

  return `<div class="cx-grid-2">
    <div class="cx-card">
      <div class="cx-card-head">
        <h3>Matriz de transição de quartil <span class="cx-title-accent">| ${mig.total_hc} HC</span></h3>
        <span class="cx-sub-note">Mês anterior ↓ × Atual →</span>
      </div>
      <div style="overflow-x:auto">
        <table class="cx-hm-table">
          <thead><tr><th>Ant. ↓ · Atual →</th>${qs.map(c => `<th>${c}</th>`).join('')}<th>Total</th></tr></thead>
          <tbody>
            ${qs.map((r, ri) => `<tr>
              <th>${r}</th>
              ${qs.map((c, ci) => `<td style="${cellStyle(ri, ci, Number(mat[r]?.[c] || 0))}">${mat[r]?.[c] || 0}</td>`).join('')}
              <td class="cx-hm-total">${mig.row_totals?.[r] || 0}</td>
            </tr>`).join('')}
            <tr class="cx-hm-foot"><th>Total</th>${qs.map(c => `<td>${mig.col_totals?.[c] || 0}</td>`).join('')}<td class="cx-hm-grand">${mig.total_hc}</td></tr>
          </tbody>
        </table>
      </div>
      <div class="cx-legend-row">
        <span><i style="background:#64787D"></i>Manteve o quartil</span>
        <span><i style="background:#15803D"></i>Melhorou</span>
        <span><i style="background:#C2412D"></i>Piorou</span>
      </div>
      <p class="cx-footnote-inline">Diagonal = <b>${mig.diagonal_kept} HC</b> mantiveram · abaixo = <b style="color:#15803D">${mig.improved_any} melhoraram</b> · acima = <b style="color:#C2412D">${mig.dropped_any} pioraram</b> de quartil.</p>
    </div>

    <div style="display:flex;flex-direction:column;gap:14px">
      <div class="cx-card">
        <div class="cx-card-head"><h3>Movimento macro <span class="cx-title-accent">| Q1/Q2 × Q3/Q4</span></h3></div>
        <div class="cx-move-grid">
          <div class="cx-move-card tone-slate"><small>Q1/Q2 → Q1/Q2</small><b>${mig.kept_q1q2}</b><span>${mig.kept_q1q2_pct}% da base</span><em>Mantém boa performance</em></div>
          <div class="cx-move-card tone-green"><small>Q3/Q4 → Q1/Q2</small><b>${mig.improved_to_q1q2}</b><span>${mig.improved_to_q1q2_pct}% da base</span><em>Evolução no ciclo</em></div>
          <div class="cx-move-card tone-rose"><small>Q1/Q2 → Q3/Q4</small><b>${mig.dropped_to_q3q4}</b><span>${mig.dropped_to_q3q4_pct}% da base</span><em>Deterioração recente</em></div>
          <div class="cx-move-card tone-amber"><small>Q3/Q4 → Q3/Q4</small><b>${mig.persistent_q3q4}</b><span>${mig.persistent_q3q4_pct}% da base</span><em>Baixa performance persistente</em></div>
        </div>
      </div>
      <div class="cx-card">
        <div class="cx-card-head"><h3>Distribuição do movimento <span class="cx-title-accent">| Saldo líquido: ${mig.net_balance >= 0 ? '+' : ''}${mig.net_balance}</span></h3></div>
        ${coordBars || '<p class="cx-muted">Sem dados de movimentação neste filtro.</p>'}
        <div class="cx-legend-row" style="margin-top:8px">
          <span><i style="background:#113933"></i>Manteve Q1/Q2</span>
          <span><i style="background:#15803D"></i>Subiu p/ Q1/Q2</span>
          <span><i style="background:#C2412D"></i>Caiu p/ Q3/Q4</span>
          <span><i style="background:#D97706"></i>Persistente Q3/Q4</span>
        </div>
      </div>
    </div>
  </div>`;
}

/* True Floating Waterfall SVG Chart (Impacto em p.p. por Pilar) */
function renderWaterfallPillarSvg(bars, totalRate, totalLabel = 'Recontato 24h') {
  if (!bars || !bars.length) {
    return '<div style="padding:36px;text-align:center;color:#64748B;font-size:12.5px">Sem desvios registrados neste recorte para compor o impacto em p.p.</div>';
  }
  const items = bars.slice(-5);
  const w = 640, h = 250, padL = 22, padR = 22, padT = 34, padB = 56;
  const cw = w - padL - padR, ch = h - padT - padB;
  const maxVal = Math.max(0.5, Number(totalRate || 0), items.reduce((acc, b) => acc + Number(b.impact_pp || 0), 0));
  const cols = items.length + 1;
  const stepX = cw / cols;
  const bw = Math.min(68, stepX * 0.62);
  let cum = 0;

  const rects = items.map((b, i) => {
    const v = Number(b.impact_pp || 0);
    const yTop = padT + ch - ((cum + v) / maxVal) * ch;
    const bh = Math.max(4, (v / maxVal) * ch);
    const x = padL + stepX * i + (stepX - bw) / 2;
    cum += v;
    const shortNm = b.pillar.replace(/\s*\([^)]*\)/g, '').slice(0, 14);
    const line1 = shortNm.split(' ').slice(0, 2).join(' ');
    const line2 = shortNm.split(' ').slice(2).join(' ');
    const conn = i < items.length ? `<line x1="${(x + bw).toFixed(1)}" y1="${yTop.toFixed(1)}" x2="${(x + stepX).toFixed(1)}" y2="${yTop.toFixed(1)}" stroke="#CBD5E1" stroke-dasharray="3 2" stroke-width="1"></line>` : '';
    return `<g>
      <rect x="${x.toFixed(1)}" y="${yTop.toFixed(1)}" width="${bw.toFixed(1)}" height="${bh.toFixed(1)}" rx="3" fill="#113933"></rect>
      <text x="${(x + bw / 2).toFixed(1)}" y="${(yTop - 7).toFixed(1)}" text-anchor="middle" font-size="11.5" font-weight="800" fill="#C2412D">${v.toFixed(2).replace('.', ',')} p.p.</text>
      <text x="${(x + bw / 2).toFixed(1)}" y="${padT + ch + 18}" text-anchor="middle" font-size="10.2" font-weight="600" fill="#475569">${escapeHtml(line1)}</text>
      ${line2 ? `<text x="${(x + bw / 2).toFixed(1)}" y="${padT + ch + 31}" text-anchor="middle" font-size="9.6" fill="#64748B">${escapeHtml(line2)}</text>` : ''}
      ${conn}
    </g>`;
  }).join('');

  const tx = padL + stepX * items.length + (stepX - bw) / 2;
  const th = Math.max(8, (Number(totalRate || cum) / maxVal) * ch);
  const ty = padT + ch - th;
  const totalBar = `<g>
    <rect x="${tx.toFixed(1)}" y="${ty.toFixed(1)}" width="${bw.toFixed(1)}" height="${th.toFixed(1)}" rx="3" fill="#1F7A6E"></rect>
    <text x="${(tx + bw / 2).toFixed(1)}" y="${(ty - 7).toFixed(1)}" text-anchor="middle" font-size="11.5" font-weight="800" fill="#113933">${Number(totalRate || cum).toFixed(2).replace('.', ',')}%</text>
    <text x="${(tx + bw / 2).toFixed(1)}" y="${padT + ch + 18}" text-anchor="middle" font-size="10.2" font-weight="700" fill="#113933">${escapeHtml(totalLabel)}</text>
    <text x="${(tx + bw / 2).toFixed(1)}" y="${padT + ch + 31}" text-anchor="middle" font-size="9.5" fill="#64748B">Total base</text>
  </g>`;

  return `<svg viewBox="0 0 ${w} ${h}" style="width:100%;height:auto;display:block">
    <line x1="${padL}" y1="${padT + ch}" x2="${w - padR}" y2="${padT + ch}" stroke="#CBD5E1" stroke-width="1.3"></line>
    ${rects}
    ${totalBar}
  </svg>`;
}

/* Paired Gain Projection Chart (Atual x Cenário Base -50%) */
function renderPairedProjectionSvg(items) {
  if (!items || !items.length) return '';
  const w = 520, h = 215, padL = 26, padR = 18, padT = 28, padB = 42;
  const cw = w - padL - padR, ch = h - padT - padB;
  const maxV = Math.max(10, ...items.flatMap(it => [Number(it.current_qa || 0), Number(it.base_qa || 0)])) + 4;
  const minV = Math.max(0, Math.min(...items.flatMap(it => [Number(it.current_qa || 0), Number(it.base_qa || 0)])) - 12);
  const span = Math.max(10, maxV - minV);
  const stepX = cw / Math.max(1, items.length);
  const bw = Math.min(34, stepX * 0.28);

  const bars = items.map((it, i) => {
    const cx = padL + stepX * i + stepX / 2;
    const v1 = Number(it.current_qa || 0);
    const v2 = Number(it.base_qa || 0);
    const h1 = Math.max(10, ((v1 - minV) / span) * ch);
    const h2 = Math.max(10, ((v2 - minV) / span) * ch);
    const y1 = padT + ch - h1, y2 = padT + ch - h2;
    return `<g>
      <rect x="${(cx - bw - 3).toFixed(1)}" y="${y1.toFixed(1)}" width="${bw.toFixed(1)}" height="${h1.toFixed(1)}" rx="4" fill="#C2412D"></rect>
      <text x="${(cx - bw / 2 - 3).toFixed(1)}" y="${(y1 - 5).toFixed(1)}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#8F2D1E">${v1.toFixed(1).replace('.', ',')}</text>
      <rect x="${(cx + 3).toFixed(1)}" y="${y2.toFixed(1)}" width="${bw.toFixed(1)}" height="${h2.toFixed(1)}" rx="4" fill="#15803D"></rect>
      <text x="${(cx + bw / 2 + 3).toFixed(1)}" y="${(y2 - 5).toFixed(1)}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#15803D">${v2.toFixed(1).replace('.', ',')}</text>
      <text x="${cx.toFixed(1)}" y="${padT + ch + 18}" text-anchor="middle" font-size="10.5" font-weight="600" fill="#334155">${escapeHtml(it.short_name || it.coordination || '')}</text>
      <text x="${cx.toFixed(1)}" y="${padT + ch + 32}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#15803D">+${(v2 - v1).toFixed(1).replace('.', ',')} pts</text>
    </g>`;
  }).join('');

  return `<svg viewBox="0 0 ${w} ${h}" style="width:100%;height:auto;display:block">
    <line x1="${padL}" y1="${padT + ch}" x2="${w - padR}" y2="${padT + ch}" stroke="#CBD5E1" stroke-width="1.2"></line>
    ${bars}
  </svg>
  <div class="cx-legend-row" style="justify-content:center">
    <span><i style="background:#C2412D"></i>QA Atual</span>
    <span><i style="background:#15803D"></i>Cenário Base (-50% falhas Q3/Q4)</span>
  </div>`;
}

function renderOffendersDefendersTables(offenders, defenders, titleOff = 'Ofensores prioritários (peso em p.p.)', titleDef = 'Defensores / Top Performers (Q1)') {
  return `<div class="cx-grid-2">
    <div class="cx-card">
      <div class="cx-card-head">
        <h3>${escapeHtml(titleOff)}</h3>
        <span class="cx-pill-rose">${(offenders || []).length} nominais</span>
      </div>
      <div style="overflow-x:auto"><table class="cx-table">
        <thead><tr><th>Operador</th><th>Q</th><th>QA (p.p.)</th><th>Rec. 24h</th><th>O que deixou de fazer</th></tr></thead>
        <tbody>${(offenders || []).map(o => `<tr class="is-click" onclick="openOperatorEvolutionModal('${escapeHtml(o.employee_id || '')}')">
          <td><b>${escapeHtml(o.agent_name)}</b><br><small>${escapeHtml((o.supervisor || '').split(' ').slice(0, 2).join(' '))}${o.has_human_audit ? '' : ' · <span style="color:#C2412D;font-weight:700">Sem escuta</span>'}</small></td>
          <td><span class="cx-q-badge ${o.bpo_quartile === 'Q4' ? 'q4' : 'q3'}">${escapeHtml(o.bpo_quartile || '—')}</span></td>
          <td><b>${o.qa_score}</b><br><span style="color:${Number(o.weight_qa_pp) < 0 ? '#C2412D' : '#15803D'};font-size:10.5px;font-weight:700">${Number(o.weight_qa_pp) >= 0 ? '+' : ''}${Number(o.weight_qa_pp).toFixed(2)} p.p.</span></td>
          <td><b>${o.recontact_24h_pct}%</b><br><span style="color:${Number(o.weight_rec_pp) > 0 ? '#C2412D' : '#15803D'};font-size:10.5px;font-weight:700">${Number(o.weight_rec_pp) >= 0 ? '+' : ''}${Number(o.weight_rec_pp).toFixed(2)} p.p.</span></td>
          <td class="cx-cell-missed">${escapeHtml(o.what_missed || '—')}</td>
        </tr>`).join('') || '<tr><td colspan="5">Sem ofensores neste recorte.</td></tr>'}</tbody>
      </table></div>
    </div>

    <div class="cx-card">
      <div class="cx-card-head">
        <h3>${escapeHtml(titleDef)}</h3>
        <span class="cx-pill-green">${(defenders || []).length} referências</span>
      </div>
      <div style="overflow-x:auto"><table class="cx-table">
        <thead><tr><th>Operador</th><th>Q</th><th>QA (p.p.)</th><th>CSAT</th><th>Rec. 24h</th><th>Papel no plano</th></tr></thead>
        <tbody>${(defenders || []).map(d => `<tr class="is-click" onclick="openOperatorEvolutionModal('${escapeHtml(d.employee_id || '')}')">
          <td><b style="color:#145A3A">${escapeHtml(d.agent_name)}</b><br><small>${escapeHtml((d.supervisor || '').split(' ').slice(0, 2).join(' '))}</small></td>
          <td><span class="cx-q-badge q1">${escapeHtml(d.bpo_quartile || 'Q1')}</span></td>
          <td><b>${d.qa_score}</b><br><span style="color:#15803D;font-size:10.5px;font-weight:700">${Number(d.weight_qa_pp) >= 0 ? '+' : ''}${Number(d.weight_qa_pp).toFixed(2)} p.p.</span></td>
          <td><b>${d.csat}</b></td>
          <td>${d.recontact_24h_pct}%</td>
          <td><span class="cx-role-pill">${escapeHtml(d.benchmark_role || 'Buddy P2P')}</span></td>
        </tr>`).join('') || '<tr><td colspan="6">—</td></tr>'}</tbody>
      </table></div>
    </div>
  </div>`;
}

function render5w2hTable(plan) {
  if (!plan || !plan.length) return '';
  return `<div class="cx-card">
    <div class="cx-card-head"><h3>Plano de ação estruturado <span class="cx-title-accent">| 5W2H</span></h3><span class="cx-sub-note">Frentes nominais com responsável, prazo e validação semanal</span></div>
    <div style="overflow-x:auto"><table class="cx-table">
      <thead><tr><th>Frente</th><th>O quê</th><th>Por quê</th><th>Quem</th><th>Onde</th><th>Quando</th><th>Como</th></tr></thead>
      <tbody>${plan.map(p => `<tr>
        <td><b>${escapeHtml(p.frente)}</b></td>
        <td>${escapeHtml(p.what)}</td>
        <td>${escapeHtml(p.why)}</td>
        <td><small>${escapeHtml(p.who)}</small></td>
        <td><small>${escapeHtml(p.where)}</small></td>
        <td><span class="cx-pill-green">${escapeHtml(p.when)}</span></td>
        <td>${escapeHtml(p.how)}</td>
      </tr>`).join('')}</tbody>
    </table></div>
  </div>`;
}

function renderWeeklyQueueCard(wq) {
  if (!wq) return '';
  const cov = wq.coverage || { q3q4_total: 0, with_human: 0, without_any_audit: 0, gap_pct: 0, covered_pct: 0 };
  const q = wq.queue || [];
  return `<div class="cx-card">
    <div class="cx-card-head">
      <div>
        <h3>Principal prioridade da fila de monitoria da semana</h3>
        <span class="cx-sub-note">Cruza quartil atual (Q3/Q4), ausência de escuta humana, queda de quartil e pressão em Recontato 24h</span>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <span class="cx-pill-slate">Q3/Q4: ${cov.q3q4_total} HC</span>
        <span class="cx-pill-green">Com escuta: ${cov.with_human} (${cov.covered_pct}%)</span>
        <span class="cx-pill-rose">Sem escuta: ${cov.without_any_audit} (${cov.gap_pct}%)</span>
      </div>
    </div>
    <div class="cx-cov-bar">
      <div style="width:${Math.max(0, cov.covered_pct)}%;background:#15803D"></div>
      <div style="width:${Math.max(0, cov.gap_pct)}%;background:#C2412D"></div>
    </div>
    <div style="overflow-x:auto"><table class="cx-table">
      <thead><tr><th>Prior.</th><th>Operador</th><th>Quartil (Ant → Atual)</th><th>Rec. 24h</th><th>CSAT</th><th>QA</th><th>Evidência</th><th>Motivo da priorização</th></tr></thead>
      <tbody>${q.map((r, i) => `<tr class="is-click" onclick="openOperatorEvolutionModal('${escapeHtml(r.employee_id)}')">
        <td><span class="cx-tier-pill ${r.priority_tier === 'Máxima' ? 'max' : (r.priority_tier === 'Alta' ? 'high' : 'mon')}">${i + 1} · ${escapeHtml(r.priority_tier)}</span></td>
        <td><b>${escapeHtml(r.agent_name)}</b><br><small>${escapeHtml((r.supervisor || '').split(' ').slice(0, 2).join(' '))}</small></td>
        <td><span class="cx-q-badge ${r.bpo_quartile === 'Q4' ? 'q4' : 'q3'}">${escapeHtml(r.prev_quartile)} → ${escapeHtml(r.bpo_quartile)}</span></td>
        <td><b style="color:${r.recontact_24h_pct > 4 ? '#C2412D' : '#113933'}">${r.recontact_24h_pct}%</b></td>
        <td>${r.csat}</td>
        <td><b>${r.qa_score}</b></td>
        <td><span class="${r.has_human_audit ? 'cx-pill-green' : 'cx-pill-rose'}">${escapeHtml(r.evidence_source)}</span></td>
        <td><small>${escapeHtml(r.reason)}</small></td>
      </tr>`).join('') || '<tr><td colspan="8">Sem operadores pendentes nesta fila.</td></tr>'}</tbody>
    </table></div>
  </div>`;
}

function renderRealCasesCard(cases) {
  if (!cases || !cases.length) return '';
  return `<div class="cx-card">
    <div class="cx-card-head">
      <div>
        <h3>O que o operador deixou de fazer <span class="cx-title-accent">| Casos reais</span></h3>
        <span class="cx-sub-note">Evidências extraídas das monitorias recentes (100% dados sintéticos Cajuí)</span>
      </div>
      <span class="cx-pill-slate">${cases.length} casos</span>
    </div>
    <div style="overflow-x:auto"><table class="cx-table">
      <thead><tr><th>Caso · Operador</th><th>O que o operador fez</th><th>O que o operador deixou de fazer</th><th>Execução esperada</th></tr></thead>
      <tbody>${cases.map(c => `<tr class="is-click" onclick="openOperatorEvolutionModal('${escapeHtml(c.employee_id)}')">
        <td><b style="color:#113933">${escapeHtml(c.case_title)}</b><br><b>${escapeHtml(c.agent_name)}</b><br><small>${escapeHtml(c.quartile)} · Nota ${c.score} · ${escapeHtml((c.supervisor || '').split(' ').slice(0, 2).join(' '))}</small></td>
        <td>${escapeHtml(c.what_agent_did)}</td>
        <td class="cx-cell-missed">${escapeHtml(c.what_agent_missed)}</td>
        <td class="cx-cell-expected">${escapeHtml(c.expected_execution)}</td>
      </tr>`).join('')}</tbody>
    </table></div>
  </div>`;
}

function renderUnclosedZeroingsTable(zeros) {
  if (!zeros || !zeros.length) return '';
  return `<div class="cx-card">
    <div class="cx-card-head"><h3>Zeramentos / NCGs em destaque</h3><span class="cx-pill-rose">${zeros.length} registro(s)</span></div>
    <div style="overflow-x:auto"><table class="cx-table">
      <thead><tr><th>Supervisor</th><th>Operador</th><th>Protocolo</th><th>NCG</th><th>Causa raiz</th><th>Ação recomendada</th></tr></thead>
      <tbody>${zeros.map(z => `<tr>
        <td><small>${escapeHtml((z.supervisor || '').split(' ').slice(0, 2).join(' '))}</small></td>
        <td><b>${escapeHtml(z.agent_name)}</b></td>
        <td><code style="font-size:10.5px">${escapeHtml(z.protocol)}</code></td>
        <td><span class="cx-pill-rose">${escapeHtml(z.ncg_code)}</span></td>
        <td class="cx-cell-missed">${escapeHtml(z.root_cause)}</td>
        <td>${escapeHtml(z.recommended_action)}</td>
      </tr>`).join('')}</tbody>
    </table></div>
  </div>`;
}

function renderGreenDiagnosticCard(data) {
  const fo = data.filter_options || {};
  const dg = state.analyticsDiag || {};
  const ctx = getActiveDiagScopeData(data);
  const { aud, scopeKey, obj, coordVal, selSup, filteredSups } = ctx;
  const step = dg.diagStep || 'all';
  const showS = n => (step === 'all' || step === n);
  const wfSrc = dg.wfSource || 'human';
  const cur = ensureAnalyticsCurated();
  const effectiveHeadline = cur.headlineByScope[scopeKey] || obj.headline_takeaway || '';
  const dispatches = data.recent_dispatches || [];
  const hypsIncluded = getEffectiveHypotheses(data).filter(h => h.include);
  const scopeCtx = `${ctx.title} ${ctx.accent} | ${effectiveHeadline} | KPIs: ${(obj.kpis_7 || []).map(k => `${k.label}=${k.value}`).join(', ')}`;

  // Audience comparison table for Step 1 right panel
  const coordCompareRows = (aud === 'directorate' && (obj.coordination_table || []).length)
    ? obj.coordination_table.map(c => ({ name: c.coordination, sub: c.top_offender, hc: c.hc, val: c.qa, q4: c.q4_pct, pp: c.impact_qa_pp, rec: c.rec24 }))
    : (aud === 'coordination' && (obj.supervisions_table || []).length)
      ? obj.supervisions_table.slice(0, 8).map(s => ({ name: s.short_name, sub: s.sector, hc: s.hc, val: s.avg_qa, q4: s.q4_pct, pp: s.weight_qa_pp, rec: s.avg_recontact }))
      : (data.diagnostic_hub?.by_supervisor || []).slice(0, 8).map(s => ({ name: s.short_name, sub: s.sector, hc: s.q_dist?.hc || 0, val: s.avg_qa, q4: s.q_dist?.q4_pct || 0, pp: Number((s.avg_qa - 90).toFixed(1)), rec: s.avg_recontact }));
  const maxQ4 = Math.max(10, ...coordCompareRows.map(r => Number(r.q4 || 0)));

  // Waterfall data for Step 3
  const wf = obj.pillar_waterfall || { base_rate: obj.kpis_7?.[1]?.num || 0, human_bars: [], ai_bars: [], top_motives: [], failure_patterns: [], human_total: 0 };
  const activeWfBars = (wfSrc === 'ai' && (wf.ai_bars || []).length) ? wf.ai_bars : (wf.human_bars || []);
  const top3SumPct = (wf.top_motives || []).slice(0, 3).reduce((a, m) => a + Number(m.pct || 0), 0);
  const topPillarCard = [...activeWfBars].sort((a, b) => b.impact_pp - a.impact_pp)[0];
  const pillarIcons = [['alert', 'rose'], ['network', 'brand'], ['wifi', 'teal'], ['scale', 'amber'], ['wrench', 'slate']];
  const gain = obj.gain_projection || {};
  const projBars = (aud === 'directorate' && (obj.coordination_projection || []).length)
    ? obj.coordination_projection
    : (aud === 'coordination' && (obj.supervisions_table || []).length)
      ? obj.supervisions_table.slice(0, 6).map(s => ({ short_name: s.short_name, current_qa: s.avg_qa, base_qa: Math.min(98, Number((s.avg_qa + Math.max(0.8, (90 - s.avg_qa) * 0.35)).toFixed(1))) }))
      : [{ short_name: ctx.accent.split(' ').slice(0, 2).join(' '), current_qa: gain.current_qa || 0, base_qa: gain.base_qa || 0 }];

  const offList = obj.offenders_pp || obj.top_offending_operators || [];
  const defList = obj.defenders_q1 || obj.top_defenders || [];

  const batchQueueHtml = (aud === 'supervisor_batch_by_coord') ? `<div class="cx-card" style="margin-bottom:14px">
    <div class="cx-card-head"><h3>Fila do lote por coordenação <span class="cx-title-accent">| ${filteredSups.length} e-mails individualizados</span></h3></div>
    <div style="overflow-x:auto"><table class="cx-table">
      <thead><tr><th>Supervisor</th><th>Setor</th><th>QA</th><th>CSAT</th><th>Rec. 24h</th><th>% Q4</th><th>Status</th><th></th></tr></thead>
      <tbody>${filteredSups.map(s => `<tr class="is-click ${s.supervisor === selSup ? 'is-selected' : ''}" onclick="updateDiagConfig('supervisor','${escapeHtml(s.supervisor).replace(/'/g, "\\'")}')">
        <td><b>${escapeHtml(s.short_name)}</b><br><small>${escapeHtml(s.email || '—')}</small></td>
        <td><small>${escapeHtml(s.sector)}</small></td>
        <td><b>${s.avg_qa}</b></td><td>${s.avg_csat}</td><td>${s.avg_recontact}%</td><td>${s.q_dist?.q4_pct ?? 0}%</td>
        <td><span class="${s.needs_attention ? 'cx-pill-rose' : 'cx-pill-green'}">${s.needs_attention ? 'Atenção' : 'Saudável'}</span></td>
        <td><span class="cx-role-pill">Prévia</span></td>
      </tr>`).join('')}</tbody>
    </table></div>
  </div>` : '';

  const story = obj.narrative_story || {};
  const foSum = (obj.pillar_waterfall && obj.pillar_waterfall.fo_summary) || {};
  const storyBox = (tag, text, cls = '') => text ? `<div class="cx-story-card ${cls}"><span class="cx-story-tag">${tag}</span><p>${escapeHtml(text)}</p></div>` : '';
  const dirActionNowHtml = (aud === 'directorate') ? `
    <div class="cx-card" style="border-top:3px solid #C2412D">
      <div class="cx-card-head">
        <div>
          <h3>Onde a Diretoria precisa atuar agora <span class="cx-title-accent">| Independente de setor</span></h3>
          <span class="cx-sub-note">Ranking nominal pelo peso exato em p.p. sobre o resultado global da operação</span>
        </div>
        <span class="cx-pill-rose">Prioridade executiva</span>
      </div>
      <div class="cx-grid-2" style="margin-bottom:12px">
        <div style="overflow-x:auto">
          <div class="cx-mini-title">Supervisões de maior impacto negativo (todos os setores)</div>
          <table class="cx-hm-table compact">
            <thead><tr><th style="text-align:left">Supervisão · Setor</th><th>HC</th><th>QA</th><th>Rec. 24h</th><th>% Q4</th><th>Impacto p.p.</th></tr></thead>
            <tbody>${(obj.top_offending_supervisors || []).map(s => `<tr>
              <td style="text-align:left"><b>${escapeHtml(s.short_name)}</b><br><small style="color:#64748B">${escapeHtml(s.sector || '')}</small></td>
              <td>${s.hc}</td><td><b>${s.avg_qa}</b></td><td>${s.avg_recontact}%</td>
              <td style="${_cxHeatBg(s.q4_pct || 0, 60, 'rose')}">${s.q4_pct ?? 0}%</td>
              <td style="font-weight:800;color:#C2412D">${Number(s.impact_qa_pp).toFixed(2)} p.p.</td>
            </tr>`).join('')}</tbody>
          </table>
        </div>
        <div style="overflow-x:auto">
          <div class="cx-mini-title">Operadores de maior impacto na operação (independente de setor)</div>
          <table class="cx-table">
            <thead><tr><th>Operador · Setor</th><th>Q</th><th>QA (p.p.)</th><th>Rec. 24h</th><th>Área</th></tr></thead>
            <tbody>${(obj.top_offending_operators || []).slice(0, 8).map(o => `<tr class="is-click" onclick="openOperatorEvolutionModal('${escapeHtml(o.employee_id || '')}')">
              <td><b>${escapeHtml(o.agent_name)}</b><br><small>${escapeHtml(o.sector || '')} · ${escapeHtml((o.supervisor || '').split(' ').slice(0, 2).join(' '))}</small></td>
              <td><span class="cx-q-badge ${o.bpo_quartile === 'Q4' ? 'q4' : 'q3'}">${escapeHtml(o.bpo_quartile || '—')}</span></td>
              <td><b>${o.qa_score}</b><br><span style="color:#C2412D;font-size:10.5px;font-weight:700">${Number(o.weight_qa_pp).toFixed(2)} p.p.</span></td>
              <td>${o.recontact_24h_pct}%</td>
              <td><span class="cx-role-pill">${escapeHtml(o.action_owner || 'Operação')}</span></td>
            </tr>`).join('')}</tbody>
          </table>
        </div>
      </div>
    </div>` : '';

  const step1Html = showS('1') ? `<section class="cx-section">
    <div class="cx-sec-label"><span>01</span> Panorama &amp; Evolução (Mês a Mês · Semana a Semana)</div>
    ${storyBox('Começo · Problema e evidência', story.beginning)}
    ${aud === 'directorate' && obj.scr_summary ? `
      <div class="cx-scr-grid">
        <div class="cx-scr-card"><small>Situação</small><p>${escapeHtml(obj.scr_summary.situation)}</p></div>
        <div class="cx-scr-card is-alert"><small>Complicação</small><p>${escapeHtml(obj.scr_summary.complication)}</p></div>
        <div class="cx-scr-card is-ok"><small>Resolução &amp; Projeção</small><p>${escapeHtml(obj.scr_summary.resolution)}</p></div>
      </div>
      <div class="cx-copc-grid">
        ${(obj.copc_pillars || []).map(cp => `<div class="cx-copc-card ${cp.ok ? 'ok' : 'bad'}">
          <small>${escapeHtml(cp.pillar)}</small>
          <strong>${escapeHtml(cp.value)}</strong>
          <div class="cx-copc-kpi">${escapeHtml(cp.kpi)}</div>
          <span class="cx-delta-pill ${cp.ok ? 'good' : 'bad'}">${escapeHtml(cp.delta)}</span>
          <p>${escapeHtml(cp.note)}</p>
        </div>`).join('')}
      </div>` : ''}
    ${renderExecKpiGrid(obj.kpis_7)}
    ${dirActionNowHtml}
    <div class="cx-grid-2">
      <div class="cx-card">
        <div class="cx-card-head">
          <h3>Evolução comparativa <span class="cx-title-accent">| MoM &amp; WoW</span></h3>
          <span class="cx-sub-note">Tendência recente da qualidade</span>
        </div>
        ${renderPairedEvolutionSvg(obj.mom_wow_evolution, obj.kpis_7?.[0]?.num || 80)}
      </div>
      <div class="cx-card">
        <div class="cx-card-head">
          <h3>Concentração atual <span class="cx-title-accent">| Peso em p.p.</span></h3>
          <span class="cx-sub-note">${aud === 'directorate' ? 'Por coordenação' : 'Por supervisão'}</span>
        </div>
        <div style="overflow-x:auto"><table class="cx-hm-table compact">
          <thead><tr><th style="text-align:left">Equipe</th><th>HC</th><th>QA</th><th>Rec. 24h</th><th>% Q4</th><th>Peso p.p.</th></tr></thead>
          <tbody>${coordCompareRows.map(r => `<tr>
            <td style="text-align:left"><b>${escapeHtml(r.name)}</b><br><small style="color:#64748B">${escapeHtml(String(r.sub || '').slice(0, 26))}</small></td>
            <td>${r.hc}</td>
            <td><b>${r.val}</b></td>
            <td>${r.rec}%</td>
            <td style="${_cxHeatBg(r.q4, maxQ4, 'rose')}">${r.q4}%</td>
            <td style="font-weight:800;color:${Number(r.pp) < 0 ? '#C2412D' : '#15803D'}">${Number(r.pp) >= 0 ? '+' : ''}${Number(r.pp).toFixed(2)} p.p.</td>
          </tr>`).join('')}</tbody>
        </table></div>
      </div>
    </div>
  </section>` : '';

  const step2Html = showS('2') ? `<section class="cx-section">
    <div class="cx-sec-label"><span>02</span> Migração de Quartis</div>
    ${renderQuartileMigrationBlock(obj.quartile_migration)}
  </section>` : '';

  const foStripHtml = (foSum.fo_pp !== undefined) ? `<div class="cx-fo-grid">
      <div class="cx-fo-box is-fo"><small>Falha Operacional (Acionável)</small><b>${Number(foSum.fo_pp || 0).toFixed(2).replace('.', ',')} p.p.</b><span>${Number(foSum.fo_pct || 0).toFixed(1).replace('.', ',')}% do desvio · Conhecimento + Comportamento</span></div>
      <div class="cx-fo-box"><small>Conhecimento (Treinamento)</small><b>${Number(foSum.conhecimento_pp || 0).toFixed(2).replace('.', ',')} p.p.</b><span>${Number(foSum.conhecimento_pct || 0).toFixed(1).replace('.', ',')}% · KB, regra, diagnóstico</span></div>
      <div class="cx-fo-box"><small>Comportamento (Operação)</small><b>${Number(foSum.comportamento_pp || 0).toFixed(2).replace('.', ',')} p.p.</b><span>${Number(foSum.comportamento_pct || 0).toFixed(1).replace('.', ',')}% · condução, NCG, transferência fria</span></div>
      <div class="cx-fo-box is-ext"><small>Fatores Não Operacionais</small><b>${Number(foSum.external_pp || 0).toFixed(2).replace('.', ',')} p.p.</b><span>${Number(foSum.external_pct || 0).toFixed(1).replace('.', ',')}% · Processo/Regra, Ferramenta e Cliente</span></div>
    </div>` : '';

  const step3Html = showS('3') ? `<section class="cx-section">
    <div class="cx-sec-label"><span>03</span> Estratificação nos 5 Pilares <span class="cx-title-accent">| Falha Operacional vs Externos</span></div>
    ${storyBox('Meio · Explicação da causa raiz', story.middle, 'is-mid')}
    ${foStripHtml}
    <div class="cx-callout-dark">
      ${biCircleIcon('trendUp', 'white', 40)}
      <p>No recorte atual, o recontato 24h está em <b>${Number(wf.base_rate || 0).toFixed(2).replace('.', ',')}%</b>. ${topPillarCard ? `O maior peso vem de <b>${escapeHtml(topPillarCard.pillar)} (${topPillarCard.pct}% | ${topPillarCard.impact_pp.toFixed(2).replace('.', ',')} p.p.)</b>.` : 'Monitorando distribuição proporcional dos pilares de responsabilidade.'}</p>
      <div class="cx-seg-toggle">
        <button type="button" class="${wfSrc === 'human' ? 'active' : ''}" onclick="setDiagWfSource('human')">Humana</button>
        <button type="button" class="${wfSrc === 'ai' ? 'active' : ''}" onclick="setDiagWfSource('ai')">IA</button>
      </div>
    </div>
    <div class="cx-grid-2">
      <div class="cx-card">
        <div class="cx-card-head"><h3>Top motivos da amostra</h3><span class="cx-sub-note">${wf.human_total || 0} desvios</span></div>
        <div style="overflow-x:auto"><table class="cx-table">
          <thead><tr><th>Motivo</th><th>Pilar</th><th>Vol.</th><th>% amostra</th></tr></thead>
          <tbody>${(wf.top_motives || []).map(m => `<tr>
            <td>${escapeHtml(m.criterion)}</td>
            <td><small>${escapeHtml(m.pillar.replace(/\s*\([^)]*\)/g, ''))}</small></td>
            <td><b>${m.count}</b></td>
            <td><b style="color:#113933">${m.pct}%</b></td>
          </tr>`).join('') || '<tr><td colspan="4">Sem motivos registrados neste filtro.</td></tr>'}</tbody>
        </table></div>
        ${top3SumPct > 0 ? `<div class="cx-info-bar">${biIcon('info', 14)} Os 3 maiores motivos somam <b>${top3SumPct.toFixed(1).replace('.', ',')}%</b> da amostra.</div>` : ''}
      </div>
      <div class="cx-card">
        <div class="cx-card-head"><h3>Impacto em p.p. por pilar</h3><span class="cx-sub-note">estimativa proporcional (${wfSrc === 'ai' ? 'IA' : 'Humana'})</span></div>
        ${renderWaterfallPillarSvg(activeWfBars, wf.base_rate || 0, 'Recontato')}
      </div>
    </div>
    <div class="cx-pillar-grid">
      ${[...activeWfBars].reverse().slice(0, 5).map((pb, idx) => {
        const [ic, tn] = pillarIcons[idx % pillarIcons.length];
        return `<div class="cx-pillar-card">
          <div class="cx-pillar-head">
            ${biCircleIcon(ic, 'solid-' + tn, 36)}
            <div><b>${escapeHtml(pb.pillar.replace(/\s*\([^)]*\)/g, ''))}</b><span>(${pb.pct}% | ${pb.impact_pp.toFixed(2).replace('.', ',')} p.p.)</span></div>
          </div>
          <ul>${(pb.top_motives || []).slice(0, 3).map(m => `<li><b>${m.pct}%</b> ${escapeHtml(m.label.slice(0, 58))}</li>`).join('') || `<li>${pb.count} ocorrência(s) mapeadas</li>`}</ul>
        </div>`;
      }).join('')}
    </div>
    ${(wf.failure_patterns || []).length ? `<div class="cx-grid-2" style="margin-top:14px">
      <div class="cx-card" style="grid-column:${aud === 'quality' ? 'auto' : '1 / -1'}">
        <div class="cx-card-head"><h3>Temas de falha e o que o operador deixa de fazer</h3><span class="cx-sub-note">Padrão qualitativo por tema</span></div>
        <div style="overflow-x:auto"><table class="cx-table">
          <thead><tr><th>Tema</th><th>Q3</th><th>Q4</th><th>Total</th><th>Padrão identificado nas justificativas</th></tr></thead>
          <tbody>${wf.failure_patterns.map(fp => `<tr>
            <td><b>${escapeHtml(fp.theme)}</b></td>
            <td>${fp.q3_count}</td>
            <td style="color:#C2412D;font-weight:700">${fp.q4_count}</td>
            <td><b>${fp.total}</b></td>
            <td>${escapeHtml(fp.what_missed_pattern)}</td>
          </tr>`).join('')}</tbody>
        </table></div>
      </div>
      ${aud === 'quality' ? `<div class="cx-card">
        <div class="cx-card-head"><h3>Comparativo IA × Humana por pilar</h3><span class="cx-sub-note">Calibração COPC: ${obj.calibration_top_vs_bottom?.global_match_pct || 0}%</span></div>
        <div style="overflow-x:auto"><table class="cx-table">
          <thead><tr><th>Pilar</th><th>Humana</th><th>IA</th><th>Delta</th></tr></thead>
          <tbody>${(obj.ia_vs_human_pillars || []).map(p => {
            const d = (p.ai_pct - p.human_pct).toFixed(1);
            return `<tr><td><b>${escapeHtml(p.pillar.replace(/\s*\([^)]*\)/g, ''))}</b></td><td>${p.human_count} (${p.human_pct}%)</td><td>${p.ai_count} (${p.ai_pct}%)</td><td><span class="cx-delta-pill ${Math.abs(Number(d)) <= 8 ? 'good' : 'bad'}">${Number(d) >= 0 ? '+' : ''}${d} pp</span></td></tr>`;
          }).join('')}</tbody>
        </table></div>
      </div>` : ''}
    </div>` : ''}
  </section>` : '';

  const step4Html = showS('4') ? `<section class="cx-section">
    <div class="cx-sec-label"><span>04</span> Achados Qualitativos &amp; Fila Prioritária da Semana</div>
    ${renderWeeklyQueueCard(obj.weekly_monitoring_queue)}
    ${renderRealCasesCard(obj.real_cases)}
    ${renderOffendersDefendersTables(offList, defList)}
    ${renderUnclosedZeroingsTable(obj.unclosed_zeroings)}
  </section>` : '';

  const areasHtml = (story.area_responsibilities && story.area_responsibilities.length) ? `<div class="cx-card">
      <div class="cx-card-head"><h3>Quem executa cada frente <span class="cx-title-accent">| Governança COPC</span></h3><span class="cx-sub-note">Divisão clara entre Operação, Treinamento, Qualidade e Processos &amp; TI</span></div>
      <div class="cx-area-grid">${story.area_responsibilities.map(ar => `<div class="cx-area-card">
        <div class="cx-area-top"><b>${escapeHtml(ar.area)}</b><span class="cx-pill-slate">${escapeHtml(ar.deadline)}</span></div>
        <div class="cx-area-focus">${escapeHtml(ar.pillar_focus)}</div>
        <p>${escapeHtml(ar.action)}</p>
      </div>`).join('')}</div>
    </div>` : '';

  const step5Html = showS('5') ? `<section class="cx-section">
    <div class="cx-sec-label"><span>05</span> Plano de Ação &amp; Projeção de Ganhos</div>
    ${storyBox('Fim · Como resolver e quem executa', story.end, 'is-end')}
    ${areasHtml}
    ${gain.current_qa ? `<div class="cx-grid-2">
      <div class="cx-card">
        <div class="cx-card-head"><h3>Projeção de ganhos <span class="cx-title-accent">| -50% falhas Q3/Q4</span></h3></div>
        <div class="cx-proj-grid">
          <div class="cx-proj-box"><small>Nota QA atual</small><b>${gain.current_qa}</b><span>${gain.q3q4_count} ops Q3/Q4 (${gain.q3q4_pct}%)</span></div>
          <div class="cx-proj-box is-base"><small>Cenário base (-50%)</small><b>${gain.base_qa}</b><span>+${gain.gain_qa_base} pts · Rec ${gain.base_rec}%</span></div>
          <div class="cx-proj-box is-evit"><small>Com evitabilidade</small><b>${gain.evit_qa}</b><span>+${gain.gain_qa_evit} pts · Rec ${gain.evit_rec}%</span></div>
        </div>
        <div class="cx-info-bar" style="margin-top:12px">${biIcon('trendDown', 14)} Reduzindo pela metade as falhas operacionais em Q3/Q4, o Recontato 24h cai de <b>${gain.current_rec}%</b> para <b>${gain.base_rec}% (-${gain.gain_rec_base} p.p.)</b> e o CSAT avança de <b>${gain.current_csat}</b> para <b>${gain.base_csat}</b>.</div>
      </div>
      <div class="cx-card">
        <div class="cx-card-head"><h3>Impacto projetado por frente</h3></div>
        ${renderPairedProjectionSvg(projBars)}
      </div>
    </div>` : ''}
    ${aud === 'directorate' && (obj.decisions_rich || []).length ? `<div class="cx-card">
      <div class="cx-card-head"><h3>Decisões executivas recomendadas</h3><span class="cx-sub-note">Priorização direta para a liderança</span></div>
      <div class="cx-dec-grid">${obj.decisions_rich.map((d, i) => `<div class="cx-dec-card">
        <span class="cx-dec-num">${i + 1}</span>
        <p>${escapeHtml(d.decision)}</p>
        <div class="cx-dec-meta"><span><b>Responsável:</b> ${escapeHtml(d.owner)}</span><span><b>Prazo:</b> ${escapeHtml(d.deadline)}</span><span class="cx-pill-green">${escapeHtml(d.expected_impact)}</span></div>
      </div>`).join('')}</div>
    </div>` : ''}
    ${render5w2hTable(obj.plan_5w2h)}

    <div class="cx-card">
      <div class="cx-card-head">
        <div>
          <h3>Curadoria da analista &amp; disparo formal</h3>
          <span class="cx-sub-note">${hypsIncluded.length} hipótese(s) validada(s) · ${cur.extraInsights.length} nota(s) adicional(is) incluídas no relatório e e-mail</span>
        </div>
        <button type="button" class="cx-btn-icon-soft" onclick="openAnalyticsAiAssistantModal('curate_insights','${escapeHtml(ctx.title + ' ' + ctx.accent).replace(/'/g, "\\'")}','${escapeHtml(scopeCtx).replace(/'/g, "\\'")}')" title="Sugerir insights com IA" aria-label="Sugerir insights">${biIcon('sparkle', 16)}</button>
      </div>
      <div style="display:flex;gap:8px;margin-bottom:10px;flex-wrap:wrap">
        <input id="customInsightInput" style="flex:1;min-width:220px;padding:8px 12px;border-radius:9px;border:1px solid #CBD5E1;font-size:12.5px" placeholder="Registrar nota validada para constar no relatório e disparo...">
        <button type="button" class="btn btn-sm" onclick="addCustomDiagnosticInsight()">Incluir nota</button>
      </div>
      ${cur.extraInsights.length ? `<div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px">${cur.extraInsights.map((tx, i) => `<span class="cx-pill-green">${escapeHtml(tx)} <button type="button" style="border:0;background:none;color:inherit;cursor:pointer;padding-left:4px" onclick="removeCustomDiagnosticInsight(${i})">${biIcon('x', 11)}</button></span>`).join('')}</div>` : ''}
      <div class="cx-grid-2" style="gap:10px">
        <div class="field"><label>E-mail de destino opcional</label><input id="diagCustomEmail" value="${escapeHtml(dg.customEmail || '')}" oninput="state.analyticsDiag.customEmail=this.value" placeholder="Padrão corporativo automático"></div>
        <div class="field"><label>Direcionamento complementar</label><input id="diagCustomNote" value="${escapeHtml(dg.customNote || '')}" oninput="state.analyticsDiag.customNote=this.value" placeholder="Ex.: Priorizar fila até sexta-feira às 16h"></div>
      </div>
      ${dispatches.length ? `<div style="margin-top:12px;overflow-x:auto"><table class="cx-table">
        <thead><tr><th>Data</th><th>Público</th><th>Destinatário</th><th>Assunto</th><th>Status</th><th></th></tr></thead>
        <tbody>${dispatches.slice(0, 6).map((dp, i) => `<tr>
          <td><small>${escapeHtml(String(dp.created_at).slice(5, 16))}</small></td>
          <td><span class="cx-pill-green">${escapeHtml(dp.scope_label)}</span></td>
          <td><b>${escapeHtml(dp.recipient_name)}</b><br><small>${escapeHtml(dp.recipient_email)}</small></td>
          <td><small>${escapeHtml(dp.subject)}</small></td>
          <td><span class="cx-pill-slate">${escapeHtml(dp.status)}</span></td>
          <td><button type="button" class="btn btn-sm btn-ghost" onclick="previewDispatchedEmail(${i})">Ver</button></td>
        </tr>`).join('')}</tbody>
      </table></div>` : ''}
    </div>
  </section>` : '';

  const stepsMeta = [
    ['1', 'Panorama & Evolução'],
    ['2', 'Migração de Quartis'],
    ['3', 'Estratificação (p.p.)'],
    ['4', 'Achados & Fila'],
    ['5', 'Plano & Projeção'],
  ];

  return `<div class="cx-exec-shell" id="greenDiagnosticCaptureCard">
    <div class="cx-exec-header">
      <div>
        <h2>${escapeHtml(ctx.title)} <span class="cx-title-accent">| ${escapeHtml(ctx.accent)}</span></h2>
        <p>${escapeHtml(ctx.subtitle)}</p>
      </div>
      <div class="cx-toolbar">
        <button type="button" class="cx-ai-icon-btn dark" onclick="openAnalyticsAiAssistantModal('rewrite_directorate','${escapeHtml(ctx.title + ' · ' + ctx.accent).replace(/'/g, "\\'")}','${escapeHtml(scopeCtx).replace(/'/g, "\\'")}')" title="Assistente Analítico" aria-label="Assistente Analítico">${biIcon('sparkle', 16)}</button>
        <button type="button" class="cx-tool-btn" onclick="exportDiagnosticPng()">${biIcon('download', 14)} Slide PNG</button>
        <button type="button" class="cx-tool-btn" onclick="exportDiagnosticHtmlReport()">${biIcon('fileText', 14)} Relatório PDF</button>
        <button type="button" class="cx-tool-btn primary" id="dispatchDiagBtn" onclick="triggerDiagnosticEmailDispatch()">${biIcon('mail', 14)} Disparar E-mail</button>
      </div>
    </div>

    <div class="cx-aud-bar">
      <div class="cx-aud-pills">
        ${[
          ['supervisor_single', 'Supervisão'],
          ['supervisor_batch_by_coord', 'Lote Coordenação'],
          ['coordination', 'Coordenação'],
          ['quality', 'Qualidade'],
          ['directorate', 'Diretoria'],
        ].map(([k, lbl]) => `<button type="button" class="cx-aud-btn ${aud === k ? 'active' : ''}" onclick="updateDiagConfig('audience','${k}')">${lbl}</button>`).join('')}
      </div>
      <div class="cx-aud-filters">
        ${(aud === 'supervisor_single' || aud === 'supervisor_batch_by_coord' || aud === 'coordination') ? `
          <select onchange="updateDiagConfig('coordination',this.value)"><option value="">Todas as Coordenações</option>${(fo.coordinations || []).map(c => `<option value="${escapeHtml(c)}" ${coordVal === c ? 'selected' : ''}>${escapeHtml(c)}</option>`).join('')}</select>
          ${aud === 'supervisor_single' ? `<select onchange="updateDiagConfig('supervisor',this.value)">${filteredSups.map(s => `<option value="${escapeHtml(s.supervisor)}" ${s.supervisor === selSup ? 'selected' : ''}>${escapeHtml(s.short_name)} (QA ${s.avg_qa})</option>`).join('')}</select>` : ''}` : ''}
        <button type="button" class="cx-view-toggle ${step === 'all' ? 'active' : ''}" onclick="setDiagStep('all')">Visão Completa</button>
      </div>
    </div>

    <div class="cx-callout">
      ${biCircleIcon('target', 'rose', 40)}
      <div class="cx-callout-body">
        ${dg.editingHeadline
          ? `<textarea rows="2" class="cx-callout-input" oninput="ensureAnalyticsCurated().headlineByScope['${escapeHtml(scopeKey)}']=this.value">${escapeHtml(effectiveHeadline)}</textarea>`
          : `<p>${escapeHtml(effectiveHeadline)}</p>`}
      </div>
      <button type="button" class="cx-btn-icon-soft" onclick="toggleDiagHeadlineEdit()" title="${dg.editingHeadline ? 'Concluir edição' : 'Editar síntese executiva'}">${biIcon(dg.editingHeadline ? 'check' : 'edit', 15)}</button>
    </div>

    ${batchQueueHtml}
    ${step1Html}
    ${step2Html}
    ${step3Html}
    ${step4Html}
    ${step5Html}

    <nav class="cx-stepper" aria-label="Etapas do diagnóstico">
      ${stepsMeta.map(([num, lbl], idx) => `
        <button type="button" class="cx-step-btn ${step === num ? 'active' : ''}" onclick="setDiagStep('${num}')">
          <span class="cx-step-num">${num}</span>
          <span class="cx-step-lbl">${lbl}</span>
        </button>
        ${idx < stepsMeta.length - 1 ? '<span class="cx-step-line"></span>' : ''}`).join('')}
    </nav>
  </div>`;
}

/* ---------- 8B. ANALYTICAL ASSISTANT MODAL (MINIMALIST ICON TRIGGER) ---------- */
function openAnalyticsAiAssistantModal(defaultMode = 'deepen_dmaic', topicOverride = '', ctxOverride = '') {
  const data = state.lastAnalyticsData || {};
  const ctxInfo = getActiveDiagScopeData(data);
  const topic = topicOverride || `${ctxInfo.title} · ${ctxInfo.accent}` || 'Analítica Cajuí QA';
  const baseCtx = ctxOverride || `${ctxInfo.obj?.headline_takeaway || ''} | KPIs: ${(ctxInfo.obj?.kpis_7 || []).map(k => `${k.label}=${k.value}`).join(', ')} | Pareto #1: ${(data.pareto_offenders?.[0]?.criterion || '—')}`;
  window.__aiAssistState = { topic, context: baseCtx, mode: defaultMode, lastBullets: [] };

  document.getElementById('detailModalBody').innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:14px;flex-wrap:wrap">
      <div style="display:flex;align-items:center;gap:10px">
        ${biCircleIcon('sparkle', 'brand', 38)}
        <div>
          <span class="cx-pill-slate">Assistente Analítico</span>
          <h2 style="font-size:17px;font-weight:800;margin-top:3px;color:#113933">${escapeHtml(topic)}</h2>
        </div>
      </div>
      <button type="button" class="btn btn-sm btn-ghost" onclick="closeModal()">Fechar</button>
    </div>
    <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px">
      ${[
        ['rewrite_directorate', 'Síntese para Diretoria'],
        ['deepen_dmaic', 'Aprofundar causa raiz'],
        ['build_5w2h', 'Gerar plano 5W2H'],
        ['test_hypothesis', 'Avaliar hipóteses'],
        ['curate_insights', 'Curar achados'],
      ].map(([m, lbl]) => `<button type="button" class="btn btn-sm ${m === defaultMode ? '' : 'btn-ghost'}" onclick="runAnalyticsAiAssistantPrompt('${m}')">${lbl}</button>`).join('')}
    </div>
    <div style="display:flex;gap:8px;margin-bottom:12px">
      <input id="aiAssistCustomInput" style="flex:1;padding:9px 12px;border-radius:9px;border:1px solid #CBD5E1;font-size:12.5px" placeholder="Descreva a análise ou ajuste de redação desejado...">
      <button type="button" class="btn btn-sm" onclick="runAnalyticsAiAssistantPrompt('custom')">Analisar</button>
    </div>
    <div id="aiAssistOutputBox" style="padding:14px;border-radius:11px;background:#F5F7F6;border:1px solid #DCE5E3;font-size:12.8px;line-height:1.58;white-space:pre-line;min-height:110px">Selecione um atalho acima ou escreva sua solicitação.</div>
    <div id="aiAssistActions" style="display:flex;gap:8px;flex-wrap:wrap;margin-top:12px"></div>`;
  document.getElementById('detailModal').classList.remove('hidden');
  runAnalyticsAiAssistantPrompt(defaultMode);
}

async function runAnalyticsAiAssistantPrompt(mode) {
  const st = window.__aiAssistState || { topic: 'Analítica', context: '' };
  const out = document.getElementById('aiAssistOutputBox');
  const acts = document.getElementById('aiAssistActions');
  const instr = document.getElementById('aiAssistCustomInput')?.value?.trim() || '';
  if (out) out.textContent = 'Processando os indicadores do recorte atual...';
  if (acts) acts.innerHTML = '';
  try {
    const res = await apiRequest('/api/analytics/ai-insight', {
      method: 'POST',
      body: JSON.stringify({ topic: st.topic, mode, instruction: instr, context: st.context }),
    });
    const text = res.insight || 'Sem resposta.';
    const bullets = res.suggested_bullets || [];
    window.__aiAssistState.lastText = text;
    window.__aiAssistState.lastBullets = bullets;
    if (out) out.textContent = text;
    if (acts) {
      acts.innerHTML = `
        <button type="button" class="btn btn-sm" style="background:#15803D;color:#fff" onclick="applyAiTextToHeadline()">Aplicar como síntese executiva</button>
        <button type="button" class="btn btn-sm btn-secondary" onclick="addCustomDiagnosticInsight(window.__aiAssistState.lastBullets?.[0] || window.__aiAssistState.lastText.slice(0,160))">Incluir nas notas do relatório</button>
        <button type="button" class="btn btn-sm btn-ghost" onclick="navigator.clipboard.writeText(window.__aiAssistState.lastText);showToast('Texto copiado.')">Copiar</button>`;
    }
  } catch (err) {
    if (out) out.textContent = 'Erro ao consultar assistente: ' + err.message;
  }
}

function applyAiTextToHeadline() {
  const data = state.lastAnalyticsData || {};
  const ctx = getActiveDiagScopeData(data);
  const txt = (window.__aiAssistState?.lastText || '').replace(/\n+/g, ' ').slice(0, 380);
  if (!txt) return;
  ensureAnalyticsCurated().headlineByScope[ctx.scopeKey] = txt;
  showToast('Síntese executiva atualizada.');
  closeModal();
  if (state.lastAnalyticsData) renderAnalyticsFromCache(state.lastAnalyticsData);
}

/* ---------- 8C. FORMAL WHITE-CANVAS HTML / PRINT-READY PDF REPORT ---------- */
function exportDiagnosticHtmlReport() {
  const data = state.lastAnalyticsData;
  if (!data) return;
  const ctx = getActiveDiagScopeData(data);
  const obj = ctx.obj || {};
  const cur = ensureAnalyticsCurated();
  const headline = cur.headlineByScope[ctx.scopeKey] || obj.headline_takeaway || '';
  const kpis = obj.kpis_7 || [];
  const off = obj.offenders_pp || obj.top_offending_operators || [];
  const def = obj.defenders_q1 || obj.top_defenders || [];
  const wq = (obj.weekly_monitoring_queue?.queue) || [];
  const cases = obj.real_cases || [];
  const w5 = obj.plan_5w2h || [];
  const gain = obj.gain_projection || {};
  const hyps = getEffectiveHypotheses(data).filter(h => h.include);
  const dt = new Date().toLocaleString('pt-BR');

  const htmlDoc = `<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>${escapeHtml(ctx.title)} · ${escapeHtml(ctx.accent)}</title>
    <style>
      body{font-family:'Segoe UI',Arial,sans-serif;background:#f5f7f6;color:#0f2421;margin:0;padding:24px}
      .sheet{max-width:1060px;margin:0 auto;background:#fff;border:1px solid #dce5e3;border-radius:14px;overflow:hidden;box-shadow:0 8px 28px rgba(17,57,51,.08)}
      .hero{padding:26px 32px;border-bottom:3px solid #113933;display:flex;justify-content:space-between;align-items:flex-end;gap:16px}
      .hero small{color:#1f7a6e;font-weight:700;letter-spacing:.08em;text-transform:uppercase;font-size:11px}
      .hero h1{margin:6px 0 4px;font-size:24px;color:#113933}.hero h1 span{color:#c2412d}
      .pad{padding:24px 32px}
      .callout{background:#f0f9f7;border:1px solid #bfe3da;border-left:4px solid #1f7a6e;padding:12px 16px;border-radius:10px;font-size:13px;margin-bottom:18px;line-height:1.5}
      .kgrid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:20px}
      .kbox{border:1px solid #e2e8f0;border-radius:10px;padding:11px 13px;background:#fff}
      .kbox small{font-size:10px;text-transform:uppercase;color:#64748b;font-weight:700;display:block}
      .kbox b{display:block;font-size:22px;margin:4px 0;color:#113933}.kbox.bad b{color:#c2412d}.kbox.ok b{color:#15803d}
      .kbox span{font-size:10.5px;color:#475569}
      h2{font-size:15px;color:#113933;border-bottom:2px solid #e2e8f0;padding-bottom:6px;margin:22px 0 10px}
      table{width:100%;border-collapse:collapse;font-size:11.5px;margin-bottom:14px}
      th{background:#113933;color:#fff;text-align:left;padding:8px 9px;font-weight:600}
      td{padding:7px 9px;border-bottom:1px solid #e2e8f0;vertical-align:top}
      .red{background:#fdf6f3}.grn{background:#f0faf5}
      .btn-print{position:fixed;right:24px;bottom:24px;background:#113933;color:#fff;border:0;padding:11px 20px;border-radius:99px;font-weight:700;cursor:pointer}
      @media print{.btn-print{display:none}body{padding:0;background:#fff}.sheet{box-shadow:none;border:0}}
    </style></head><body>
    <button class="btn-print" onclick="window.print()">Imprimir / Salvar PDF</button>
    <div class="sheet">
      <div class="hero"><div><small>Cajuí Fibra &amp; Móvel · Diagnóstico Executivo · ${dt}</small><h1>${escapeHtml(ctx.title)} <span>| ${escapeHtml(ctx.accent)}</span></h1><div style="color:#475569;font-size:13px">${escapeHtml(ctx.subtitle)}</div></div></div>
      <div class="pad">
        <div class="callout"><b>Síntese Executiva:</b> ${escapeHtml(headline)}</div>${obj.narrative_story ? `<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:16px;font-size:11.8px"><div style="border:1px solid #dce5e3;border-top:3px solid #113933;padding:10px;border-radius:8px"><b>Começo · Problema</b><p style="margin:4px 0 0">${escapeHtml(obj.narrative_story.beginning)}</p></div><div style="border:1px solid #dce5e3;border-top:3px solid #c2412d;padding:10px;border-radius:8px"><b>Meio · Causa raiz</b><p style="margin:4px 0 0">${escapeHtml(obj.narrative_story.middle)}</p></div><div style="border:1px solid #dce5e3;border-top:3px solid #15803d;padding:10px;border-radius:8px"><b>Fim · Plano</b><p style="margin:4px 0 0">${escapeHtml(obj.narrative_story.end)}</p></div></div>` : ""}
        <div class="kgrid">${kpis.map(k => `<div class="kbox ${k.ok ? 'ok' : 'bad'}"><small>${escapeHtml(k.label)}</small><b>${escapeHtml(k.value)}</b><span>Meta ${escapeHtml(k.target)} · MoM ${escapeHtml(k.delta_mom || k.gap || '')}</span></div>`).join('')}</div>
        ${wq.length ? `<h2>1. Principal Prioridade da Fila de Monitoria da Semana</h2><table><thead><tr><th>Operador</th><th>Quartil</th><th>Rec. 24h</th><th>QA</th><th>Evidência</th><th>Motivo</th></tr></thead><tbody>${wq.slice(0, 8).map(r => `<tr><td><b>${escapeHtml(r.agent_name)}</b></td><td>${escapeHtml(r.prev_quartile)} → ${escapeHtml(r.bpo_quartile)}</td><td>${r.recontact_24h_pct}%</td><td>${r.qa_score}</td><td class="${r.has_human_audit ? 'grn' : 'red'}">${escapeHtml(r.evidence_source)}</td><td>${escapeHtml(r.reason)}</td></tr>`).join('')}</tbody></table>` : ''}
        ${cases.length ? `<h2>2. O que o Operador Deixou de Fazer (Casos Reais)</h2><table><thead><tr><th>Caso · Operador</th><th>O que fez</th><th>O que deixou de fazer</th><th>Execução esperada</th></tr></thead><tbody>${cases.map(c => `<tr><td><b>${escapeHtml(c.case_title)}</b><br>${escapeHtml(c.agent_name)} (${escapeHtml(c.quartile)})</td><td>${escapeHtml(c.what_agent_did)}</td><td class="red">${escapeHtml(c.what_agent_missed)}</td><td class="grn">${escapeHtml(c.expected_execution)}</td></tr>`).join('')}</tbody></table>` : ''}
        <h2>3. Ofensores (Peso em p.p.) &amp; Defensores Q1</h2>
        <table><thead><tr><th>Operador</th><th>Q</th><th>QA (p.p.)</th><th>Rec. 24h (p.p.)</th><th>O que deixou de fazer</th></tr></thead><tbody>${off.map(o => `<tr><td><b>${escapeHtml(o.agent_name)}</b></td><td>${escapeHtml(o.bpo_quartile || '—')}</td><td><b>${o.qa_score}</b> (${Number(o.weight_qa_pp).toFixed(2)})</td><td>${o.recontact_24h_pct}% (${Number(o.weight_rec_pp).toFixed(2)})</td><td class="red">${escapeHtml(o.what_missed || '—')}</td></tr>`).join('')}</tbody></table>
        <table><thead><tr><th>Defensor Q1</th><th>QA (p.p.)</th><th>CSAT</th><th>Rec. 24h</th><th>Papel</th></tr></thead><tbody>${def.map(d => `<tr><td><b>${escapeHtml(d.agent_name)}</b></td><td><b>${d.qa_score}</b> (+${Math.abs(Number(d.weight_qa_pp)).toFixed(2)})</td><td>${d.csat}</td><td>${d.recontact_24h_pct}%</td><td class="grn">${escapeHtml(d.benchmark_role || 'Buddy P2P')}</td></tr>`).join('')}</tbody></table>
        ${gain.current_qa ? `<p style="font-size:12.5px;background:#f0faf5;border:1px solid #bbf7d0;padding:10px 14px;border-radius:8px"><b>Projeção de Ganhos (-50% falhas Q3/Q4):</b> QA <b>${gain.current_qa} → ${gain.base_qa}</b> (+${gain.gain_qa_base} pts) · Recontato 24h <b>${gain.current_rec}% → ${gain.base_rec}%</b> (-${gain.gain_rec_base} p.p.) · CSAT <b>${gain.current_csat} → ${gain.base_csat}</b>.</p>` : ''}
        ${(hyps.length || cur.extraInsights.length) ? `<h2>4. Notas e Hipóteses Validadas</h2><ul>${hyps.map(h => `<li><b>${escapeHtml(h.id)} (${escapeHtml(h.status_label)}):</b> ${escapeHtml(h.evidence)}</li>`).join('')}${cur.extraInsights.map(x => `<li>${escapeHtml(x)}</li>`).join('')}</ul>` : ''}
        ${w5.length ? `<h2>5. Plano de Ação 5W2H</h2><table><thead><tr><th>Frente</th><th>O quê</th><th>Quem</th><th>Quando</th><th>Como</th></tr></thead><tbody>${w5.map(p => `<tr><td><b>${escapeHtml(p.frente)}</b></td><td>${escapeHtml(p.what)}</td><td>${escapeHtml(p.who)}</td><td>${escapeHtml(p.when)}</td><td>${escapeHtml(p.how)}</td></tr>`).join('')}</tbody></table>` : ''}
        <p style="font-size:11px;color:#64748b;margin-top:20px">Emitido por ${escapeHtml(state.user?.full_name || 'Qualidade')} · Portal Cajuí QA (Dados 100% sintéticos — LGPD).</p>
      </div>
    </div></body></html>`;

  const blob = new Blob([htmlDoc], { type: 'text/html;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `diagnostico_executivo_cajui_${ctx.aud}_${new Date().toISOString().slice(0, 10)}.html`;
  document.body.appendChild(a);
  a.click();
  a.remove();
  window.open(url, '_blank');
  showToast('Relatório HTML aberto para impressão em PDF.');
}

function previewDispatchedEmail(idx) {
  const dp = (state.lastAnalyticsData?.recent_dispatches || [])[idx];
  if (!dp) return;
  const mailtoUrl = `mailto:${encodeURIComponent(dp.recipient_email)}?subject=${encodeURIComponent(dp.subject)}&body=${encodeURIComponent(dp.summary_text || '')}`;
  document.getElementById('detailModalBody').innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:12px;flex-wrap:wrap">
      <div>
        <span class="cx-pill-green">${escapeHtml(dp.status)} · ${escapeHtml(dp.delivery_mode)}</span>
        <h2 style="font-size:16px;font-weight:800;margin-top:4px;color:#113933">${escapeHtml(dp.subject)}</h2>
        <small style="color:var(--text-muted)">Para: <b>${escapeHtml(dp.recipient_name)}</b> &lt;${escapeHtml(dp.recipient_email)}&gt; · ${escapeHtml(dp.sent_by)} em ${escapeHtml(dp.created_at)}</small>
      </div>
      <div style="display:flex;gap:6px">
        <a class="btn btn-sm" href="${mailtoUrl}">Abrir no e-mail</a>
        <button class="btn btn-sm btn-ghost" onclick="closeModal()">Fechar</button>
      </div>
    </div>
    <pre style="white-space:pre-wrap;background:#F5F7F6;padding:14px;border-radius:10px;border:1px solid #E2E8F0;font-family:inherit;font-size:12.5px;line-height:1.55;max-height:58vh;overflow-y:auto">${escapeHtml(dp.summary_text || '')}</pre>`;
  document.getElementById('detailModal').classList.remove('hidden');
}

async function triggerDiagnosticEmailDispatch() {
  const btn = document.getElementById('dispatchDiagBtn');
  const dg = state.analyticsDiag || {};
  const flt = state.analyticsFilters || {};
  const hub = state.lastAnalyticsData?.diagnostic_hub || {};
  const coordVal = dg.coordination || flt.coordination || '';
  const filteredSups = coordVal ? (hub.by_supervisor || []).filter(s => s.coordination === coordVal) : (hub.by_supervisor || []);
  const supVal = dg.supervisor || flt.supervisor || (filteredSups[0]?.supervisor || '');
  if (btn) { btn.disabled = true; btn.textContent = 'Disparando...'; }
  try {
    const cur = ensureAnalyticsCurated();
    const ctxInfo = getActiveDiagScopeData(state.lastAnalyticsData || {});
    const curatedPayload = {
      headline: cur.headlineByScope[ctxInfo.scopeKey] || ctxInfo.obj?.headline_takeaway || '',
      extra_insights: cur.extraInsights || [],
      valid_hypotheses: getEffectiveHypotheses(state.lastAnalyticsData || {}).filter(h => h.include),
    };
    const res = await apiRequest('/api/analytics/dispatch-diagnostic', {
      method: 'POST',
      body: JSON.stringify({
        audience_type: dg.audience || 'supervisor_single',
        coordination: coordVal,
        supervisor: supVal,
        custom_email: (document.getElementById('diagCustomEmail')?.value || dg.customEmail || '').trim(),
        custom_note: (document.getElementById('diagCustomNote')?.value || dg.customNote || '').trim(),
        curated_insights: curatedPayload,
        ...flt,
      }),
    });
    playNotificationBeep('upload_done');
    showToast(res.message || 'Diagnóstico disparado com sucesso.');
    await renderAnalyticsView({ preserveScroll: true });
    if (res.dispatched && res.dispatched.length) {
      const first = res.dispatched[0];
      const mailto = `mailto:${encodeURIComponent(first.recipient_email)}?subject=${encodeURIComponent(first.subject)}&body=${encodeURIComponent(first.summary_text)}`;
      document.getElementById('detailModalBody').innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;flex-wrap:wrap;gap:8px">
          <div><span class="cx-pill-green">${res.count} diagnóstico(s) gerado(s)</span><h2 style="font-size:17px;font-weight:800;margin-top:4px;color:#113933">Confirmação de Disparo</h2></div>
          <button class="btn btn-sm btn-ghost" onclick="closeModal()">Fechar</button>
        </div>
        <div style="max-height:200px;overflow-y:auto;margin-bottom:12px"><table class="cx-table">
          <thead><tr><th>Destinatário</th><th>E-mail</th><th>Assunto</th><th>Status</th></tr></thead>
          <tbody>${res.dispatched.map(d => `<tr><td><b>${escapeHtml(d.recipient_name)}</b></td><td>${escapeHtml(d.recipient_email)}</td><td><small>${escapeHtml(d.subject)}</small></td><td><span class="cx-pill-slate">${escapeHtml(d.status)}</span></td></tr>`).join('')}</tbody>
        </table></div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px">
          <a class="btn btn-sm" href="${mailto}">Abrir no Outlook/Gmail</a>
          <button class="btn btn-sm btn-secondary" onclick="navigator.clipboard.writeText(${JSON.stringify(first.summary_text)});showToast('Texto copiado.')">Copiar texto</button>
        </div>
        <pre style="white-space:pre-wrap;background:#F5F7F6;padding:12px;border-radius:10px;border:1px solid #E2E8F0;font-family:inherit;font-size:12px;max-height:38vh;overflow-y:auto">${escapeHtml(first.summary_text)}</pre>`;
      document.getElementById('detailModal').classList.remove('hidden');
    }
  } catch (err) {
    showToast('Erro no disparo: ' + err.message, true);
  } finally {
    if (btn) { btn.disabled = false; btn.innerHTML = `${biIcon('mail', 14)} Disparar E-mail`; }
  }
}

/* ---------- 9. 16:9 WHITE-CANVAS CONSULTING PNG SLIDE (1600x900) ---------- */
function exportDiagnosticPng() {
  const data = state.lastAnalyticsData;
  if (!data) return;
  const ctxInfo = getActiveDiagScopeData(data);
  const { aud, scopeKey, obj } = ctxInfo;
  const cur = ensureAnalyticsCurated();
  const headline = cur.headlineByScope[scopeKey] || obj.headline_takeaway || '';
  const kpis7 = obj.kpis_7 || [];
  const off = obj.offenders_pp || obj.top_offending_operators || [];
  const def = obj.defenders_q1 || obj.top_defenders || [];
  const wqCov = obj.weekly_monitoring_queue?.coverage || {};
  const gain = obj.gain_projection || {};
  const w5 = obj.plan_5w2h || [];

  const canvas = document.createElement('canvas');
  canvas.width = 1600; canvas.height = 900;
  const ctx = canvas.getContext('2d');

  // Clean consulting canvas
  ctx.fillStyle = '#F5F7F6'; ctx.fillRect(0, 0, 1600, 900);
  ctx.fillStyle = '#113933'; ctx.fillRect(0, 0, 1600, 6);

  ctx.fillStyle = '#113933'; ctx.font = 'bold 34px Segoe UI, Arial, sans-serif';
  const titleFull = `${ctxInfo.title}  |  `;
  ctx.fillText(titleFull, 48, 62);
  const tW = ctx.measureText(titleFull).width;
  ctx.fillStyle = '#C2412D';
  ctx.fillText(ctxInfo.accent, 48 + tW, 62);

  ctx.fillStyle = '#526764'; ctx.font = '15px Segoe UI, Arial, sans-serif';
  ctx.fillText(`${ctxInfo.subtitle}  ·  ${new Date().toLocaleDateString('pt-BR')}`, 48, 90);

  function wrap(txt, x, y, maxW, lh, maxL = 2) {
    const words = String(txt || '').split(/\s+/);
    let line = '', row = 0;
    for (const w of words) {
      const test = line ? `${line} ${w}` : w;
      if (ctx.measureText(test).width > maxW && line) {
        ctx.fillText(line, x, y + row * lh);
        row++; if (row >= maxL) return;
        line = w;
      } else line = test;
    }
    if (line && row < maxL) ctx.fillText(line, x, y + row * lh);
  }

  // Executive callout pill
  ctx.fillStyle = '#F0F9F7'; ctx.strokeStyle = '#BFE3DA'; ctx.lineWidth = 1.5;
  ctx.beginPath(); ctx.roundRect(48, 114, 1504, 68, 14); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#1F7A6E'; ctx.beginPath(); ctx.arc(88, 148, 20, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#FFFFFF'; ctx.font = 'bold 14px Segoe UI, Arial, sans-serif'; ctx.fillText('QA', 77, 153);
  ctx.fillStyle = '#0F2421'; ctx.font = '15.5px Segoe UI, Arial, sans-serif';
  wrap(headline, 124, 143, 1400, 21, 2);

  // Top 4 white KPI cards
  kpis7.slice(0, 4).forEach((k, i) => {
    const bw = 361, gap = 20, bx = 48 + i * (bw + gap), by = 204, bh = 112;
    ctx.fillStyle = '#FFFFFF'; ctx.strokeStyle = '#E2E8F0'; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.roundRect(bx, by, bw, bh, 14); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#64748B'; ctx.font = 'bold 12px Segoe UI, Arial, sans-serif';
    ctx.fillText(k.label.toUpperCase(), bx + 20, by + 28);
    ctx.fillStyle = k.ok ? '#113933' : '#C2412D'; ctx.font = 'bold 34px Segoe UI, Arial, sans-serif';
    ctx.fillText(k.value, bx + 20, by + 72);
    ctx.fillStyle = '#64748B'; ctx.font = '12px Segoe UI, Arial, sans-serif';
    ctx.fillText(`Meta ${k.target}  ·  MoM ${k.delta_mom || k.gap || ''}  ·  WoW ${k.delta_wow || ''}`, bx + 20, by + 96);
  });

  // Left card: Offenders (p.p.)
  ctx.fillStyle = '#FFFFFF'; ctx.strokeStyle = '#E2E8F0'; ctx.lineWidth = 1.5;
  ctx.beginPath(); ctx.roundRect(48, 340, 960, 310, 14); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#113933'; ctx.font = 'bold 17px Segoe UI, Arial, sans-serif';
  ctx.fillText('Ofensores prioritários (peso em p.p. e evidência)', 70, 372);
  let oy = 406;
  off.slice(0, 4).forEach((o, i) => {
    ctx.fillStyle = i % 2 === 0 ? '#FDF6F3' : '#FFFFFF';
    ctx.fillRect(68, oy - 16, 920, 56);
    ctx.fillStyle = '#0F2421'; ctx.font = 'bold 13.5px Segoe UI, Arial, sans-serif';
    ctx.fillText(`${i + 1}. ${o.agent_name} (${o.bpo_quartile || '—'})  ·  QA ${o.qa_score} (${Number(o.weight_qa_pp).toFixed(2)} p.p.)  ·  Rec ${o.recontact_24h_pct}%`, 80, oy + 2);
    ctx.fillStyle = '#475569'; ctx.font = '12px Segoe UI, Arial, sans-serif';
    wrap(o.what_missed || '—', 80, oy + 22, 896, 16, 1);
    oy += 60;
  });

  // Right card: Defenders Q1 + Queue Gap
  ctx.fillStyle = '#FFFFFF'; ctx.strokeStyle = '#E2E8F0'; ctx.lineWidth = 1.5;
  ctx.beginPath(); ctx.roundRect(1028, 340, 524, 310, 14); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#113933'; ctx.font = 'bold 17px Segoe UI, Arial, sans-serif';
  ctx.fillText('Defensores Q1 & Fila da Semana', 1050, 372);
  let dy = 404;
  def.slice(0, 3).forEach((d, i) => {
    ctx.fillStyle = '#F2FAF5';
    ctx.beginPath(); ctx.roundRect(1050, dy - 14, 480, 48, 8); ctx.fill();
    ctx.fillStyle = '#145A3A'; ctx.font = 'bold 13px Segoe UI, Arial, sans-serif';
    ctx.fillText(`${i + 1}. ${d.agent_name}  ·  QA ${d.qa_score}  ·  CSAT ${d.csat}`, 1066, dy + 14);
    dy += 56;
  });
  ctx.fillStyle = '#FDF6F3';
  ctx.beginPath(); ctx.roundRect(1050, 578, 480, 54, 8); ctx.fill();
  ctx.fillStyle = '#8F2D1E'; ctx.font = 'bold 13px Segoe UI, Arial, sans-serif';
  ctx.fillText(`Lacuna Q3/Q4 sem escuta humana: ${wqCov.without_any_audit || 0}/${wqCov.q3q4_total || 0} HC (${wqCov.gap_pct || 0}%)`, 1066, 610);

  // Bottom card: Projection + 5W2H
  ctx.fillStyle = '#FFFFFF'; ctx.strokeStyle = '#E2E8F0'; ctx.lineWidth = 1.5;
  ctx.beginPath(); ctx.roundRect(48, 672, 1504, 168, 14); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#113933'; ctx.font = 'bold 17px Segoe UI, Arial, sans-serif';
  ctx.fillText(`Plano de ação & Projeção  |  QA ${gain.current_qa || 0} → ${gain.base_qa || 0} (+${gain.gain_qa_base || 0} pts)  ·  Recontato ${gain.current_rec || 0}% → ${gain.base_rec || 0}%`, 70, 704);
  w5.slice(0, 2).forEach((p, idx) => {
    const px = 70 + idx * 740, py = 724;
    ctx.fillStyle = '#F8FAFC'; ctx.strokeStyle = '#DCE5E3'; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.roundRect(px, py, 720, 96, 10); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#113933'; ctx.font = 'bold 13.5px Segoe UI, Arial, sans-serif';
    ctx.fillText(`${p.frente}  |  ${p.when}`, px + 16, py + 26);
    ctx.fillStyle = '#475569'; ctx.font = '12.5px Segoe UI, Arial, sans-serif';
    wrap(`${p.what}  (${p.who})`, px + 16, py + 50, 688, 18, 2);
  });

  ctx.fillStyle = '#64748B'; ctx.font = '12px Segoe UI, Arial, sans-serif';
  ctx.fillText('Cajuí Fibra & Móvel · Portal Cajuí QA · Dados 100% sintéticos (LGPD)', 48, 872);

  const dataUrl = canvas.toDataURL('image/png');
  const fname = `slide_executivo_cajui_${aud}_${new Date().toISOString().slice(0, 10)}.png`;
  const a = document.createElement('a'); a.href = dataUrl; a.download = fname;
  document.body.appendChild(a); a.click(); a.remove();
  playNotificationBeep('upload_done');
  showToast(`Slide PNG exportado: ${fname}`);

  document.getElementById('detailModalBody').innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;flex-wrap:wrap;gap:8px">
      <div><span class="cx-pill-green">Slide 16:9 (1600×900)</span><h2 style="font-size:16px;font-weight:800;margin-top:3px;color:#113933">${escapeHtml(fname)}</h2></div>
      <div style="display:flex;gap:6px">
        <a class="btn btn-sm" download="${escapeHtml(fname)}" href="${dataUrl}">Baixar PNG</a>
        <button class="btn btn-sm btn-secondary" onclick="exportDiagnosticHtmlReport()">Relatório HTML/PDF</button>
        <button class="btn btn-sm btn-ghost" onclick="closeModal()">Fechar</button>
      </div>
    </div>
    <img src="${dataUrl}" alt="Slide Executivo Cajuí" style="width:100%;border-radius:10px;border:1px solid #E2E8F0">`;
  document.getElementById('detailModal').classList.remove('hidden');
}

/* ---------- 10. MODALS (SCORECARD TOP 3 + OPERATOR DRILLDOWN + DRILLTHROUGH) ---------- */
function renderMiniEvolutionSvg(series, accentColor = '#2E8C83') {
  return renderKpiEvolutionSvg((series || []).map(x => ({ label: x.label, value: x.avg_score ?? x.value ?? 0, count: x.count })), 'qa_score', accentColor);
}

function openScorecardDiagnosticModal(scorecardId) {
  const sc = (state.lastAnalyticsData?.scorecard_diagnostics || []).find(x => x.scorecard_id === scorecardId);
  if (!sc) return;
  const ctxSummary = `Ficha: ${sc.scorecard_name} | Total: ${sc.count} monitorias | Média QA: ${sc.avg_score} | NCG: ${sc.zeroed_count} (${sc.zeroed_pct}%) | Pilar Dominante: ${sc.dominant_pillar} | Top 3 Erros: ${(sc.top3_errors || []).map(e => `${e.criterion} (${e.count}x)`).join('; ')} | Top Supervisões Ofensoras: ${(sc.top_offending_sups || []).map(s => `${s.name} (${s.count})`).join(', ')}`;
  document.getElementById('detailModalBody').innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;margin-bottom:14px;flex-wrap:wrap">
      <div>
        <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:4px">
          <span class="badge badge-voice">${escapeHtml(sc.scorecard_id)}</span>
          <span class="badge ${sc.avg_score >= 90 ? 'badge-success' : (sc.avg_score >= 70 ? 'badge-warning' : 'badge-danger')}">Nota Média: ${sc.avg_score}</span>
          <span class="badge badge-danger">NCG: ${sc.zeroed_pct}% (${sc.zeroed_count})</span>
          <span class="badge badge-gold"> ${sc.above_target} acima meta</span>
        </div>
        <h2 style="font-family:'Archivo Black',sans-serif;font-size:18px">${escapeHtml(sc.scorecard_name)}</h2>
        <span style="font-size:12px;color:var(--text-muted)">Pilar dominante de impacto: <b>${escapeHtml(sc.dominant_pillar)}</b> · Base: ${sc.count} monitorias</span>
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap">
        <button class="btn btn-sm btn-secondary" onclick="closeModal();toggleAnalyticsCrossFilter('scorecard_id','${escapeHtml(sc.scorecard_id)}')">Filtrar Painel para esta Ficha</button>
        <button class="btn btn-sm btn-ghost" onclick="closeModal()">Fechar</button>
      </div>
    </div>

    <div style="padding:13px 15px;border-radius:12px;background:var(--ai-bg);border:1.5px solid rgba(109,91,208,.35);margin-bottom:14px">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:6px;flex-wrap:wrap">
        <strong style="font-size:13px;color:var(--ai-accent)">Insight Diagnóstico da IA Cajuí</strong>
        <button type="button" class="btn btn-ai btn-sm" id="scAiInsightBtn" onclick="requestLiveAiAnalyticsInsight('scAiInsightBody','scAiInsightBtn','${escapeHtml(sc.scorecard_name).replace(/'/g, "\\'")}','${escapeHtml(ctxSummary).replace(/'/g, "\\'")}','${escapeHtml(sc.auto_insight).replace(/'/g, "\\'")}')">Aprofundar com IA Generativa</button>
      </div>
      <div id="scAiInsightBody" style="font-size:12.5px;line-height:1.55;white-space:pre-line">${escapeHtml(sc.auto_insight)}</div>
    </div>

    <div class="grid-2" style="margin-bottom:14px">
      <div style="border:1px solid var(--border);border-radius:12px;padding:12px">
        <h3 style="font-size:13.5px;margin-bottom:8px">Top 3 Principais Erros nesta Ficha</h3>
        ${(sc.top3_errors || []).length ? sc.top3_errors.map((e, i) => `
          <div style="padding:8px;border-radius:9px;background:${i === 0 ? 'var(--danger-bg)' : 'var(--surface-bg)'};border:1px solid var(--border);margin-bottom:6px">
            <div style="display:flex;justify-content:space-between;gap:8px;font-size:12px">
              <b>#${i + 1} · ${escapeHtml(e.criterion)}</b>
              <span class="badge badge-danger" style="flex-shrink:0">${e.count}x (${e.pct}%)</span>
            </div>
            <div class="pbi-bullet-track"><div class="pbi-bullet-fill" style="width:${Math.min(100, e.pct)}%;background:var(--danger)"></div></div>
          </div>`).join('') : '<p style="font-size:12px;color:var(--success)">Nenhum erro recorrente registrado nesta ficha!</p>'}
      </div>
      <div style="border:1px solid var(--border);border-radius:12px;padding:12px">
        <h3 style="font-size:13.5px;margin-bottom:8px">Pilares que Afetam esta Ficha</h3>
        ${(sc.pillar_breakdown || []).map(p => `
          <div style="margin-bottom:7px;font-size:12px">
            <div style="display:flex;justify-content:space-between"><span><b>${escapeHtml(p.pillar)}</b></span><span>${p.count} (${p.pct}%)</span></div>
            <div class="pbi-bullet-track"><div class="pbi-bullet-fill" style="width:${p.pct}%;background:${p.pillar.includes('Sem Desvio') ? 'var(--success)' : 'var(--brand-dark)'}"></div></div>
          </div>`).join('')}
      </div>
    </div>

    <div class="grid-3">
      <div style="border:1px solid var(--border);border-radius:11px;padding:10px;font-size:12px">
        <b style="display:block;margin-bottom:6px">Coordenações Ofensoras</b>
        ${(sc.top_offending_coords || []).map(x => `<div style="display:flex;justify-content:space-between;padding:3px 0"><span>${escapeHtml(x.name)}</span><span class="badge badge-warning">${x.count}</span></div>`).join('') || '<span style="color:var(--text-muted)">Sem desvios</span>'}
      </div>
      <div style="border:1px solid var(--border);border-radius:11px;padding:10px;font-size:12px">
        <b style="display:block;margin-bottom:6px">Supervisões Ofensoras</b>
        ${(sc.top_offending_sups || []).map(x => `<div style="display:flex;justify-content:space-between;padding:3px 0;cursor:pointer" onclick="closeModal();toggleAnalyticsCrossFilter('supervisor','${escapeHtml(x.name).replace(/'/g, "\\'")}')"><span>${escapeHtml(x.name)}</span><span class="badge badge-danger">${x.count}</span></div>`).join('') || '<span style="color:var(--text-muted)">Sem desvios</span>'}
      </div>
      <div style="border:1px solid var(--border);border-radius:11px;padding:10px;font-size:12px">
        <b style="display:block;margin-bottom:6px">Operadores c/ Mais Desvios</b>
        ${(sc.top_offending_agents || []).map(x => `<div style="display:flex;justify-content:space-between;padding:3px 0"><span>${escapeHtml(x.name)}</span><span class="badge badge-danger">${x.count}</span></div>`).join('') || '<span style="color:var(--text-muted)">Sem desvios</span>'}
      </div>
    </div>`;
  document.getElementById('detailModal').classList.remove('hidden');
}

async function requestLiveAiAnalyticsInsight(bodyId, btnId, topic, contextTxt, fallbackTxt) {
  const btn = document.getElementById(btnId);
  const body = document.getElementById(bodyId);
  if (btn) { btn.disabled = true; btn.textContent = 'Gerando insight IA...'; }
  try {
    const res = await apiRequest('/api/analytics/ai-insight', {
      method: 'POST',
      body: JSON.stringify({ topic, context: contextTxt, fallback: fallbackTxt }),
    });
    if (body) body.textContent = res.insight || fallbackTxt;
    playNotificationBeep('upload_done');
  } catch (err) {
    if (body) body.textContent = fallbackTxt || err.message;
  } finally {
    if (btn) { btn.disabled = false; btn.textContent = 'Atualizar Insight IA'; }
  }
}

async function openOperatorEvolutionModal(empId) {
  document.getElementById('detailModalBody').innerHTML = '<div style="padding:28px;text-align:center;color:var(--text-muted)">Carregando Raio-X do Operador (MoM 4 Meses · WoW 4 Semanas · KPIs)...</div>';
  document.getElementById('detailModal').classList.remove('hidden');
  try {
    const op = await apiRequest(`/api/analytics/operator/${encodeURIComponent(empId)}`);
    const k = op.kpis || {};
    document.getElementById('detailModalBody').innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;margin-bottom:14px;flex-wrap:wrap">
        <div>
          <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:4px">
            <span class="badge badge-voice">${escapeHtml(op.employee_id)}</span>
            <span class="badge">${escapeHtml(op.sector)}</span>
            <span class="badge">${escapeHtml(op.supervisor)}</span>
            <span class="badge badge-voice">Pilar atenção: ${escapeHtml(op.top_pillar)}</span>
          </div>
          <h2 style="font-family:'Archivo Black',sans-serif;font-size:18px">Raio-X Individual · ${escapeHtml(op.agent_name)}</h2>
          <span style="font-size:12px;color:var(--text-muted)">${escapeHtml(op.coordination)} · ${op.evaluations.length} monitorias registradas no histórico longitudinal</span>
          ${op.powerbi_profile ? `<div style="margin-top:6px;display:flex;gap:6px;flex-wrap:wrap;font-size:11.5px">
            <span class="badge badge-success">Power BI: ${escapeHtml(op.powerbi_profile.site_operacao)} (${escapeHtml(op.powerbi_profile.regime_trabalho)})</span>
            <span class="badge badge-voice">${escapeHtml(op.powerbi_profile.canal_exclusivo)}</span>
            <span class="badge">Log: ${escapeHtml(op.powerbi_profile.hora_log_media)} · NR-17: ${escapeHtml(op.powerbi_profile.pausa_1_10min)} / ${escapeHtml(op.powerbi_profile.pausa_lanche_20min)} / ${escapeHtml(op.powerbi_profile.pausa_2_10min)}</span>
            <span class="badge">${escapeHtml(op.powerbi_profile.faixa_senioridade)} (${op.powerbi_profile.tempo_empresa_meses}m)</span>
          </div>` : ''}
        </div>
        <button class="btn btn-ghost btn-sm" onclick="closeModal()">Fechar</button>
      </div>
      <div class="kpi-strip" style="margin-bottom:14px">
        <div class="kpi-strip-grid" style="grid-template-columns:repeat(auto-fit,minmax(125px,1fr))">
          <div class="kpi-pill"><small>Nota QA</small><b>${k.qa_score ?? '—'}</b></div>
          <div class="kpi-pill"><small>CSAT (≥4,0)</small><b>${k.csat ?? '—'}</b></div>
          <div class="kpi-pill"><small>Recontato 24h</small><b>${k.recontact_24h_pct ?? '—'}%</b></div>
          <div class="kpi-pill"><small>Rechamada 7d</small><b>${k.repeat_7d_pct ?? '—'}%</b></div>
          <div class="kpi-pill"><small>TMA</small><b>${k.tma_sec ?? '—'}s</b></div>
          <div class="kpi-pill"><small>Escalon. L2</small><b>${k.l2_escalation_pct ?? '—'}%</b></div>
        </div>
      </div>
      <div style="padding:12px 14px;border-radius:11px;background:var(--ai-bg);border:1px solid rgba(109,91,208,.32);margin-bottom:14px;font-size:12.5px">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;gap:8px;flex-wrap:wrap">
          <b style="color:var(--ai-accent)">Insight Individual de Coaching (IA Cajuí)</b>
          <button type="button" class="btn btn-ai btn-sm" id="opAiBtn" onclick="requestLiveAiAnalyticsInsight('opAiBody','opAiBtn','Operador ${escapeHtml(op.agent_name).replace(/'/g, "\\'")}','QA=${k.qa_score} CSAT=${k.csat} Rec24h=${k.recontact_24h_pct}% TMA=${k.tma_sec}s Pilar=${escapeHtml(op.top_pillar)} Erros=${escapeHtml((op.top_errors || []).map(x => x.criterion).join('; ')).replace(/'/g, "\\'")}','${escapeHtml(op.ai_coaching_insight).replace(/'/g, "\\'")}')">Gerar Plano 1:1 com IA</button>
        </div>
        <div id="opAiBody" style="white-space:pre-line">${escapeHtml(op.ai_coaching_insight)}</div>
      </div>
      <div class="grid-2" style="margin-bottom:14px">
        <div style="border:1px solid var(--border);border-radius:12px;padding:12px"><h3 style="font-size:13px;margin-bottom:6px">Evolução Mês contra Mês (${op.powerbi_profile && (op.powerbi_profile.series_12m || []).length ? `${op.powerbi_profile.series_12m.length} Meses Power BI` : '4 Meses'})</h3>${renderMiniEvolutionSvg((op.powerbi_profile && (op.powerbi_profile.series_12m || []).length) ? op.powerbi_profile.series_12m.map(x => ({ label: x.label, avg_score: x.nota_qa, count: x.qtd_monitorias })) : op.mom, '#2E8C83')}</div>
        <div style="border:1px solid var(--border);border-radius:12px;padding:12px"><h3 style="font-size:13px;margin-bottom:6px">Evolução Semana contra Semana (${op.powerbi_profile && (op.powerbi_profile.series_weekly_nov_dez || []).length ? '9 Semanas Nov/Dez Power BI' : '4 Semanas'})</h3>${renderMiniEvolutionSvg((op.powerbi_profile && (op.powerbi_profile.series_weekly_nov_dez || []).length) ? op.powerbi_profile.series_weekly_nov_dez.map(x => ({ label: x.label, avg_score: x.nota_qa, count: x.volume })) : op.wow, '#6D5BD0')}</div>
      </div>
      <div style="max-height:220px;overflow-y:auto"><table>
        <thead><tr><th>Data</th><th>ID</th><th>Ficha · Canal</th><th>Pilar</th><th>Avaliador</th><th>Nota</th><th></th></tr></thead>
        <tbody>${(op.evaluations || []).map(e => `<tr>
          <td>${escapeHtml(e.contact_date)}</td>
          <td><code style="font-size:10.5px">${escapeHtml(e.evaluation_id)}</code></td>
          <td>${escapeHtml(e.scorecard_name)} · <small>${escapeHtml(e.channel)}</small></td>
          <td><small>${escapeHtml(e.root_cause_pillar)}</small></td>
          <td><small>${escapeHtml(e.evaluator_name)}</small></td>
          <td><span class="badge ${e.is_zeroed_ncg ? 'badge-danger' : (e.final_score >= 90 ? 'badge-success' : 'badge-warning')}">${e.final_score}</span></td>
          <td><button class="btn btn-sm btn-ghost" onclick="closeModal();openEvaluationDetail('${escapeHtml(e.evaluation_id)}')">Abrir</button></td>
        </tr>`).join('')}</tbody>
      </table></div>`;
  } catch (err) {
    document.getElementById('detailModalBody').innerHTML = `<div class="card">Erro ao carregar operador: ${escapeHtml(err.message)}</div>`;
  }
}

function openAnalyticsDrillthrough() {
  const rows = state.lastAnalyticsData?.filtered_evaluations || [];
  document.getElementById('detailModalBody').innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">
      <div>
        <h2 style="font-family:'Archivo Black',sans-serif;font-size:17px">Drill-Through · Monitorias do Filtro (${rows.length})</h2>
        <span style="font-size:12px;color:var(--text-muted)">Clique em "Abrir" para inspecionar transcrição/áudio ou no nome do operador para ver sua evolução MoM/WoW.</span>
      </div>
      <button class="btn btn-ghost btn-sm" onclick="closeModal()">Fechar</button>
    </div>
    ${rows.length ? `<div style="max-height:62vh;overflow-y:auto"><table>
      <thead><tr><th>ID</th><th>Operador (clique p/ MoM/WoW)</th><th>Ficha · Canal</th><th>Pilar</th><th>Nota</th><th></th></tr></thead>
      <tbody>${rows.map(r => `<tr>
        <td><code style="font-size:11px">${escapeHtml(r.evaluation_id)}</code></td>
        <td><a href="javascript:void(0)" onclick="openOperatorEvolutionModal('${escapeHtml(r.agent_employee_id)}')" style="font-weight:700;color:var(--brand-dark)">${escapeHtml(r.agent_name)}</a><br><small style="color:var(--text-muted)">${escapeHtml(r.supervisor_name)}</small></td>
        <td>${escapeHtml(r.scorecard_name)}<br><small style="color:var(--text-muted)">${escapeHtml(r.channel)} · ${escapeHtml(r.product)}</small></td>
        <td><small>${escapeHtml(r.root_cause_pillar)}</small></td>
        <td><span class="badge ${r.is_zeroed_ncg ? 'badge-danger' : (r.final_score >= 90 ? 'badge-success' : 'badge-warning')}">${r.final_score}</span>${r.is_above_target ? ' <span class="badge badge-gold"></span>' : ''}</td>
        <td><button class="btn btn-sm btn-secondary" onclick="closeModal();openEvaluationDetail('${escapeHtml(r.evaluation_id)}')">Abrir</button></td>
      </tr>`).join('')}</tbody>
    </table></div>` : '<p style="color:var(--text-muted)">Nenhuma monitoria neste recorte.</p>'}`;
  document.getElementById('detailModal').classList.remove('hidden');
}

/* ---------- 11. MAIN ANALYTICS VIEW CONTROLLER (ZERO SCROLL JUMP!) ---------- */
async function renderAnalyticsView(opts = {}) {
  const container = document.getElementById('view-analytics');
  const savedY = opts.preserveScroll ? getCurrentScrollY() : 0;
  const alreadyRendered = Boolean(state.lastAnalyticsData && container.innerHTML.trim().length > 120);

  if (alreadyRendered) {
    showBiUpdatingBadge(true);
  } else {
    container.innerHTML = '<div class="card" style="padding:30px;text-align:center;color:var(--text-muted)">Carregando Analítica Executiva · Cajuí QA...</div>';
  }

  let data;
  try {
    const params = new URLSearchParams();
    Object.entries(state.analyticsFilters || {}).forEach(([k, v]) => { if (v) params.set(k, v); });
    data = await apiRequest(`/api/analytics/operational${params.toString() ? '?' + params.toString() : ''}`);
    state.lastAnalyticsData = data;
  } catch (err) {
    showBiUpdatingBadge(false);
    container.innerHTML = `<div class="card" style="border-left:4px solid var(--danger)"><b style="color:var(--danger)">Erro ao carregar Analítica Operacional:</b> ${escapeHtml(err.message)}<br><button class="btn btn-sm" style="margin-top:10px" onclick="renderAnalyticsView()">Tentar novamente</button></div>`;
    return;
  }

  showBiUpdatingBadge(false);
  renderAnalyticsFromCache(data);
  if (opts.preserveScroll && savedY > 0) {
    restoreScrollY(savedY);
  }
}

function renderAnalyticsFromCache(data) {
  const container = document.getElementById('view-analytics');
  const fo = data.filter_options || {};
  const flt = state.analyticsFilters || {};
  const tab = state.analyticsTab || 'overview';
  const showSec = name => (tab === 'all' || tab === name);

  const cov = data.supervisor_coverage || { total_supervisors: 14, supervisors_monitored: 0, supervisors_not_monitored: 14, supervisors_who_audited: 0, supervisors_who_did_not_audit: 14 };
  const pareto = data.pareto_offenders || [];
  const corr = data.kpi_correlations || { sample_size: 0, pairs: [] };
  const scDiagsAll = data.scorecard_diagnostics || [];
  const scDiags = state.analyticsScFilter ? scDiagsAll.filter(x => x.scorecard_id === state.analyticsScFilter) : scDiagsAll;
  const calIns = data.calibration_insights || { kpis: {}, most_calibrated_supervisors: [], most_uncalibrated_supervisors: [] };
  const calK = calIns.kpis || {};
  const calWeekly = data.calibration_weekly || { weekly_summary: [], supervisor_weekly: [], top_divergent_criteria: [], deep_narrative: '' };
  const qSummary = data.quartile_summary || [];
  const topPerfs = data.top_performers || [];
  const prioQueue = data.priority_to_monitor || [];
  const kpiOff = data.kpi_offenders || {};
  const hierOff = data.hierarchy_offenders || { management: [], coordination: [], supervision: [] };
  const kpiCardsPack = data.kpi_cards_mom || { cards: [], mom_by_kpi: {}, wow_by_kpi: {} };
  const evoKpi = state.analyticsEvoKpi || 'qa_score';
  const evoCfg = BI_KPI_CONFIG[evoKpi] || BI_KPI_CONFIG.qa_score;
  const momSeriesKpi = (kpiCardsPack.mom_by_kpi || {})[evoKpi] || [];
  const wowSeriesKpi = (kpiCardsPack.wow_by_kpi || {})[evoKpi] || [];
  const teamMomWow = data.team_mom_wow || [];
  const spotOps = data.spotlight_operators || [];
  const fivePillars = data.five_pillars_clean || data.by_pillar || [];
  const fraudNcg = data.fraud_ncg_breakdown || [];
  const specialUnits = data.special_units || [];

  const pieScorecard = (data.by_scorecard || []).map(x => ({ label: x.name, value: x.count, filterValue: x.scorecard_id, avg_score: x.avg_score, zeroed_pct: x.zeroed_pct }));
  const pieChannel = (data.by_channel || []).map(x => ({ label: x.name, value: x.count, avg_score: x.avg_score, zeroed_pct: x.zeroed_pct }));
  const pieProduct = (data.by_product || []).map(x => ({ label: x.name, value: x.count, avg_score: x.avg_score, zeroed_pct: x.zeroed_pct }));
  const pieSupervisor = (data.by_supervisor || []).map(x => ({ label: x.name, value: x.count, avg_score: x.avg_score, zeroed_pct: x.zeroed_pct }));
  const pieSupMonitored = [
    { label: 'Supervisores com equipe monitorada', value: cov.supervisors_monitored, color: '#2E8C83' },
    { label: 'Sem monitoria ainda', value: cov.supervisors_not_monitored, color: '#DCE5E3' },
  ];
  const pieSupAudited = [
    { label: 'Supervisores que realizaram monitorias', value: cov.supervisors_who_audited, color: '#6D5BD0' },
    { label: 'Ainda não monitoraram', value: cov.supervisors_who_did_not_audit, color: '#E4DFEE' },
  ];

  const chipLabels = {
    coordination: 'Coordenação', supervisor: 'Supervisão', site: 'Site', modality: 'Modalidade', channel: 'Canal', product: 'Produto',
    scorecard_id: 'Ficha', pillar: 'Pilar', kpi_filter: 'KPI', above_target_only: ' Acima Meta', ncg_only: 'Somente NCG', quartile: 'Quartil',
  };
  const pbiFeed = data.powerbi_feed || { connected: false };
  const activeFilterChips = [];
  Object.entries(flt).forEach(([k, v]) => {
    if (v) {
      const dispVal = k === 'kpi_filter' ? (BI_KPI_FILTER_LABELS[v] || v) : (v === '1' ? 'Sim' : v);
      activeFilterChips.push(`<span class="pbi-chip active" onclick="updateAnalyticsFilter('${k}','')">${chipLabels[k] || k}: ${escapeHtml(dispVal)} ×</span>`);
    }
  });

  // Calibration filtered rows
  const calFlt = state.analyticsCalFilter || 'all';
  const calSupRows = (calWeekly.supervisor_weekly || []).filter(s =>
    calFlt === 'calibrated' ? s.overall_match_pct >= 85 : (calFlt === 'priority' ? s.overall_match_pct < 85 : true)
  );
  const calInsightCtx = `Match Geral: ${calK.global_match_pct || 0}% | Match NCG: ${calK.global_ncg_match_pct || 0}% | Falsos 100: ${calK.false_100_detected || 0} | ${calWeekly.deep_narrative || ''}`;

  container.innerHTML = `
    <!-- TOP BI RIBBON -->
    <div class="pbi-slicer-ribbon">
      <div class="pbi-chip-bar">
        <span style="font-size:11px;text-transform:uppercase;letter-spacing:.1em;color:#8CEBE0;font-weight:800;margin-right:4px">Analítica Executiva</span>
        <button type="button" class="pbi-chip ${flt.above_target_only === '1' ? 'active-gold' : ''}" onclick="toggleAnalyticsCrossFilter('above_target_only','1')"> Acima Meta (${data.above_target_count || 0})</button>
        <button type="button" class="pbi-chip ${flt.ncg_only === '1' ? 'active-red' : ''}" onclick="toggleAnalyticsCrossFilter('ncg_only','1')">Somente NCG (${data.zeroed_count || 0})</button>
        ${['Q1', 'Q2', 'Q3', 'Q4'].map(qc => `<button type="button" class="pbi-chip ${flt.quartile === qc ? 'active' : ''}" onclick="toggleAnalyticsCrossFilter('quartile','${qc}')">${qc}</button>`).join('')}
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap">
        <button type="button" class="pbi-chip cx-ai-icon-btn" onclick="openAnalyticsAiAssistantModal('deepen_dmaic')" title="Assistente Analítico" aria-label="Assistente Analítico">${biIcon('sparkle', 15)}</button>
        ${pbiFeed.connected ? `<button type="button" id="syncPowerBiBtn" class="pbi-chip" style="background:rgba(27,135,85,.28);border-color:#4ADE80;color:#D1FAE5" onclick="syncPowerBiNow()" title="Sincronizar Star Schema Power BI (${pbiFeed.counts.colaboradores} colab · ${pbiFeed.counts.operadores} ops · 12M + Semanal)">Power BI Sync (${pbiFeed.counts.operadores} ops)</button>` : ''}
        <button type="button" class="pbi-chip" onclick="openAnalyticsDrillthrough()">Drill-Through (${data.total_evaluations})</button>
        ${activeFilterChips.length ? `<button type="button" class="pbi-chip active-red" onclick="clearAnalyticsFilters()">× Limpar Todos (${activeFilterChips.length})</button>` : ''}
        ${hasPermission('export_csv') ? `<button type="button" class="pbi-chip" onclick="downloadCsvExport()">Exportar CSV</button>` : ''}
      </div>
    </div>

    <!-- STICKY ACTIVE FILTERS BAR (NEVER LOSE TRACK WHILE SCROLLING!) -->
    ${activeFilterChips.length ? `<div class="bi-sticky-filters">
      <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">
        <span style="font-size:11px;font-weight:800;color:#8CEBE0">FILTROS ATIVOS:</span>
        ${activeFilterChips.join('')}
      </div>
      <button type="button" class="pbi-chip active-red" onclick="clearAnalyticsFilters()">× Limpar Todos</button>
    </div>` : ''}

    <!-- GLOBAL FILTER BAR WITH KPI, SITE & MODALITY FILTERS (CONNECTED TO POWER BI STAR SCHEMA) -->
    <div class="filter-bar" style="grid-template-columns:repeat(auto-fit,minmax(145px,1fr))">
      <div class="field"><label>Coordenação</label><select onchange="updateAnalyticsFilter('coordination',this.value)"><option value="">Todas</option>${(fo.coordinations || []).map(c => `<option value="${escapeHtml(c)}" ${flt.coordination === c ? 'selected' : ''}>${escapeHtml(c)}</option>`).join('')}</select></div>
      <div class="field"><label>Supervisão (14)</label><select onchange="updateAnalyticsFilter('supervisor',this.value)"><option value="">Todas (14)</option>${(fo.supervisors || []).map(s => `<option value="${escapeHtml(s)}" ${flt.supervisor === s ? 'selected' : ''}>${escapeHtml(s)}</option>`).join('')}</select></div>
      <div class="field"><label>Site (Power BI)</label><select onchange="updateAnalyticsFilter('site',this.value)"><option value="">Todos Sites</option>${(fo.sites || []).map(s => `<option value="${escapeHtml(s)}" ${flt.site === s ? 'selected' : ''}>${escapeHtml(s)}</option>`).join('')}</select></div>
      <div class="field"><label>Modalidade (Power BI)</label><select onchange="updateAnalyticsFilter('modality',this.value)"><option value="">Todas</option>${(fo.modalities || []).map(m => `<option value="${escapeHtml(m)}" ${flt.modality === m ? 'selected' : ''}>${escapeHtml(m)}</option>`).join('')}</select></div>
      <div class="field"><label>Filtro de KPIs</label><select onchange="updateAnalyticsFilter('kpi_filter',this.value)"><option value="">Todos os KPIs</option>${Object.entries(BI_KPI_FILTER_LABELS).map(([k, lbl]) => `<option value="${k}" ${flt.kpi_filter === k ? 'selected' : ''}>${escapeHtml(lbl)}</option>`).join('')}</select></div>
      <div class="field"><label>Canal</label><select onchange="updateAnalyticsFilter('channel',this.value)"><option value="">Todos</option>${(fo.channels || []).map(c => `<option value="${escapeHtml(c)}" ${flt.channel === c ? 'selected' : ''}>${escapeHtml(c)}</option>`).join('')}</select></div>
      <div class="field"><label>Ficha de Monitoria</label><select onchange="updateAnalyticsFilter('scorecard_id',this.value)"><option value="">Todas</option>${(fo.scorecards || []).map(([id, nm]) => `<option value="${escapeHtml(id)}" ${flt.scorecard_id === id ? 'selected' : ''}>${escapeHtml(nm)}</option>`).join('')}</select></div>
      <div class="field"><label>5 Pilares Causa Raiz</label><select onchange="updateAnalyticsFilter('pillar',this.value)"><option value="">Todos</option>${(fo.pillars || []).map(p => `<option value="${escapeHtml(p)}" ${flt.pillar === p ? 'selected' : ''}>${escapeHtml(p)}</option>`).join('')}</select></div>
    </div>

    <!-- SEGMENTED BI SUB-TABS (CRISP MONOCHROME ICONS) -->
    <div class="bi-subtabs">
      <button type="button" class="bi-subtab-btn ${tab === 'overview' ? 'active' : ''}" onclick="setAnalyticsTab('overview')">${biIcon('barChart', 14)} Visão Geral &amp; KPIs</button>
      <button type="button" class="bi-subtab-btn ${tab === 'matrix_pareto' ? 'active' : ''}" onclick="setAnalyticsTab('matrix_pareto')">${biIcon('grid', 14)} Matriz, Pareto &amp; Correlações</button>
      <button type="button" class="bi-subtab-btn ${tab === 'quartiles_trend' ? 'active' : ''}" onclick="setAnalyticsTab('quartiles_trend')">${biIcon('trendUp', 14)} Quartis, Evolução &amp; Tendência</button>
      <button type="button" class="bi-subtab-btn ${tab === 'calibration' ? 'active' : ''}" onclick="setAnalyticsTab('calibration')">${biIcon('target', 14)} Calibração</button>
      <button type="button" class="bi-subtab-btn ${tab === 'diagnostic' ? 'active-green' : ''}" onclick="setAnalyticsTab('diagnostic')" style="${tab !== 'diagnostic' ? 'color:#113933;border-color:rgba(31,122,110,.35);background:#F0F9F7' : ''}">${biIcon('briefcase', 14)} Diagnóstico Executivo &amp; Disparo</button>
      <button type="button" class="bi-subtab-btn ${tab === 'all' ? 'active' : ''}" onclick="setAnalyticsTab('all')" style="margin-left:auto">${biIcon('layers', 14)} Visão Completa</button>
    </div>
<!-- EXECUTIVE INTERACTIVE KPI STRIP (HIDDEN ON DIAGNOSTIC TAB TO AVOID DUPLICATION) -->
    ${tab !== 'diagnostic' ? (() => {
      const kPeriod = state.analyticsKpiPeriod || 'mom';
      return `<div class="cx-strip-bar">
        <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">
          <span class="cx-strip-title">Indicadores Executivos · ${kPeriod === 'wow' ? 'Evolução Semanal (WoW)' : 'Evolução Mensal (MoM)'}</span>
          <span class="cx-strip-hint">Clique no card para filtrar ofensores fora da meta</span>
          ${flt.kpi_filter ? `<button type="button" class="cx-pill-rose" style="border:0;cursor:pointer" onclick="updateAnalyticsFilter('kpi_filter','')">Filtro ativo ×</button>` : ''}
        </div>
        <div class="cx-strip-toggle" role="tablist" aria-label="Período dos KPIs">
          <button type="button" class="${kPeriod === 'mom' ? 'active' : ''}" onclick="setKpiStripPeriod('mom')">Mensal (MoM)</button>
          <button type="button" class="${kPeriod === 'wow' ? 'active' : ''}" onclick="setKpiStripPeriod('wow')">Semanal (WoW)</button>
        </div>
      </div>
      <div class="kpi-mom-grid">
        ${(kpiCardsPack.cards || []).map(c => {
          const isSel = flt.kpi_filter === c.filter_code;
          const col = c.on_target ? '#15803D' : '#C2412D';
          const activeSeries = (kPeriod === 'wow' && (kpiCardsPack.wow_by_kpi || {})[c.key]?.length) ? kpiCardsPack.wow_by_kpi[c.key] : (c.mom || []);
          const lastVal = activeSeries.length ? Number(activeSeries[activeSeries.length - 1].value) : Number(c.current || 0);
          const prevVal = activeSeries.length >= 2 ? Number(activeSeries[activeSeries.length - 2].value) : lastVal;
          const delta = kPeriod === 'wow' ? (lastVal - prevVal) : Number(c.delta_mom || 0);
          const deltaGood = c.higher_better ? (delta >= 0) : (delta <= 0);
          const dSign = delta > 0 ? '+' : '';
          const dIcon = delta > 0 ? biIcon('trendUp', 11) : (delta < 0 ? biIcon('trendDown', 11) : '');
          return `<div class="kpi-mom-card ${c.on_target ? 'is-ok' : 'is-alert'} ${isSel ? 'active' : ''}" onclick="toggleAnalyticsCrossFilter('kpi_filter','${c.filter_code}')" title="Clique para filtrar operadores fora da meta de ${escapeHtml(c.label)}">
            <div class="kpi-mom-top">
              <span class="kpi-mom-label">${escapeHtml(c.label)}</span>
              <span class="cx-delta-pill ${deltaGood ? 'good' : 'bad'}">${dIcon} ${dSign}${fmtKpiVal(c.key, delta)}</span>
            </div>
            <div class="kpi-mom-mid">
              <b class="kpi-mom-val" style="color:${col}">${fmtKpiVal(c.key, c.current)}</b>
              <span class="kpi-mom-meta">Meta ${c.higher_better ? '≥' : '≤'} ${fmtKpiVal(c.key, c.target)}</span>
            </div>
            ${renderKpiSparklineSvg(activeSeries, col, c.key, c.target)}
            <div class="kpi-mom-foot">
              <span class="kpi-mom-act">${isSel ? 'Filtrado · clique p/ remover' : 'Filtrar ofensores'}</span>
              <button type="button" class="kpi-mom-link" onclick="event.stopPropagation();state.analyticsTab='quartiles_trend';updateEvoKpi('${c.key}');">Ver evolução →</button>
            </div>
          </div>`;
        }).join('')}
      </div>`;
    })() : ''}

    <!-- ==================== TAB 1: VISÃO GERAL, FICHAS, PIZZAS & 5 PILARES ==================== -->
    ${showSec('overview') ? `
      ${renderMasterDetailScorecardStudio(data)}

      <!-- OFENSORES POR GERÊNCIA, COORDENAÇÃO & SUPERVISÃO -->
      <div class="card">
        <div class="card-header">
          <div>
            <h2>Ofensores por Gerência, Coordenação &amp; Supervisão (14 Equipes Oficiais)</h2>
            <span style="font-size:12px;color:var(--text-muted)">Clique em qualquer linha para filtrar sem voltar ao topo.</span>
          </div>
        </div>
        ${(hierOff.management || []).length ? `<div style="margin-bottom:10px;padding:10px 12px;border-radius:10px;background:var(--brand-tint);font-size:12px">
          ${hierOff.management.map(m => `<b>Gerência · ${escapeHtml(m.name)}</b>: ${m.count} mon. · QA <b>${m.avg_score}</b> · NCG <b>${m.zeroed_pct}%</b> · Pior Ficha: <b>${escapeHtml(m.worst_scorecard)}</b> · Top Erro: <i>${escapeHtml(m.top_error)}</i>`).join('<br>')}
        </div>` : ''}
        <div class="grid-2">
          <div style="overflow-x:auto">
            <h3 style="font-size:12.5px;margin-bottom:6px">Ofensores por Coordenação</h3>
            <table><thead><tr><th>Coordenação</th><th>QA</th><th>NCG%</th><th>CSAT</th><th>Pior Ficha</th></tr></thead>
              <tbody>${(hierOff.coordination || []).map(c => `<tr style="cursor:pointer;${flt.coordination === c.name ? 'background:var(--brand-tint)' : ''}" onclick="toggleAnalyticsCrossFilter('coordination','${escapeHtml(c.name).replace(/'/g, "\\'")}')">
                <td><b>${escapeHtml(c.name)}</b><br><small style="color:var(--text-muted)">${escapeHtml(c.top_error)}</small></td>
                <td><span class="badge ${c.avg_score >= 90 ? 'badge-success' : (c.avg_score >= 70 ? 'badge-warning' : 'badge-danger')}">${c.avg_score}</span></td>
                <td>${c.zeroed_pct}%</td><td>${c.avg_csat ?? '—'}</td>
                <td><small>${escapeHtml(c.worst_scorecard)}</small></td>
              </tr>`).join('')}</tbody>
            </table>
          </div>
          <div style="max-height:270px;overflow-y:auto">
            <h3 style="font-size:12.5px;margin-bottom:6px">Ofensores por Supervisão (14 Equipes)</h3>
            <table><thead><tr><th>Supervisão</th><th>QA</th><th>NCG%</th><th>CSAT</th><th>Pior Ficha / Top Erro</th></tr></thead>
              <tbody>${(hierOff.supervision || []).map(s => `<tr style="cursor:pointer;${flt.supervisor === s.name ? 'background:var(--brand-tint)' : ''}" onclick="toggleAnalyticsCrossFilter('supervisor','${escapeHtml(s.name).replace(/'/g, "\\'")}')">
                <td><b>${escapeHtml(s.name.split(' ').slice(0, 2).join(' '))}</b></td>
                <td><span class="badge ${s.avg_score >= 90 ? 'badge-success' : (s.avg_score >= 70 ? 'badge-warning' : 'badge-danger')}">${s.avg_score}</span></td>
                <td>${s.zeroed_pct}%</td><td>${s.avg_csat ?? '—'}</td>
                <td><small><b>${escapeHtml(s.worst_scorecard)}</b><br>${escapeHtml(s.top_error)}</small></td>
              </tr>`).join('')}</tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- 4 DONUT CHARTS + COBERTURA 14/14 + 5 PILARES LIMPOS -->
      <div class="grid-2">
        <div class="card">
          <div class="card-header">
            <h2>Monitorias por Ficha</h2>
            <div style="display:flex;gap:6px;align-items:center">
              <select onchange="updateAnalyticsFilter('scorecard_id',this.value)" style="padding:4px 8px;border-radius:8px;border:1px solid var(--border);font-size:11.5px;max-width:165px">
                <option value="">Todas (${pieScorecard.length})</option>
                ${(fo.scorecards || []).map(([id, nm]) => `<option value="${escapeHtml(id)}" ${flt.scorecard_id === id ? 'selected' : ''}>${escapeHtml(nm)}</option>`).join('')}
              </select>
              ${flt.scorecard_id ? `<button type="button" class="btn btn-sm btn-danger" onclick="updateAnalyticsFilter('scorecard_id','')">×</button>` : ''}
            </div>
          </div>
          ${renderSvgDonutChart(pieScorecard, String(data.total_evaluations), 'monitorias', 'scorecard_id')}
        </div>
        <div class="card"><div class="card-header"><h2>Monitorias por Canal</h2><span class="badge">${pieChannel.length} canais</span></div>${renderSvgDonutChart(pieChannel, String(data.total_evaluations), 'contatos', 'channel')}</div>
        <div class="card"><div class="card-header"><h2>Monitorias por Produto / Plano</h2><span class="badge">${pieProduct.length} produtos</span></div>${renderSvgDonutChart(pieProduct, String(data.total_evaluations), 'planos', 'product')}</div>
        <div class="card">
          <div class="card-header"><h2>Distribuição por Supervisão (14 Equipes)</h2><span class="badge">${pieSupervisor.length} equipes</span></div>
          ${renderSvgDonutChart(pieSupervisor, String(pieSupervisor.reduce((a, b) => a + b.value, 0)), 'equipes', 'supervisor')}
          ${specialUnits.length ? `<div style="margin-top:8px;padding-top:8px;border-top:1px dashed var(--border);font-size:11px;color:var(--text-muted)"><b>Unidades Especiais (fora das 14 supervisões L1/L2):</b> ${specialUnits.map(u => `${escapeHtml(u.name)} (${u.count})`).join(' · ')}</div>` : ''}
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <h2>Cobertura de Supervisores (${cov.supervisors_monitored}/${cov.total_supervisors} Monitorados · ${cov.supervisors_who_audited}/${cov.total_supervisors} Monitoraram) &amp; 5 Pilares Oficiais</h2>
        </div>
        <div class="grid-2" style="margin-bottom:14px">
          <div style="padding:10px;border:1px solid var(--border);border-radius:12px">
            <div style="font-size:12px;font-weight:700;margin-bottom:6px;color:var(--brand-dark)">Supervisores com Equipe Monitorada</div>
            ${renderSvgDonutChart(pieSupMonitored, `${cov.supervisors_monitored}/${cov.total_supervisors}`, 'monitorados')}
          </div>
          <div style="padding:10px;border:1px solid var(--border);border-radius:12px">
            <div style="font-size:12px;font-weight:700;margin-bottom:6px;color:var(--ai-accent)">Supervisores que Realizaram Monitorias</div>
            ${renderSvgDonutChart(pieSupAudited, `${cov.supervisors_who_audited}/${cov.total_supervisors}`, 'auditaram')}
          </div>
        </div>
        <div class="grid-2">
          <div>
            <h3 style="font-size:13px;margin-bottom:6px">5 Pilares Oficiais de Causa Raiz (Consolidado Limpo)</h3>
            <table><thead><tr><th>Pilar Oficial (clique p/ filtrar)</th><th>Casos</th><th>%</th></tr></thead><tbody>
              ${fivePillars.map(p => `<tr style="cursor:pointer;${flt.pillar === p.pillar ? 'background:var(--brand-tint)' : ''}" onclick="toggleAnalyticsCrossFilter('pillar','${String(p.pillar).replace(/'/g, "\\'")}')"><td><b>${escapeHtml(p.pillar)}</b></td><td>${p.count}</td><td><b>${p.pct}%</b></td></tr>`).join('')}
            </tbody></table>
          </div>
          <div>
            <h3 style="font-size:13px;margin-bottom:6px">Classificações Especiais (Fraude KB-FRD / NCG / Destaque)</h3>
            ${fraudNcg.length ? `<table><thead><tr><th>Classificação</th><th>Casos</th><th>%</th></tr></thead><tbody>
              ${fraudNcg.map(f => `<tr><td><b>${escapeHtml(f.label)}</b></td><td>${f.count}</td><td>${f.pct}%</td></tr>`).join('')}
            </tbody></table>` : '<p style="font-size:12px;color:var(--text-muted)">Sem ocorrências especiais neste filtro.</p>'}
          </div>
        </div>
      </div>

      ${tab === 'overview' ? `<div style="padding:14px 18px;border-radius:14px;background:linear-gradient(135deg,#EAF9F1,#E1F6EB);border:2px solid #2A9D68;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:14px">
        <div><b style="color:#0F3D2E;font-size:14px">Diagnóstico Verde Pronto para Envio (Supervisor · Coordenação · Qualidade · Diretoria)</b><div style="font-size:12px;color:#235C42">Inclui planos de ação comprovados, botão de Print PNG e disparo automático por e-mail.</div></div>
        <button type="button" class="btn btn-sm" style="background:#1B8755;color:#fff" onclick="setAnalyticsTab('diagnostic')">Abrir Diagnóstico Verde &amp; Disparo →</button>
      </div>` : ''}
    ` : ''}

    <!-- ==================== TAB 2: MATRIZ KPI × KPI + GRÁFICO PARETO 80/20 REAL + CORRELAÇÕES ==================== -->
    ${showSec('matrix_pareto') ? `
      ${renderConfigurableMatrixBlock(data)}

      <!-- REAL DUAL-AXIS PARETO 80/20 CHART + DETAILED TABLE BELOW -->
      <div class="card">
        <div class="card-header">
          <div>
            <h2>Gráfico de Pareto 80/20 Real · Principais Ofensores (${data.total_defects || 0} ocorrências)</h2>
            <span style="font-size:12px;color:var(--text-muted)">Gráfico de barras verticais + curva % acumulada acima, com a lista detalhada completa embaixo (sem textos cortados).</span>
          </div>
          <span class="badge badge-danger">Regra 80/20</span>
        </div>
        ${renderRealParetoSvg(pareto)}
        ${pareto.length ? `<div style="margin-top:14px;overflow-x:auto"><table>
          <thead><tr><th>#</th><th>Critério Ofensor (Texto Completo)</th><th>Ficha</th><th>Pilar</th><th>Ocorr.</th><th>%</th><th>% Acum.</th><th>Faixa</th></tr></thead>
          <tbody>${pareto.map((p, i) => `<tr style="cursor:pointer" onclick="toggleAnalyticsCrossFilter('scorecard_id','${escapeHtml(p.scorecard_id || '')}')">
            <td><b>#${i + 1}</b></td>
            <td style="font-weight:600">${escapeHtml(p.criterion)}</td>
            <td><span class="badge">${escapeHtml(p.scorecard_id || '—')}</span></td>
            <td><small>${escapeHtml(p.pillar || '—')}</small></td>
            <td><b>${p.count}</b></td>
            <td>${p.pct}%</td>
            <td><b>${p.cumulative_pct}%</b></td>
            <td><span class="badge ${p.is_vital_80 ? 'badge-danger' : 'badge-success'}">${p.is_vital_80 ? 'Vital 80%' : 'Cauda 20%'}</span></td>
          </tr>`).join('')}</tbody>
        </table></div>` : ''}
      </div>

      <!-- VISUAL CORRELATION BARS + KPI OFFENDERS -->
      ${renderCorrelationBarsHtml(corr)}

      <div class="card">
        <div class="card-header">
          <div>
            <h2>Ofensores por KPI Correlacionados com Nota de Qualidade (Clique no operador p/ Raio-X)</h2>
            <span style="font-size:12px;color:var(--text-muted)">Cruza CSAT, Recontato 24h, TMA e Escalonamento L2 diretamente com a Nota QA e Quartil BPO.</span>
          </div>
        </div>
        <div class="grid-2">
          <div style="border:1px solid var(--border);border-radius:11px;padding:10px">
            <b style="font-size:12.5px;color:var(--danger);display:block;margin-bottom:6px">Piores em CSAT × Nota QA</b>
            <table><thead><tr><th>Operador</th><th>CSAT</th><th>Nota QA</th><th>Q</th></tr></thead><tbody>
              ${(kpiOff.csat || []).map(a => `<tr style="cursor:pointer" onclick="openOperatorEvolutionModal('${escapeHtml(a.employee_id)}')"><td><b>${escapeHtml(a.agent_name)}</b></td><td><span class="badge badge-danger">${a.csat}</span></td><td>${a.qa_score}</td><td><span class="badge">${a.bpo_quartile}</span></td></tr>`).join('')}
            </tbody></table>
          </div>
          <div style="border:1px solid var(--border);border-radius:11px;padding:10px">
            <b style="font-size:12.5px;color:var(--danger);display:block;margin-bottom:6px">Maiores em Recontato 24h × Nota QA</b>
            <table><thead><tr><th>Operador</th><th>Rec. 24h</th><th>Nota QA</th><th>Q</th></tr></thead><tbody>
              ${(kpiOff.recontact_24h || []).map(a => `<tr style="cursor:pointer" onclick="openOperatorEvolutionModal('${escapeHtml(a.employee_id)}')"><td><b>${escapeHtml(a.agent_name)}</b></td><td><span class="badge badge-danger">${a.recontact_24h_pct}%</span></td><td>${a.qa_score}</td><td><span class="badge">${a.bpo_quartile}</span></td></tr>`).join('')}
            </tbody></table>
          </div>
          <div style="border:1px solid var(--border);border-radius:11px;padding:10px">
            <b style="font-size:12.5px;color:var(--warning);display:block;margin-bottom:6px">Maiores em TMA (segundos) × Nota QA</b>
            <table><thead><tr><th>Operador</th><th>TMA</th><th>Nota QA</th><th>Q</th></tr></thead><tbody>
              ${(kpiOff.tma || []).map(a => `<tr style="cursor:pointer" onclick="openOperatorEvolutionModal('${escapeHtml(a.employee_id)}')"><td><b>${escapeHtml(a.agent_name)}</b></td><td><span class="badge badge-warning">${a.tma_sec}s</span></td><td>${a.qa_score}</td><td><span class="badge">${a.bpo_quartile}</span></td></tr>`).join('')}
            </tbody></table>
          </div>
          <div style="border:1px solid var(--border);border-radius:11px;padding:10px">
            <b style="font-size:12.5px;color:var(--warning);display:block;margin-bottom:6px">Maiores em Escalonamento L2 × Nota QA</b>
            <table><thead><tr><th>Operador</th><th>Esc. L2</th><th>Nota QA</th><th>Q</th></tr></thead><tbody>
              ${(kpiOff.l2_escalation || []).map(a => `<tr style="cursor:pointer" onclick="openOperatorEvolutionModal('${escapeHtml(a.employee_id)}')"><td><b>${escapeHtml(a.agent_name)}</b></td><td><span class="badge badge-warning">${a.l2_escalation_pct}%</span></td><td>${a.qa_score}</td><td><span class="badge">${a.bpo_quartile}</span></td></tr>`).join('')}
            </tbody></table>
          </div>
        </div>
      </div>
    ` : ''}

    <!-- ==================== TAB 3: QUARTIS BPO + EVOLUÇÃO MoM/WoW + MOTOR DE TENDÊNCIA & ESFORÇO MÍNIMO ==================== -->
    ${showSec('quartiles_trend') ? `
      <div class="card">
        <div class="card-header">
          <div>
            <h2>Classificação BPO por Quartis (Q1 Melhor → Q4 Crítico) · Fila de Monitoria Ao Vivo</h2>
            <span style="font-size:12px;color:var(--text-muted)">Filtre por Coordenação, Supervisão, KPI ou Quartil sem voltar ao topo; use o botão <b>×</b> para sair do filtro rapidamente.</span>
          </div>
          ${(flt.quartile || flt.kpi_filter || flt.supervisor || flt.coordination) ? `<button class="btn btn-sm btn-danger" onclick="clearAnalyticsFilters()">× Limpar Filtros dos Quartis</button>` : '<span class="badge">Todos os Quartis</span>'}
        </div>
        <div class="bi-inline-filters">
          <label>Coordenação:</label>
          <select onchange="updateAnalyticsFilter('coordination',this.value)"><option value="">Todas</option>${(fo.coordinations || []).map(c => `<option value="${escapeHtml(c)}" ${flt.coordination === c ? 'selected' : ''}>${escapeHtml(c)}</option>`).join('')}</select>
          <label>Supervisão:</label>
          <select onchange="updateAnalyticsFilter('supervisor',this.value)"><option value="">Todas (14)</option>${(fo.supervisors || []).map(s => `<option value="${escapeHtml(s)}" ${flt.supervisor === s ? 'selected' : ''}>${escapeHtml(s)}</option>`).join('')}</select>
          <label>KPI:</label>
          <select onchange="updateAnalyticsFilter('kpi_filter',this.value)"><option value="">Todos os KPIs</option>${Object.entries(BI_KPI_FILTER_LABELS).map(([k, l]) => `<option value="${k}" ${flt.kpi_filter === k ? 'selected' : ''}>${escapeHtml(l)}</option>`).join('')}</select>
          ${flt.quartile ? `<button type="button" class="btn btn-sm btn-danger" onclick="updateAnalyticsFilter('quartile','')">× Sair de ${escapeHtml(flt.quartile)}</button>` : ''}
        </div>
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;margin-bottom:14px">
          ${qSummary.map(qs => {
            const cols = { Q1: ['#1B8755', 'var(--success-bg)'], Q2: ['#2E8C83', 'var(--brand-tint)'], Q3: ['#C98A1C', 'var(--warning-bg)'], Q4: ['#C83A3A', 'var(--danger-bg)'] }[qs.quartile] || ['#2E8C83', 'var(--surface-bg)'];
            const isSel = flt.quartile === qs.quartile;
            return `<div onclick="toggleAnalyticsCrossFilter('quartile','${qs.quartile}')" style="cursor:pointer;padding:12px 14px;border-radius:12px;background:${cols[1]};border:2px solid ${isSel ? cols[0] : 'transparent'};box-shadow:${isSel ? '0 4px 16px rgba(0,0,0,.12)' : 'none'}">
              <div style="display:flex;justify-content:space-between;align-items:center">
                <strong style="font-size:12.5px;color:${cols[0]}">${escapeHtml(qs.label)}</strong>
                <span class="badge" style="background:#fff;color:${cols[0]}">${qs.count} ops</span>
              </div>
              <div style="font-size:11.5px;margin:6px 0;color:var(--text-main)">QA <b>${qs.avg_qa}</b> · CSAT <b>${qs.avg_csat}</b> · Rec24h <b>${qs.avg_recontact}%</b> · TMA <b>${qs.avg_tma}s</b></div>
              <div style="font-size:11px;color:var(--text-muted)">${isSel ? ' Filtrado (clique novamente ou no × para sair)' : escapeHtml(qs.desc)}</div>
            </div>`;
          }).join('')}
        </div>
        <div class="grid-2">
          <div style="border:1px solid var(--border);border-radius:12px;padding:12px">
            <h3 style="font-size:13.5px;margin-bottom:8px;color:var(--danger)">Principais Pessoas a Monitorar Agora (Prioridade Q4)</h3>
            <div style="max-height:245px;overflow-y:auto"><table>
              <thead><tr><th>Operador</th><th>Q</th><th>QA</th><th>CSAT</th><th>Rec24h</th><th>Motivo</th></tr></thead>
              <tbody>${prioQueue.map(a => `<tr style="cursor:pointer" onclick="openOperatorEvolutionModal('${escapeHtml(a.employee_id)}')">
                <td><b style="color:var(--brand-dark)">${escapeHtml(a.agent_name)}</b><br><small style="color:var(--text-muted)">${escapeHtml(a.supervisor)}</small></td>
                <td><span class="badge ${a.bpo_quartile === 'Q4' ? 'badge-danger' : 'badge-warning'}">${a.bpo_quartile}</span></td>
                <td><b>${a.qa_score}</b></td><td>${a.csat}</td><td>${a.recontact_24h_pct}%</td>
                <td><small style="color:var(--danger)">${escapeHtml(a.priority_reason)}</small></td>
              </tr>`).join('')}</tbody>
            </table></div>
          </div>
          <div style="border:1px solid var(--border);border-radius:12px;padding:12px">
            <h3 style="font-size:13.5px;margin-bottom:8px;color:var(--success)">Top Performers · Qualidade &amp; KPIs (Q1 )</h3>
            <div style="max-height:245px;overflow-y:auto"><table>
              <thead><tr><th>Operador</th><th>Q</th><th>QA</th><th>CSAT</th><th>Rec24h</th><th>Índice BPO</th></tr></thead>
              <tbody>${topPerfs.map(a => `<tr style="cursor:pointer" onclick="openOperatorEvolutionModal('${escapeHtml(a.employee_id)}')">
                <td><b style="color:var(--success)">${escapeHtml(a.agent_name)}</b><br><small style="color:var(--text-muted)">${escapeHtml(a.supervisor)}</small></td>
                <td><span class="badge badge-success">${a.bpo_quartile}</span></td>
                <td><b>${a.qa_score}</b></td><td><b>${a.csat}</b></td><td>${a.recontact_24h_pct}%</td>
                <td><span class="badge badge-gold"> ${a.composite_score}</span></td>
              </tr>`).join('')}</tbody>
            </table></div>
          </div>
        </div>
      </div>

      <!-- EVOLUÇÃO LONGITUDINAL MoM / WoW COM FILTROS LOCAIS DE KPI + SUPERVISOR + COORDENAÇÃO -->
      <div class="card">
        <div class="card-header">
          <div>
            <h2>Evolução Longitudinal · Mês contra Mês (4 Meses) &amp; Semana contra Semana (4 Semanas)</h2>
            <span style="font-size:12px;color:var(--text-muted)">Alterne livremente entre <b>Nota QA, CSAT, Recontato 24h, TMA, TPH e Escalonamento L2</b> e filtre por equipe sem voltar ao topo.</span>
          </div>
          <span class="badge badge-voice">Métrica: ${escapeHtml(evoCfg.label)}</span>
        </div>
        <div class="bi-inline-filters">
          <label>KPI da Curva:</label>
          <select onchange="updateEvoKpi(this.value)">${Object.entries(BI_KPI_CONFIG).map(([k, c]) => `<option value="${k}" ${evoKpi === k ? 'selected' : ''}>${escapeHtml(c.label)}</option>`).join('')}</select>
          <label>Coordenação:</label>
          <select onchange="updateAnalyticsFilter('coordination',this.value)"><option value="">Todas</option>${(fo.coordinations || []).map(c => `<option value="${escapeHtml(c)}" ${flt.coordination === c ? 'selected' : ''}>${escapeHtml(c)}</option>`).join('')}</select>
          <label>Supervisão:</label>
          <select onchange="updateAnalyticsFilter('supervisor',this.value)"><option value="">Todas (14)</option>${(fo.supervisors || []).map(s => `<option value="${escapeHtml(s)}" ${flt.supervisor === s ? 'selected' : ''}>${escapeHtml(s)}</option>`).join('')}</select>
          ${(flt.supervisor || flt.coordination) ? `<button type="button" class="btn btn-sm btn-danger" onclick="updateAnalyticsFilter('supervisor','');updateAnalyticsFilter('coordination','')">× Limpar</button>` : ''}
        </div>
        <div class="grid-2" style="margin-bottom:14px">
          <div style="border:1px solid var(--border);border-radius:12px;padding:12px">
            <h3 style="font-size:13px;margin-bottom:6px">Série Oficial Power BI · 12 Meses · ${escapeHtml(evoCfg.label)} (Jan → Dez/26)</h3>
            ${renderKpiEvolutionSvg(
              (pbiFeed.connected && (pbiFeed.series_12m || []).length)
                ? pbiFeed.series_12m.map(x => ({ label: x.label, value: x[evoKpi], count: x.active_ops }))
                : momSeriesKpi,
              evoKpi, '#2E8C83'
            )}
          </div>
          <div style="border:1px solid var(--border);border-radius:12px;padding:12px">
            <h3 style="font-size:13px;margin-bottom:6px">Série Oficial Power BI · 9 Semanas Nov &amp; Dez · ${escapeHtml(evoCfg.label)}</h3>
            ${renderKpiEvolutionSvg(
              (pbiFeed.connected && (pbiFeed.series_9w_nov_dez || []).length)
                ? pbiFeed.series_9w_nov_dez.map(x => ({ label: x.label, value: x[evoKpi], count: x.volume }))
                : wowSeriesKpi,
              evoKpi, '#6D5BD0'
            )}
          </div>
        </div>
        ${pbiFeed.connected ? `<div class="grid-2" style="margin-bottom:14px">
          <div style="border:1px solid var(--border);border-radius:12px;padding:11px">
            <h3 style="font-size:12.5px;margin-bottom:6px;display:flex;align-items:center;gap:6px">${biIcon('layers', 13)} Desempenho por Site (Power BI · clique p/ filtrar)</h3>
            <table><thead><tr><th>Site de Operação</th><th>Ops</th><th>QA</th><th>CSAT</th><th>Rec24h</th><th>TMA</th></tr></thead><tbody>
              ${(pbiFeed.by_site || []).map(s => `<tr style="cursor:pointer;${flt.site === s.name ? 'background:var(--brand-tint)' : ''}" onclick="toggleAnalyticsCrossFilter('site','${escapeHtml(s.name).replace(/'/g, "\\'")}')">
                <td><b>${escapeHtml(s.name)}</b></td><td>${s.ops}</td><td><b>${s.avg_qa}</b></td><td>${s.avg_csat}</td><td>${s.avg_recontact}%</td><td>${s.avg_tma}s</td>
              </tr>`).join('')}
            </tbody></table>
          </div>
          <div style="border:1px solid var(--border);border-radius:12px;padding:11px">
            <h3 style="font-size:12.5px;margin-bottom:6px">Desempenho por Modalidade Exclusiva (Power BI · clique p/ filtrar)</h3>
            <table><thead><tr><th>Modalidade Exclusiva</th><th>Ops</th><th>QA</th><th>CSAT</th><th>Rec24h</th><th>TMA</th></tr></thead><tbody>
              ${(pbiFeed.by_modality || []).map(m => `<tr style="cursor:pointer;${flt.modality === m.name ? 'background:var(--brand-tint)' : ''}" onclick="toggleAnalyticsCrossFilter('modality','${escapeHtml(m.name).replace(/'/g, "\\'")}')">
                <td><b>${escapeHtml(m.name)}</b></td><td>${m.ops}</td><td><b>${m.avg_qa}</b></td><td>${m.avg_csat}</td><td>${m.avg_recontact}%</td><td>${m.avg_tma}s</td>
              </tr>`).join('')}
            </tbody></table>
          </div>
        </div>` : ''}
        <div class="grid-2">
          <div style="max-height:270px;overflow-y:auto">
            <h3 style="font-size:12.5px;margin-bottom:6px">Evolução Completa MoM / WoW por Equipe (14 Supervisões · clique p/ filtrar)</h3>
            <table>
              <thead><tr><th>Supervisão</th><th>Set</th><th>Out</th><th>Nov</th><th>Dez</th><th>Δ MoM</th><th>S3→S4</th></tr></thead>
              <tbody>${teamMomWow.map(t => `<tr style="cursor:pointer;${flt.supervisor === t.supervisor ? 'background:var(--brand-tint)' : ''}" onclick="toggleAnalyticsCrossFilter('supervisor','${escapeHtml(t.supervisor).replace(/'/g, "\\'")}')">
                <td><b>${escapeHtml(t.supervisor.split(' ').slice(0, 2).join(' '))}</b></td>
                <td>${t.months['2026-09'] ?? '—'}</td><td>${t.months['2026-10'] ?? '—'}</td><td>${t.months['2026-11'] ?? '—'}</td><td><b>${t.months['2026-12'] ?? '—'}</b></td>
                <td style="font-weight:700;color:${(t.delta_mom || 0) >= 0 ? 'var(--success)' : 'var(--danger)'}">${t.delta_mom !== null ? `${t.delta_mom >= 0 ? '+' : ''}${t.delta_mom}` : '—'}</td>
                <td style="font-weight:700;color:${(t.delta_wow || 0) >= 0 ? 'var(--success)' : 'var(--danger)'}">${t.delta_wow !== null ? `${t.delta_wow >= 0 ? '+' : ''}${t.delta_wow}` : '—'}</td>
              </tr>`).join('')}</tbody>
            </table>
          </div>
          <div style="max-height:270px;overflow-y:auto">
            <h3 style="font-size:12.5px;margin-bottom:6px">Operadores Monitorados Multi-Semana / Multi-Mês (clique p/ Raio-X)</h3>
            <table>
              <thead><tr><th>Operador</th><th>Q</th><th>Mon.</th><th>Sequência Recente</th><th>Média QA</th></tr></thead>
              <tbody>${spotOps.map(op => `<tr style="cursor:pointer" onclick="openOperatorEvolutionModal('${escapeHtml(op.employee_id)}')">
                <td><b style="color:var(--brand-dark)">${escapeHtml(op.agent_name)}</b><br><small style="color:var(--text-muted)">${escapeHtml(op.supervisor.split(' ').slice(0, 2).join(' '))}</small></td>
                <td><span class="badge ${op.bpo_quartile === 'Q1' ? 'badge-success' : (op.bpo_quartile === 'Q4' ? 'badge-danger' : 'badge-warning')}">${op.bpo_quartile}</span></td>
                <td>${op.count}</td>
                <td><code style="font-size:10.5px">${(op.scores_seq || []).join(' → ')}</code></td>
                <td><span class="badge ${op.avg_score >= 90 ? 'badge-success' : (op.avg_score >= 70 ? 'badge-warning' : 'badge-danger')}">${op.avg_score}</span></td>
              </tr>`).join('')}</tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- DYNAMIC TREND & MINIMUM INDIVIDUAL EFFORT SIMULATOR -->
      ${renderTrendAndEffortBlock(data)}
    ` : ''}

    <!-- ==================== TAB 4: ABA DEDICADA DE INSIGHTS DE CALIBRAÇÃO (BARRAS SEMANAIS POR SUPERVISOR) ==================== -->
    ${showSec('calibration') ? `
      <div class="card">
        <div class="card-header">
          <div>
            <h2>Insights Profundos de Calibração QA · Evolução Semanal por Supervisor (COPC)</h2>
            <span style="font-size:12px;color:var(--text-muted)">Match Geral: <b>${calK.global_match_pct || 0}%</b> (Meta ≥ 85%) · Match NCG: <b>${calK.global_ncg_match_pct || 0}%</b> · Falsos 100: <b>${calK.false_100_detected || 0}</b> · ${calK.total_sessions || 0} sessões</span>
          </div>
          <div style="display:flex;gap:6px;flex-wrap:wrap">
            <button type="button" class="btn btn-ai btn-sm" id="calAnalyticsAiBtn" onclick="requestLiveAiAnalyticsInsight('calAnalyticsAiBody','calAnalyticsAiBtn','Insights de Calibração QA Semanal','${escapeHtml(calInsightCtx).replace(/'/g, "\\'")}','${escapeHtml(calWeekly.deep_narrative || '').replace(/'/g, "\\'")}')">Insight IA Profundo</button>
            <button type="button" class="btn btn-secondary btn-sm" onclick="navigateTo('calibration')">Abrir Central de Calibração</button>
          </div>
        </div>

        <div id="calAnalyticsAiBody" style="padding:11px 14px;border-radius:11px;background:var(--ai-bg);border:1.5px solid rgba(109,91,208,.3);font-size:12.5px;line-height:1.55;margin-bottom:14px;white-space:pre-line">${escapeHtml(calWeekly.deep_narrative || '')}</div>

        <!-- WEEKLY GLOBAL EVOLUTION STRIP -->
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(165px,1fr));gap:10px;margin-bottom:14px">
          ${(calWeekly.weekly_summary || []).map(w => `<div style="padding:11px 13px;border-radius:11px;background:var(--surface-bg);border:1px solid var(--border)">
            <small style="font-size:11px;font-weight:700;color:var(--text-muted)">${escapeHtml(w.label)} · ${w.entries} avaliações</small>
            <div style="font-family:'Archivo Black',sans-serif;font-size:21px;color:${(w.match_pct || 0) >= 85 ? 'var(--success)' : ((w.match_pct || 0) >= 65 ? 'var(--warning)' : 'var(--danger)')}">${w.match_pct !== null ? w.match_pct + '%' : '—'}</div>
            <small style="color:var(--text-muted)">NCG Match: <b>${w.ncg_match_pct ?? '—'}%</b> · F100: <b>${w.false_100}</b></small>
          </div>`).join('')}
        </div>

        <!-- GROUPED BAR CHART: SUPERVISOR WEEK-OVER-WEEK CALIBRATION COMPARISON -->
        <div style="border:1px solid var(--border);border-radius:12px;padding:13px;margin-bottom:14px">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:8px">
            <h3 style="font-size:13.5px">Comparativo Semanal de Calibração por Supervisor (Sem 1 × Sem 2 × Sem 3 × Sem 4)</h3>
            <div style="display:flex;gap:5px">
              <button type="button" class="btn btn-sm ${calFlt === 'all' ? '' : 'btn-ghost'}" onclick="updateCalFilter('all')">Todos (${(calWeekly.supervisor_weekly || []).length})</button>
              <button type="button" class="btn btn-sm ${calFlt === 'calibrated' ? '' : 'btn-ghost'}" onclick="updateCalFilter('calibrated')"> Calibrados (≥85%)</button>
              <button type="button" class="btn btn-sm ${calFlt === 'priority' ? '' : 'btn-ghost'}" onclick="updateCalFilter('priority')">Prioridade (&lt;85%)</button>
            </div>
          </div>
          ${renderCalibrationWeeklyBarChartSvg(calSupRows)}
        </div>

        <div class="grid-2" style="margin-bottom:14px">
          <div>
            <h3 style="font-size:13px;color:var(--success);margin-bottom:6px">Supervisores Mais Calibrados &amp; Evolução</h3>
            <table><thead><tr><th>Supervisor</th><th>S1</th><th>S2</th><th>S3</th><th>S4</th><th>Geral</th><th>Tend.</th></tr></thead>
              <tbody>${(calWeekly.supervisor_weekly || []).slice(0, 7).map(s => `<tr>
                <td><b>${escapeHtml(s.short_name)}</b></td>
                <td>${s.weeks.S1 ?? '—'}%</td><td>${s.weeks.S2 ?? '—'}%</td><td>${s.weeks.S3 ?? '—'}%</td><td>${s.weeks.S4 ?? '—'}%</td>
                <td><span class="badge ${s.overall_match_pct >= 85 ? 'badge-success' : 'badge-warning'}">${s.overall_match_pct}%</span></td>
                <td>${s.trend.icon}</td>
              </tr>`).join('')}</tbody>
            </table>
          </div>
          <div>
            <h3 style="font-size:13px;color:var(--danger);margin-bottom:6px">Prioridade de Recalibração (Desvio &amp; Viés)</h3>
            <table><thead><tr><th>Supervisor</th><th>Match</th><th>Viés (Δ)</th><th>F100</th><th>Perfil Diagnóstico</th></tr></thead>
              <tbody>${[...(calWeekly.supervisor_weekly || [])].reverse().slice(0, 7).map(s => `<tr>
                <td><b>${escapeHtml(s.short_name)}</b></td>
                <td><span class="badge ${s.overall_match_pct >= 85 ? 'badge-success' : 'badge-danger'}">${s.overall_match_pct}%</span></td>
                <td style="font-weight:700;color:${s.avg_delta > 0 ? 'var(--warning)' : 'var(--danger)'}">${s.avg_delta > 0 ? '+' : ''}${s.avg_delta} pts</td>
                <td>${s.false_100}</td>
                <td><span class="badge ${s.profile.includes('Calibrado') ? 'badge-success' : (s.profile.includes('Leniente') ? 'badge-warning' : 'badge-danger')}">${escapeHtml(s.profile)}</span></td>
              </tr>`).join('')}</tbody>
            </table>
          </div>
        </div>

        ${(calWeekly.top_divergent_criteria || []).length ? `<div>
          <h3 style="font-size:13px;margin-bottom:6px">Critérios com Maior Divergência entre Avaliadores (Onde Calibrar a Régua)</h3>
          <table><thead><tr><th>Critério da Ficha</th><th>Avaliações</th><th>Divergências</th><th>Taxa Divergência</th></tr></thead><tbody>
            ${calWeekly.top_divergent_criteria.map(c => `<tr><td><b>${escapeHtml(c.criterion)}</b></td><td>${c.total}</td><td>${c.divergent}</td><td><span class="badge ${c.divergence_pct >= 30 ? 'badge-danger' : 'badge-warning'}">${c.divergence_pct}%</span></td></tr>`).join('')}
          </tbody></table>
        </div>` : ''}
      </div>
    ` : ''}

    <!-- ==================== TAB 5: CARD VERDE DE DIAGNÓSTICO + PLANOS DE AÇÃO + PRINT PNG + DISPARO E-MAIL ==================== -->
    ${showSec('diagnostic') ? renderGreenDiagnosticCard(data) : ''}

    <!-- FLOATING AI ASSISTANT BUTTON (ALWAYS ACCESSIBLE ACROSS ALL ANALYTICS SUB-TABS) -->
    <button type="button" class="cx-ai-fab" onclick="openAnalyticsAiAssistantModal('deepen_dmaic')" title="Assistente Analítico" aria-label="Assistente Analítico">${biIcon('sparkle', 19)}</button>
  `;
}
