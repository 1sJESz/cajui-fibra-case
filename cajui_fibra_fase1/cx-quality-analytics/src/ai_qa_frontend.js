/* ==================== MONITORIA POR IA (MACHINE DRAFT, HUMAN CHECK) ==================== */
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
    only_wav: false,
    search: '',
  },
  wavSearch: '',
  wavScenario: '',
  expandedId: '',
  runningBatch: false,
  lastBatchMsg: '',
};

function _aiQaEsc(v) {
  return escapeHtml(String(v == null ? '' : v));
}

function _aiQaSemMeta(bucket) {
  if (bucket === 'red_critical') return { label: 'Crítico / NCG', color: '#DC2626', bg: '#FEE2E2', dot: '●' };
  if (bucket === 'yellow_review') return { label: 'Revisão Rápida', color: '#B45309', bg: '#FEF3C7', dot: '●' };
  return { label: 'Auto-Aprovada', color: '#15803D', bg: '#DCFCE7', dot: '●' };
}

function _aiQaRevBadge(status) {
  const m = {
    auto_approved: ['Auto-Aprovada IA', '#DCFCE7', '#166534'],
    pending_review: ['Aguardando Revisão', '#FEF3C7', '#92400E'],
    approved: ['Aprovada (Humana)', '#DBEAFE', '#1E40AF'],
    adjusted: ['Ajustada (Analista)', '#EDE9FE', '#5B21B6'],
    rejected: ['Rejeitada', '#FEE2E2', '#991B1B'],
  }[status] || [status || '—', '#E5E7EB', '#374151'];
  return `<span style="display:inline-flex;align-items:center;padding:3px 9px;border-radius:999px;font-size:11px;font-weight:700;background:${m[1]};color:${m[2]};white-space:nowrap">${_aiQaEsc(m[0])}</span>`;
}

async function fetchAiQaDashboard() {
  const f = aiQaState.filters;
  const qs = new URLSearchParams();
  if (f.semaphore) qs.set('semaphore', f.semaphore);
  if (f.channel) qs.set('channel', f.channel);
  if (f.sector) qs.set('sector', f.sector);
  if (f.scorecard) qs.set('scorecard', f.scorecard);
  if (f.review_status) qs.set('review_status', f.review_status);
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
    container.innerHTML = `<div class="card" style="padding:36px;text-align:center"><div class="wave-bars" style="justify-content:center;margin-bottom:12px"><span></span><span></span><span></span><span></span><span></span></div><strong>Carregando Monitoria por IA (1.200 contatos de Dez/2026)...</strong></div>`;
    aiQaState.loading = true;
    try {
      await fetchAiQaDashboard();
    } catch (err) {
      container.innerHTML = `<div class="card" style="color:#B91C1C">Erro ao carregar Monitoria por IA: ${_aiQaEsc(err.message)}</div>`;
      aiQaState.loading = false;
      return;
    }
    aiQaState.loading = false;
  }

  const d = aiQaState.data || { summary: {}, msa: {}, pillar_impact_pp: [], backlog_lss: [], by_scorecard: [], by_channel: [], facets: {}, items: [], wav_library: [] };
  const s = d.summary || {};
  const sem = s.semaphore || {};
  const msa = d.msa || {};

  const subTabs = [
    ['overview', `Visão Geral & Lote (${s.total_audited || 0})`],
    ['queue', `Fila de Revisão (${(sem.red_critical || 0) + (sem.yellow_review || 0)})`],
    ['wavs', `Biblioteca de ${s.wav_count || 60} Áudios .wav`],
    ['msa', `MSA Kappa (${Number(msa.cohen_kappa || 0).toFixed(2)}) & Backlog LSS`],
  ];

  const headerHtml = `
    <div class="card" style="background:linear-gradient(125deg,#11302A 0%,#1F7A6E 100%);color:#fff;border:0;margin-bottom:16px">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:14px;flex-wrap:wrap">
        <div>
          <span style="display:inline-flex;align-items:center;gap:6px;padding:4px 11px;border-radius:999px;background:rgba(255,255,255,.14);font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase">
            Machine Draft · Human Check · Dez/2026
          </span>
          <h2 style="font-family:'Archivo Black',sans-serif;font-size:22px;color:#fff;margin:8px 0 4px">Monitoria por IA · Cobertura 100%</h2>
          <p style="font-size:13px;color:#D8EFEA;max-width:740px">
            Motor híbrido em 3 camadas: Regras Determinísticas + Telemetria/NR-17 + LLM (${_aiQaEsc((s.ai_provider || 'gemini').toUpperCase())}) com RAG nas 73 KBs e suas 5 regras aprovadas de calibração.
          </p>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
          <button type="button" class="btn btn-sm" style="background:#fff;color:#11302A;font-weight:700" onclick="triggerAiQaBatch(false)" ${aiQaState.runningBatch ? 'disabled' : ''}>
            ${aiQaState.runningBatch ? 'Processando...' : '↻ Reavaliar 1.200 (Camada 1)'}
          </button>
          <button type="button" class="btn btn-sm" style="background:#E8924C;color:#11302A;font-weight:700" onclick="triggerAiQaBatch(true)" ${aiQaState.runningBatch ? 'disabled' : ''}>
            ✦ Refinar 12 Críticos (LLM Real)
          </button>
          <button type="button" class="btn btn-sm" style="background:rgba(255,255,255,.16);color:#fff;border:1px solid rgba(255,255,255,.35)" onclick="downloadAiQaCsv()">
            ⇩ CSV Power BI
          </button>
        </div>
      </div>
      ${aiQaState.lastBatchMsg ? `<div style="margin-top:10px;padding:8px 12px;border-radius:10px;background:rgba(255,255,255,.14);font-size:12px;font-weight:600">${_aiQaEsc(aiQaState.lastBatchMsg)}</div>` : ''}
    </div>

    <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px">
      ${subTabs.map(([id, lbl]) => `
        <button type="button" class="btn btn-sm ${aiQaState.subTab === id ? 'btn-primary' : 'btn-secondary'}" onclick="switchAiQaSubTab('${id}')">${_aiQaEsc(lbl)}</button>
      `).join('')}
    </div>
  `;

  let bodyHtml = '';
  if (aiQaState.subTab === 'overview') bodyHtml = renderAiQaOverviewTab(d);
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

function renderAiQaOverviewTab(d) {
  const s = d.summary || {};
  const sem = s.semaphore || {};
  const total = s.total_audited || 1;
  const scRows = d.by_scorecard || [];
  const maxSc = Math.max(1, ...scRows.map(x => x.count));
  const redPct = ((sem.red_critical || 0) * 100 / total).toFixed(1);
  const yelPct = ((sem.yellow_review || 0) * 100 / total).toFixed(1);
  const grnPct = ((sem.green_auto || 0) * 100 / total).toFixed(1);

  return `
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;margin-bottom:16px">
      <div class="card" style="padding:16px">
        <small style="color:var(--text-muted);font-weight:700;text-transform:uppercase;font-size:10.5px">Cobertura Operacional</small>
        <div style="font-family:'Archivo Black',sans-serif;font-size:26px;color:var(--brand-dark);margin:4px 0">0,9% → 100%</div>
        <small style="color:var(--text-muted)">${s.total_audited || 0} contatos auditados · +${s.hours_saved_month || 0}h/mês salvas</small>
      </div>
      <div class="card" style="padding:16px;border-left:4px solid #DC2626">
        <small style="color:#991B1B;font-weight:700;text-transform:uppercase;font-size:10.5px">🔴 Crítico / NCG (Bloqueado)</small>
        <div style="font-family:'Archivo Black',sans-serif;font-size:26px;color:#DC2626;margin:4px 0">${sem.red_critical || 0}</div>
        <small style="color:var(--text-muted)">${redPct}% · Exige revisão obrigatória da Analista</small>
      </div>
      <div class="card" style="padding:16px;border-left:4px solid #D97706">
        <small style="color:#92400E;font-weight:700;text-transform:uppercase;font-size:10.5px">🟡 Revisão Rápida</small>
        <div style="font-family:'Archivo Black',sans-serif;font-size:26px;color:#B45309;margin:4px 0">${sem.yellow_review || 0}</div>
        <small style="color:var(--text-muted)">${yelPct}% · Nota &lt;80 ou pilar Ferramenta/Cliente</small>
      </div>
      <div class="card" style="padding:16px;border-left:4px solid #16A34A">
        <small style="color:#166534;font-weight:700;text-transform:uppercase;font-size:10.5px">🟢 Auto-Aprovadas IA</small>
        <div style="font-family:'Archivo Black',sans-serif;font-size:26px;color:#15803D;margin:4px 0">${sem.green_auto || 0}</div>
        <small style="color:var(--text-muted)">${grnPct}% · Confiança ≥90% sem desvios graves</small>
      </div>
      <div class="card" style="padding:16px">
        <small style="color:var(--text-muted);font-weight:700;text-transform:uppercase;font-size:10.5px">Abandono → Pesquisa CSAT</small>
        <div style="font-family:'Archivo Black',sans-serif;font-size:26px;color:#B91C1C;margin:4px 0">${s.abandon_to_survey_count || 0}</div>
        <small style="color:var(--text-muted)">Detectados automaticamente (NCG-02)</small>
      </div>
      <div class="card" style="padding:16px">
        <small style="color:var(--text-muted);font-weight:700;text-transform:uppercase;font-size:10.5px">Sem Classificação SF</small>
        <div style="font-family:'Archivo Black',sans-serif;font-size:26px;color:var(--sidebar-bg);margin:4px 0">${s.sf_blank_count || 0}</div>
        <small style="color:var(--text-muted)">+ ${s.sf_wrong_count || 0} tabulações divergentes · ${s.nr17_violations || 0} NR-17</small>
      </div>
    </div>

    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:16px">
      <div class="card">
        <div class="card-header">
          <h3 style="margin:0;font-size:15px">Roteamento Automático por Ficha (1.200 Contatos)</h3>
          <button type="button" class="btn btn-ghost btn-sm" onclick="switchAiQaSubTab('queue')">Abrir Fila →</button>
        </div>
        <div style="display:grid;gap:10px">
          ${scRows.map(sc => {
            const w = Math.max(4, Math.round((sc.count / maxSc) * 100));
            return `
              <div>
                <div style="display:flex;justify-content:space-between;font-size:12px;margin-bottom:3px">
                  <span><b>${_aiQaEsc(sc.scorecard_id)}</b> · ${_aiQaEsc(sc.name)}</span>
                  <span><b>${sc.count}</b> (${sc.ncg_count} NCG · média ${sc.avg_score})</span>
                </div>
                <div style="height:10px;background:#E5EFEA;border-radius:999px;overflow:hidden">
                  <div style="height:100%;width:${w}%;background:linear-gradient(90deg,#1F7A6E,#32A89C);border-radius:999px"></div>
                </div>
              </div>
            `;
          }).join('')}
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <h3 style="margin:0;font-size:15px">Semáforo de Governança COPC &amp; Áudios Reais</h3>
        </div>
        <div style="display:flex;height:28px;border-radius:999px;overflow:hidden;margin-bottom:14px">
          <div style="width:${redPct}%;background:#DC2626" title="Crítico: ${redPct}%"></div>
          <div style="width:${yelPct}%;background:#F59E0B" title="Revisão Rápida: ${yelPct}%"></div>
          <div style="width:${grnPct}%;background:#16A34A" title="Auto-Aprovada: ${grnPct}%"></div>
        </div>
        <div style="display:grid;gap:10px;font-size:12.5px">
          <div style="padding:10px 12px;border-radius:10px;background:var(--surface-alt,#F4F8F7);display:flex;justify-content:space-between">
            <span><b>Nota Média IA (Dez/26):</b></span><b style="color:var(--brand-dark)">${s.avg_ai_score || 0} / 100</b>
          </div>
          <div style="padding:10px 12px;border-radius:10px;background:var(--surface-alt,#F4F8F7);display:flex;justify-content:space-between">
            <span><b>Taxa de NCGs Eliminatórios:</b></span><b style="color:#DC2626">${s.ncg_count || 0} (${s.ncg_rate_pct || 0}%)</b>
          </div>
          <div style="padding:10px 12px;border-radius:10px;background:var(--surface-alt,#F4F8F7);display:flex;justify-content:space-between">
            <span><b>Refinados com LLM Real (Gemini/Groq):</b></span><b>${s.llm_refined_count || 0} contatos</b>
          </div>
          <div style="padding:10px 12px;border-radius:10px;background:#ECFDF5;color:#065F46;display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap">
            <span><b>🎧 ${s.wav_count || 60} Áudios .wav prontos para ouvir e baixar</b></span>
            <button type="button" class="btn btn-primary btn-sm" onclick="switchAiQaSubTab('wavs')">Abrir Biblioteca .wav</button>
          </div>
        </div>
      </div>
    </div>
  `;
}

function renderAiQaQueueTab(d) {
  const f = aiQaState.filters;
  const facets = d.facets || {};
  const items = d.items || [];
  return `
    <div class="card" style="margin-bottom:14px">
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px;align-items:end">
        <div class="field">
          <label>Semáforo</label>
          <select onchange="updateAiQaFilter('semaphore', this.value)">
            <option value="">Todos</option>
            <option value="red_critical" ${f.semaphore === 'red_critical' ? 'selected' : ''}>🔴 Crítico / NCG</option>
            <option value="yellow_review" ${f.semaphore === 'yellow_review' ? 'selected' : ''}>🟡 Revisão Rápida</option>
            <option value="green_auto" ${f.semaphore === 'green_auto' ? 'selected' : ''}>🟢 Auto-Aprovada</option>
          </select>
        </div>
        <div class="field">
          <label>Canal</label>
          <select onchange="updateAiQaFilter('channel', this.value)">
            <option value="">Todos</option>
            ${(facets.channels || []).map(c => `<option value="${_aiQaEsc(c)}" ${f.channel === c ? 'selected' : ''}>${_aiQaEsc(c)}</option>`).join('')}
          </select>
        </div>
        <div class="field">
          <label>Ficha Roteada</label>
          <select onchange="updateAiQaFilter('scorecard', this.value)">
            <option value="">Todas</option>
            ${(facets.scorecards || []).map(c => `<option value="${_aiQaEsc(c)}" ${f.scorecard === c ? 'selected' : ''}>${_aiQaEsc(c)}</option>`).join('')}
          </select>
        </div>
        <div class="field">
          <label>Status Revisão</label>
          <select onchange="updateAiQaFilter('review_status', this.value)">
            <option value="">Todos</option>
            <option value="pending_review" ${f.review_status === 'pending_review' ? 'selected' : ''}>Aguardando Revisão</option>
            <option value="approved" ${f.review_status === 'approved' ? 'selected' : ''}>Aprovada (Humana)</option>
            <option value="adjusted" ${f.review_status === 'adjusted' ? 'selected' : ''}>Ajustada (Analista)</option>
            <option value="auto_approved" ${f.review_status === 'auto_approved' ? 'selected' : ''}>Auto-Aprovada IA</option>
          </select>
        </div>
        <div class="field">
          <label>Busca (Operador / Cliente / Prot.)</label>
          <input value="${_aiQaEsc(f.search)}" placeholder="Ex.: NCG-02, abandono, AG001..." onkeydown="if(event.key==='Enter') updateAiQaFilter('search', this.value)">
        </div>
        <div style="display:flex;gap:8px;align-items:center;padding-bottom:6px">
          <label style="display:flex;align-items:center;gap:6px;font-size:12px;font-weight:600;cursor:pointer">
            <input type="checkbox" ${f.only_wav ? 'checked' : ''} onchange="updateAiQaFilter('only_wav', this.checked)"> Só com .wav
          </label>
          <button type="button" class="btn btn-secondary btn-sm" onclick="clearAiQaFilters()">Limpar</button>
        </div>
      </div>
      <div style="font-size:12px;color:var(--text-muted);margin-top:8px">
        Exibindo <b>${items.length}</b> de <b>${(d.summary && d.summary.filtered_total) || items.length}</b> contatos filtrados.
      </div>
    </div>

    <div style="display:grid;gap:12px">
      ${items.length === 0 ? `<div class="card" style="text-align:center;color:var(--text-muted)">Nenhum contato encontrado para os filtros selecionados.</div>` : items.map(r => renderAiQaRowCard(r)).join('')}
    </div>
  `;
}

function renderAiQaRowCard(r) {
  const sm = _aiQaSemMeta(r.semaphore_bucket);
  const isOpen = aiQaState.expandedId === r.audit_id;
  const alerts = Array.isArray(r.ai_alerts) ? r.ai_alerts : [];
  const hasWav = Boolean(r.has_wav && r.media_url);
  return `
    <div class="card" style="padding:14px 16px;border-left:5px solid ${sm.color}">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap">
        <div style="min-width:260px;flex:1">
          <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin-bottom:4px">
            <span style="padding:2px 8px;border-radius:999px;font-size:11px;font-weight:800;background:${sm.bg};color:${sm.color}">${sm.dot} ${_aiQaEsc(sm.label)}</span>
            <span class="badge" style="font-size:11px">${_aiQaEsc(r.routed_scorecard_id)}</span>
            ${r.ai_ncg_code ? `<span class="badge badge-danger" style="font-size:11px">${_aiQaEsc(r.ai_ncg_code)}</span>` : ''}
            ${hasWav ? `<span class="badge badge-success" style="font-size:11px">🎧 WAV</span>` : ''}
            ${r.fcr_chain_id ? `<span class="badge" style="background:#E0E7FF;color:#3730A3;font-size:11px">FCR ${r.fcr_order}/${r.fcr_total}</span>` : ''}
            ${_aiQaRevBadge(r.review_status)}
          </div>
          <div style="font-size:13.5px;font-weight:700;color:var(--sidebar-bg)">
            ${_aiQaEsc(r.audit_id)} · Prot. ${_aiQaEsc(r.protocol)} · ${_aiQaEsc(r.agent_name)} (${_aiQaEsc(r.agent_employee_id)})
          </div>
          <div style="font-size:12px;color:var(--text-muted);margin-top:2px">
            ${_aiQaEsc(r.contact_date)} ${_aiQaEsc(r.contact_time)} · ${_aiQaEsc(r.channel)} · Cliente: <b>${_aiQaEsc(r.customer_name)}</b> (${_aiQaEsc(r.customer_id)}) · CSAT: <b>${_aiQaEsc(r.csat_score || 'N/R')}</b> · NPS: <b>${_aiQaEsc(r.nps_score || 'N/R')}</b> · Pilar: <b>${_aiQaEsc(r.ai_pillar)}</b>
          </div>
          ${r.disconnect_reason && r.disconnect_reason.toLowerCase().includes('abandono') ? `<div style="font-size:11.5px;color:#B91C1C;font-weight:700;margin-top:4px">⚠ ${_aiQaEsc(r.disconnect_reason)}</div>` : ''}
          ${!r.nr17_shift_ok ? `<div style="font-size:11.5px;color:#92400E;font-weight:600;margin-top:2px">⚠ ${_aiQaEsc(r.nr17_warning)}</div>` : ''}
        </div>

        <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">
          <div style="text-align:right">
            <div style="font-family:'Archivo Black',sans-serif;font-size:22px;color:${Number(r.ai_score) === 0 ? '#DC2626' : (Number(r.ai_score) >= 90 ? '#15803D' : '#B45309')}">${r.ai_score}</div>
            <small style="font-size:10.5px;color:var(--text-muted)">Conf. ${r.ai_confidence_pct}%</small>
          </div>
          <button type="button" class="btn btn-secondary btn-sm" onclick="toggleAiQaExpand('${_aiQaEsc(r.audit_id)}')">${isOpen ? 'Ocultar' : 'Detalhes / Áudio'}</button>
        </div>
      </div>

      ${isOpen ? `
        <div style="margin-top:12px;padding-top:12px;border-top:1px solid var(--border,#DCE7E4)">
          ${hasWav ? `
            <div style="background:#11302A;color:#fff;border-radius:12px;padding:12px 14px;margin-bottom:12px">
              <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:6px">
                <strong style="font-size:12px">🎧 Gravação Neural PT-BR: ${_aiQaEsc(r.media_url.split('/').pop())}</strong>
                <a class="btn btn-sm" style="background:#32A89C;color:#11302A;text-decoration:none;font-weight:700" href="${_aiQaEsc(r.media_url)}" download>⇩ Baixar .wav</a>
              </div>
              <audio controls preload="metadata" src="${_aiQaEsc(r.media_url)}" style="width:100%;height:38px"></audio>
            </div>
          ` : (r.media_url ? `<div style="margin-bottom:10px;font-size:12px"><a href="${_aiQaEsc(r.media_url)}" target="_blank" rel="noopener" style="color:var(--brand-dark);font-weight:700">📄 Abrir/baixar transcrição completa (.txt)</a></div>` : '')}

          ${alerts.length ? `
            <div style="margin-bottom:10px;display:grid;gap:6px">
              ${alerts.map(a => `
                <div style="padding:8px 10px;border-radius:8px;font-size:12px;background:${a.severity === 'ncg' ? '#FEF2F2' : (a.severity === 'warning' ? '#FFFBEB' : '#EFF6FF')};border:1px solid ${a.severity === 'ncg' ? '#FECACA' : (a.severity === 'warning' ? '#FDE68A' : '#BFDBFE')}">
                  <b>${_aiQaEsc(a.ncg_code)} · ${_aiQaEsc(a.title)}</b> — ${_aiQaEsc(a.evidence)}
                </div>
              `).join('')}
            </div>
          ` : ''}

          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px;margin-bottom:10px;font-size:12.5px">
            <div style="padding:10px;border-radius:10px;background:var(--surface-alt,#F4F8F7)">
              <strong style="display:block;font-size:11px;text-transform:uppercase;color:var(--brand-dark);margin-bottom:4px">Devolutiva / Causa Raiz (IA)</strong>
              <div><b>Pontos Fortes:</b> ${_aiQaEsc(r.ai_strengths)}</div>
              <div style="margin-top:4px"><b>Oportunidades:</b> ${_aiQaEsc(r.ai_improvements)}</div>
              <div style="margin-top:6px"><b>Recado ao Operador:</b> ${_aiQaEsc(r.ai_agent_message)}</div>
            </div>
            <div style="padding:10px;border-radius:10px;background:var(--surface-alt,#F4F8F7)">
              <strong style="display:block;font-size:11px;text-transform:uppercase;color:var(--sidebar-bg);margin-bottom:4px">Transcrição do Contato</strong>
              <pre style="white-space:pre-wrap;font-family:inherit;font-size:11.5px;max-height:210px;overflow:auto;margin:0">${_aiQaEsc(r.transcript || 'Sem transcrição')}</pre>
            </div>
          </div>

          <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
            <button type="button" class="btn btn-primary btn-sm" onclick="submitAiQaReview('${_aiQaEsc(r.audit_id)}','approve',false)">✓ Aprovar IA</button>
            <button type="button" class="btn btn-secondary btn-sm" onclick="submitAiQaReview('${_aiQaEsc(r.audit_id)}','approve',true)">★ Aprovar &amp; Publicar na Monitoria</button>
            <button type="button" class="btn btn-secondary btn-sm" onclick="openAiQaAdjustModal('${_aiQaEsc(r.audit_id)}')">✎ Ajustar Nota / NCG</button>
            <button type="button" class="btn btn-secondary btn-sm" onclick="triggerAiQaSingleLlm('${_aiQaEsc(r.audit_id)}')">✦ Refinar com LLM Real</button>
            ${r.promoted_evaluation_id ? `<span class="badge badge-success">Publicada: ${_aiQaEsc(r.promoted_evaluation_id)}</span>` : ''}
          </div>
        </div>
      ` : ''}
    </div>
  `;
}

function renderAiQaWavLibraryTab(d) {
  const allWavs = d.wav_library || [];
  const q = aiQaState.wavSearch.trim().toLowerCase();
  const sc = aiQaState.wavScenario;
  const scenarios = [...new Set(allWavs.map(w => w.ground_truth_scenario).filter(Boolean))].sort();
  const filtered = allWavs.filter(w => {
    if (sc && w.ground_truth_scenario !== sc) return false;
    if (q) {
      const hay = `${w.media_url} ${w.agent_name} ${w.customer_name} ${w.protocol} ${w.ground_truth_scenario} ${w.ai_ncg_code}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });

  return `
    <div class="card" style="margin-bottom:14px">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap">
        <div>
          <h3 style="margin:0;font-size:16px">🎧 Biblioteca Completa dos ${allWavs.length} Áudios .wav Reais (Dez/2026)</h3>
          <p style="font-size:12.5px;color:var(--text-muted);margin-top:4px">
            Ouça direto pelo navegador (streaming HTTP 206) ou baixe qualquer gravação <code>.wav</code> em 1 clique para subir na aba <b>Nova Monitoria</b> e testar o STT + IA em tempo real.
          </p>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap">
          <select onchange="aiQaState.wavScenario=this.value;renderAiQaView(true)" style="padding:7px 10px;border-radius:8px;border:1px solid var(--border,#D5E2DF)">
            <option value="">Todos os cenários</option>
            ${scenarios.map(x => `<option value="${_aiQaEsc(x)}" ${sc === x ? 'selected' : ''}>${_aiQaEsc(x)}</option>`).join('')}
          </select>
          <input value="${_aiQaEsc(aiQaState.wavSearch)}" placeholder="Buscar operador, cliente, prot..." oninput="aiQaState.wavSearch=this.value;renderAiQaView(true)" style="padding:7px 10px;border-radius:8px;border:1px solid var(--border,#D5E2DF)">
        </div>
      </div>
    </div>

    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(360px,1fr));gap:14px">
      ${filtered.map(w => {
        const sm = _aiQaSemMeta(w.semaphore_bucket);
        const fn = (w.media_url || '').split('/').pop();
        return `
          <div class="card" style="padding:14px;border-top:4px solid ${sm.color}">
            <div style="display:flex;justify-content:space-between;gap:8px;align-items:flex-start;margin-bottom:6px">
              <div style="font-size:11.5px;font-weight:700;color:var(--brand-dark);word-break:break-all">${_aiQaEsc(fn)}</div>
              <span class="badge" style="background:${sm.bg};color:${sm.color};font-size:11px;white-space:nowrap">IA: ${w.ai_score}</span>
            </div>
            <div style="font-size:12px;color:var(--text-muted);margin-bottom:8px">
              <b>Cenário:</b> ${_aiQaEsc(w.ground_truth_scenario)} ${w.ai_ncg_code ? `· <b style="color:#DC2626">${_aiQaEsc(w.ai_ncg_code)}</b>` : ''}<br>
              <b>Operador:</b> ${_aiQaEsc(w.agent_name)} (${_aiQaEsc(w.agent_employee_id)}) · <b>Cliente:</b> ${_aiQaEsc(w.customer_name)}<br>
              <b>Prot.:</b> ${_aiQaEsc(w.protocol)} · <b>CSAT:</b> ${_aiQaEsc(w.csat_score || 'N/R')} · <b>Ficha:</b> ${_aiQaEsc(w.routed_scorecard_id)}
            </div>
            <audio controls preload="metadata" src="${_aiQaEsc(w.media_url)}" style="width:100%;height:36px;margin-bottom:8px"></audio>
            <div style="display:flex;gap:8px;flex-wrap:wrap">
              <a class="btn btn-primary btn-sm" style="text-decoration:none" href="${_aiQaEsc(w.media_url)}" download>⇩ Baixar .wav</a>
              <button type="button" class="btn btn-secondary btn-sm" onclick="triggerAiQaSingleLlm('${_aiQaEsc(w.audit_id)}')">✦ Auditar LLM</button>
              <button type="button" class="btn btn-ghost btn-sm" onclick="aiQaState.subTab='queue';aiQaState.expandedId='${_aiQaEsc(w.audit_id)}';aiQaState.filters.search='${_aiQaEsc(w.protocol)}';fetchAiQaDashboard().then(()=>renderAiQaView())">Ver Auditoria →</button>
            </div>
          </div>
        `;
      }).join('')}
    </div>
  `;
}

function renderAiQaMsaTab(d) {
  const m = d.msa || {};
  const pp = d.pillar_impact_pp || [];
  const bl = d.backlog_lss || [];
  const kOk = Number(m.cohen_kappa || 0) >= Number(m.copc_target_kappa || 0.8);

  return `
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(175px,1fr));gap:14px;margin-bottom:16px">
      <div class="card" style="padding:16px;border-left:4px solid ${kOk ? '#16A34A' : '#D97706'}">
        <small style="font-size:10.5px;font-weight:700;text-transform:uppercase;color:var(--text-muted)">Cohen's Kappa (κ)</small>
        <div style="font-family:'Archivo Black',sans-serif;font-size:28px;color:${kOk ? '#15803D' : '#B45309'};margin:4px 0">${Number(m.cohen_kappa || 0).toFixed(3)}</div>
        <small style="color:var(--text-muted)">Meta COPC: ≥ 0,80 (${kOk ? 'Aprovado' : 'Calibrar'})</small>
      </div>
      <div class="card" style="padding:16px">
        <small style="font-size:10.5px;font-weight:700;text-transform:uppercase;color:var(--text-muted)">Match Exato NCG</small>
        <div style="font-family:'Archivo Black',sans-serif;font-size:28px;color:var(--brand-dark);margin:4px 0">${m.exact_match_pct || 0}%</div>
        <small style="color:var(--text-muted)">${m.reviewed_count || 0} auditorias calibradas</small>
      </div>
      <div class="card" style="padding:16px">
        <small style="font-size:10.5px;font-weight:700;text-transform:uppercase;color:var(--text-muted)">F1 / Precision / Recall NCG</small>
        <div style="font-family:'Archivo Black',sans-serif;font-size:24px;color:var(--sidebar-bg);margin:4px 0">${Number(m.f1_ncg || 0).toFixed(2)}</div>
        <small style="color:var(--text-muted)">P: ${Number(m.precision_ncg || 0).toFixed(2)} · R: ${Number(m.recall_ncg || 0).toFixed(2)}</small>
      </div>
      <div class="card" style="padding:16px">
        <small style="font-size:10.5px;font-weight:700;text-transform:uppercase;color:var(--text-muted)">MAE / Matriz Confusão</small>
        <div style="font-family:'Archivo Black',sans-serif;font-size:24px;color:var(--sidebar-bg);margin:4px 0">${Number(m.mae_score || 0).toFixed(1)} pts</div>
        <small style="color:var(--text-muted)">FP: ${m.fp || 0} · FN: ${m.fn || 0} · TP: ${m.tp || 0}</small>
      </div>
    </div>

    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:16px;margin-bottom:16px">
      ${['Recontato 24h', 'CSAT Detrator (1–2)'].map(ind => {
        const rows = pp.filter(x => x.indicator === ind);
        const totRate = rows.length ? rows[0].total_rate_pct : 0;
        const maxPp = Math.max(0.1, ...rows.map(x => x.impact_pp));
        return `
          <div class="card">
            <h3 style="margin:0 0 4px;font-size:15px">Impacto por Pilar (pp) · ${_aiQaEsc(ind)}</h3>
            <div style="font-size:12px;color:var(--text-muted);margin-bottom:12px">Taxa total: <b>${totRate}%</b> (soma exata dos pilares)</div>
            <div style="display:grid;gap:9px">
              ${rows.map(r => `
                <div>
                  <div style="display:flex;justify-content:space-between;font-size:12px;margin-bottom:3px">
                    <span><b>${_aiQaEsc(r.pillar)}</b> (${r.cases} casos)</span>
                    <span><b>${r.impact_pp} pp</b> (${r.share_pct}%)</span>
                  </div>
                  <div style="height:9px;background:#E5EFEA;border-radius:999px;overflow:hidden">
                    <div style="height:100%;width:${Math.max(4, Math.round(r.impact_pp * 100 / maxPp))}%;background:#1F7A6E;border-radius:999px"></div>
                  </div>
                </div>
              `).join('') || '<div style="font-size:12px;color:var(--text-muted)">Sem ocorrências.</div>'}
            </div>
          </div>
        `;
      }).join('')}
    </div>

    <div class="card">
      <div class="card-header">
        <h3 style="margin:0;font-size:15px">Backlog Priorizado Scrum / Lean Six Sigma (Top Processos &amp; Gaps)</h3>
      </div>
      <div style="overflow-x:auto">
        <table class="data-table" style="width:100%;min-width:780px">
          <thead>
            <tr>
              <th>Prioridade</th><th>KB</th><th>Motivo / Setor</th><th>Casos</th><th>% NCG</th><th>% Recontato</th><th>CSAT Médio</th><th>Ação Recomendada</th>
            </tr>
          </thead>
          <tbody>
            ${bl.map(b => `
              <tr>
                <td><span class="badge ${b.priority.startsWith('P0') ? 'badge-danger' : (b.priority.startsWith('P1') ? 'badge-warning' : '')}">${_aiQaEsc(b.priority)}</span></td>
                <td><b>${_aiQaEsc(b.kb_process)}</b></td>
                <td><b>${_aiQaEsc(b.motif)}</b><br><small style="color:var(--text-muted)">${_aiQaEsc(b.sector)}</small></td>
                <td>${b.cases}</td>
                <td>${b.ncg_rate_pct}%</td>
                <td>${b.recontact_rate_pct}%</td>
                <td>${b.avg_csat == null ? '—' : b.avg_csat}</td>
                <td style="font-size:12px">${_aiQaEsc(b.recommended_action)}</td>
              </tr>
            `).join('')}
          </tbody>
        </table>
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
  aiQaState.filters = { semaphore: '', channel: '', sector: '', scorecard: '', review_status: '', only_wav: false, search: '' };
  await fetchAiQaDashboard();
  renderAiQaView(true);
}

function toggleAiQaExpand(auditId) {
  aiQaState.expandedId = aiQaState.expandedId === auditId ? '' : auditId;
  renderAiQaView(true);
}

async function triggerAiQaBatch(useLlm) {
  aiQaState.runningBatch = true;
  aiQaState.lastBatchMsg = useLlm ? 'Refinando contatos críticos com LLM Real (Gemini/Groq)...' : 'Reavaliando 1.200 contatos com Camada 1 + RAG Regras...';
  renderAiQaView(true);
  try {
    const res = await apiRequest('/api/ai-qa/run-batch', {
      method: 'POST',
      body: JSON.stringify({ use_llm: useLlm, llm_limit: 12, only_critical: useLlm }),
    });
    aiQaState.lastBatchMsg = `✓ Concluído em ${res.elapsed_ms}ms · ${res.processed} contatos processados · ${res.llm_refined} refinados com LLM (${(res.llm_provider || 'none').toUpperCase()}) · CSV Power BI atualizado!`;
    await fetchAiQaDashboard();
  } catch (err) {
    aiQaState.lastBatchMsg = `Erro no lote: ${err.message}`;
  }
  aiQaState.runningBatch = false;
  renderAiQaView(true);
}

async function triggerAiQaSingleLlm(auditId) {
  aiQaState.lastBatchMsg = `Auditando ${auditId} com LLM Real...`;
  renderAiQaView(true);
  try {
    const res = await apiRequest('/api/ai-qa/run-batch', {
      method: 'POST',
      body: JSON.stringify({ use_llm: true, llm_limit: 1, target_audit_ids: [auditId] }),
    });
    aiQaState.lastBatchMsg = `✓ ${auditId} refinado em ${res.elapsed_ms}ms (${(res.llm_provider || 'none').toUpperCase()})!`;
    aiQaState.expandedId = auditId;
    aiQaState.subTab = 'queue';
    await fetchAiQaDashboard();
  } catch (err) {
    aiQaState.lastBatchMsg = `Erro ao refinar ${auditId}: ${err.message}`;
  }
  renderAiQaView(true);
}

async function submitAiQaReview(auditId, action, promoteToEval, extra = {}) {
  try {
    const res = await apiRequest('/api/ai-qa/review', {
      method: 'POST',
      body: JSON.stringify({ audit_id: auditId, action, promote_to_eval: promoteToEval, ...extra }),
    });
    aiQaState.lastBatchMsg = promoteToEval && res.promoted_evaluation_id
      ? `✓ Revisão salva e publicada na Monitoria oficial como ${res.promoted_evaluation_id}!`
      : `✓ Revisão salva em ${auditId} — MSA Kappa recalculado ao vivo!`;
    await fetchAiQaDashboard();
    if (promoteToEval) await fetchEvaluations();
    renderAiQaView(true);
  } catch (err) {
    alert('Erro ao salvar revisão: ' + err.message);
  }
}

function openAiQaAdjustModal(auditId) {
  const row = (aiQaState.data && (aiQaState.data.items || []).find(x => x.audit_id === auditId)) || null;
  if (!row) return;
  const newScoreStr = prompt(`Ajustar nota humana para ${auditId} (IA sugeriu ${row.ai_score}):`, String(row.ai_score));
  if (newScoreStr === null) return;
  const newScore = Number(String(newScoreStr).replace(',', '.'));
  if (Number.isNaN(newScore) || newScore < 0 || newScore > 100) { alert('Informe uma nota entre 0 e 100.'); return; }
  const newNcg = prompt('Código NCG (deixe em branco se NÃO houve erro eliminatório):', String(row.ai_ncg_code || ''));
  if (newNcg === null) return;
  const note = prompt('Justificativa da Analista (usada na calibração MSA):', 'Ajuste manual após revisão da gravação.');
  if (note === null) return;
  submitAiQaReview(auditId, 'adjust', false, { human_final_score: newScore, human_ncg_code: newNcg.trim(), human_notes: note.trim() });
}

function downloadAiQaCsv() {
  const url = `/api/ai-qa/export-csv?token=${encodeURIComponent(state.token || '')}`;
  fetch('/api/ai-qa/export-csv', { headers: { 'X-Session-Token': state.token || '' } })
    .then(r => r.blob())
    .then(blob => {
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = 'fMonitoria_IA_Dez2026.csv';
      a.click();
    })
    .catch(err => alert('Erro ao exportar CSV: ' + err.message));
}
