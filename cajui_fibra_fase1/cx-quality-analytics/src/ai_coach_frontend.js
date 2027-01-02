/* ==================== COACH IA CAJUI (FUNCTION CALLING · RAG · RBAC · TELEMETRIA) ==================== */
const coachState = {
  context: null,
  loadingCtx: false,
  messages: [],
  busy: false,
  drawerOpen: false,
  selectedMatricula: '',
  lastDrill: null,
};

function _coachEsc(v) {
  return escapeHtml(String(v == null ? '' : v));
}

function _coachIcon(name, size = 15) {
  const s = `width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" style="flex-shrink:0"`;
  const map = {
    sparkle: `<svg ${s}><path d="M12 3l1.9 5.8L20 10.7l-6.1 1.9L12 18.4l-1.9-5.8L4 10.7l6.1-1.9L12 3z"/></svg>`,
    shield: `<svg ${s}><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>`,
    send: `<svg ${s}><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>`,
    close: `<svg ${s}><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>`,
    maximize: `<svg ${s}><polyline points="15 3 21 3 21 9"/><polyline points="9 21 3 21 3 15"/><line x1="21" y1="3" x2="14" y2="10"/><line x1="3" y1="21" x2="10" y2="14"/></svg>`,
    tool: `<svg ${s}><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09a1.65 1.65 0 0 0-1-1.51 1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09a1.65 1.65 0 0 0 1.51-1 1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>`,
    check: `<svg ${s}><polyline points="20 6 9 17 4 12"/></svg>`,
    refresh: `<svg ${s}><polyline points="23 4 23 10 17 10"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/></svg>`,
  };
  return map[name] || map.sparkle;
}

function _coachFormatMarkdown(text) {
  let s = _coachEsc(text || '');
  s = s.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
  s = s.replace(/\n/g, '<br>');
  return s;
}

async function fetchCoachContext() {
  if (coachState.loadingCtx) return coachState.context;
  coachState.loadingCtx = true;
  try {
    const res = await apiRequest('/api/coach/context');
    coachState.context = res;
    if (!coachState.selectedMatricula) {
      const agents = res.agents || [];
      if (res.user?.role === 'agent' && res.user?.employee_id) {
        coachState.selectedMatricula = res.user.employee_id;
      } else if (agents.length > 0) {
        coachState.selectedMatricula = agents[0].employee_id;
      }
    }
    return res;
  } finally {
    coachState.loadingCtx = false;
  }
}

function _coachQuickPrompts() {
  const mat = coachState.selectedMatricula || (coachState.context?.user?.employee_id || 'AG001');
  return [
    [`KPIs & Tendência OLS`, `Quais são os KPIs atuais, quartil e tendência OLS do operador ${mat}?`],
    [`Pareto & Esforço Mínimo`, `Mostre o Pareto individual e o esforço mínimo para melhorar ${mat}.`],
    [`Últimas Monitorias`, `Quais foram as últimas monitorias humanas e de IA de ${mat}?`],
    [`Regra Oficial na KB`, `Qual a regra da KB oficial para religue de confiança e fatura em atraso?`],
    [`Gerar Roleplay 1:1`, `Gere um exercício de roleplay 1:1 focado no maior ofensor de ${mat}.`],
    [`Critérios da Ficha (Zera)`, `Quais são os criterios da ficha que zeram o atendimento?`],
    [`Exemplos Reais (Bom × Ruim)`, `Mostre exemplos reais anonimizados de atendimentos bons e ruins (como fazer um bom atendimento).`],
  ];
}

function _renderCoachTracePills(toolCalls, rbacBlocked) {
  if (!Array.isArray(toolCalls) || !toolCalls.length) return '';
  return `
    <div style="display:flex;gap:5px;flex-wrap:wrap;margin-top:8px">
      ${toolCalls.map(tc => {
        const denied = !tc.rbac_allowed || tc.status === 'rbac_denied';
        const bg = denied ? '#FEE2E2' : '#ECF7F5';
        const fg = denied ? '#991B1B' : '#113933';
        const bd = denied ? '#FCA5A5' : '#8FCAC2';
        return `<span title="${_coachEsc(tc.summary || '')}" style="display:inline-flex;align-items:center;gap:4px;padding:2px 8px;border-radius:999px;background:${bg};color:${fg};border:1px solid ${bd};font-size:10px;font-weight:700">
          ${_coachIcon(denied ? 'shield' : 'tool', 10)} ${_coachEsc(tc.tool)} · ${Number(tc.latency_ms || 0).toFixed(0)}ms · ${denied ? 'RBAC Negado' : 'OK'}
        </span>`;
      }).join('')}
      ${rbacBlocked ? `<span style="padding:2px 8px;border-radius:999px;background:#C2412D;color:#fff;font-size:10px;font-weight:800">BLOQUEIO RBAC ATIVO</span>` : ''}
    </div>
  `;
}

function _renderCoachDrillCard(drill) {
  if (!drill || !drill.ok) return '';
  const items = Array.isArray(drill.evaluation_checklist) ? drill.evaluation_checklist : [];
  return `
    <div style="margin-top:10px;padding:12px 14px;border-radius:10px;background:#F0F7F5;border:1.5px solid #1F7A6E">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:6px">
        <strong style="color:#113933;font-size:13px">${_coachEsc(drill.title || 'Roleplay 1:1 Cajuí')}</strong>
        <span style="padding:2px 8px;border-radius:999px;background:#113933;color:#fff;font-size:10px;font-weight:700">${Number(drill.coaching_duration_min || 15)} min</span>
      </div>
      <div style="font-size:11.5px;color:#334155;margin-bottom:5px"><strong>Referência KB:</strong> ${_coachEsc(drill.kb_reference || 'Manual Jeito Cajuí')}</div>
      <div style="font-size:11.5px;color:#334155;margin-bottom:5px"><strong>Cenário:</strong> ${_coachEsc(drill.scenario_brief || '')}</div>
      <div style="font-size:11.5px;color:#1E293B;background:#FFFFFF;border-left:3px solid #D97706;padding:6px 9px;border-radius:5px;margin-bottom:5px"><strong>Cliente:</strong> "${_coachEsc(drill.opening_customer_line || '')}"</div>
      <div style="font-size:11.5px;color:#113933;background:#FFFFFF;border-left:3px solid #15803D;padding:6px 9px;border-radius:5px;margin-bottom:6px"><strong>Fala ideal (Jeito Cajuí):</strong> "${_coachEsc(drill.ideal_jeito_cajui_script || '')}"</div>
      <div style="font-size:11px;color:#991B1B;margin-bottom:6px"><strong>Armadilha a evitar:</strong> ${_coachEsc(drill.trap_to_avoid || '')}</div>
      ${(drill.real_good_pattern || drill.real_bad_pattern) ? `
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:6px;margin-bottom:6px">
          ${drill.real_good_pattern ? `<div style="padding:6px 8px;border-radius:6px;background:#DCFCE7;color:#14532D;font-size:10.5px"><strong>Padrão Exemplar (Base Viva):</strong> ${_coachEsc(drill.real_good_pattern)}</div>` : ''}
          ${drill.real_bad_pattern ? `<div style="padding:6px 8px;border-radius:6px;background:#FEE2E2;color:#991B1B;font-size:10.5px"><strong>Erro Real a Evitar:</strong> ${_coachEsc(drill.real_bad_pattern)}</div>` : ''}
        </div>
      ` : ''}
      ${items.length ? `
        <div style="font-size:11px;color:#113933;font-weight:700;margin-bottom:3px">Checklist de Avaliação 1:1:</div>
        <div style="display:flex;flex-direction:column;gap:2px">
          ${items.map(it => `<div style="font-size:11px;color:#334155;display:flex;align-items:flex-start;gap:5px"><span style="color:#15803D;margin-top:2px">${_coachIcon('check', 11)}</span><span>${_coachEsc(it)}</span></div>`).join('')}
        </div>
      ` : ''}
    </div>
  `;
}

function _renderCoachMessagesHtml() {
  if (!coachState.messages.length) {
    return `
      <div style="text-align:center;padding:24px 12px;color:#64748B">
        <div style="display:inline-flex;padding:11px;border-radius:999px;background:#ECF7F5;color:#1F7A6E;margin-bottom:8px">${_coachIcon('sparkle', 22)}</div>
        <div style="font-size:13.5px;font-weight:800;color:#113933;margin-bottom:4px">Pronto para coaching 1:1 baseado em dados reais</div>
        <div style="font-size:12px;max-width:440px;margin:0 auto;line-height:1.45">
          Selecione um operador e clique em um dos atalhos acima ou digite sua pergunta. O Coach IA decide sozinho quais ferramentas chamar (máx. 4 por turno), respeita seu RBAC e registra tudo em <code>llm_telemetry</code>.
        </div>
      </div>
    `;
  }
  return coachState.messages.map(m => {
    const isUser = m.role === 'user';
    if (isUser) {
      return `
        <div style="display:flex;justify-content:flex-end;margin-bottom:10px">
          <div style="max-width:82%;padding:9px 13px;border-radius:12px 12px 2px 12px;background:#113933;color:#FFFFFF;font-size:12.5px;line-height:1.45">
            ${_coachEsc(m.text)}
          </div>
        </div>
      `;
    }
    return `
      <div style="display:flex;justify-content:flex-start;margin-bottom:12px">
        <div style="max-width:92%;padding:11px 14px;border-radius:12px 12px 12px 2px;background:#FFFFFF;border:1px solid ${m.rbac_blocked ? '#FCA5A5' : '#DCE5E3'};color:#1E293B;font-size:12.5px;line-height:1.5;box-shadow:0 1px 3px rgba(17,57,51,.05)">
          <div style="display:flex;align-items:center;gap:6px;margin-bottom:5px;font-size:10.5px;font-weight:800;color:${m.rbac_blocked ? '#991B1B' : '#1F7A6E'};text-transform:uppercase">
            ${_coachIcon(m.rbac_blocked ? 'shield' : 'sparkle', 12)} Coach IA Cajuí · ${_coachEsc(m.mode || 'function-calling')}
          </div>
          <div>${_coachFormatMarkdown(m.text)}</div>
          ${_renderCoachDrillCard(m.roleplay_drill)}
          ${_renderCoachTracePills(m.tool_calls, m.rbac_blocked)}
        </div>
      </div>
    `;
  }).join('');
}

async function renderCoachView(preserveScroll = false) {
  const container = document.getElementById('view-coach');
  if (!container) return;
  const prevY = preserveScroll ? window.scrollY : 0;

  if (!coachState.context) {
    container.innerHTML = `<div class="card" style="padding:32px;text-align:center"><strong>Carregando Coach IA Cajuí e telemetria...</strong></div>`;
    try {
      await fetchCoachContext();
    } catch (err) {
      container.innerHTML = `<div class="card" style="color:#C2412D">Erro ao carregar Coach IA: ${_coachEsc(err.message)}</div>`;
      return;
    }
  }

  const ctx = coachState.context || {};
  const agents = ctx.agents || [];
  const tel = ctx.telemetry || { total_calls: 0, rbac_denied_count: 0, avg_latency_ms: 0, items: [] };
  const sfs = ctx.self_feed_stats || { kb_count: 86, scorecard_count: 12, exemplar_audits_count: 0, critical_audits_count: 0, total_audits_fed: 0 };
  const prompts = _coachQuickPrompts();

  container.innerHTML = `
    <div class="card" style="background:linear-gradient(125deg,#0E2F2A 0%,#113933 55%,#1F7A6E 100%);color:#fff;border:0;margin-bottom:14px">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:14px;flex-wrap:wrap">
        <div style="min-width:250px;flex:1">
          <span style="display:inline-flex;align-items:center;gap:6px;padding:4px 11px;border-radius:999px;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.22);font-size:10.5px;font-weight:700;letter-spacing:.07em;text-transform:uppercase">
            ${_coachIcon('shield', 12)} RBAC: ${_coachEsc(ctx.user?.scope_label || 'Ativo')} · Máx. ${ctx.max_tool_calls || 4} tools/turno
          </span>
          <h2 style="font-size:22px;font-weight:800;color:#fff;margin:8px 0 4px;letter-spacing:-.02em">Coach IA Cajuí · Autoalimentado &amp; Modo Operador</h2>
          <p style="font-size:12.5px;color:#D8EFEA;max-width:740px;margin:0 0 10px;line-height:1.45">
            Se autoalimenta continuamente de <strong>todas as KBs</strong>, das <strong>fichas de monitoria</strong> e dos <strong>atendimentos bons e ruins</strong> (anonimizados) para ensinar o Jeito Cajuí com roleplay 1:1.
          </p>
          <div style="display:flex;gap:7px;flex-wrap:wrap;font-size:11px;font-weight:700">
            <span style="padding:3px 10px;border-radius:999px;background:rgba(255,255,255,.16);color:#fff">${sfs.kb_count} KBs Oficiais</span>
            <span style="padding:3px 10px;border-radius:999px;background:rgba(255,255,255,.16);color:#fff">${sfs.scorecard_count} Fichas de Monitoria</span>
            <span style="padding:3px 10px;border-radius:999px;background:#DCFCE7;color:#14532D">${sfs.exemplar_audits_count} Exemplares (≥95)</span>
            <span style="padding:3px 10px;border-radius:999px;background:#FEE2E2;color:#991B1B">${sfs.critical_audits_count} Críticos / NCG</span>
          </div>
        </div>
        <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
          <button type="button" class="btn btn-sm" style="background:rgba(255,255,255,.16);color:#fff;border:1px solid rgba(255,255,255,.32);display:inline-flex;align-items:center;gap:5px" onclick="refreshCoachTelemetry()">
            ${_coachIcon('refresh', 13)} Atualizar Telemetria
          </button>
          <button type="button" class="btn btn-sm" style="background:#FFFFFF;color:#113933;font-weight:800" onclick="clearCoachChat()">Nova Conversa</button>
        </div>
      </div>
    </div>

    <div style="display:grid;grid-template-columns:minmax(0,2fr) minmax(280px,1fr);gap:14px;align-items:start" class="coach-main-grid">
      <!-- CHAT & TOOL ORCHESTRATOR -->
      <div class="card" style="padding:16px">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px">
          <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;flex:1;min-width:220px">
            <label for="coachTargetSelect" style="font-size:11px;font-weight:800;color:#113933;text-transform:uppercase">Operador foco:</label>
            <select id="coachTargetSelect" onchange="setCoachMatricula(this.value)" style="padding:6px 10px;border:1px solid #CBD5E1;border-radius:8px;font-size:12px;max-width:340px;flex:1">
              ${agents.map(a => `<option value="${_coachEsc(a.employee_id)}" ${coachState.selectedMatricula === a.employee_id ? 'selected' : ''}>${_coachEsc(a.employee_id)} — ${_coachEsc(a.full_name)} (${_coachEsc(a.bpo_quartile || '—')} · QA ${a.qa_score != null ? a.qa_score : '—'})</option>`).join('')}
            </select>
          </div>
          <span style="font-size:11px;color:#64748B;font-weight:600">${agents.length} operador(es) no seu escopo</span>
        </div>

        <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px">
          ${prompts.map(([lbl, q]) => `
            <button type="button" class="btn btn-sm btn-secondary" style="font-size:11px;padding:4px 9px" onclick="sendCoachQuickPrompt(${JSON.stringify(q)})">${_coachEsc(lbl)}</button>
          `).join('')}
        </div>

        <div id="coachChatLog" style="height:410px;overflow-y:auto;padding:12px;border:1px solid #DCE5E3;border-radius:10px;background:#F5F7F6;margin-bottom:10px">
          ${_renderCoachMessagesHtml()}
          ${coachState.busy ? `<div style="font-size:12px;color:#1F7A6E;font-weight:700;padding:6px 4px">Consultando ferramentas e verificando RBAC...</div>` : ''}
        </div>

        <form onsubmit="event.preventDefault();submitCoachMessage('coachInput');" style="display:flex;gap:8px;align-items:center">
          <input id="coachInput" type="text" placeholder="Pergunte sobre KPIs, esforço mínimo, monitorias, regras da KB ou peça um roleplay 1:1..." style="flex:1;padding:10px 12px;border:1px solid #CBD5E1;border-radius:9px;font-size:12.5px" ${coachState.busy ? 'disabled' : ''}>
          <button type="submit" id="coachSendBtn" class="btn btn-primary btn-sm" style="padding:10px 16px;font-weight:800;display:inline-flex;align-items:center;gap:6px" ${coachState.busy ? 'disabled' : ''}>
            ${_coachIcon('send', 14)} Enviar
          </button>
        </form>
      </div>

      <!-- RIGHT PANEL: TOOLS + TELEMETRY -->
      <div style="display:flex;flex-direction:column;gap:14px">
        <div class="card" style="padding:14px;border-top:3px solid #1F7A6E">
          <h3 style="font-size:13px;margin:0 0 8px;color:#113933;display:flex;align-items:center;gap:6px">${_coachIcon('tool', 14)} 7 Ferramentas (Autoalimentação Viva)</h3>
          <div style="display:flex;flex-direction:column;gap:5px;font-size:11.5px;color:#334155">
            <div><code style="color:#113933;font-weight:700">get_agent_kpis</code> — MoM/WoW, Q1–Q4 &amp; OLS</div>
            <div><code style="color:#113933;font-weight:700">get_agent_effort_plan</code> — Pareto &amp; esforço mínimo</div>
            <div><code style="color:#113933;font-weight:700">get_recent_audits</code> — Últimas monitorias H + IA</div>
            <div><code style="color:#113933;font-weight:700">search_kb_hybrid</code> — RAG oficial Cajuí (86 KBs)</div>
            <div><code style="color:#113933;font-weight:700">get_scorecard_guidelines</code> — Critérios das 12 fichas</div>
            <div><code style="color:#113933;font-weight:700">get_best_and_worst_examples</code> — Bons × Ruins (anon.)</div>
            <div><code style="color:#113933;font-weight:700">create_roleplay_drill</code> — Simulação 1:1 (15 min)</div>
          </div>
        </div>

        <div class="card" style="padding:14px;border-top:3px solid #113933">
          <h3 style="font-size:13px;margin:0 0 8px;color:#113933">Telemetria (<code>llm_telemetry</code>)</h3>
          <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-bottom:10px">
            <div style="padding:7px;border-radius:7px;background:#F5F7F6;border:1px solid #DCE5E3;text-align:center">
              <div style="font-size:16px;font-weight:800;color:#113933">${tel.total_calls || 0}</div>
              <small style="font-size:9.5px;color:#64748B;font-weight:700">CALLS</small>
            </div>
            <div style="padding:7px;border-radius:7px;background:#FEE2E2;border:1px solid #FCA5A5;text-align:center">
              <div style="font-size:16px;font-weight:800;color:#C2412D">${tel.rbac_denied_count || 0}</div>
              <small style="font-size:9.5px;color:#991B1B;font-weight:700">RBAC</small>
            </div>
            <div style="padding:7px;border-radius:7px;background:#ECF7F5;border:1px solid #8FCAC2;text-align:center">
              <div style="font-size:16px;font-weight:800;color:#1F7A6E">${Number(tel.avg_latency_ms || 0).toFixed(0)}ms</div>
              <small style="font-size:9.5px;color:#113933;font-weight:700">LATÊN.</small>
            </div>
          </div>
          <div style="max-height:260px;overflow-y:auto;display:flex;flex-direction:column;gap:5px">
            ${(tel.items || []).slice(0, 12).map(it => {
              const denied = !it.rbac_allowed;
              return `
                <div style="padding:6px 8px;border-radius:7px;border:1px solid ${denied ? '#FCA5A5' : '#DCE5E3'};background:${denied ? '#FEF2F2' : '#FFFFFF'};font-size:10.5px">
                  <div style="display:flex;justify-content:space-between;gap:4px">
                    <strong style="color:${denied ? '#991B1B' : '#113933'}">${_coachEsc(it.tool_name)}</strong>
                    <span style="color:#64748B">${Number(it.latency_ms || 0).toFixed(0)}ms</span>
                  </div>
                  <div style="color:#475569;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${_coachEsc(it.result_summary || '')}</div>
                </div>
              `;
            }).join('') || `<div style="font-size:11.5px;color:#64748B;text-align:center;padding:12px">Nenhuma chamada registrada ainda.</div>`}
          </div>
        </div>
      </div>
    </div>
  `;

  const styleFix = document.getElementById('coachResponsiveStyle');
  if (!styleFix) {
    const st = document.createElement('style');
    st.id = 'coachResponsiveStyle';
    st.textContent = `@media (max-width: 920px){ .coach-main-grid { grid-template-columns: 1fr !important; } }`;
    document.head.appendChild(st);
  }
  const log = document.getElementById('coachChatLog');
  if (log) log.scrollTop = log.scrollHeight;
  if (preserveScroll) requestAnimationFrame(() => window.scrollTo(0, prevY));
}

function _isCoachViewActive() {
  const el = document.getElementById('view-coach');
  return Boolean(el && !el.classList.contains('hidden'));
}

function setCoachMatricula(mat) {
  coachState.selectedMatricula = String(mat || '').trim().toUpperCase();
  if (_isCoachViewActive()) renderCoachView(true);
  if (coachState.drawerOpen) renderCoachDrawer();
}

function clearCoachChat() {
  coachState.messages = [];
  coachState.lastDrill = null;
  if (_isCoachViewActive()) renderCoachView(true);
  if (coachState.drawerOpen) renderCoachDrawer();
}

async function refreshCoachTelemetry() {
  coachState.loadingCtx = false;
  await fetchCoachContext();
  if (_isCoachViewActive()) renderCoachView(true);
}

async function sendCoachQuickPrompt(text) {
  await _sendCoachMessageText(text);
}

async function submitCoachMessage(inputId) {
  const el = document.getElementById(inputId);
  const txt = String(el?.value || '').trim();
  if (!txt) return;
  el.value = '';
  await _sendCoachMessageText(txt);
}

async function _sendCoachMessageText(text) {
  if (coachState.busy || !text) return;
  coachState.messages.push({ role: 'user', text });
  coachState.busy = true;
  if (_isCoachViewActive()) renderCoachView(true);
  if (coachState.drawerOpen) renderCoachDrawer();

  try {
    const hist = coachState.messages.slice(-8, -1).map(m => ({ role: m.role, text: m.text }));
    const resp = await apiRequest('/api/coach/chat', {
      method: 'POST',
      body: JSON.stringify({
        message: text,
        history: hist,
        target_matricula: coachState.selectedMatricula,
      }),
    });
    coachState.messages.push({
      role: 'assistant',
      text: resp.reply || 'Sem resposta.',
      mode: resp.mode || 'function-calling',
      rbac_blocked: Boolean(resp.rbac_blocked),
      tool_calls: resp.tool_calls || [],
      roleplay_drill: resp.roleplay_drill || null,
    });
    if (resp.roleplay_drill) coachState.lastDrill = resp.roleplay_drill;
    await fetchCoachContext();
  } catch (err) {
    coachState.messages.push({
      role: 'assistant',
      text: `Não foi possível consultar o Coach IA agora: ${err.message}`,
      mode: 'erro',
      rbac_blocked: false,
      tool_calls: [],
    });
  } finally {
    coachState.busy = false;
    if (_isCoachViewActive()) renderCoachView(true);
    if (coachState.drawerOpen) renderCoachDrawer();
  }
}

/* ==================== FLOATING FAB + SLIDE-OVER DRAWER ==================== */

function initCoachFloatingButton() {
  const host = document.getElementById('coachDrawerHost');
  if (!host) return;
  host.style.display = 'block';
  renderCoachDrawer();
}

function hideCoachFloatingButton() {
  const host = document.getElementById('coachDrawerHost');
  if (!host) return;
  coachState.drawerOpen = false;
  coachState.context = null;
  coachState.messages = [];
  host.style.display = 'none';
  host.innerHTML = '';
}

async function toggleCoachDrawer(forceOpen) {
  coachState.drawerOpen = typeof forceOpen === 'boolean' ? forceOpen : !coachState.drawerOpen;
  if (coachState.drawerOpen && !coachState.context) {
    try { await fetchCoachContext(); } catch {}
  }
  renderCoachDrawer();
}

function openCoachFullView() {
  coachState.drawerOpen = false;
  renderCoachDrawer();
  if (typeof navigateTo === 'function') navigateTo('coach');
}

function renderCoachDrawer() {
  const host = document.getElementById('coachDrawerHost');
  if (!host || !state.user) return;
  const mat = coachState.selectedMatricula || state.user.employee_id || 'AG001';
  const fab = `
    <button type="button" id="coachDrawerFab" title="Abrir Coach IA Cajuí" aria-label="Coach IA Cajuí"
            onclick="toggleCoachDrawer()"
            style="position:fixed;right:20px;bottom:20px;z-index:940;height:46px;padding:0 16px;border-radius:999px;border:1px solid rgba(255,255,255,.22);background:#113933;color:#FFFFFF;font-weight:800;font-size:12.5px;display:inline-flex;align-items:center;gap:7px;cursor:pointer;box-shadow:0 8px 24px rgba(17,57,51,.32)">
      ${_coachIcon('sparkle', 16)} Coach IA
    </button>
  `;
  if (!coachState.drawerOpen) {
    host.innerHTML = fab;
    return;
  }
  const agents = coachState.context?.agents || [];
  host.innerHTML = `
    ${fab}
    <div id="coachDrawerBackdrop" onclick="toggleCoachDrawer(false)" style="position:fixed;inset:0;background:rgba(15,23,42,.35);z-index:950"></div>
    <aside id="coachDrawer" role="dialog" aria-label="Coach IA Cajuí"
           style="position:fixed;top:0;right:0;bottom:0;width:min(440px,100vw);background:#F5F7F6;z-index:960;display:flex;flex-direction:column;box-shadow:-8px 0 32px rgba(17,57,51,.22);border-left:1px solid #DCE5E3">
      <div style="padding:14px 16px;background:linear-gradient(125deg,#0E2F2A 0%,#113933 60%,#1F7A6E 100%);color:#fff;display:flex;justify-content:space-between;align-items:center;gap:8px">
        <div>
          <div style="font-size:14px;font-weight:800;display:flex;align-items:center;gap:6px">${_coachIcon('sparkle', 15)} Coach IA Cajuí</div>
          <div style="font-size:10.5px;color:#D8EFEA">Foco: ${_coachEsc(mat)} · RBAC ativo · máx. 4 tools</div>
        </div>
        <div style="display:flex;gap:6px">
          <button type="button" title="Abrir em Tela Cheia" onclick="openCoachFullView()" style="background:rgba(255,255,255,.16);color:#fff;border:0;border-radius:7px;padding:6px 8px;cursor:pointer;display:inline-flex;align-items:center;gap:4px;font-size:11px;font-weight:700">${_coachIcon('maximize', 13)} Tela Cheia</button>
          <button type="button" title="Fechar" onclick="toggleCoachDrawer(false)" style="background:rgba(255,255,255,.16);color:#fff;border:0;border-radius:7px;padding:6px 8px;cursor:pointer;display:inline-flex">${_coachIcon('close', 15)}</button>
        </div>
      </div>
      <div style="padding:8px 14px;background:#FFFFFF;border-bottom:1px solid #DCE5E3;display:flex;gap:8px;align-items:center">
        <select onchange="setCoachMatricula(this.value)" style="flex:1;padding:6px 8px;border:1px solid #CBD5E1;border-radius:7px;font-size:11.5px">
          ${agents.map(a => `<option value="${_coachEsc(a.employee_id)}" ${coachState.selectedMatricula === a.employee_id ? 'selected' : ''}>${_coachEsc(a.employee_id)} — ${_coachEsc(a.full_name)}</option>`).join('')}
        </select>
        <button type="button" class="btn btn-sm btn-secondary" style="font-size:10.5px;padding:4px 8px" onclick="clearCoachChat()">Limpar</button>
      </div>
      <div style="flex:1;overflow-y:auto;padding:12px" id="coachDrawerLog">
        ${_renderCoachMessagesHtml()}
        ${coachState.busy ? `<div style="font-size:11.5px;color:#1F7A6E;font-weight:700">Consultando ferramentas...</div>` : ''}
      </div>
      <form onsubmit="event.preventDefault();submitCoachMessage('coachDrawerInput');" style="padding:10px 12px;background:#FFFFFF;border-top:1px solid #DCE5E3;display:flex;gap:7px">
        <input id="coachDrawerInput" type="text" placeholder="Pergunte ao Coach IA..." style="flex:1;padding:9px 11px;border:1px solid #CBD5E1;border-radius:8px;font-size:12px" ${coachState.busy ? 'disabled' : ''}>
        <button type="submit" class="btn btn-primary btn-sm" style="padding:8px 13px;font-weight:800" ${coachState.busy ? 'disabled' : ''}>${_coachIcon('send', 14)}</button>
      </form>
    </aside>
  `;
  const dl = document.getElementById('coachDrawerLog');
  if (dl) dl.scrollTop = dl.scrollHeight;
}
