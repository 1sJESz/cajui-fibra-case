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
  if (btn) { btn.disabled = true; btn.textContent = '⏳ Sincronizando Power BI...'; }
  try {
    const res = await apiRequest('/api/powerbi/sync', { method: 'POST', body: '{}' });
    if (res.ok) {
      playNotificationBeep('upload_done');
      showToast(`🟢 Power BI sincronizado: ${res.synced_operators} operadores atualizados (${res.counts.mensal_12m} linhas 12M + ${res.counts.semanal_nov_dez} semanais)!`);
      await renderAnalyticsView({ preserveScroll: true });
    } else {
      showToast(res.error || 'Falha ao sincronizar Power BI.', true);
    }
  } catch (err) {
    showToast('Erro na sincronização Power BI: ' + err.message, true);
  } finally {
    if (btn) { btn.disabled = false; btn.textContent = '🔄 Sincronizar Power BI'; }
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

/* ---------- 1. EXECUTIVE KPI SPARKLINE SVG (MoM 4 MESES) ---------- */
function renderKpiSparklineSvg(series, color = '#2E8C83', kKey = 'qa_score') {
  if (!series || !series.length) return '';
  const w = 165, h = 44, padX = 12, padY = 8;
  const vals = series.map(s => Number(s.value));
  const mn = Math.min(...vals);
  const mx = Math.max(...vals);
  const span = Math.max(0.01, mx - mn);
  const pts = series.map((s, i) => {
    const x = padX + (i / Math.max(1, series.length - 1)) * (w - padX * 2);
    const y = padY + (h - padY * 2) - ((Number(s.value) - mn) / span) * (h - padY * 2);
    return { x, y, ...s };
  });
  const poly = pts.map(p => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(' ');
  const dots = pts.map(p => {
    const tip = `<strong>${escapeHtml(p.label)}</strong>${escapeHtml((BI_KPI_CONFIG[kKey] || {}).label || kKey)}: <b>${fmtKpiVal(kKey, p.value)}</b>`;
    return `<circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="3.4" fill="${color}" stroke="#fff" stroke-width="1.5" onmousemove="showPbiTooltip(event,'${tip.replace(/'/g, "\\'")}')" onmouseleave="hidePbiTooltip()"></circle>`;
  }).join('');
  return `<svg viewBox="0 0 ${w} ${h}" style="width:100%;height:42px;display:block">
    <polyline fill="none" stroke="${color}" stroke-width="2.2" points="${poly}"></polyline>
    ${dots}
    ${pts.map(p => `<text x="${p.x.toFixed(1)}" y="${h - 1}" text-anchor="middle" font-size="8" fill="var(--text-muted)">${escapeHtml(String(p.label).slice(0, 3))}</text>`).join('')}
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
    star:       { title: `★ Referência (${xc.short}${xRuleGood} · ${yc.short}${yRuleGood})`, bg: 'var(--success-bg)', col: 'var(--success)', desc: 'Na meta em ambos os KPIs — usar como benchmark.' },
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
        <h2>🎯 Matriz Diagnóstica Interativa KPI × KPI (${escapeHtml(xc.short)} × ${escapeHtml(yc.short)} · ${shown.length}/${enriched.length} ${lvlLbl})</h2>
        <span style="font-size:12px;color:var(--text-muted)">Compare qualquer par de KPIs por Operador, Supervisão ou Coordenação. Clique nos quadrantes ou bolhas para filtrar <b>sem voltar ao topo</b>.</span>
      </div>
      ${hasLocalReset ? `<button type="button" class="btn btn-sm btn-danger" onclick="state.analyticsMatrix.quadrant='';clearAnalyticsFilters()">✕ Limpar Filtros</button>` : '<span class="badge badge-voice">Scatter KPI × KPI</span>'}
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
      ${mx.quadrant ? `<button type="button" class="btn btn-sm btn-danger" onclick="updateMatrixConfig('quadrant','')">✕ Sair Quadrante</button>` : ''}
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
          <div style="font-size:10px;color:var(--text-muted);margin-top:2px">${isSel ? '✓ Filtrado (clique p/ sair)' : 'Clique p/ filtrar'}</div>
        </div>`;
      }).join('')}
    </div>
  </div>`;
}

/* ---------- 4. VISUAL CORRELATION BAR CHART (-1 to +1) ---------- */
function renderCorrelationBarsHtml(corr) {
  const pairToKeys = {
    'Nota QA × CSAT': ['qa_score', 'csat'],
    'Recontato 24h × CSAT': ['recontact_24h_pct', 'csat'],
    'Nota QA × Recontato 24h': ['qa_score', 'recontact_24h_pct'],
    'TMA × Nota QA': ['tma_sec', 'qa_score'],
    'TMA × Recontato 24h': ['tma_sec', 'recontact_24h_pct'],
    'Escalonamento L2 × Recontato 24h': ['l2_escalation_pct', 'recontact_24h_pct'],
  };
  const pairs = corr.pairs || [];
  const corrCtx = pairs.map(p => `${p.pair}: r=${p.r}`).join(' | ');
  const corrFallback = pairs.map(p => `• ${p.pair} (r=${p.r !== null ? (p.r >= 0 ? '+' + p.r.toFixed(2) : p.r.toFixed(2)) : '—'}): ${p.note}`).join('\n');
  return `<div class="card">
    <div class="card-header">
      <div>
        <h2>🔗 Correlação Visual de KPIs (Pearson r · ${corr.sample_size || 0} operadores)</h2>
        <span style="font-size:12px;color:var(--text-muted)">Clique em qualquer barra de correlação para projetar esse par na Matriz KPI × KPI acima e gerar insight IA.</span>
      </div>
      <button type="button" class="btn btn-ai btn-sm" id="corrAiBtn" onclick="requestLiveAiAnalyticsInsight('corrAiBody','corrAiBtn','Correlação de KPIs × Qualidade','${escapeHtml(corrCtx).replace(/'/g, "\\'")}','${escapeHtml(corrFallback).replace(/'/g, "\\'")}')">✨ Insight IA das Correlações</button>
    </div>
    <div id="corrAiBody" style="padding:10px 13px;border-radius:10px;background:var(--ai-bg);border:1px solid rgba(109,91,208,.28);font-size:12px;margin-bottom:12px;white-space:pre-line">${escapeHtml(corrFallback)}</div>
    <div style="display:grid;gap:8px">
      ${pairs.map(p => {
        const rv = p.r === null ? 0 : Number(p.r);
        const pct = Math.min(50, Math.abs(rv) * 50);
        const left = rv >= 0 ? 50 : (50 - pct);
        const col = Math.abs(rv) >= 0.45 ? (rv >= 0 ? '#1B8755' : '#C83A3A') : '#D4A017';
        const ks = pairToKeys[p.pair] || ['qa_score', 'csat'];
        return `<div onclick="applyMatrixPreset('${ks[0]}','${ks[1]}')" style="cursor:pointer;display:grid;grid-template-columns:220px 1fr 70px;gap:10px;align-items:center;padding:8px 10px;border-radius:10px;border:1px solid var(--border);background:var(--surface-bg)" title="Clique para plotar ${escapeHtml(p.pair)} na Matriz KPI × KPI">
          <div><b style="font-size:12px">${escapeHtml(p.pair)}</b><br><small style="color:var(--text-muted);font-size:10.5px">${escapeHtml(p.note.slice(0, 72))}</small></div>
          <div style="position:relative;height:16px;background:var(--card-bg);border-radius:99px;border:1px solid var(--border);overflow:hidden">
            <div style="position:absolute;left:50%;top:0;bottom:0;width:1.5px;background:var(--text-muted);opacity:.4"></div>
            <div style="position:absolute;left:${left.toFixed(1)}%;width:${Math.max(2, pct).toFixed(1)}%;top:2px;bottom:2px;border-radius:99px;background:${col}"></div>
          </div>
          <span class="badge" style="justify-content:center;background:${col}1A;color:${col};font-weight:800">${p.r === null ? '—' : (rv >= 0 ? '+' : '') + rv.toFixed(2)}</span>
        </div>`;
      }).join('')}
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
        <h2>🚀 Motor de Tendência Dinâmico &amp; Simulador de Recuperação / Esforço Mínimo por Integrante</h2>
        <span style="font-size:12px;color:var(--text-muted)">Calcula automaticamente quem tende a melhorar ou piorar (regressão linear), simula o impacto no time ao melhorar um KPI e calcula o <b>esforço mínimo individual</b> de cada integrante.</span>
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap">
        <span class="badge badge-success">📈 ${te.summary.improving_teams || 0} equipes subindo</span>
        <span class="badge badge-warning">➡️ ${te.summary.stable_teams || 0} estáveis</span>
        <span class="badge badge-danger">📉 ${te.summary.declining_teams || 0} em queda</span>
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
          <small style="color:var(--text-muted)">${gapAfter <= 0.01 ? '✓ Equipe bate a meta!' : `Ainda faltam ${fmtKpiVal(kKey, gapAfter)} p/ meta`}</small>
        </div>
        <div style="background:var(--card-bg);padding:11px 13px;border-radius:11px;border:1px solid var(--border)">
          <small style="font-size:10.5px;color:var(--text-muted);font-weight:700">TENDÊNCIA DA EQUIPE</small>
          <div style="font-weight:800;font-size:14px;margin-top:4px;color:${team.trend_mom.direction === 'improving' ? 'var(--success)' : (team.trend_mom.direction === 'declining' ? 'var(--danger)' : 'var(--warning)')}">${team.trend_mom.icon} ${escapeHtml(team.trend_mom.label)}</div>
          <small style="color:var(--text-muted)">Inclinação MoM: ${team.trend_mom.slope >= 0 ? '+' : ''}${team.trend_mom.slope} pts/mês</small>
        </div>
      </div>

      <h3 style="font-size:13px;margin-bottom:6px">📋 Esforço Mínimo Individual por Integrante · Equipe ${escapeHtml(team.supervisor)} (${escapeHtml(cfg.label)})</h3>
      <div style="max-height:270px;overflow-y:auto;background:var(--card-bg);border-radius:11px;border:1px solid var(--border)">
        <table>
          <thead><tr><th>Integrante (clique p/ Raio-X)</th><th>Q</th><th>Tendência</th><th>Atual (${escapeHtml(cfg.short)})</th><th>Esforço Mínimo Necessário</th><th>Meta Individual</th><th>Impacto no Time</th><th>Simulação</th></tr></thead>
          <tbody>
            ${simMembers.map(m => {
              const ef = (m.min_effort && m.min_effort[kKey]) || { effort: 0, target_individual: m[kKey], team_lift: 0, status: '—' };
              const tr = m.trend || { icon: '➡️', label: 'Estável', direction: 'stable' };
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

/* ---------- 8. GREEN EXECUTIVE DIAGNOSTIC CARD + PROVEN ACTION PLANS + PNG PRINT + EMAIL DISPATCH ---------- */
function renderGreenDiagnosticCard(data) {
  const hub = data.diagnostic_hub || {};
  const dg = state.analyticsDiag || { audience: 'supervisor_single', coordination: '', supervisor: '', customEmail: '', customNote: '' };
  const supDiags = hub.by_supervisor || [];
  const fo = data.filter_options || {};
  const coordVal = dg.coordination || state.analyticsFilters.coordination || '';
  const filteredSups = coordVal ? supDiags.filter(s => s.coordination === coordVal) : supDiags;
  const selSup = (dg.supervisor && filteredSups.some(s => s.supervisor === dg.supervisor))
    ? dg.supervisor
    : (state.analyticsFilters.supervisor && filteredSups.some(s => s.supervisor === state.analyticsFilters.supervisor)
      ? state.analyticsFilters.supervisor
      : (filteredSups[0]?.supervisor || ''));
  const activeSupObj = filteredSups.find(s => s.supervisor === selSup) || supDiags[0] || null;
  const dir = hub.diretoria_fast || { headline_numbers: [], top_risks: [], decisions_needed: [] };
  const dispatches = data.recent_dispatches || [];

  const aud = dg.audience || 'supervisor_single';
  let bodyHtml = '';

  if (aud === 'directorate') {
    bodyHtml = `
      <div style="background:#fff;border-radius:13px;padding:15px;border:1.5px solid rgba(27,135,85,.28)">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;flex-wrap:wrap;gap:8px">
          <strong style="font-size:14.5px;color:#113933">⚡ Flash Executivo · Diretoria CX (Direto nos Números · Zero Lenga-Lenga)</strong>
          <span class="badge badge-success">Leitura em 20 segundos</span>
        </div>
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px;margin-bottom:14px">
          ${(dir.headline_numbers || []).map(h => `<div style="padding:11px 13px;border-radius:11px;background:${h.ok ? '#EAF9F1' : '#FDEBEB'};border:1px solid ${h.ok ? '#2A9D68' : '#C83A3A'}">
            <small style="font-size:10.5px;font-weight:700;color:var(--text-muted)">${escapeHtml(h.label)} (${escapeHtml(h.target)})</small>
            <div style="font-family:'Archivo Black',sans-serif;font-size:22px;color:${h.ok ? '#145A3A' : '#A92222'}">${escapeHtml(h.value)}</div>
            <small style="font-weight:700">${escapeHtml(h.delta)}</small>
          </div>`).join('')}
        </div>
        <div class="grid-2">
          <div style="padding:12px;border-radius:11px;background:#FFF6F6;border:1px solid #F5C2C2">
            <b style="color:#A92222;display:block;margin-bottom:6px">🚨 Principais Riscos Agora</b>
            <ul style="padding-left:18px;font-size:12.5px;line-height:1.55">${(dir.top_risks || []).map(r => `<li>${escapeHtml(r)}</li>`).join('')}</ul>
          </div>
          <div style="padding:12px;border-radius:11px;background:#EAF9F1;border:1px solid #A7DFC0">
            <b style="color:#145A3A;display:block;margin-bottom:6px">⚡ Decisões &amp; Alavancas de Recuperação</b>
            <ul style="padding-left:18px;font-size:12.5px;line-height:1.55">${(dir.decisions_needed || []).map(d => `<li>${escapeHtml(d)}</li>`).join('')}</ul>
          </div>
        </div>
      </div>`;
  } else if (aud === 'supervisor_single' || aud === 'supervisor_batch_by_coord') {
    bodyHtml = `
      <div class="bi-inline-filters" style="background:#fff">
        <label>Coordenação:</label>
        <select onchange="updateDiagConfig('coordination',this.value)"><option value="">Todas as Coordenações</option>${(fo.coordinations || []).map(c => `<option value="${escapeHtml(c)}" ${coordVal === c ? 'selected' : ''}>${escapeHtml(c)}</option>`).join('')}</select>
        ${aud === 'supervisor_single' ? `<label>Supervisor:</label><select onchange="updateDiagConfig('supervisor',this.value)">${filteredSups.map(s => `<option value="${escapeHtml(s.supervisor)}" ${s.supervisor === selSup ? 'selected' : ''}>${escapeHtml(s.short_name)} (QA ${s.avg_qa} · ${s.needs_attention ? '⚠ Atenção' : '✓ Saudável'})</option>`).join('')}</select>` : `<span class="badge badge-success">📦 Lote Ativo: ${filteredSups.length} e-mail(s) individualizado(s) (1 por supervisor)</span>`}
      </div>
      ${activeSupObj ? `
        <div style="background:#fff;border-radius:13px;padding:15px;border:1.5px solid rgba(27,135,85,.28)">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:10px">
            <div>
              <strong style="font-size:15px;color:#113933">${aud === 'supervisor_batch_by_coord' ? `Prévia do Lote · Exemplo: ${escapeHtml(activeSupObj.supervisor)}` : `Diagnóstico Individual · ${escapeHtml(activeSupObj.supervisor)}`}</strong>
              <div style="font-size:12px;color:var(--text-muted)">${escapeHtml(activeSupObj.sector)} · ${escapeHtml(activeSupObj.coordination)} · ${escapeHtml(activeSupObj.email || '—')}</div>
            </div>
            <div style="display:flex;gap:6px;flex-wrap:wrap">
              <span class="badge ${activeSupObj.avg_qa >= 90 ? 'badge-success' : 'badge-danger'}">QA ${activeSupObj.avg_qa}</span>
              <span class="badge ${activeSupObj.avg_csat >= 4 ? 'badge-success' : 'badge-warning'}">CSAT ${activeSupObj.avg_csat}</span>
              <span class="badge">Rec24h ${activeSupObj.avg_recontact}%</span>
              <span class="badge">${activeSupObj.trend_mom.icon} ${escapeHtml(activeSupObj.trend_mom.label)}</span>
            </div>
          </div>
          <div class="grid-2" style="margin-bottom:12px">
            <div style="padding:11px;border-radius:10px;background:#EAF9F1;border:1px solid #A7DFC0">
              <b style="color:#145A3A;font-size:12.5px;display:block;margin-bottom:5px">✓ O Que Esta Equipe Já Tem de Bom (Não Precisa Intervenção)</b>
              <ul style="padding-left:17px;font-size:12px;line-height:1.55">${(activeSupObj.strengths || []).map(x => `<li>${escapeHtml(x)}</li>`).join('')}</ul>
            </div>
            <div style="padding:11px;border-radius:10px;background:#FFF6F6;border:1px solid #F5C2C2">
              <b style="color:#A92222;font-size:12.5px;display:block;margin-bottom:5px">⚠ O Que Precisa Melhorar com Urgência</b>
              <ul style="padding-left:17px;font-size:12px;line-height:1.55">${(activeSupObj.improvements || []).map(x => `<li>${escapeHtml(x)}</li>`).join('') || '<li>Equipe dentro das metas principais — foco em sustentação.</li>'}</ul>
            </div>
          </div>
          <div style="margin-bottom:12px">
            <b style="font-size:12.5px;color:#113933;display:block;margin-bottom:6px">✅ Planos de Ação Assertivos &amp; Comprovados para esta Equipe</b>
            <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:9px">
              ${(activeSupObj.action_plans || []).map(p => `<div style="padding:10px 12px;border-radius:10px;background:var(--surface-bg);border-left:4px solid #1B8755;font-size:12px">
                <div style="font-weight:800;color:#113933;margin-bottom:2px">${escapeHtml(p.title)}</div>
                <div style="font-size:11px;color:#1B8755;font-weight:700;margin-bottom:4px">${escapeHtml(p.methodology)} · Prazo: ${escapeHtml(p.deadline)} · Ganho: ${escapeHtml(p.expected_lift)}</div>
                <div style="color:var(--text-main);line-height:1.45">${escapeHtml(p.action)}</div>
              </div>`).join('')}
            </div>
          </div>
          <div style="font-size:12px;padding:9px 11px;border-radius:9px;background:#F4F8F7;border:1px solid var(--border)">
            <b>🎯 Operadores Prioritários &amp; Esforço Mínimo QA:</b>
            ${(activeSupObj.priority_ops || []).map(o => `<span class="badge" style="margin:3px 4px 0 0;background:#fff">${o.trend_icon} ${escapeHtml(o.agent_name)}: QA ${o.qa_score} → <b>+${o.effort_qa} pts</b> (equipe +${o.team_lift_qa})</span>`).join('')}
          </div>
        </div>` : ''}
    `;
  } else if (aud === 'quality') {
    const pareto = data.pareto_offenders || [];
    const cw = data.calibration_weekly || {};
    bodyHtml = `
      <div style="background:#fff;border-radius:13px;padding:15px;border:1.5px solid rgba(27,135,85,.28)">
        <strong style="font-size:14.5px;color:#113933;display:block;margin-bottom:8px">🔬 Diagnóstico Geral · Qualidade (Pareto 80/20 + Calibração COPC + Revisão de KB)</strong>
        <p style="font-size:12.5px;margin-bottom:10px;line-height:1.55">${escapeHtml(cw.deep_narrative || '')}</p>
        <div class="grid-2" style="margin-bottom:10px">
          <div style="padding:11px;border-radius:10px;background:#FFF6F6;border:1px solid #F5C2C2">
            <b style="color:#A92222;font-size:12.5px;display:block;margin-bottom:5px">🔥 Top 5 Pareto 80/20 (Foco de Treinamento &amp; KB)</b>
            <ol style="padding-left:18px;font-size:12px;line-height:1.55">${pareto.slice(0, 5).map(p => `<li><b>${escapeHtml(p.criterion)}</b> — ${p.count}x (${p.cumulative_pct}% acum.)</li>`).join('')}</ol>
          </div>
          <div style="padding:11px;border-radius:10px;background:#EAF9F1;border:1px solid #A7DFC0">
            <b style="color:#145A3A;font-size:12.5px;display:block;margin-bottom:5px">✅ Planos de Ação Comprovados (Qualidade)</b>
            <ul style="padding-left:17px;font-size:12px;line-height:1.55">${(hub.global_action_plans || []).map(p => `<li><b>${escapeHtml(p.title)}</b> (${escapeHtml(p.expected_lift)}): ${escapeHtml(p.action)}</li>`).join('')}</ul>
          </div>
        </div>
      </div>`;
  } else {
    // Coordination tactical view
    const att = (hub.teams_need_attention || []).filter(t => !coordVal || t.coordination === coordVal);
    const hl = (hub.teams_healthy || []).filter(t => !coordVal || t.coordination === coordVal);
    bodyHtml = `
      <div class="bi-inline-filters" style="background:#fff">
        <label>Coordenação:</label>
        <select onchange="updateDiagConfig('coordination',this.value)"><option value="">Todas as Coordenações</option>${(fo.coordinations || []).map(c => `<option value="${escapeHtml(c)}" ${coordVal === c ? 'selected' : ''}>${escapeHtml(c)}</option>`).join('')}</select>
      </div>
      <div style="background:#fff;border-radius:13px;padding:15px;border:1.5px solid rgba(27,135,85,.28)">
        <strong style="font-size:14.5px;color:#113933;display:block;margin-bottom:10px">📋 Diagnóstico Tático · Coordenação (${escapeHtml(coordVal || 'Operação Geral')})</strong>
        <div class="grid-2" style="margin-bottom:12px">
          <div style="padding:11px;border-radius:10px;background:#FFF6F6;border:1px solid #F5C2C2">
            <b style="color:#A92222;font-size:12.5px;display:block;margin-bottom:6px">🚨 Equipes que Precisam de Atenção (${att.length})</b>
            ${att.map(t => `<div style="padding:5px 0;border-bottom:1px dashed #F3D1D1;font-size:12px;display:flex;justify-content:space-between"><span><b>${escapeHtml(t.short_name)}</b> (${t.trend.icon})</span><span>QA <b>${t.avg_qa}</b> · CSAT <b>${t.avg_csat}</b></span></div>`).join('') || '<span style="font-size:12px">Nenhuma equipe em risco!</span>'}
          </div>
          <div style="padding:11px;border-radius:10px;background:#EAF9F1;border:1px solid #A7DFC0">
            <b style="color:#145A3A;font-size:12.5px;display:block;margin-bottom:6px">✓ Equipes Saudáveis / Não Precisam Intervenção (${hl.length})</b>
            ${hl.map(t => `<div style="padding:5px 0;border-bottom:1px dashed #C0E8D2;font-size:12px;display:flex;justify-content:space-between"><span><b>${escapeHtml(t.short_name)}</b> (${t.trend.icon})</span><span>QA <b>${t.avg_qa}</b> · CSAT <b>${t.avg_csat}</b></span></div>`).join('') || '<span style="font-size:12px">—</span>'}
          </div>
        </div>
        <b style="font-size:12.5px;color:#113933;display:block;margin-bottom:6px">✅ Planos de Ação Comprovados para a Coordenação</b>
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(245px,1fr));gap:8px">
          ${(hub.global_action_plans || []).map(p => `<div style="padding:9px 11px;border-radius:10px;background:var(--surface-bg);border-left:4px solid #1B8755;font-size:12px"><b>${escapeHtml(p.title)}</b><br><small style="color:#1B8755;font-weight:700">${escapeHtml(p.deadline)} · ${escapeHtml(p.expected_lift)}</small><div style="margin-top:3px">${escapeHtml(p.action)}</div></div>`).join('')}
        </div>
      </div>`;
  }

  return `<div class="bi-green-card" id="greenDiagnosticCaptureCard">
    <div class="bi-green-header">
      <div>
        <span style="font-size:11px;font-weight:800;text-transform:uppercase;letter-spacing:.09em;color:#145A3A">Central de Insights Gerais · Planos de Ação Comprovados &amp; Disparo Automático</span>
        <h2 style="font-family:'Archivo Black',sans-serif;font-size:19px;color:#0E3D28;margin:3px 0">🌿 Diagnóstico Executivo Pronto para Envio</h2>
        <span style="font-size:12px;color:#235C42">Escolha o público (Supervisor individual, Lote por Coordenação, Coordenação, Qualidade ou Diretoria), gere o <b>Print PNG</b> ou dispare por <b>E-mail automático</b>.</span>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <button type="button" class="btn btn-sm" style="background:#113933;color:#fff" onclick="exportDiagnosticPng()">📸 Gerar Print do Diagnóstico (PNG)</button>
        <button type="button" class="btn btn-sm" style="background:#1B8755;color:#fff" id="dispatchDiagBtn" onclick="triggerDiagnosticEmailDispatch()">📧 Disparar Diagnóstico por E-mail</button>
      </div>
    </div>

    <div class="bi-audience-pills">
      ${[
        ['supervisor_single', '👤 Por Supervisor (Individual)'],
        ['supervisor_batch_by_coord', '📦 Disparar p/ Cada Supervisor da Coordenação'],
        ['coordination', '📋 Geral Coordenação'],
        ['quality', '🔬 Geral Qualidade'],
        ['directorate', '⚡ Geral Diretoria (Rápido)'],
      ].map(([k, lbl]) => `<button type="button" class="bi-aud-btn ${aud === k ? 'active' : ''}" onclick="updateDiagConfig('audience','${k}')">${lbl}</button>`).join('')}
    </div>

    ${bodyHtml}

    <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:12px">
      <div class="field"><label style="color:#145A3A">E-mail de destino opcional (sobrescreve o padrão do destinatário)</label><input id="diagCustomEmail" value="${escapeHtml(dg.customEmail || '')}" oninput="state.analyticsDiag.customEmail=this.value" placeholder="Deixe vazio para usar o e-mail corporativo automático"></div>
      <div class="field"><label style="color:#145A3A">Recado / Direcionamento adicional (opcional)</label><input id="diagCustomNote" value="${escapeHtml(dg.customNote || '')}" oninput="state.analyticsDiag.customNote=this.value" placeholder="Ex.: Alinhar estes 3 operadores até sexta 16h..."></div>
    </div>

    ${dispatches.length ? `<div style="margin-top:14px;background:#fff;border-radius:11px;padding:11px 13px;border:1px solid rgba(27,135,85,.25)">
      <div style="font-size:12px;font-weight:800;color:#145A3A;margin-bottom:6px">📬 Histórico Recente de Disparos de Diagnóstico (${dispatches.length})</div>
      <div style="max-height:165px;overflow-y:auto"><table>
        <thead><tr><th>Data/Hora</th><th>Público / Escopo</th><th>Destinatário</th><th>Assunto</th><th>Status</th><th></th></tr></thead>
        <tbody>${dispatches.slice(0, 8).map((dp, i) => `<tr>
          <td><small>${escapeHtml(String(dp.created_at).slice(5, 16))}</small></td>
          <td><span class="badge badge-success">${escapeHtml(dp.scope_label)}</span></td>
          <td><b>${escapeHtml(dp.recipient_name)}</b><br><small style="color:var(--text-muted)">${escapeHtml(dp.recipient_email)}</small></td>
          <td><small>${escapeHtml(dp.subject)}</small></td>
          <td><span class="badge badge-voice">${escapeHtml(dp.status)}</span></td>
          <td><button class="btn btn-sm btn-ghost" onclick="previewDispatchedEmail(${i})">Ver / Abrir E-mail</button></td>
        </tr>`).join('')}</tbody>
      </table></div>
    </div>` : ''}
  </div>`;
}

function previewDispatchedEmail(idx) {
  const dp = (state.lastAnalyticsData?.recent_dispatches || [])[idx];
  if (!dp) return;
  const mailtoUrl = `mailto:${encodeURIComponent(dp.recipient_email)}?subject=${encodeURIComponent(dp.subject)}&body=${encodeURIComponent(dp.summary_text || '')}`;
  document.getElementById('detailModalBody').innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:12px;flex-wrap:wrap">
      <div>
        <span class="badge badge-success">${escapeHtml(dp.status)} · ${escapeHtml(dp.delivery_mode)}</span>
        <h2 style="font-family:'Archivo Black',sans-serif;font-size:16px;margin-top:4px">${escapeHtml(dp.subject)}</h2>
        <small style="color:var(--text-muted)">Para: <b>${escapeHtml(dp.recipient_name)}</b> &lt;${escapeHtml(dp.recipient_email)}&gt; · Enviado por ${escapeHtml(dp.sent_by)} em ${escapeHtml(dp.created_at)}</small>
      </div>
      <div style="display:flex;gap:6px">
        <a class="btn btn-sm" href="${mailtoUrl}">✉ Abrir no Cliente de E-mail</a>
        <button class="btn btn-sm btn-ghost" onclick="closeModal()">Fechar</button>
      </div>
    </div>
    <pre style="white-space:pre-wrap;background:var(--surface-bg);padding:14px;border-radius:11px;border:1px solid var(--border);font-family:inherit;font-size:12.5px;line-height:1.55;max-height:58vh;overflow-y:auto">${escapeHtml(dp.summary_text || '')}</pre>`;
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
  if (btn) { btn.disabled = true; btn.textContent = '⏳ Disparando...'; }
  try {
    const res = await apiRequest('/api/analytics/dispatch-diagnostic', {
      method: 'POST',
      body: JSON.stringify({
        audience_type: dg.audience || 'supervisor_single',
        coordination: coordVal,
        supervisor: supVal,
        custom_email: (document.getElementById('diagCustomEmail')?.value || dg.customEmail || '').trim(),
        custom_note: (document.getElementById('diagCustomNote')?.value || dg.customNote || '').trim(),
        ...flt,
      }),
    });
    playNotificationBeep('upload_done');
    showToast(`✓ ${res.message}`);
    await renderAnalyticsView({ preserveScroll: true });
    if (res.dispatched && res.dispatched.length) {
      const first = res.dispatched[0];
      const mailto = `mailto:${encodeURIComponent(first.recipient_email)}?subject=${encodeURIComponent(first.subject)}&body=${encodeURIComponent(first.summary_text)}`;
      document.getElementById('detailModalBody').innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;flex-wrap:wrap;gap:8px">
          <div>
            <span class="badge badge-success">✓ ${res.count} Diagnóstico(s) Disparado(s) &amp; Registrado(s)</span>
            <h2 style="font-family:'Archivo Black',sans-serif;font-size:17px;margin-top:4px">Confirmação de Disparo de Diagnóstico</h2>
          </div>
          <button class="btn btn-sm btn-ghost" onclick="closeModal()">Fechar</button>
        </div>
        <div style="max-height:200px;overflow-y:auto;margin-bottom:12px"><table>
          <thead><tr><th>Destinatário</th><th>E-mail</th><th>Assunto</th><th>Modo</th></tr></thead>
          <tbody>${res.dispatched.map(d => `<tr><td><b>${escapeHtml(d.recipient_name)}</b></td><td>${escapeHtml(d.recipient_email)}</td><td><small>${escapeHtml(d.subject)}</small></td><td><span class="badge badge-voice">${escapeHtml(d.status)}</span></td></tr>`).join('')}</tbody>
        </table></div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px">
          <a class="btn btn-sm" href="${mailto}">✉ Abrir Primeiro E-mail no Outlook/Gmail</a>
          <button class="btn btn-sm btn-secondary" onclick="navigator.clipboard.writeText(${JSON.stringify(first.summary_text)});showToast('Texto do diagnóstico copiado!')">📋 Copiar Texto Pronto</button>
        </div>
        <pre style="white-space:pre-wrap;background:var(--surface-bg);padding:12px;border-radius:10px;border:1px solid var(--border);font-family:inherit;font-size:12px;max-height:38vh;overflow-y:auto">${escapeHtml(first.summary_text)}</pre>`;
      document.getElementById('detailModal').classList.remove('hidden');
    }
  } catch (err) {
    showToast('Erro no disparo: ' + err.message, true);
  } finally {
    if (btn) { btn.disabled = false; btn.textContent = '📧 Disparar Diagnóstico por E-mail'; }
  }
}

/* ---------- 9. HIGH-RESOLUTION EXECUTIVE PNG GENERATOR (ZERO EXTERNAL DEPENDENCIES!) ---------- */
function exportDiagnosticPng() {
  const data = state.lastAnalyticsData;
  if (!data) return;
  const hub = data.diagnostic_hub || {};
  const dg = state.analyticsDiag || {};
  const aud = dg.audience || 'supervisor_single';
  const supDiags = hub.by_supervisor || [];
  const coordVal = dg.coordination || state.analyticsFilters.coordination || '';
  const filteredSups = coordVal ? supDiags.filter(s => s.coordination === coordVal) : supDiags;
  const activeSup = filteredSups.find(s => s.supervisor === (dg.supervisor || state.analyticsFilters.supervisor)) || filteredSups[0];
  const dir = hub.diretoria_fast || {};

  const canvas = document.createElement('canvas');
  canvas.width = 1280;
  canvas.height = 860;
  const ctx = canvas.getContext('2d');

  // Background
  ctx.fillStyle = '#F2FBF6';
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  // Header gradient
  const grad = ctx.createLinearGradient(0, 0, canvas.width, 118);
  grad.addColorStop(0, '#0F3D2E');
  grad.addColorStop(1, '#1B8755');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, canvas.width, 118);

  const audNames = {
    supervisor_single: `DIAGNÓSTICO INDIVIDUAL · ${activeSup ? activeSup.supervisor.toUpperCase() : 'SUPERVISÃO'}`,
    supervisor_batch_by_coord: `LOTE SUPERVISORES · ${coordVal || 'OPERAÇÃO GERAL'}`,
    coordination: `DIAGNÓSTICO TÁTICO · COORDENAÇÃO (${coordVal || 'GERAL'})`,
    quality: 'DIAGNÓSTICO TÉCNICO · QUALIDADE & CALIBRAÇÃO COPC',
    directorate: 'FLASH EXECUTIVO · DIRETORIA CX (VISÃO RÁPIDA)',
  };
  ctx.fillStyle = '#9BF5C8';
  ctx.font = 'bold 14px Segoe UI, Arial, sans-serif';
  ctx.fillText('CAJUÍ FIBRA & MÓVEL · PORTAL QA & CX ANALYTICS', 38, 36);
  ctx.fillStyle = '#FFFFFF';
  ctx.font = 'bold 26px Segoe UI, Arial, sans-serif';
  ctx.fillText(audNames[aud] || 'DIAGNÓSTICO OPERACIONAL', 38, 72);
  ctx.fillStyle = '#D5F7E6';
  ctx.font = '14px Segoe UI, Arial, sans-serif';
  ctx.fillText(`Gerado em ${new Date().toLocaleString('pt-BR')} · Analista: ${state.user?.full_name || 'Qualidade'} · Base: ${data.total_evaluations} monitorias`, 38, 100);

  // Helper to wrap text cleanly
  function drawWrapped(text, x, y, maxW, lineH, maxLines = 4) {
    const words = String(text || '').split(/\s+/);
    let line = '', row = 0;
    for (const w of words) {
      const test = line ? `${line} ${w}` : w;
      if (ctx.measureText(test).width > maxW && line) {
        ctx.fillText(line, x, y + row * lineH);
        row += 1;
        if (row >= maxLines) return y + row * lineH;
        line = w;
      } else {
        line = test;
      }
    }
    if (line && row < maxLines) {
      ctx.fillText(line, x, y + row * lineH);
      row += 1;
    }
    return y + row * lineH;
  }

  // Top 4 KPI boxes
  const kpiRow = aud === 'supervisor_single' && activeSup
    ? [
        { l: 'NOTA QA (META ≥90)', v: String(activeSup.avg_qa), s: activeSup.trend_mom.label, ok: activeSup.avg_qa >= 90 },
        { l: 'CSAT (META ≥4,0)', v: String(activeSup.avg_csat), s: `Setor: ${activeSup.sector}`, ok: activeSup.avg_csat >= 4 },
        { l: 'RECONTATO 24H (≤4%)', v: `${activeSup.avg_recontact}%`, s: `TMA: ${activeSup.avg_tma}s`, ok: activeSup.avg_recontact <= 4 },
        { l: 'CALIBRAÇÃO COPC', v: `${activeSup.cal_match_pct || 0}%`, s: activeSup.cal_profile, ok: (activeSup.cal_match_pct || 0) >= 85 },
      ]
    : (dir.headline_numbers || []).map(h => ({ l: `${h.label.toUpperCase()} (${h.target})`, v: h.value, s: h.delta, ok: h.ok }));

  kpiRow.slice(0, 4).forEach((k, i) => {
    const bx = 38 + i * 305, by = 140, bw = 285, bh = 104;
    ctx.fillStyle = '#FFFFFF';
    ctx.strokeStyle = k.ok ? '#2A9D68' : '#C83A3A';
    ctx.lineWidth = 2.5;
    ctx.beginPath(); ctx.roundRect(bx, by, bw, bh, 12); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#5F7270'; ctx.font = 'bold 12px Segoe UI, Arial, sans-serif';
    ctx.fillText(k.l, bx + 16, by + 28);
    ctx.fillStyle = k.ok ? '#145A3A' : '#A92222'; ctx.font = 'bold 34px Segoe UI, Arial, sans-serif';
    ctx.fillText(k.v, bx + 16, by + 68);
    ctx.fillStyle = '#334155'; ctx.font = '13px Segoe UI, Arial, sans-serif';
    ctx.fillText(String(k.s || '').slice(0, 34), bx + 16, by + 91);
  });

  // Left panel: Strengths / Healthy | Right panel: Attention / Gaps
  const leftItems = aud === 'supervisor_single' && activeSup
    ? activeSup.strengths
    : (aud === 'directorate' ? (dir.decisions_needed || []) : (hub.teams_healthy || []).map(t => `${t.short_name}: QA ${t.avg_qa} · CSAT ${t.avg_csat} (${t.trend.label})`));
  const rightItems = aud === 'supervisor_single' && activeSup
    ? activeSup.improvements
    : (aud === 'directorate' ? (dir.top_risks || []) : (hub.teams_need_attention || []).slice(0, 6).map(t => `${t.short_name}: QA ${t.avg_qa} · CSAT ${t.avg_csat} (${t.trend.label})`));

  // Left green box
  ctx.fillStyle = '#FFFFFF'; ctx.strokeStyle = '#2A9D68'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.roundRect(38, 266, 590, 250, 12); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#145A3A'; ctx.font = 'bold 16px Segoe UI, Arial, sans-serif';
  ctx.fillText(aud === 'directorate' ? '⚡ DECISÕES & ALAVANCAS DE RECUPERAÇÃO' : '✓ PONTOS FORTES / EQUIPES SAUDÁVEIS', 58, 298);
  ctx.fillStyle = '#1B2827'; ctx.font = '14px Segoe UI, Arial, sans-serif';
  let ly = 328;
  (leftItems || []).slice(0, 5).forEach(it => { ly = drawWrapped(`• ${it}`, 58, ly, 550, 20, 2) + 8; });

  // Right coral box
  ctx.fillStyle = '#FFFFFF'; ctx.strokeStyle = '#C83A3A'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.roundRect(652, 266, 590, 250, 12); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#A92222'; ctx.font = 'bold 16px Segoe UI, Arial, sans-serif';
  ctx.fillText(aud === 'directorate' ? '🚨 PRINCIPAIS RISCOS OPERACIONAIS' : '⚠ PONTOS DE ATENÇÃO / PRIORIDADES', 672, 298);
  ctx.fillStyle = '#1B2827'; ctx.font = '14px Segoe UI, Arial, sans-serif';
  let ry = 328;
  (rightItems || []).slice(0, 5).forEach(it => { ry = drawWrapped(`• ${it}`, 672, ry, 550, 20, 2) + 8; });

  // Bottom box: Proven Action Plans
  const plans = (aud === 'supervisor_single' && activeSup ? activeSup.action_plans : hub.global_action_plans) || [];
  ctx.fillStyle = '#FFFFFF'; ctx.strokeStyle = '#1B8755'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.roundRect(38, 536, 1204, 290, 12); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#0F3D2E'; ctx.font = 'bold 17px Segoe UI, Arial, sans-serif';
  ctx.fillText('✅ PLANOS DE AÇÃO ASSERTIVOS & COMPROVADOS (COPC / BPO)', 58, 568);
  plans.slice(0, 3).forEach((p, idx) => {
    const py = 592 + idx * 74;
    ctx.fillStyle = '#EAF9F1';
    ctx.beginPath(); ctx.roundRect(56, py, 1168, 64, 8); ctx.fill();
    ctx.fillStyle = '#113933'; ctx.font = 'bold 14px Segoe UI, Arial, sans-serif';
    ctx.fillText(`${idx + 1}. ${p.title}  |  Prazo: ${p.deadline}  |  Ganho esperado: ${p.expected_lift}`, 72, py + 22);
    ctx.fillStyle = '#334155'; ctx.font = '13px Segoe UI, Arial, sans-serif';
    drawWrapped(p.action, 72, py + 43, 1135, 18, 2);
  });

  const dataUrl = canvas.toDataURL('image/png');
  const fname = `diagnostico_cajui_${aud}_${new Date().toISOString().slice(0, 10)}.png`;
  const a = document.createElement('a');
  a.href = dataUrl;
  a.download = fname;
  document.body.appendChild(a);
  a.click();
  a.remove();
  playNotificationBeep('upload_done');
  showToast(`📸 Print PNG baixado: ${fname}`);

  // Also show crisp preview modal ready to copy/view
  document.getElementById('detailModalBody').innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;flex-wrap:wrap;gap:8px">
      <div>
        <span class="badge badge-success">✓ PNG Gerado &amp; Baixado</span>
        <h2 style="font-family:'Archivo Black',sans-serif;font-size:16px;margin-top:3px">Prévia do Print Executivo (${escapeHtml(fname)})</h2>
      </div>
      <div style="display:flex;gap:6px">
        <a class="btn btn-sm" download="${escapeHtml(fname)}" href="${dataUrl}">⬇ Baixar Novamente</a>
        <button class="btn btn-sm btn-ghost" onclick="closeModal()">Fechar</button>
      </div>
    </div>
    <img src="${dataUrl}" alt="Diagnóstico Cajuí PNG" style="width:100%;border-radius:11px;border:1px solid var(--border);box-shadow:var(--shadow)">`;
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
          <span class="badge badge-gold">★ ${sc.above_target} acima meta</span>
        </div>
        <h2 style="font-family:'Archivo Black',sans-serif;font-size:18px">${escapeHtml(sc.scorecard_name)}</h2>
        <span style="font-size:12px;color:var(--text-muted)">Pilar dominante de impacto: <b>${escapeHtml(sc.dominant_pillar)}</b> · Base: ${sc.count} monitorias</span>
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap">
        <button class="btn btn-sm btn-secondary" onclick="closeModal();toggleAnalyticsCrossFilter('scorecard_id','${escapeHtml(sc.scorecard_id)}')">🔎 Filtrar Painel para esta Ficha</button>
        <button class="btn btn-sm btn-ghost" onclick="closeModal()">Fechar</button>
      </div>
    </div>

    <div style="padding:13px 15px;border-radius:12px;background:var(--ai-bg);border:1.5px solid rgba(109,91,208,.35);margin-bottom:14px">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:6px;flex-wrap:wrap">
        <strong style="font-size:13px;color:var(--ai-accent)">✨ Insight Diagnóstico da IA Cajuí</strong>
        <button type="button" class="btn btn-ai btn-sm" id="scAiInsightBtn" onclick="requestLiveAiAnalyticsInsight('scAiInsightBody','scAiInsightBtn','${escapeHtml(sc.scorecard_name).replace(/'/g, "\\'")}','${escapeHtml(ctxSummary).replace(/'/g, "\\'")}','${escapeHtml(sc.auto_insight).replace(/'/g, "\\'")}')">✨ Aprofundar com IA Generativa</button>
      </div>
      <div id="scAiInsightBody" style="font-size:12.5px;line-height:1.55;white-space:pre-line">${escapeHtml(sc.auto_insight)}</div>
    </div>

    <div class="grid-2" style="margin-bottom:14px">
      <div style="border:1px solid var(--border);border-radius:12px;padding:12px">
        <h3 style="font-size:13.5px;margin-bottom:8px">🔥 Top 3 Principais Erros nesta Ficha</h3>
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
        <h3 style="font-size:13.5px;margin-bottom:8px">🧭 Pilares que Afetam esta Ficha</h3>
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
  if (btn) { btn.disabled = true; btn.textContent = '⏳ Gerando insight IA...'; }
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
    if (btn) { btn.disabled = false; btn.textContent = '✨ Atualizar Insight IA'; }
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
            <span class="badge badge-success">🟢 Power BI: ${escapeHtml(op.powerbi_profile.site_operacao)} (${escapeHtml(op.powerbi_profile.regime_trabalho)})</span>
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
          <b style="color:var(--ai-accent)">✨ Insight Individual de Coaching (IA Cajuí)</b>
          <button type="button" class="btn btn-ai btn-sm" id="opAiBtn" onclick="requestLiveAiAnalyticsInsight('opAiBody','opAiBtn','Operador ${escapeHtml(op.agent_name).replace(/'/g, "\\'")}','QA=${k.qa_score} CSAT=${k.csat} Rec24h=${k.recontact_24h_pct}% TMA=${k.tma_sec}s Pilar=${escapeHtml(op.top_pillar)} Erros=${escapeHtml((op.top_errors || []).map(x => x.criterion).join('; ')).replace(/'/g, "\\'")}','${escapeHtml(op.ai_coaching_insight).replace(/'/g, "\\'")}')">✨ Gerar Plano 1:1 com IA</button>
        </div>
        <div id="opAiBody" style="white-space:pre-line">${escapeHtml(op.ai_coaching_insight)}</div>
      </div>
      <div class="grid-2" style="margin-bottom:14px">
        <div style="border:1px solid var(--border);border-radius:12px;padding:12px"><h3 style="font-size:13px;margin-bottom:6px">📅 Evolução Mês contra Mês (${op.powerbi_profile && (op.powerbi_profile.series_12m || []).length ? `${op.powerbi_profile.series_12m.length} Meses Power BI` : '4 Meses'})</h3>${renderMiniEvolutionSvg((op.powerbi_profile && (op.powerbi_profile.series_12m || []).length) ? op.powerbi_profile.series_12m.map(x => ({ label: x.label, avg_score: x.nota_qa, count: x.qtd_monitorias })) : op.mom, '#2E8C83')}</div>
        <div style="border:1px solid var(--border);border-radius:12px;padding:12px"><h3 style="font-size:13px;margin-bottom:6px">📆 Evolução Semana contra Semana (${op.powerbi_profile && (op.powerbi_profile.series_weekly_nov_dez || []).length ? '9 Semanas Nov/Dez Power BI' : '4 Semanas'})</h3>${renderMiniEvolutionSvg((op.powerbi_profile && (op.powerbi_profile.series_weekly_nov_dez || []).length) ? op.powerbi_profile.series_weekly_nov_dez.map(x => ({ label: x.label, avg_score: x.nota_qa, count: x.volume })) : op.wow, '#6D5BD0')}</div>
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
        <td><span class="badge ${r.is_zeroed_ncg ? 'badge-danger' : (r.final_score >= 90 ? 'badge-success' : 'badge-warning')}">${r.final_score}</span>${r.is_above_target ? ' <span class="badge badge-gold">★</span>' : ''}</td>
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
    container.innerHTML = '<div class="card" style="padding:30px;text-align:center;color:var(--text-muted)">Carregando Analítica Operacional &amp; Diagnóstico (BI Interativo V12 · KPIs MoM · Pareto · Tendência · Diagnóstico Verde)...</div>';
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
    scorecard_id: 'Ficha', pillar: 'Pilar', kpi_filter: 'KPI', above_target_only: '★ Acima Meta', ncg_only: '⚠ Somente NCG', quartile: 'Quartil',
  };
  const pbiFeed = data.powerbi_feed || { connected: false };
  const activeFilterChips = [];
  Object.entries(flt).forEach(([k, v]) => {
    if (v) {
      const dispVal = k === 'kpi_filter' ? (BI_KPI_FILTER_LABELS[v] || v) : (v === '1' ? 'Sim' : v);
      activeFilterChips.push(`<span class="pbi-chip active" onclick="updateAnalyticsFilter('${k}','')">${chipLabels[k] || k}: ${escapeHtml(dispVal)} ✕</span>`);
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
        <span style="font-size:11px;text-transform:uppercase;letter-spacing:.1em;color:#8CEBE0;font-weight:800;margin-right:4px">BI Diagnóstico V12</span>
        <button type="button" class="pbi-chip ${flt.above_target_only === '1' ? 'active-gold' : ''}" onclick="toggleAnalyticsCrossFilter('above_target_only','1')">★ Acima Meta (${data.above_target_count || 0})</button>
        <button type="button" class="pbi-chip ${flt.ncg_only === '1' ? 'active-red' : ''}" onclick="toggleAnalyticsCrossFilter('ncg_only','1')">⚠ Somente NCG (${data.zeroed_count || 0})</button>
        ${['Q1', 'Q2', 'Q3', 'Q4'].map(qc => `<button type="button" class="pbi-chip ${flt.quartile === qc ? 'active' : ''}" onclick="toggleAnalyticsCrossFilter('quartile','${qc}')">${qc}</button>`).join('')}
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap">
        ${pbiFeed.connected ? `<button type="button" id="syncPowerBiBtn" class="pbi-chip" style="background:rgba(27,135,85,.28);border-color:#4ADE80;color:#D1FAE5" onclick="syncPowerBiNow()" title="Sincronizar Star Schema Power BI (${pbiFeed.counts.colaboradores} colab · ${pbiFeed.counts.operadores} ops · 12M + Semanal)">🟢 Power BI Sync (${pbiFeed.counts.operadores} ops)</button>` : ''}
        <button type="button" class="pbi-chip" onclick="openAnalyticsDrillthrough()">🔎 Drill-Through (${data.total_evaluations})</button>
        ${activeFilterChips.length ? `<button type="button" class="pbi-chip active-red" onclick="clearAnalyticsFilters()">✕ Limpar Todos (${activeFilterChips.length})</button>` : ''}
        ${hasPermission('export_csv') ? `<button type="button" class="pbi-chip" onclick="downloadCsvExport()">⬇ Exportar CSV</button>` : ''}
      </div>
    </div>

    <!-- STICKY ACTIVE FILTERS BAR (NEVER LOSE TRACK WHILE SCROLLING!) -->
    ${activeFilterChips.length ? `<div class="bi-sticky-filters">
      <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">
        <span style="font-size:11px;font-weight:800;color:#8CEBE0">FILTROS ATIVOS:</span>
        ${activeFilterChips.join('')}
      </div>
      <button type="button" class="pbi-chip active-red" onclick="clearAnalyticsFilters()">✕ Limpar Todos</button>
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

    <!-- SEGMENTED BI SUB-TABS (CLEAN WORKSPACES + DEDICATED CALIBRATION & GREEN DIAGNOSTIC) -->
    <div class="bi-subtabs">
      <button type="button" class="bi-subtab-btn ${tab === 'overview' ? 'active' : ''}" onclick="setAnalyticsTab('overview')">📊 Visão Geral &amp; KPIs MoM</button>
      <button type="button" class="bi-subtab-btn ${tab === 'matrix_pareto' ? 'active' : ''}" onclick="setAnalyticsTab('matrix_pareto')">📈 Matriz KPI×KPI, Pareto &amp; Correlações</button>
      <button type="button" class="bi-subtab-btn ${tab === 'quartiles_trend' ? 'active' : ''}" onclick="setAnalyticsTab('quartiles_trend')">🏆 Quartis, Evolução &amp; Tendência</button>
      <button type="button" class="bi-subtab-btn ${tab === 'calibration' ? 'active' : ''}" onclick="setAnalyticsTab('calibration')">🎯 Insights de Calibração</button>
      <button type="button" class="bi-subtab-btn ${tab === 'diagnostic' ? 'active-green' : ''}" onclick="setAnalyticsTab('diagnostic')" style="${tab !== 'diagnostic' ? 'color:#145A3A;border-color:rgba(27,135,85,.32);background:#EAF9F1' : ''}">🌿 Diagnóstico Verde &amp; Disparo</button>
      <button type="button" class="bi-subtab-btn ${tab === 'all' ? 'active' : ''}" onclick="setAnalyticsTab('all')" style="margin-left:auto">🗂 Ver Tudo em 1 Página</button>
    </div>

    <!-- EXECUTIVE KPI CARDS WITH 4-MONTH MoM EVOLUTION (ALWAYS EASY TO SEE AT TOP!) -->
    <div class="kpi-mom-grid">
      ${(kpiCardsPack.cards || []).map(c => {
        const isSel = flt.kpi_filter === c.filter_code;
        const col = c.on_target ? '#1B8755' : '#C83A3A';
        const dSign = c.delta_mom > 0 ? '+' : '';
        return `<div class="kpi-mom-card ${isSel ? 'active' : ''}" onclick="toggleAnalyticsCrossFilter('kpi_filter','${c.filter_code}')" title="Clique para filtrar operadores fora da meta de ${escapeHtml(c.label)}">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:4px">
            <small style="font-size:10.5px;font-weight:800;color:var(--text-muted);text-transform:uppercase">${escapeHtml(c.label)}</small>
            <span class="badge ${c.on_target ? 'badge-success' : 'badge-danger'}" style="font-size:10px">${c.trend.icon} ${dSign}${fmtKpiVal(c.key, c.delta_mom)}</span>
          </div>
          <div style="display:flex;align-items:baseline;justify-content:space-between">
            <b style="font-family:'Archivo Black',sans-serif;font-size:21px;color:${col}">${fmtKpiVal(c.key, c.current)}</b>
            <small style="font-size:10.5px;color:var(--text-muted)">Meta ${c.higher_better ? '≥' : '≤'} ${fmtKpiVal(c.key, c.target)}</small>
          </div>
          ${renderKpiSparklineSvg(c.mom, col, c.key)}
        </div>`;
      }).join('')}
    </div>

    <!-- ==================== TAB 1: VISÃO GERAL, FICHAS, PIZZAS & 5 PILARES ==================== -->
    ${showSec('overview') ? `
      <div class="card">
        <div class="card-header">
          <div>
            <h2>✨ Diagnóstico Inteligente por Ficha (Limpo · Clique no card p/ Top 3 Erros &amp; IA)</h2>
            <span style="font-size:12px;color:var(--text-muted)">Resumo objetivo por ficha sem cortes de texto. Use o filtro ao lado para focar em uma ficha específica.</span>
          </div>
          <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
            <select onchange="updateScLocalFilter(this.value)" style="padding:6px 10px;border-radius:9px;border:1px solid var(--border);font-size:12px;font-weight:600">
              <option value="">Todas as Fichas (${scDiagsAll.length})</option>
              ${scDiagsAll.map(sc => `<option value="${escapeHtml(sc.scorecard_id)}" ${state.analyticsScFilter === sc.scorecard_id ? 'selected' : ''}>${escapeHtml(sc.scorecard_name)}</option>`).join('')}
            </select>
            ${state.analyticsScFilter ? `<button type="button" class="btn btn-sm btn-danger" onclick="updateScLocalFilter('')">✕</button>` : ''}
          </div>
        </div>
        <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:12px">
          ${scDiags.map(sc => {
            const stCol = sc.avg_score >= 90 ? 'var(--success)' : (sc.avg_score >= 70 ? 'var(--warning)' : 'var(--danger)');
            const stLbl = sc.avg_score >= 90 ? 'Na Meta' : (sc.avg_score >= 70 ? 'Atenção' : 'Crítico');
            return `<div onclick="openScorecardDiagnosticModal('${escapeHtml(sc.scorecard_id)}')" style="cursor:pointer;border:1.5px solid ${flt.scorecard_id === sc.scorecard_id ? 'var(--brand-dark)' : 'var(--border)'};border-left:5px solid ${stCol};border-radius:12px;padding:12px 14px;background:var(--surface-bg);display:flex;flex-direction:column;gap:6px;transition:.15s" onmouseover="this.style.transform='translateY(-2px)'" onmouseout="this.style.transform='none'">
              <div style="display:flex;justify-content:space-between;align-items:center;gap:6px">
                <span class="badge">${escapeHtml(sc.scorecard_id)}</span>
                <span class="badge ${sc.avg_score >= 90 ? 'badge-success' : (sc.avg_score >= 70 ? 'badge-warning' : 'badge-danger')}">QA ${sc.avg_score} · ${stLbl}</span>
              </div>
              <div style="font-weight:700;font-size:13px;line-height:1.35" title="${escapeHtml(sc.scorecard_name)}">${escapeHtml(sc.scorecard_name)}</div>
              <div style="font-size:11.5px;color:var(--text-muted);display:flex;flex-wrap:wrap;gap:6px">
                <span><b>${sc.count}</b> mon.</span> · <span>NCG <b style="color:${sc.zeroed_pct > 15 ? 'var(--danger)' : 'inherit'}">${sc.zeroed_pct}%</b></span> · <span>Pilar: <b>${escapeHtml(sc.dominant_pillar)}</b></span>
              </div>
              <div style="font-size:11.5px;padding:7px 9px;border-radius:8px;background:var(--card-bg);border:1px solid var(--border);line-height:1.38">
                ${(sc.top3_errors && sc.top3_errors.length)
                  ? `<b>Top 1 erro (${sc.top3_errors[0].count}x):</b> ${escapeHtml(sc.top3_errors[0].criterion)}`
                  : '<span style="color:var(--success)">✓ Sem ofensores críticos nesta ficha</span>'}
              </div>
              <div style="font-size:11px;font-weight:700;color:var(--ai-accent);margin-top:auto">✨ Clique p/ Top 3 Erros, Ofensores &amp; Insight IA →</div>
            </div>`;
          }).join('')}
        </div>
      </div>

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
              ${flt.scorecard_id ? `<button type="button" class="btn btn-sm btn-danger" onclick="updateAnalyticsFilter('scorecard_id','')">✕</button>` : ''}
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
            <h3 style="font-size:13px;margin-bottom:6px">🧭 5 Pilares Oficiais de Causa Raiz (Consolidado Limpo)</h3>
            <table><thead><tr><th>Pilar Oficial (clique p/ filtrar)</th><th>Casos</th><th>%</th></tr></thead><tbody>
              ${fivePillars.map(p => `<tr style="cursor:pointer;${flt.pillar === p.pillar ? 'background:var(--brand-tint)' : ''}" onclick="toggleAnalyticsCrossFilter('pillar','${String(p.pillar).replace(/'/g, "\\'")}')"><td><b>${escapeHtml(p.pillar)}</b></td><td>${p.count}</td><td><b>${p.pct}%</b></td></tr>`).join('')}
            </tbody></table>
          </div>
          <div>
            <h3 style="font-size:13px;margin-bottom:6px">🛡 Classificações Especiais (Fraude KB-FRD / NCG / Destaque)</h3>
            ${fraudNcg.length ? `<table><thead><tr><th>Classificação</th><th>Casos</th><th>%</th></tr></thead><tbody>
              ${fraudNcg.map(f => `<tr><td><b>${escapeHtml(f.label)}</b></td><td>${f.count}</td><td>${f.pct}%</td></tr>`).join('')}
            </tbody></table>` : '<p style="font-size:12px;color:var(--text-muted)">Sem ocorrências especiais neste filtro.</p>'}
          </div>
        </div>
      </div>

      ${tab === 'overview' ? `<div style="padding:14px 18px;border-radius:14px;background:linear-gradient(135deg,#EAF9F1,#E1F6EB);border:2px solid #2A9D68;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:14px">
        <div><b style="color:#0F3D2E;font-size:14px">🌿 Diagnóstico Verde Pronto para Envio (Supervisor · Coordenação · Qualidade · Diretoria)</b><div style="font-size:12px;color:#235C42">Inclui planos de ação comprovados, botão de Print PNG e disparo automático por e-mail.</div></div>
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
            <h2>📊 Gráfico de Pareto 80/20 Real · Principais Ofensores (${data.total_defects || 0} ocorrências)</h2>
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
            <h2>🏆 Classificação BPO por Quartis (Q1 Melhor → Q4 Crítico) · Fila de Monitoria Ao Vivo</h2>
            <span style="font-size:12px;color:var(--text-muted)">Filtre por Coordenação, Supervisão, KPI ou Quartil sem voltar ao topo; use o botão <b>✕</b> para sair do filtro rapidamente.</span>
          </div>
          ${(flt.quartile || flt.kpi_filter || flt.supervisor || flt.coordination) ? `<button class="btn btn-sm btn-danger" onclick="clearAnalyticsFilters()">✕ Limpar Filtros dos Quartis</button>` : '<span class="badge">Todos os Quartis</span>'}
        </div>
        <div class="bi-inline-filters">
          <label>Coordenação:</label>
          <select onchange="updateAnalyticsFilter('coordination',this.value)"><option value="">Todas</option>${(fo.coordinations || []).map(c => `<option value="${escapeHtml(c)}" ${flt.coordination === c ? 'selected' : ''}>${escapeHtml(c)}</option>`).join('')}</select>
          <label>Supervisão:</label>
          <select onchange="updateAnalyticsFilter('supervisor',this.value)"><option value="">Todas (14)</option>${(fo.supervisors || []).map(s => `<option value="${escapeHtml(s)}" ${flt.supervisor === s ? 'selected' : ''}>${escapeHtml(s)}</option>`).join('')}</select>
          <label>KPI:</label>
          <select onchange="updateAnalyticsFilter('kpi_filter',this.value)"><option value="">Todos os KPIs</option>${Object.entries(BI_KPI_FILTER_LABELS).map(([k, l]) => `<option value="${k}" ${flt.kpi_filter === k ? 'selected' : ''}>${escapeHtml(l)}</option>`).join('')}</select>
          ${flt.quartile ? `<button type="button" class="btn btn-sm btn-danger" onclick="updateAnalyticsFilter('quartile','')">✕ Sair de ${escapeHtml(flt.quartile)}</button>` : ''}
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
              <div style="font-size:11px;color:var(--text-muted)">${isSel ? '✓ Filtrado (clique novamente ou no ✕ para sair)' : escapeHtml(qs.desc)}</div>
            </div>`;
          }).join('')}
        </div>
        <div class="grid-2">
          <div style="border:1px solid var(--border);border-radius:12px;padding:12px">
            <h3 style="font-size:13.5px;margin-bottom:8px;color:var(--danger)">🚨 Principais Pessoas a Monitorar Agora (Prioridade Q4)</h3>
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
            <h3 style="font-size:13.5px;margin-bottom:8px;color:var(--success)">🏆 Top Performers · Qualidade &amp; KPIs (Q1 ★)</h3>
            <div style="max-height:245px;overflow-y:auto"><table>
              <thead><tr><th>Operador</th><th>Q</th><th>QA</th><th>CSAT</th><th>Rec24h</th><th>Índice BPO</th></tr></thead>
              <tbody>${topPerfs.map(a => `<tr style="cursor:pointer" onclick="openOperatorEvolutionModal('${escapeHtml(a.employee_id)}')">
                <td><b style="color:var(--success)">${escapeHtml(a.agent_name)}</b><br><small style="color:var(--text-muted)">${escapeHtml(a.supervisor)}</small></td>
                <td><span class="badge badge-success">${a.bpo_quartile}</span></td>
                <td><b>${a.qa_score}</b></td><td><b>${a.csat}</b></td><td>${a.recontact_24h_pct}%</td>
                <td><span class="badge badge-gold">★ ${a.composite_score}</span></td>
              </tr>`).join('')}</tbody>
            </table></div>
          </div>
        </div>
      </div>

      <!-- EVOLUÇÃO LONGITUDINAL MoM / WoW COM FILTROS LOCAIS DE KPI + SUPERVISOR + COORDENAÇÃO -->
      <div class="card">
        <div class="card-header">
          <div>
            <h2>📅 Evolução Longitudinal · Mês contra Mês (4 Meses) &amp; Semana contra Semana (4 Semanas)</h2>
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
          ${(flt.supervisor || flt.coordination) ? `<button type="button" class="btn btn-sm btn-danger" onclick="updateAnalyticsFilter('supervisor','');updateAnalyticsFilter('coordination','')">✕ Limpar</button>` : ''}
        </div>
        <div class="grid-2" style="margin-bottom:14px">
          <div style="border:1px solid var(--border);border-radius:12px;padding:12px">
            <h3 style="font-size:13px;margin-bottom:6px">📅 Série Oficial Power BI · 12 Meses · ${escapeHtml(evoCfg.label)} (Jan → Dez/26)</h3>
            ${renderKpiEvolutionSvg(
              (pbiFeed.connected && (pbiFeed.series_12m || []).length)
                ? pbiFeed.series_12m.map(x => ({ label: x.label, value: x[evoKpi], count: x.active_ops }))
                : momSeriesKpi,
              evoKpi, '#2E8C83'
            )}
          </div>
          <div style="border:1px solid var(--border);border-radius:12px;padding:12px">
            <h3 style="font-size:13px;margin-bottom:6px">📆 Série Oficial Power BI · 9 Semanas Nov &amp; Dez · ${escapeHtml(evoCfg.label)}</h3>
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
            <h3 style="font-size:12.5px;margin-bottom:6px">🏢 Desempenho por Site (Power BI · clique p/ filtrar)</h3>
            <table><thead><tr><th>Site de Operação</th><th>Ops</th><th>QA</th><th>CSAT</th><th>Rec24h</th><th>TMA</th></tr></thead><tbody>
              ${(pbiFeed.by_site || []).map(s => `<tr style="cursor:pointer;${flt.site === s.name ? 'background:var(--brand-tint)' : ''}" onclick="toggleAnalyticsCrossFilter('site','${escapeHtml(s.name).replace(/'/g, "\\'")}')">
                <td><b>${escapeHtml(s.name)}</b></td><td>${s.ops}</td><td><b>${s.avg_qa}</b></td><td>${s.avg_csat}</td><td>${s.avg_recontact}%</td><td>${s.avg_tma}s</td>
              </tr>`).join('')}
            </tbody></table>
          </div>
          <div style="border:1px solid var(--border);border-radius:12px;padding:11px">
            <h3 style="font-size:12.5px;margin-bottom:6px">🎧 Desempenho por Modalidade Exclusiva (Power BI · clique p/ filtrar)</h3>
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
            <h2>🎯 Insights Profundos de Calibração QA · Evolução Semanal por Supervisor (COPC)</h2>
            <span style="font-size:12px;color:var(--text-muted)">Match Geral: <b>${calK.global_match_pct || 0}%</b> (Meta ≥ 85%) · Match NCG: <b>${calK.global_ncg_match_pct || 0}%</b> · Falsos 100: <b>${calK.false_100_detected || 0}</b> · ${calK.total_sessions || 0} sessões</span>
          </div>
          <div style="display:flex;gap:6px;flex-wrap:wrap">
            <button type="button" class="btn btn-ai btn-sm" id="calAnalyticsAiBtn" onclick="requestLiveAiAnalyticsInsight('calAnalyticsAiBody','calAnalyticsAiBtn','Insights de Calibração QA Semanal','${escapeHtml(calInsightCtx).replace(/'/g, "\\'")}','${escapeHtml(calWeekly.deep_narrative || '').replace(/'/g, "\\'")}')">✨ Insight IA Profundo</button>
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
            <h3 style="font-size:13.5px">📊 Comparativo Semanal de Calibração por Supervisor (Sem 1 × Sem 2 × Sem 3 × Sem 4)</h3>
            <div style="display:flex;gap:5px">
              <button type="button" class="btn btn-sm ${calFlt === 'all' ? '' : 'btn-ghost'}" onclick="updateCalFilter('all')">Todos (${(calWeekly.supervisor_weekly || []).length})</button>
              <button type="button" class="btn btn-sm ${calFlt === 'calibrated' ? '' : 'btn-ghost'}" onclick="updateCalFilter('calibrated')">✓ Calibrados (≥85%)</button>
              <button type="button" class="btn btn-sm ${calFlt === 'priority' ? '' : 'btn-ghost'}" onclick="updateCalFilter('priority')">⚠ Prioridade (&lt;85%)</button>
            </div>
          </div>
          ${renderCalibrationWeeklyBarChartSvg(calSupRows)}
        </div>

        <div class="grid-2" style="margin-bottom:14px">
          <div>
            <h3 style="font-size:13px;color:var(--success);margin-bottom:6px">🏆 Supervisores Mais Calibrados &amp; Evolução</h3>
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
            <h3 style="font-size:13px;color:var(--danger);margin-bottom:6px">⚠ Prioridade de Recalibração (Desvio &amp; Viés)</h3>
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
          <h3 style="font-size:13px;margin-bottom:6px">🔍 Critérios com Maior Divergência entre Avaliadores (Onde Calibrar a Régua)</h3>
          <table><thead><tr><th>Critério da Ficha</th><th>Avaliações</th><th>Divergências</th><th>Taxa Divergência</th></tr></thead><tbody>
            ${calWeekly.top_divergent_criteria.map(c => `<tr><td><b>${escapeHtml(c.criterion)}</b></td><td>${c.total}</td><td>${c.divergent}</td><td><span class="badge ${c.divergence_pct >= 30 ? 'badge-danger' : 'badge-warning'}">${c.divergence_pct}%</span></td></tr>`).join('')}
          </tbody></table>
        </div>` : ''}
      </div>
    ` : ''}

    <!-- ==================== TAB 5: CARD VERDE DE DIAGNÓSTICO + PLANOS DE AÇÃO + PRINT PNG + DISPARO E-MAIL ==================== -->
    ${showSec('diagnostic') ? renderGreenDiagnosticCard(data) : ''}
  `;
}
