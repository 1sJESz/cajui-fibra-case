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
  showToast('✓ Insight incluído no Diagnóstico Oficial, Print PNG e E-mail!');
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
        <h2>🔗 Tabela Crítica de Correlações KPI × KPI (Pearson r · ${corr.sample_size || 0} operadores)</h2>
        <span style="font-size:12px;color:var(--text-muted)">Separa o que <b>está correlacionado (${corrYes})</b> do que <b>não tem correlação relevante (${corrNo})</b>. Clique em qualquer linha para plotar na Matriz KPI × KPI acima.</span>
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap">
        <button type="button" class="btn btn-ai btn-sm" onclick="openAnalyticsAiAssistantModal('test_hypothesis','Correlações KPI × KPI e Hipóteses','${escapeHtml(corrCtx).replace(/'/g, "\\'")}')">🤖 Avaliar com IA</button>
        <button type="button" class="btn btn-ai btn-sm" id="corrAiBtn" onclick="requestLiveAiAnalyticsInsight('corrAiBody','corrAiBtn','Correlação de KPIs × Qualidade','${escapeHtml(corrCtx).replace(/'/g, "\\'")}','${escapeHtml(corrFallback).replace(/'/g, "\\'")}')">✨ Insight Rápido</button>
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
          <h3 style="font-size:14px;color:#113933">🧪 Hipóteses Testadas × Descartadas (Curadoria Editável da Analista)</h3>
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
                <option value="valid" ${h.status === 'valid' ? 'selected' : ''}>✓ Válida</option>
                <option value="partial" ${h.status === 'partial' ? 'selected' : ''}>⚠ Parcial</option>
                <option value="discarded" ${h.status === 'discarded' ? 'selected' : ''}>✕ Descartada</option>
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

/* ---------- 4B. MASTER-DETAIL DMAIC SCORECARD STUDIO (CLEAN, READABLE, ZERO CLUTTER) ---------- */
function renderMasterDetailScorecardStudio(data) {
  const scDiagsAll = data.scorecard_diagnostics || [];
  const flt = state.analyticsFilters || {};
  const scDiags = state.analyticsScFilter ? scDiagsAll.filter(x => x.scorecard_id === state.analyticsScFilter) : scDiagsAll;
  if (!scDiags.length) {
    return `<div class="card"><div class="card-header"><h2>✨ Diagnóstico Inteligente por Ficha</h2></div><p style="font-size:12.5px;color:var(--text-muted)">Nenhuma ficha encontrada neste filtro.</p></div>`;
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
        <h2>🎯 Estúdio de Diagnóstico por Ficha (Master-Detail DMAIC · Leitura Limpa)</h2>
        <span style="font-size:12px;color:var(--text-muted)">Selecione uma ficha à esquerda para visualizar o dossiê completo: impacto em p.p., Top 3 erros sem corte, ofensores, defensores e ação recomendada.</span>
      </div>
      <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
        <select onchange="updateScLocalFilter(this.value)" style="padding:6px 10px;border-radius:9px;border:1px solid var(--border);font-size:12px;font-weight:600">
          <option value="">Todas as Fichas (${scDiagsAll.length})</option>
          ${scDiagsAll.map(x => `<option value="${escapeHtml(x.scorecard_id)}" ${state.analyticsScFilter === x.scorecard_id ? 'selected' : ''}>${escapeHtml(x.scorecard_name)}</option>`).join('')}
        </select>
        ${state.analyticsScFilter ? `<button type="button" class="btn btn-sm btn-danger" onclick="updateScLocalFilter('')">✕</button>` : ''}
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
            <button type="button" class="btn btn-ai btn-sm" onclick="openAnalyticsAiAssistantModal('deepen_dmaic','Ficha ${escapeHtml(sc.scorecard_name)}','${escapeHtml(scCtx).replace(/'/g, "\\'")}')">🤖 Aprofundar com IA</button>
            <button type="button" class="btn btn-secondary btn-sm" onclick="toggleAnalyticsCrossFilter('scorecard_id','${escapeHtml(sc.scorecard_id)}')">${flt.scorecard_id === sc.scorecard_id ? '✕ Remover Filtro' : 'Filtrar Painel'}</button>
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
            <b style="font-size:12px;color:#A92222;display:block;margin-bottom:6px">🔥 Top 3 Erros Recorrentes (Texto Completo)</b>
            ${(sc.top3_errors && sc.top3_errors.length) ? sc.top3_errors.map((e, i) => `
              <div style="padding:8px 10px;border-radius:9px;background:var(--surface-bg);border:1px solid var(--border);margin-bottom:6px;font-size:11.8px">
                <div style="display:flex;justify-content:space-between;gap:8px;margin-bottom:3px"><b>#${i + 1} · ${e.count} ocorrência(s)</b><span class="badge badge-danger">${e.pct}%</span></div>
                <div style="line-height:1.4">${escapeHtml(e.criterion)}</div>
              </div>`).join('') : '<p style="font-size:12px;color:var(--success)">✓ Nenhum erro recorrente registrado nesta ficha.</p>'}
          </div>
          <div>
            <b style="font-size:12px;color:#113933;display:block;margin-bottom:6px">📊 Distribuição por Pilar Oficial</b>
            ${(sc.pillar_breakdown || []).slice(0, 5).map(p => `
              <div style="margin-bottom:6px">
                <div style="display:flex;justify-content:space-between;font-size:11.5px;margin-bottom:2px"><span>${escapeHtml(p.pillar)}</span><b>${p.count} (${p.pct}%)</b></div>
                <div style="height:8px;border-radius:99px;background:var(--surface-bg);overflow:hidden;border:1px solid var(--border)">
                  <div style="height:100%;width:${Math.max(3, p.pct)}%;background:${String(p.pillar).includes('Sem Desvio') ? '#1B8755' : stCol};border-radius:99px"></div>
                </div>
              </div>`).join('')}
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:10px">
              <div style="padding:8px 10px;border-radius:9px;background:#FFF6F6;border:1px solid #F5C2C2;font-size:11.2px">
                <b style="color:#A92222;display:block;margin-bottom:3px">⚠ Ofensores</b>
                ${(sc.top_offending_agents || []).map(a => `<div>• ${escapeHtml(a.name)} (${a.count})</div>`).join('') || '—'}
              </div>
              <div style="padding:8px 10px;border-radius:9px;background:#EAF9F1;border:1px solid #A7DFC0;font-size:11.2px">
                <b style="color:#145A3A;display:block;margin-bottom:3px">🏆 Defensores (≥90)</b>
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

/* ---------- 8. CONSULTING-GRADE DMAIC + 5W2H GREEN DIAGNOSTIC HUB (5 AUDIENCES + CURATION + AI ASSISTANT + PNG + HTML REPORT) ---------- */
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
    return { aud, scopeKey: 'directorate', title: 'Flash Executivo · Diretoria CX', subtitle: 'Todos os KPIs, Gerências, Coordenações, Supervisores, Ofensores (p.p.), Defensores & Decisões', obj: de, coordVal, selSup, filteredSups, activeSup };
  }
  if (aud === 'quality') {
    const qe = hub.quality_exec || {};
    return { aud, scopeKey: 'quality', title: 'Diagnóstico Técnico · Qualidade', subtitle: 'IA × Humana (p.p.), Lacuna de Evidência Q3/Q4, Calibração COPC & Plano 5W2H', obj: qe, coordVal, selSup, filteredSups, activeSup };
  }
  if (aud === 'coordination') {
    const ck = (coordVal && (hub.by_coordination || {})[coordVal]) ? coordVal : '__ALL__';
    const co = (hub.by_coordination || {})[ck] || {};
    return { aud, scopeKey: `coord_${ck}`, title: `Diagnóstico Tático · ${co.label || 'Operação Geral'}`, subtitle: 'Peso em p.p. por Supervisão e Operador, Ofensores, Defensores Q1 & Plano 5W2H', obj: co, coordVal, selSup, filteredSups, activeSup };
  }
  const sd = activeSup || {};
  return { aud, scopeKey: `sup_${sd.supervisor || 'all'}`, title: `Diagnóstico Individual · ${sd.supervisor || 'Supervisão'}`, subtitle: `${sd.sector || 'Atendimento'} · ${sd.coordination || ''} · ${sd.email || ''}`, obj: sd, coordVal, selSup, filteredSups, activeSup };
}

function renderKpi7Strip(kpis7) {
  return `<div class="bi-kpi7-grid">${(kpis7 || []).map(k => `
    <div class="bi-kpi7-box ${k.ok ? 'ok' : 'bad'}">
      <small>${escapeHtml(k.label)}</small>
      <strong>${escapeHtml(k.value)}</strong>
      <span>Meta ${escapeHtml(k.target)} · ${escapeHtml(k.gap || '')}</span>
    </div>`).join('')}</div>`;
}

function renderDmaicStrip(dmaic) {
  if (!dmaic) return '';
  const steps = [
    ['D · Define', dmaic.define, 'step-d'],
    ['M · Measure', dmaic.measure, 'step-m'],
    ['A · Analyze', dmaic.analyze, 'step-a'],
    ['I · Improve', dmaic.improve, 'step-i'],
    ['C · Control', dmaic.control, 'step-c'],
  ];
  return `<div class="bi-dmaic-strip">${steps.map(([lbl, txt, cls]) => `
    <div class="bi-dmaic-step ${cls}"><b>${lbl}</b>${escapeHtml(txt || '—')}</div>`).join('')}</div>`;
}

function renderGainStrip(gain) {
  if (!gain || !gain.current_qa) return '';
  return `<div class="bi-gain-strip">
    <div class="bi-gain-box"><small style="font-size:10px;font-weight:800;color:#4B635E;text-transform:uppercase">Público Alvo (Q3/Q4)</small><strong>${gain.q3q4_count} ops (${gain.q3q4_pct}%)</strong><span>Foco nominal do plano</span></div>
    <div class="bi-gain-box"><small style="font-size:10px;font-weight:800;color:#4B635E;text-transform:uppercase">Projeção QA (-50% FO)</small><strong>${gain.current_qa} → ${gain.base_qa}</strong><span style="color:#145A3A;font-weight:700">+${gain.gain_qa_base} pts (Evit.: ${gain.evit_qa})</span></div>
    <div class="bi-gain-box"><small style="font-size:10px;font-weight:800;color:#4B635E;text-transform:uppercase">Projeção Recontato 24h</small><strong>${gain.current_rec}% → ${gain.base_rec}%</strong><span style="color:#145A3A;font-weight:700">-${gain.gain_rec_base} p.p. (Evit.: ${gain.evit_rec}%)</span></div>
    <div class="bi-gain-box"><small style="font-size:10px;font-weight:800;color:#4B635E;text-transform:uppercase">Projeção CSAT</small><strong>${gain.current_csat} → ${gain.base_csat}</strong><span style="color:#145A3A;font-weight:700">+${gain.gain_csat_base} pts</span></div>
  </div>`;
}

function renderOffendersDefendersTables(offenders, defenders, titleOff = '🚨 Ofensores Prioritários (Peso em p.p. & O Que Deixou de Fazer)', titleDef = '🏆 Defensores / Top Performers (Q1)') {
  return `
    <div class="bi-subsec-title"><span>${titleOff}</span><span class="badge badge-danger">${(offenders || []).length} nominais</span></div>
    <div style="overflow-x:auto;margin-bottom:12px"><table>
      <thead><tr><th>Operador</th><th>Q</th><th>QA (Peso p.p.)</th><th>Rec24h (Peso p.p.)</th><th>CSAT / TMA</th><th>O que deixou de fazer (Evidência)</th><th>Ação recomendada</th></tr></thead>
      <tbody>${(offenders || []).map(o => `<tr style="cursor:pointer" onclick="openOperatorEvolutionModal('${escapeHtml(o.employee_id || '')}')">
        <td><b>${escapeHtml(o.agent_name)}</b><br><small style="color:var(--text-muted)">${escapeHtml((o.supervisor || '').split(' ').slice(0, 2).join(' '))} ${o.has_human_audit ? '' : '· <span style="color:#C83A3A">Sem escuta</span>'}</small></td>
        <td><span class="badge ${o.bpo_quartile === 'Q4' ? 'badge-danger' : 'badge-warning'}">${escapeHtml(o.bpo_quartile || '—')}</span></td>
        <td><b>${o.qa_score}</b><br><small style="color:${Number(o.weight_qa_pp) < 0 ? '#C83A3A' : '#145A3A'};font-weight:700">${Number(o.weight_qa_pp) >= 0 ? '+' : ''}${Number(o.weight_qa_pp).toFixed(2)} p.p.</small></td>
        <td><b>${o.recontact_24h_pct}%</b><br><small style="color:${Number(o.weight_rec_pp) > 0 ? '#C83A3A' : '#145A3A'};font-weight:700">${Number(o.weight_rec_pp) >= 0 ? '+' : ''}${Number(o.weight_rec_pp).toFixed(2)} p.p.</small></td>
        <td><small>${o.csat} / ${o.tma_sec}s</small></td>
        <td style="background:#FFF6F6;font-size:11.3px;line-height:1.38">${escapeHtml(o.what_missed || '—')}</td>
        <td style="background:#EAF9F1;font-size:11.3px;line-height:1.38">${escapeHtml(o.recommended_action || '—')}</td>
      </tr>`).join('') || '<tr><td colspan="7">Sem ofensores no escopo.</td></tr>'}</tbody>
    </table></div>

    <div class="bi-subsec-title"><span style="color:#145A3A">${titleDef}</span><span class="badge badge-success">${(defenders || []).length} referências</span></div>
    <div style="overflow-x:auto;margin-bottom:12px"><table>
      <thead><tr><th>Operador</th><th>Q</th><th>QA (Peso p.p.)</th><th>CSAT</th><th>Rec24h (Peso p.p.)</th><th>TMA</th><th>Papel no Plano</th></tr></thead>
      <tbody>${(defenders || []).map(d => `<tr style="cursor:pointer" onclick="openOperatorEvolutionModal('${escapeHtml(d.employee_id || '')}')">
        <td><b style="color:#145A3A">${escapeHtml(d.agent_name)}</b><br><small style="color:var(--text-muted)">${escapeHtml((d.supervisor || '').split(' ').slice(0, 2).join(' '))}</small></td>
        <td><span class="badge badge-success">${escapeHtml(d.bpo_quartile || 'Q1')}</span></td>
        <td><b>${d.qa_score}</b> <small style="color:#145A3A;font-weight:700">(${Number(d.weight_qa_pp) >= 0 ? '+' : ''}${Number(d.weight_qa_pp).toFixed(2)} p.p.)</small></td>
        <td><b>${d.csat}</b></td>
        <td>${d.recontact_24h_pct}% <small style="color:#145A3A">(${Number(d.weight_rec_pp) >= 0 ? '+' : ''}${Number(d.weight_rec_pp).toFixed(2)} p.p.)</small></td>
        <td>${d.tma_sec}s</td>
        <td><span class="badge badge-gold">${escapeHtml(d.benchmark_role || 'Buddy P2P / Calibração')}</span></td>
      </tr>`).join('') || '<tr><td colspan="7">—</td></tr>'}</tbody>
    </table></div>`;
}

function render5w2hTable(plan) {
  if (!plan || !plan.length) return '';
  return `<div class="bi-subsec-title"><span>📋 Plano de Ação Estruturado (5W2H)</span></div>
    <div style="overflow-x:auto;margin-bottom:12px"><table>
      <thead><tr><th>Frente</th><th>O quê (What)</th><th>Por quê (Why)</th><th>Quem (Who)</th><th>Onde (Where)</th><th>Quando (When)</th><th>Como (How)</th></tr></thead>
      <tbody>${plan.map(p => `<tr>
        <td><b>${escapeHtml(p.frente)}</b></td>
        <td style="font-size:11.5px">${escapeHtml(p.what)}</td>
        <td style="font-size:11.5px">${escapeHtml(p.why)}</td>
        <td><small>${escapeHtml(p.who)}</small></td>
        <td><small>${escapeHtml(p.where)}</small></td>
        <td><span class="badge badge-success">${escapeHtml(p.when)}</span></td>
        <td style="font-size:11.5px">${escapeHtml(p.how)}</td>
      </tr>`).join('')}</tbody>
    </table></div>`;
}

function renderUnclosedZeroingsTable(zeros) {
  if (!zeros || !zeros.length) return '';
  return `<div class="bi-subsec-title"><span style="color:#A92222">⚠ Detalhamento das Zeragens / NCGs em Destaque</span><span class="badge badge-danger">${zeros.length} caso(s)</span></div>
    <div style="overflow-x:auto;margin-bottom:12px"><table>
      <thead><tr><th>Supervisor</th><th>Operador</th><th>Protocolo</th><th>NCG</th><th>Causa Raiz (Alerta)</th><th>Ação Recomendada</th></tr></thead>
      <tbody>${zeros.map(z => `<tr>
        <td><small>${escapeHtml((z.supervisor || '').split(' ').slice(0, 2).join(' '))}</small></td>
        <td><b>${escapeHtml(z.agent_name)}</b></td>
        <td><code style="font-size:10.5px">${escapeHtml(z.protocol)}</code></td>
        <td><span class="badge ${z.severity === 'Crítico' ? 'badge-danger' : 'badge-warning'}">${escapeHtml(z.ncg_code)}</span></td>
        <td style="background:#FFF6F6;font-size:11.3px">${escapeHtml(z.root_cause)}</td>
        <td style="font-size:11.3px"><b>${escapeHtml(z.recommended_action)}</b></td>
      </tr>`).join('')}</tbody>
    </table></div>`;
}

function renderGreenDiagnosticCard(data) {
  const fo = data.filter_options || {};
  const dg = state.analyticsDiag || {};
  const ctx = getActiveDiagScopeData(data);
  const { aud, scopeKey, obj, coordVal, selSup, filteredSups } = ctx;
  const cur = ensureAnalyticsCurated();
  const effectiveHeadline = cur.headlineByScope[scopeKey] || obj.headline_takeaway || '';
  const dispatches = data.recent_dispatches || [];
  const hypsIncluded = getEffectiveHypotheses(data).filter(h => h.include);
  const scopeCtx = `${ctx.title} | ${effectiveHeadline} | KPIs: ${(obj.kpis_7 || []).map(k => `${k.label}=${k.value}`).join(', ')}`;

  let audienceSpecificHtml = '';
  if (aud === 'supervisor_batch_by_coord') {
    audienceSpecificHtml = `
      <div class="bi-subsec-title"><span>📦 Fila do Lote (${filteredSups.length} e-mails individualizados · clique para pré-visualizar qualquer equipe)</span></div>
      <div style="overflow-x:auto;margin-bottom:14px"><table>
        <thead><tr><th>Supervisor</th><th>Setor</th><th>QA</th><th>CSAT</th><th>Rec24h</th><th>% Q4</th><th>Status</th><th></th></tr></thead>
        <tbody>${filteredSups.map(s => `<tr style="cursor:pointer;${s.supervisor === selSup ? 'background:#EAF9F1' : ''}" onclick="updateDiagConfig('supervisor','${escapeHtml(s.supervisor).replace(/'/g, "\\'")}')">
          <td><b>${escapeHtml(s.short_name)}</b><br><small style="color:var(--text-muted)">${escapeHtml(s.email || '—')}</small></td>
          <td><small>${escapeHtml(s.sector)}</small></td>
          <td><span class="badge ${s.avg_qa >= 90 ? 'badge-success' : 'badge-danger'}">${s.avg_qa}</span></td>
          <td>${s.avg_csat}</td><td>${s.avg_recontact}%</td><td>${s.q_dist?.q4_pct ?? 0}%</td>
          <td><span class="badge ${s.needs_attention ? 'badge-danger' : 'badge-success'}">${s.needs_attention ? '⚠ Atenção' : '✓ Saudável'}</span></td>
          <td><button type="button" class="btn btn-sm btn-ghost">Prévia</button></td>
        </tr>`).join('')}</tbody>
      </table></div>`;
  }

  let bodyHtml = '';
  if (aud === 'directorate') {
    bodyHtml = `
      ${renderKpi7Strip(obj.kpis_7)}
      ${renderDmaicStrip(obj.dmaic)}
      ${renderGainStrip(obj.gain_projection)}
      <div class="grid-2" style="gap:12px;margin-bottom:12px">
        <div style="overflow-x:auto">
          <div class="bi-subsec-title"><span>🏢 Impacto por Coordenação (Peso em p.p.)</span></div>
          <table><thead><tr><th>Coordenação</th><th>HC</th><th>QA</th><th>CSAT</th><th>Rec24h</th><th>TMA</th><th>%Q4</th><th>Peso p.p.</th></tr></thead>
            <tbody>${(obj.coordination_table || []).map(c => `<tr>
              <td><b>${escapeHtml(c.coordination)}</b><br><small style="color:var(--text-muted)">Ofensor: ${escapeHtml(c.top_offender)}</small></td>
              <td>${c.hc}</td><td><b>${c.qa}</b></td><td>${c.csat}</td><td>${c.rec24}%</td><td>${c.tma}s</td><td>${c.q4_pct}%</td>
              <td style="font-weight:800;color:${c.impact_qa_pp < 0 ? '#A92222' : '#145A3A'}">${c.impact_qa_pp >= 0 ? '+' : ''}${c.impact_qa_pp.toFixed(2)} p.p.</td>
            </tr>`).join('')}</tbody>
          </table>
        </div>
        <div style="overflow-x:auto">
          <div class="bi-subsec-title"><span>👥 Top 5 Supervisões que Puxam a Nota (p.p.)</span></div>
          <table><thead><tr><th>Supervisão</th><th>HC</th><th>QA</th><th>Rec24h</th><th>Q4</th><th>Peso p.p.</th></tr></thead>
            <tbody>${(obj.top_offending_supervisors || []).map(s => `<tr>
              <td><b>${escapeHtml(s.short_name)}</b><br><small style="color:var(--text-muted)">${escapeHtml(s.coordination)}</small></td>
              <td>${s.hc}</td><td><b>${s.avg_qa}</b></td><td>${s.avg_recontact}%</td><td>${s.q4_count}</td>
              <td style="font-weight:800;color:#A92222">${s.impact_qa_pp >= 0 ? '+' : ''}${s.impact_qa_pp.toFixed(2)} p.p.</td>
            </tr>`).join('')}</tbody>
          </table>
        </div>
      </div>
      ${(obj.management_table || []).length ? `<div style="padding:10px 13px;border-radius:10px;background:#F4F8F7;border:1px solid var(--border);margin-bottom:12px;font-size:12px">
        <b>Gerências:</b> ${obj.management_table.map(m => `<b>${escapeHtml(m.name)}</b> (QA ${m.avg_score} · NCG ${m.zeroed_pct}% · Pior ficha: ${escapeHtml(m.worst_scorecard)})`).join(' · ')}
      </div>` : ''}
      ${renderOffendersDefendersTables(obj.top_offending_operators, obj.top_defenders, '🚨 Top Operadores Ofensores na Operação (Peso em p.p.)', '🏆 Top Defensores Q1 (Sustentação da Meta)')}
      <div style="padding:12px 14px;border-radius:11px;background:#EAF9F1;border:1.5px solid #2A9D68">
        <b style="color:#145A3A;font-size:12.5px;display:block;margin-bottom:5px">⚡ 3 Decisões Executivas Imediatas</b>
        <ol style="padding-left:18px;font-size:12.2px;line-height:1.55">${(obj.decisions_needed || []).map(d => `<li>${escapeHtml(d)}</li>`).join('')}</ol>
      </div>`;
  } else if (aud === 'quality') {
    const eg = obj.evidence_gap || {};
    bodyHtml = `
      ${renderKpi7Strip(obj.kpis_7)}
      ${renderDmaicStrip(obj.dmaic)}
      <div class="grid-2" style="gap:12px;margin-bottom:12px">
        <div style="overflow-x:auto">
          <div class="bi-subsec-title"><span>🤖×👤 Comparativo de Pilares: Monitoria IA vs Humana</span></div>
          <table><thead><tr><th>Pilar Oficial</th><th>Humana (%)</th><th>IA (%)</th><th>Δ (IA - Hum)</th></tr></thead>
            <tbody>${(obj.ia_vs_human_pillars || []).map(p => {
              const d = (p.ai_pct - p.human_pct).toFixed(1);
              return `<tr><td><b>${escapeHtml(p.pillar)}</b></td><td>${p.human_count} (${p.human_pct}%)</td><td>${p.ai_count} (${p.ai_pct}%)</td><td><span class="badge">${d >= 0 ? '+' : ''}${d} pp</span></td></tr>`;
            }).join('')}</tbody>
          </table>
        </div>
        <div style="padding:13px;border-radius:11px;background:#FFF6F6;border:1.5px solid #F5C2C2">
          <b style="color:#A92222;font-size:13px;display:block;margin-bottom:8px">🔍 Lacuna de Evidência no Público Crítico (Q3/Q4)</b>
          <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;text-align:center;margin-bottom:8px">
            <div style="background:#fff;padding:8px;border-radius:8px"><small>Total Q3/Q4</small><div style="font-family:'Archivo Black',sans-serif;font-size:20px">${eg.q3q4_total || 0}</div></div>
            <div style="background:#EAF9F1;padding:8px;border-radius:8px"><small>Com Escuta</small><div style="font-family:'Archivo Black',sans-serif;font-size:20px;color:#145A3A">${eg.q3q4_with_human_audit || 0}</div></div>
            <div style="background:#FDEBEB;padding:8px;border-radius:8px"><small>Sem Escuta</small><div style="font-family:'Archivo Black',sans-serif;font-size:20px;color:#A92222">${eg.q3q4_without_human_audit || 0}</div></div>
          </div>
          <div style="font-size:11.8px;line-height:1.45"><b>${eg.gap_pct || 0}%</b> dos operadores críticos ainda não têm escuta humana recente — principal prioridade da fila de monitoria desta semana.</div>
        </div>
      </div>
      ${renderOffendersDefendersTables(obj.offenders_pp, obj.defenders_q1)}
      ${renderUnclosedZeroingsTable(obj.unclosed_zeroings)}
      ${render5w2hTable(obj.plan_5w2h)}`;
  } else if (aud === 'coordination') {
    bodyHtml = `
      ${renderKpi7Strip(obj.kpis_7)}
      ${renderDmaicStrip(obj.dmaic)}
      ${renderGainStrip(obj.gain_projection)}
      <div class="bi-subsec-title"><span>📋 Supervisões da Coordenação (Peso em p.p. &amp; Maior Ofensor)</span></div>
      <div style="overflow-x:auto;margin-bottom:12px"><table>
        <thead><tr><th>Supervisão</th><th>HC</th><th>QA</th><th>CSAT</th><th>Rec24h</th><th>TMA</th><th>% Q4</th><th>Peso p.p.</th><th>Maior Ofensor</th></tr></thead>
        <tbody>${(obj.supervisions_table || []).map(s => `<tr>
          <td><b>${escapeHtml(s.short_name)}</b><br><small style="color:var(--text-muted)">${escapeHtml(s.sector)}</small></td>
          <td>${s.hc}</td>
          <td><span class="badge ${s.avg_qa >= 90 ? 'badge-success' : 'badge-danger'}">${s.avg_qa}</span></td>
          <td>${s.avg_csat}</td><td>${s.avg_recontact}%</td><td>${s.avg_tma}s</td><td>${s.q4_pct}%</td>
          <td style="font-weight:800;color:${s.weight_qa_pp < 0 ? '#A92222' : '#145A3A'}">${s.weight_qa_pp >= 0 ? '+' : ''}${s.weight_qa_pp.toFixed(2)} p.p.</td>
          <td><small>${escapeHtml(s.top_offender)}</small></td>
        </tr>`).join('')}</tbody>
      </table></div>
      ${renderOffendersDefendersTables(obj.offenders_pp, obj.defenders_q1, '🚨 Operadores que Mais Alteram o Resultado da Coordenação (p.p.)', '🏆 Defensores Q1 da Coordenação')}
      ${renderUnclosedZeroingsTable(obj.unclosed_zeroings)}
      ${render5w2hTable(obj.plan_5w2h)}`;
  } else {
    // supervisor_single OR supervisor_batch_by_coord
    bodyHtml = `
      ${audienceSpecificHtml}
      ${renderKpi7Strip(obj.kpis_7)}
      ${renderDmaicStrip(obj.dmaic)}
      ${renderGainStrip(obj.gain_projection)}
      ${renderOffendersDefendersTables(obj.offenders_pp, obj.defenders_q1)}
      ${renderUnclosedZeroingsTable(obj.unclosed_zeroings)}
      ${render5w2hTable(obj.plan_5w2h)}`;
  }

  return `<div class="bi-green-card" id="greenDiagnosticCaptureCard">
    <div class="bi-green-header">
      <div>
        <span style="font-size:11px;font-weight:800;text-transform:uppercase;letter-spacing:.09em;color:#145A3A">Storytelling Executivo · DMAIC + 5W2H · Peso em p.p. · Ofensores &amp; Defensores Q1</span>
        <h2 style="font-family:'Archivo Black',sans-serif;font-size:20px;color:#0E3D28;margin:3px 0">🌿 ${escapeHtml(ctx.title)}</h2>
        <span style="font-size:12px;color:#235C42">${escapeHtml(ctx.subtitle)}</span>
      </div>
      <div style="display:flex;gap:7px;flex-wrap:wrap">
        <button type="button" class="btn btn-sm bi-ai-ribbon-btn" onclick="openAnalyticsAiAssistantModal('rewrite_directorate','${escapeHtml(ctx.title).replace(/'/g, "\\'")}','${escapeHtml(scopeCtx).replace(/'/g, "\\'")}')">🤖 Refinar com IA</button>
        <button type="button" class="btn btn-sm" style="background:#113933;color:#fff" onclick="exportDiagnosticPng()">📸 Print Executivo (PNG)</button>
        <button type="button" class="btn btn-sm" style="background:#2E8C83;color:#fff" onclick="exportDiagnosticHtmlReport()">📄 Relatório Formal (HTML)</button>
        <button type="button" class="btn btn-sm" style="background:#1B8755;color:#fff" id="dispatchDiagBtn" onclick="triggerDiagnosticEmailDispatch()">📧 Disparar E-mail</button>
      </div>
    </div>

    <div class="bi-audience-pills">
      ${[
        ['supervisor_single', '👤 Supervisão (Individual)'],
        ['supervisor_batch_by_coord', '📦 Lote por Coordenação'],
        ['coordination', '📋 Geral Coordenação'],
        ['quality', '🔬 Geral Qualidade (IA×Humana)'],
        ['directorate', '⚡ Geral Diretoria'],
      ].map(([k, lbl]) => `<button type="button" class="bi-aud-btn ${aud === k ? 'active' : ''}" onclick="updateDiagConfig('audience','${k}')">${lbl}</button>`).join('')}
    </div>

    ${(aud === 'supervisor_single' || aud === 'supervisor_batch_by_coord' || aud === 'coordination') ? `
      <div class="bi-inline-filters" style="background:#fff">
        <label>Coordenação:</label>
        <select onchange="updateDiagConfig('coordination',this.value)"><option value="">Todas as Coordenações</option>${(fo.coordinations || []).map(c => `<option value="${escapeHtml(c)}" ${coordVal === c ? 'selected' : ''}>${escapeHtml(c)}</option>`).join('')}</select>
        ${aud === 'supervisor_single' ? `<label>Supervisor:</label><select onchange="updateDiagConfig('supervisor',this.value)">${filteredSups.map(s => `<option value="${escapeHtml(s.supervisor)}" ${s.supervisor === selSup ? 'selected' : ''}>${escapeHtml(s.short_name)} (QA ${s.avg_qa} · ${s.needs_attention ? '⚠ Atenção' : '✓ Saudável'})</option>`).join('')}</select>` : ''}
      </div>` : ''}

    <!-- EDITABLE EXECUTIVE TAKEAWAY BANNER -->
    <div class="bi-takeaway-banner">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:4px">
        <small style="margin:0">🎯 Conclusão Executiva (editável pela Analista — sai no Print PNG &amp; E-mail)</small>
        <button type="button" style="background:rgba(255,255,255,.15);border:1px solid rgba(255,255,255,.35);color:#fff;font-size:10.5px;font-weight:700;padding:3px 9px;border-radius:7px;cursor:pointer" onclick="openAnalyticsAiAssistantModal('rewrite_directorate','${escapeHtml(ctx.title).replace(/'/g, "\\'")}','${escapeHtml(scopeCtx).replace(/'/g, "\\'")}')">✨ Reescrever com IA</button>
      </div>
      <textarea rows="2" style="width:100%;background:rgba(255,255,255,.08);color:#fff;border:1px solid rgba(255,255,255,.22);border-radius:8px;padding:7px 10px;font-family:inherit;font-size:13px;line-height:1.45;resize:vertical" oninput="ensureAnalyticsCurated().headlineByScope['${escapeHtml(scopeKey)}']=this.value">${escapeHtml(effectiveHeadline)}</textarea>
    </div>

    <div style="background:#fff;border-radius:14px;padding:15px;border:1.5px solid rgba(27,135,85,.26)">
      ${bodyHtml}
    </div>

    <!-- ANALYST CURATION BOX (EXTRA INSIGHTS + VALIDATED HYPOTHESES) -->
    <div style="margin-top:12px;background:#fff;border-radius:12px;padding:12px 14px;border:1.5px solid rgba(109,91,208,.28)">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:8px">
        <strong style="font-size:12.5px;color:#113933">✍ Curadoria da Analista (${hypsIncluded.length} hipóteses válidas · ${cur.extraInsights.length} insight(s) extras)</strong>
        <button type="button" class="btn btn-ai btn-sm" onclick="openAnalyticsAiAssistantModal('curate_insights','${escapeHtml(ctx.title).replace(/'/g, "\\'")}','${escapeHtml(scopeCtx).replace(/'/g, "\\'")}')">🤖 Sugerir Insights com IA</button>
      </div>
      <div style="display:flex;gap:8px;margin-bottom:8px">
        <input id="customInsightInput" style="flex:1;padding:7px 10px;border-radius:9px;border:1px solid var(--border);font-size:12px" placeholder="Adicione um insight validado por você (ex.: Recontato de 2ª via subiu por falha no envio de SMS)...">
        <button type="button" class="btn btn-sm" onclick="addCustomDiagnosticInsight()">+ Incluir Insight</button>
      </div>
      ${cur.extraInsights.length ? `<div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:6px">${cur.extraInsights.map((tx, i) => `<span class="badge badge-success" style="font-size:11px">${escapeHtml(tx)} <b style="cursor:pointer;margin-left:4px" onclick="removeCustomDiagnosticInsight(${i})">✕</b></span>`).join('')}</div>` : ''}
      ${hypsIncluded.length ? `<div style="font-size:11px;color:var(--text-muted)"><b>Hipóteses incluídas no envio:</b> ${hypsIncluded.map(h => `${h.id} (${h.status_label})`).join(' · ')}</div>` : '<div style="font-size:11px;color:var(--text-muted)">Nenhuma hipótese selecionada (ajuste na aba Matriz &amp; Correlações).</div>'}
    </div>

    <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:12px">
      <div class="field"><label style="color:#145A3A">E-mail de destino opcional (sobrescreve o padrão)</label><input id="diagCustomEmail" value="${escapeHtml(dg.customEmail || '')}" oninput="state.analyticsDiag.customEmail=this.value" placeholder="Deixe vazio para usar o e-mail corporativo automático"></div>
      <div class="field"><label style="color:#145A3A">Recado / Direcionamento adicional (opcional)</label><input id="diagCustomNote" value="${escapeHtml(dg.customNote || '')}" oninput="state.analyticsDiag.customNote=this.value" placeholder="Ex.: Priorizar estes ofensores até sexta 16h..."></div>
    </div>

    ${dispatches.length ? `<div style="margin-top:12px;background:#fff;border-radius:11px;padding:11px 13px;border:1px solid rgba(27,135,85,.25)">
      <div style="font-size:12px;font-weight:800;color:#145A3A;margin-bottom:6px">📬 Histórico Recente de Disparos (${dispatches.length})</div>
      <div style="max-height:155px;overflow-y:auto"><table>
        <thead><tr><th>Data/Hora</th><th>Público</th><th>Destinatário</th><th>Assunto</th><th>Status</th><th></th></tr></thead>
        <tbody>${dispatches.slice(0, 8).map((dp, i) => `<tr>
          <td><small>${escapeHtml(String(dp.created_at).slice(5, 16))}</small></td>
          <td><span class="badge badge-success">${escapeHtml(dp.scope_label)}</span></td>
          <td><b>${escapeHtml(dp.recipient_name)}</b><br><small style="color:var(--text-muted)">${escapeHtml(dp.recipient_email)}</small></td>
          <td><small>${escapeHtml(dp.subject)}</small></td>
          <td><span class="badge badge-voice">${escapeHtml(dp.status)}</span></td>
          <td><button class="btn btn-sm btn-ghost" onclick="previewDispatchedEmail(${i})">Ver E-mail</button></td>
        </tr>`).join('')}</tbody>
      </table></div>
    </div>` : ''}
  </div>`;
}

/* ---------- 8B. INTERACTIVE ANALYTICS AI ASSISTANT ("ROBOZINHO IA") ---------- */
function openAnalyticsAiAssistantModal(defaultMode = 'deepen_dmaic', topicOverride = '', ctxOverride = '') {
  const data = state.lastAnalyticsData || {};
  const ctxInfo = getActiveDiagScopeData(data);
  const topic = topicOverride || ctxInfo.title || 'Analítica Cajuí QA';
  const baseCtx = ctxOverride || `${ctxInfo.obj?.headline_takeaway || ''} | KPIs: ${(ctxInfo.obj?.kpis_7 || []).map(k => `${k.label}=${k.value}`).join(', ')} | Pareto #1: ${(data.pareto_offenders?.[0]?.criterion || '—')}`;
  window.__aiAssistState = { topic, context: baseCtx, mode: defaultMode, lastBullets: [] };

  document.getElementById('detailModalBody').innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:12px;flex-wrap:wrap">
      <div>
        <span class="badge" style="background:#6D5BD01F;color:#4C3DA8">🤖 Robozinho IA · Assistente Executiva da Analítica</span>
        <h2 style="font-family:'Archivo Black',sans-serif;font-size:17px;margin-top:4px">${escapeHtml(topic)}</h2>
      </div>
      <button class="btn btn-sm btn-ghost" onclick="closeModal()">Fechar</button>
    </div>
    <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px">
      ${[
        ['rewrite_directorate', '⚡ Reescrever p/ Diretoria'],
        ['deepen_dmaic', '🔍 Aprofundar DMAIC'],
        ['build_5w2h', '📋 Gerar Plano 5W2H'],
        ['test_hypothesis', '🧪 Checar Hipóteses'],
        ['curate_insights', '✂ Curar Insights (Validar vs Descartar)'],
      ].map(([m, lbl]) => `<button type="button" class="btn btn-sm ${m === defaultMode ? 'bi-ai-ribbon-btn' : 'btn-ghost'}" onclick="runAnalyticsAiAssistantPrompt('${m}')">${lbl}</button>`).join('')}
    </div>
    <div style="display:flex;gap:8px;margin-bottom:10px">
      <input id="aiAssistCustomInput" style="flex:1;padding:9px 12px;border-radius:10px;border:1.5px solid rgba(109,91,208,.4);font-size:12.5px" placeholder="Ex.: Destaque quem está puxando o Recontato para cima e monte uma fala firme mas justa...">
      <button type="button" class="btn btn-sm bi-ai-ribbon-btn" onclick="runAnalyticsAiAssistantPrompt('custom')">Enviar Pergunta</button>
    </div>
    <div id="aiAssistOutputBox" style="padding:14px;border-radius:12px;background:var(--ai-bg);border:1.5px solid rgba(109,91,208,.28);font-size:12.8px;line-height:1.58;white-space:pre-line;min-height:110px">Clique em um atalho acima ou digite sua solicitação para a IA analisar os dados reais do painel atual.</div>
    <div id="aiAssistActions" style="display:flex;gap:8px;flex-wrap:wrap;margin-top:10px"></div>`;
  document.getElementById('detailModal').classList.remove('hidden');
  runAnalyticsAiAssistantPrompt(defaultMode);
}

async function runAnalyticsAiAssistantPrompt(mode) {
  const st = window.__aiAssistState || { topic: 'Analítica', context: '' };
  const out = document.getElementById('aiAssistOutputBox');
  const acts = document.getElementById('aiAssistActions');
  const instr = document.getElementById('aiAssistCustomInput')?.value?.trim() || '';
  if (out) out.textContent = '🤖 Analisando os indicadores reais do painel...';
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
        <button type="button" class="btn btn-sm" style="background:#1B8755;color:#fff" onclick="applyAiTextToHeadline()">✓ Usar como Conclusão Executiva</button>
        <button type="button" class="btn btn-sm btn-secondary" onclick="addCustomDiagnosticInsight(window.__aiAssistState.lastBullets?.[0] || window.__aiAssistState.lastText.slice(0,160))">+ Incluir Insight no Diagnóstico</button>
        <button type="button" class="btn btn-sm btn-ghost" onclick="navigator.clipboard.writeText(window.__aiAssistState.lastText);showToast('Texto copiado!')">📋 Copiar Texto</button>`;
    }
  } catch (err) {
    if (out) out.textContent = 'Erro ao consultar IA: ' + err.message;
  }
}

function applyAiTextToHeadline() {
  const data = state.lastAnalyticsData || {};
  const ctx = getActiveDiagScopeData(data);
  const txt = (window.__aiAssistState?.lastText || '').replace(/\n+/g, ' ').slice(0, 380);
  if (!txt) return;
  ensureAnalyticsCurated().headlineByScope[ctx.scopeKey] = txt;
  showToast('✓ Conclusão Executiva atualizada com a IA!');
  closeModal();
  if (state.lastAnalyticsData) renderAnalyticsFromCache(state.lastAnalyticsData);
}

/* ---------- 8C. FORMAL PRINT-READY HTML REPORT (MATCHES SENIOR QA EMAIL / PDF LAYOUT) ---------- */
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
  const zeros = obj.unclosed_zeroings || [];
  const w5 = obj.plan_5w2h || [];
  const gain = obj.gain_projection || {};
  const hyps = getEffectiveHypotheses(data).filter(h => h.include);
  const dt = new Date().toLocaleString('pt-BR');

  const htmlDoc = `<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>${escapeHtml(ctx.title)} · Cajuí QA</title>
    <style>
      body{font-family:'Segoe UI',Arial,sans-serif;background:#f4f7f6;color:#11302a;margin:0;padding:24px}
      .sheet{max-width:1040px;margin:0 auto;background:#fff;border:1px solid #d5e2df;border-radius:14px;overflow:hidden;box-shadow:0 10px 30px rgba(0,0,0,.08)}
      .hero{background:linear-gradient(135deg,#0f3d2e,#1b7a6e);color:#fff;padding:26px 30px;border-bottom:5px solid #e8924c}
      .hero small{color:#9cf0c4;font-weight:700;letter-spacing:.08em;text-transform:uppercase}
      .hero h1{margin:6px 0 4px;font-size:24px}
      .pad{padding:24px 30px}
      .callout{background:#eaf9f1;border-left:5px solid #1b8755;padding:12px 16px;border-radius:8px;font-size:13.5px;margin-bottom:16px}
      .kgrid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:18px}
      .kbox{border:1.5px solid #d5e2df;border-radius:10px;padding:10px 12px;text-align:center}
      .kbox.ok{background:#eaf9f1;border-color:#2a9d68}.kbox.bad{background:#fdeceb;border-color:#c83a3a}
      .kbox b{display:block;font-size:22px}.kbox small{font-size:10.5px;text-transform:uppercase;color:#4b635e;font-weight:700}
      h2{font-size:15px;color:#0f3d2e;border-bottom:2px solid #e3ece9;padding-bottom:5px;margin:20px 0 10px}
      table{width:100%;border-collapse:collapse;font-size:11.8px;margin-bottom:14px}
      th{background:#11302a;color:#fff;text-align:left;padding:8px 9px}
      td{padding:7px 9px;border-bottom:1px solid #e3ece9;vertical-align:top}
      .red{background:#fff6f6}.grn{background:#eaf9f1}
      .btn-print{position:fixed;right:24px;bottom:24px;background:#11302a;color:#fff;border:0;padding:12px 20px;border-radius:99px;font-weight:700;cursor:pointer}
      @media print{.btn-print{display:none}body{padding:0;background:#fff}.sheet{box-shadow:none;border:0}}
    </style></head><body>
    <button class="btn-print" onclick="window.print()">🖨 Imprimir / Salvar PDF</button>
    <div class="sheet">
      <div class="hero"><small>Cajuí Fibra &amp; Móvel · Diagnóstico DMAIC + 5W2H · ${dt}</small><h1>${escapeHtml(ctx.title)}</h1><div>${escapeHtml(ctx.subtitle)}</div></div>
      <div class="pad">
        <div class="callout"><b>Leitura Executiva:</b> ${escapeHtml(headline)}</div>
        <div class="kgrid">${kpis.map(k => `<div class="kbox ${k.ok ? 'ok' : 'bad'}"><small>${escapeHtml(k.label)}</small><b>${escapeHtml(k.value)}</b><span>Meta ${escapeHtml(k.target)} · ${escapeHtml(k.gap || '')}</span></div>`).join('')}</div>
        ${gain.current_qa ? `<p style="font-size:12.5px;background:#f4f8f7;padding:10px 14px;border-radius:8px"><b>Projeção de Ganhos (-50% falhas Q3/Q4):</b> QA <b>${gain.current_qa} → ${gain.base_qa}</b> (+${gain.gain_qa_base} pts) · Recontato 24h <b>${gain.current_rec}% → ${gain.base_rec}%</b> (-${gain.gain_rec_base} p.p.) · CSAT <b>${gain.current_csat} → ${gain.base_csat}</b>.</p>` : ''}
        <h2>1. Principais Ofensores (Peso em p.p. &amp; O Que Deixou de Fazer)</h2>
        <table><thead><tr><th>Operador</th><th>Q</th><th>QA (p.p.)</th><th>Rec24h (p.p.)</th><th>O que deixou de fazer</th><th>Ação recomendada</th></tr></thead><tbody>
          ${off.map(o => `<tr><td><b>${escapeHtml(o.agent_name)}</b><br><small>${escapeHtml(o.supervisor || '')}</small></td><td>${escapeHtml(o.bpo_quartile || '—')}</td><td><b>${o.qa_score}</b> (${Number(o.weight_qa_pp).toFixed(2)})</td><td>${o.recontact_24h_pct}% (${Number(o.weight_rec_pp).toFixed(2)})</td><td class="red">${escapeHtml(o.what_missed || '—')}</td><td class="grn">${escapeHtml(o.recommended_action || '—')}</td></tr>`).join('')}
        </tbody></table>
        <h2>2. Defensores / Top Performers (Q1)</h2>
        <table><thead><tr><th>Operador</th><th>QA (p.p.)</th><th>CSAT</th><th>Rec24h</th><th>Papel no Plano</th></tr></thead><tbody>
          ${def.map(d => `<tr><td><b>${escapeHtml(d.agent_name)}</b></td><td><b>${d.qa_score}</b> (+${Math.abs(Number(d.weight_qa_pp)).toFixed(2)})</td><td>${d.csat}</td><td>${d.recontact_24h_pct}%</td><td>${escapeHtml(d.benchmark_role || 'Buddy P2P')}</td></tr>`).join('')}
        </tbody></table>
        ${zeros.length ? `<h2>3. Zeramentos / NCGs em Destaque</h2><table><thead><tr><th>Supervisor</th><th>Operador</th><th>NCG</th><th>Causa Raiz</th><th>Ação</th></tr></thead><tbody>${zeros.map(z => `<tr><td>${escapeHtml(z.supervisor)}</td><td><b>${escapeHtml(z.agent_name)}</b></td><td>${escapeHtml(z.ncg_code)}</td><td class="red">${escapeHtml(z.root_cause)}</td><td>${escapeHtml(z.recommended_action)}</td></tr>`).join('')}</tbody></table>` : ''}
        ${(hyps.length || cur.extraInsights.length) ? `<h2>4. Hipóteses Validadas &amp; Insights Curados</h2><ul>${hyps.map(h => `<li><b>${escapeHtml(h.id)} (${escapeHtml(h.status_label)}):</b> ${escapeHtml(h.evidence)}</li>`).join('')}${cur.extraInsights.map(x => `<li>${escapeHtml(x)}</li>`).join('')}</ul>` : ''}
        ${w5.length ? `<h2>5. Plano de Ação 5W2H</h2><table><thead><tr><th>Frente</th><th>O quê</th><th>Por quê</th><th>Quem</th><th>Quando</th><th>Como</th></tr></thead><tbody>${w5.map(p => `<tr><td><b>${escapeHtml(p.frente)}</b></td><td>${escapeHtml(p.what)}</td><td>${escapeHtml(p.why)}</td><td>${escapeHtml(p.who)}</td><td>${escapeHtml(p.when)}</td><td>${escapeHtml(p.how)}</td></tr>`).join('')}</tbody></table>` : ''}
        <p style="font-size:11px;color:#64748b;margin-top:20px">Emitido por ${escapeHtml(state.user?.full_name || 'Qualidade')} · Portal Cajuí QA (Dados 100% sintéticos — LGPD).</p>
      </div>
    </div></body></html>`;

  const blob = new Blob([htmlDoc], { type: 'text/html;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `relatorio_dmaic_cajui_${ctx.aud}_${new Date().toISOString().slice(0, 10)}.html`;
  document.body.appendChild(a);
  a.click();
  a.remove();
  window.open(url, '_blank');
  showToast('📄 Relatório Formal HTML aberto para visualização e impressão em PDF!');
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

/* ---------- 9. HIGH-RESOLUTION CONSULTING PNG SLIDE GENERATOR (1600×1180 · DMAIC + 7 KPIs + OFFENDERS p.p. + DEFENDERS Q1 + 5W2H) ---------- */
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
  const gain = obj.gain_projection || {};
  const w5 = obj.plan_5w2h || (data.diagnostic_hub?.global_action_plans || []).map((p, i) => ({ frente: `${i + 1} · ${p.title}`, when: p.deadline, what: p.action }));

  const canvas = document.createElement('canvas');
  canvas.width = 1600;
  canvas.height = 1140;
  const ctx = canvas.getContext('2d');

  // Background
  ctx.fillStyle = '#F4F7F6';
  ctx.fillRect(0, 0, 1600, 1140);

  // Header gradient
  const grad = ctx.createLinearGradient(0, 0, 1600, 116);
  grad.addColorStop(0, '#0F3D2E');
  grad.addColorStop(1, '#1F7A6E');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 1600, 116);
  ctx.fillStyle = '#E8924C';
  ctx.fillRect(0, 112, 1600, 5);

  ctx.fillStyle = '#9BF5C8';
  ctx.font = 'bold 14px Segoe UI, Arial, sans-serif';
  ctx.fillText('CAJUÍ FIBRA & MÓVEL · DIAGNÓSTICO EXECUTIVO DMAIC + 5W2H (100% DADOS SINTÉTICOS)', 42, 34);
  ctx.fillStyle = '#FFFFFF';
  ctx.font = 'bold 30px Segoe UI, Arial, sans-serif';
  ctx.fillText(ctxInfo.title.toUpperCase(), 42, 72);
  ctx.fillStyle = '#D5F7E6';
  ctx.font = '14px Segoe UI, Arial, sans-serif';
  ctx.fillText(`${ctxInfo.subtitle}  ·  Emitido em ${new Date().toLocaleString('pt-BR')}  ·  ${state.user?.full_name || 'Qualidade'}`, 42, 99);

  function drawWrapped(text, x, y, maxW, lineH, maxLines = 3) {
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

  // Headline Takeaway Banner
  ctx.fillStyle = '#113933';
  ctx.beginPath(); ctx.roundRect(42, 134, 1516, 78, 12); ctx.fill();
  ctx.fillStyle = '#E8924C';
  ctx.fillRect(42, 134, 6, 78);
  ctx.fillStyle = '#9CF0C4'; ctx.font = 'bold 12px Segoe UI, Arial, sans-serif';
  ctx.fillText('LEITURA EXECUTIVA (CAUSA RAIZ + IMPACTO + PROJEÇÃO)', 62, 156);
  ctx.fillStyle = '#FFFFFF'; ctx.font = '15px Segoe UI, Arial, sans-serif';
  drawWrapped(headline, 62, 179, 1476, 20, 2);

  // Full 7 KPIs + NCG Strip (8 boxes)
  kpis7.slice(0, 8).forEach((k, i) => {
    const bw = 180, gap = 10.8, bx = 42 + i * (bw + gap), by = 228, bh = 86;
    ctx.fillStyle = k.ok ? '#EAF9F1' : '#FDEBEB';
    ctx.strokeStyle = k.ok ? '#2A9D68' : '#C83A3A';
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.roundRect(bx, by, bw, bh, 10); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#4B635E'; ctx.font = 'bold 11px Segoe UI, Arial, sans-serif';
    ctx.fillText(k.label.toUpperCase(), bx + 12, by + 22);
    ctx.fillStyle = k.ok ? '#145A3A' : '#A92222'; ctx.font = 'bold 26px Segoe UI, Arial, sans-serif';
    ctx.fillText(k.value, bx + 12, by + 55);
    ctx.fillStyle = '#334155'; ctx.font = '11px Segoe UI, Arial, sans-serif';
    ctx.fillText(`Meta ${k.target} · ${k.gap || ''}`.slice(0, 26), bx + 12, by + 74);
  });

  // Gain Projection Banner
  if (gain.current_qa) {
    ctx.fillStyle = '#FFFFFF'; ctx.strokeStyle = '#1F7A6E'; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.roundRect(42, 330, 1516, 48, 10); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#11302A'; ctx.font = 'bold 14.5px Segoe UI, Arial, sans-serif';
    ctx.fillText(`PROJEÇÃO DE GANHOS (-50% FALHAS EM Q3/Q4 · ${gain.q3q4_count} OPS):     QA  ${gain.current_qa} → ${gain.base_qa} (+${gain.gain_qa_base} pts)     |     Recontato 24h  ${gain.current_rec}% → ${gain.base_rec}% (-${gain.gain_rec_base} p.p.)     |     CSAT  ${gain.current_csat} → ${gain.base_csat}`, 62, 360);
  }

  // Left: Offenders with p.p. & What Missed
  ctx.fillStyle = '#FFFFFF'; ctx.strokeStyle = '#C83A3A'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.roundRect(42, 396, 980, 380, 12); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#A92222'; ctx.font = 'bold 16px Segoe UI, Arial, sans-serif';
  ctx.fillText('🚨 OFENSORES PRIORITÁRIOS (PESO EM P.P. + O QUE DEIXOU DE FAZER)', 62, 426);
  let oy = 454;
  off.slice(0, 5).forEach((o, i) => {
    ctx.fillStyle = i % 2 === 0 ? '#FFF6F6' : '#FFFFFF';
    ctx.fillRect(58, oy - 16, 948, 60);
    ctx.fillStyle = '#11302A'; ctx.font = 'bold 13.5px Segoe UI, Arial, sans-serif';
    ctx.fillText(`${i + 1}. ${o.agent_name} (${o.bpo_quartile || '—'})  ·  QA ${o.qa_score} (${Number(o.weight_qa_pp).toFixed(2)} p.p.)  ·  Rec ${o.recontact_24h_pct}% (${Number(o.weight_rec_pp).toFixed(2)} p.p.)`, 68, oy + 2);
    ctx.fillStyle = '#475569'; ctx.font = '12.5px Segoe UI, Arial, sans-serif';
    drawWrapped(`Evidência: ${o.what_missed || '—'}`, 68, oy + 22, 926, 17, 2);
    oy += 64;
  });

  // Right: Defenders Q1
  ctx.fillStyle = '#FFFFFF'; ctx.strokeStyle = '#1B8755'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.roundRect(1042, 396, 516, 380, 12); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#145A3A'; ctx.font = 'bold 16px Segoe UI, Arial, sans-serif';
  ctx.fillText('🏆 DEFENSORES / TOP PERFORMERS (Q1)', 1062, 426);
  let dy = 458;
  def.slice(0, 4).forEach((d, i) => {
    ctx.fillStyle = '#EAF9F1';
    ctx.beginPath(); ctx.roundRect(1060, dy - 16, 480, 66, 8); ctx.fill();
    ctx.fillStyle = '#11302A'; ctx.font = 'bold 13.5px Segoe UI, Arial, sans-serif';
    ctx.fillText(`${i + 1}. ${d.agent_name} (${d.bpo_quartile || 'Q1'})`, 1074, dy + 4);
    ctx.fillStyle = '#145A3A'; ctx.font = 'bold 12.5px Segoe UI, Arial, sans-serif';
    ctx.fillText(`QA ${d.qa_score} (+${Math.abs(Number(d.weight_qa_pp)).toFixed(2)} p.p.) · CSAT ${d.csat} · Rec ${d.recontact_24h_pct}%`, 1074, dy + 25);
    ctx.fillStyle = '#4B635E'; ctx.font = '11.5px Segoe UI, Arial, sans-serif';
    ctx.fillText(d.benchmark_role || 'Buddy P2P / Calibração', 1074, dy + 42);
    dy += 77;
  });

  // Bottom: 5W2H Action Plan
  ctx.fillStyle = '#FFFFFF'; ctx.strokeStyle = '#113933'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.roundRect(42, 796, 1516, 300, 12); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#113933'; ctx.font = 'bold 16px Segoe UI, Arial, sans-serif';
  ctx.fillText('📋 PLANO DE AÇÃO ESTRUTURADO (5W2H) & GOVERNANÇA SEMANAL', 62, 826);
  w5.slice(0, 4).forEach((p, idx) => {
    const col = idx % 2, row = Math.floor(idx / 2);
    const px = 62 + col * 748, py = 846 + row * 116;
    ctx.fillStyle = '#F4F8F7'; ctx.strokeStyle = '#1F7A6E'; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.roundRect(px, py, 728, 102, 8); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#11302A'; ctx.font = 'bold 13.5px Segoe UI, Arial, sans-serif';
    ctx.fillText(`${p.frente}  |  Prazo: ${p.when}`, px + 14, py + 24);
    ctx.fillStyle = '#334155'; ctx.font = '12.5px Segoe UI, Arial, sans-serif';
    drawWrapped(`${p.what}${p.who ? `  (Resp.: ${p.who})` : ''}`, px + 14, py + 48, 700, 18, 2);
    ctx.fillStyle = '#1F7A6E'; ctx.font = '11.5px Segoe UI, Arial, sans-serif';
    drawWrapped(`Como: ${p.how || 'Portal Cajuí QA + feedback nominal'}`, px + 14, py + 86, 700, 16, 1);
  });

  ctx.fillStyle = '#5F7873'; ctx.font = '12px Segoe UI, Arial, sans-serif';
  ctx.fillText('Portal Cajuí QA · Dados 100% sintéticos (LGPD) · Modelo DMAIC + 5W2H + COPC', 42, 1122);

  const dataUrl = canvas.toDataURL('image/png');
  const fname = `diagnostico_dmaic_cajui_${aud}_${new Date().toISOString().slice(0, 10)}.png`;
  const a = document.createElement('a');
  a.href = dataUrl;
  a.download = fname;
  document.body.appendChild(a);
  a.click();
  a.remove();
  playNotificationBeep('upload_done');
  showToast(`📸 Slide Executivo PNG baixado: ${fname}`);

  document.getElementById('detailModalBody').innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;flex-wrap:wrap;gap:8px">
      <div>
        <span class="badge badge-success">✓ Slide Executivo PNG (1600×1140)</span>
        <h2 style="font-family:'Archivo Black',sans-serif;font-size:16px;margin-top:3px">Prévia do Diagnóstico (${escapeHtml(fname)})</h2>
      </div>
      <div style="display:flex;gap:6px">
        <a class="btn btn-sm" download="${escapeHtml(fname)}" href="${dataUrl}">⬇ Baixar PNG</a>
        <button class="btn btn-sm btn-secondary" onclick="exportDiagnosticHtmlReport()">📄 Baixar HTML/PDF</button>
        <button class="btn btn-sm btn-ghost" onclick="closeModal()">Fechar</button>
      </div>
    </div>
    <img src="${dataUrl}" alt="Diagnóstico DMAIC Cajuí PNG" style="width:100%;border-radius:11px;border:1px solid var(--border);box-shadow:var(--shadow)">`;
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
    container.innerHTML = '<div class="card" style="padding:30px;text-align:center;color:var(--text-muted)">Carregando Analítica Operacional &amp; Diagnóstico (BI Executivo V13.1 · DMAIC + 5W2H · Pareto · Tendência)...</div>';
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
        <span style="font-size:11px;text-transform:uppercase;letter-spacing:.1em;color:#8CEBE0;font-weight:800;margin-right:4px">BI Diagnóstico V13.1 · DMAIC</span>
        <button type="button" class="pbi-chip ${flt.above_target_only === '1' ? 'active-gold' : ''}" onclick="toggleAnalyticsCrossFilter('above_target_only','1')">★ Acima Meta (${data.above_target_count || 0})</button>
        <button type="button" class="pbi-chip ${flt.ncg_only === '1' ? 'active-red' : ''}" onclick="toggleAnalyticsCrossFilter('ncg_only','1')">⚠ Somente NCG (${data.zeroed_count || 0})</button>
        ${['Q1', 'Q2', 'Q3', 'Q4'].map(qc => `<button type="button" class="pbi-chip ${flt.quartile === qc ? 'active' : ''}" onclick="toggleAnalyticsCrossFilter('quartile','${qc}')">${qc}</button>`).join('')}
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap">
        <button type="button" class="pbi-chip bi-ai-ribbon-btn" onclick="openAnalyticsAiAssistantModal('deepen_dmaic')">🤖 Robozinho IA · Assistente</button>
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

    <!-- EXECUTIVE V13.1 QUICK-JUMP STRIP (UNMISTAKABLE DMAIC ENTRY POINTS) -->
    <div class="bi-v13-banner">
      <button type="button" class="bi-v13-card is-green ${tab === 'diagnostic' ? 'active' : ''}" onclick="setAnalyticsTab('diagnostic')">
        <span class="bi-v13-tag">NOVO V13.1</span>
        <strong>🌿 Diagnóstico DMAIC</strong>
        <small>5 públicos · peso em p.p. · 5W2H · PNG/HTML</small>
      </button>
      <button type="button" class="bi-v13-card ${tab === 'overview' ? 'active' : ''}" onclick="setAnalyticsTab('overview')">
        <span class="bi-v13-tag">LIMPO</span>
        <strong>🎯 Estúdio por Ficha</strong>
        <small>Master-Detail com Top 3 erros e defensores</small>
      </button>
      <button type="button" class="bi-v13-card ${tab === 'matrix_pareto' ? 'active' : ''}" onclick="setAnalyticsTab('matrix_pareto')">
        <span class="bi-v13-tag">ESTATÍSTICO</span>
        <strong>🔗 Correlações Críticas</strong>
        <small>9 pares Pearson + 6 hipóteses editáveis</small>
      </button>
      <button type="button" class="bi-v13-card is-ai" onclick="openAnalyticsAiAssistantModal('deepen_dmaic')">
        <span class="bi-v13-tag">IA AO VIVO</span>
        <strong>🤖 Robozinho IA</strong>
        <small>Reescrever p/ Diretoria, DMAIC &amp; 5W2H</small>
      </button>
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

    <!-- FLOATING AI ASSISTANT BUTTON (ALWAYS ACCESSIBLE ACROSS ALL ANALYTICS SUB-TABS) -->
    <button type="button" class="bi-ai-fab" onclick="openAnalyticsAiAssistantModal('deepen_dmaic')" title="Abrir Assistente Executiva da Analítica (IA)">🤖 Robozinho IA</button>
  `;
}
