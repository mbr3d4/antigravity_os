/**
 * tab-overview.js - Olympus 2.0 AI Agent Operations Center (Overview Landing)
 * Visão executiva inspirada na referência Nova Agentic / Modern Dark Operations.
 */

import { store } from '../store.js?v=20261101_9';

export class TabOverview {
  constructor(containerEl) {
    this.container = containerEl;

    store.subscribe((event, state) => {
      if (['OVERVIEW_UPDATED', 'ENV_CHANGED', 'TAB_CHANGED'].includes(event) && state.activeTab === 'overview') {
        this.render(state);
      }
    });
  }

  render(state) {
    const data = state.overviewData || {
      hero: {
        title: "AI Agent Operations • Live",
        subtitle: "Supervisão executiva, prontidão dos agentes cognitivos e governança operacional do Antigravity OS.",
        os_runtime: "ONLINE",
        governance_status: "ENFORCED"
      },
      kpis: {
        active_agents: 32,
        total_skills: 57,
        total_workflows: 23,
        active_incidents: (state.incidents || []).length,
        cmdb_authorities: (state.cmdbPeople || []).length,
        cmdb_components: (state.cmdbComponents || []).length
      },
      agent_runtime: {
        orchestrator: "Zeus (Orquestrador Supremo)",
        verification_engine: "Aletheia (Auditora Independente IVP)",
        active_model: "Gemini 3.8 Flash (High)",
        operational_mode: "Dual-Interface (IDE + Web Cockpit)",
        execution_boundary: "Human Air-Gapped (Tier-0 Enforced)",
        confidence_score: "100% Invariant Preserved"
      },
      pipeline: [
        { step: 1, name: "Ingestão & Intake", desc: "Captura de evidências, logs e prompts contextuais", icon: "📥" },
        { step: 2, name: "Modo Curioso & RCA", desc: "Mapeamento de matéria escura & auditoria IVP", icon: "🧐" },
        { step: 3, name: "Quad-Gate Specialists", desc: "Cassandra ➔ Héstia ➔ Aletheia ➔ Zeus", icon: "⚡" },
        { step: 4, name: "Trava Tier-0 & Git", desc: "CommandGuard Air-Gapped + commit determinístico", icon: "🛡️" }
      ],
      recent_activity: []
    };

    const envLabel = {
      'air-gapped': 'LOCAL / AIR-GAPPED',
      'none': 'NOT SELECTED',
      'stg': 'STAGING',
      'prd': 'PRODUCTION'
    }[state.environmentContext || 'air-gapped'];

    const activityRows = (data.recent_activity || []).map(act => `
      <div class="activity-row">
        <div style="display:flex; align-items:center; gap:0.6rem;">
          <span style="font-size:0.75rem; font-weight:700; color:var(--color-brand-primary);">${act.badge || '[ 📓 ]'}</span>
          <span style="font-weight:600; color:var(--color-text-main);">${act.title}</span>
        </div>
        <span style="font-size:0.72rem; color:var(--color-text-muted); font-family:var(--font-family-mono);">${act.timestamp || ''}</span>
      </div>
    `).join('') || `
      <div class="activity-row">
        <span>Sessão ativa de SRE registrada no cofre Obsidian</span>
        <span style="color:var(--color-text-muted); font-size:0.75rem;">Hoje</span>
      </div>
    `;

    this.container.innerHTML = `
      <div class="overview-wrapper">
        <!-- HERO BANNER -->
        <div class="hero-banner">
          <div>
            <div class="hero-title">
              <span>${data.hero.title}</span>
              <span class="hero-live-dot" title="Runtime Operacional"></span>
            </div>
            <div class="hero-subtitle">
              ${data.hero.subtitle}
            </div>
            <div style="display:flex; gap:0.5rem; margin-top:0.75rem; flex-wrap:wrap;">
              <span class="badge-success" style="padding:0.15rem 0.55rem; font-size:0.72rem; border-radius:999px;">
                ● OS RUNTIME: ${data.hero.os_runtime}
              </span>
              <span class="badge-neutral" style="padding:0.15rem 0.55rem; font-size:0.72rem; border-radius:999px;">
                🌐 CONTEXTO: <strong>${envLabel}</strong>
              </span>
              <span class="badge-warning" style="padding:0.15rem 0.55rem; font-size:0.72rem; border-radius:999px;">
                🛡️ GOVERNANÇA: ${data.hero.governance_status}
              </span>
            </div>
          </div>
          <div>
            <button id="btn-quick-open-chat" class="btn-po btn-po-primary" style="padding:0.6rem 1.25rem; font-size:0.85rem;">
              ⚡ Falar com Zeus & Conselho
            </button>
          </div>
        </div>

        <!-- KPI ROW (4 CARDS) -->
        <div class="kpi-row">
          <div class="kpi-card" style="cursor:pointer;" id="kpi-to-agents">
            <div class="kpi-header">
              <span>Especialistas Ativos</span>
              <span style="font-size:1.1rem;">🧠</span>
            </div>
            <div class="kpi-value">${data.kpis.active_agents}</div>
            <div class="kpi-trend">
              <span>● 100% Prontidão</span>
              <span style="color:var(--color-text-subtle); margin-left:auto; font-size:0.7rem;">Ver catálogo ➔</span>
            </div>
          </div>

          <div class="kpi-card" style="cursor:pointer;" id="kpi-to-workflows">
            <div class="kpi-header">
              <span>Skills & Workflows</span>
              <span style="font-size:1.1rem;">⚡</span>
            </div>
            <div class="kpi-value">${data.kpis.total_skills} <span style="font-size:1rem; font-weight:normal; color:var(--color-text-muted);">/ ${data.kpis.total_workflows} WFs</span></div>
            <div class="kpi-trend">
              <span>● Capacidades Mapeadas</span>
              <span style="color:var(--color-text-subtle); margin-left:auto; font-size:0.7rem;">Ver fluxos ➔</span>
            </div>
          </div>

          <div class="kpi-card" style="cursor:pointer;" id="kpi-to-incidents">
            <div class="kpi-header">
              <span>Incidentes em runs/</span>
              <span style="font-size:1.1rem;">🚨</span>
            </div>
            <div class="kpi-value" style="color:var(--color-status-danger);">${data.kpis.active_incidents}</div>
            <div class="kpi-trend" style="color:var(--color-status-danger);">
              <span>● Casos com Scorecard RCA</span>
              <span style="color:var(--color-text-subtle); margin-left:auto; font-size:0.7rem;">Investigar ➔</span>
            </div>
          </div>

          <div class="kpi-card" style="cursor:pointer;" id="kpi-to-governance">
            <div class="kpi-header">
              <span>Saúde da Governança</span>
              <span style="font-size:1.1rem;">🛡️</span>
            </div>
            <div class="kpi-value" style="color:var(--color-status-success);">100%</div>
            <div class="kpi-trend">
              <span>● Invariante Tier-0 Air-Gapped</span>
              <span style="color:var(--color-text-subtle); margin-left:auto; font-size:0.7rem;">Políticas ➔</span>
            </div>
          </div>
        </div>

        <!-- MAIN GRID: 2 COLUMNS -->
        <div class="overview-main-grid">
          
          <!-- LEFT COLUMN: RUNTIME & ACTIVITY -->
          <div style="display:flex; flex-direction:column; gap:1.35rem;">
            
            <!-- CARD: HOW ANTIGRAVITY OS OPERATES -->
            <div class="card-box">
              <div class="card-box-header">
                <div class="card-box-title">
                  <span>🎯 How Antigravity OS Operates (Pipeline Canônico)</span>
                </div>
                <span class="badge-neutral" style="font-size:0.7rem; padding:0.1rem 0.4rem; border-radius:4px;">
                  Quad-Gate Protocol
                </span>
              </div>
              <div class="pipeline-flow">
                ${data.pipeline.map(step => `
                  <div class="pipeline-step">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                      <span class="step-num">ETAPA ${step.step}</span>
                      <span style="font-size:1rem;">${step.icon}</span>
                    </div>
                    <div class="step-name">${step.name}</div>
                    <div class="step-desc">${step.desc}</div>
                  </div>
                `).join('')}
              </div>
            </div>

            <!-- CARD: RECENT ACTIVITY TIMELINE -->
            <div class="card-box">
              <div class="card-box-header">
                <div class="card-box-title">
                  <span>🕒 Atividade Recente & Diário SRE Obsidian</span>
                </div>
                <button id="btn-view-all-journals" class="btn-po btn-po-secondary" style="font-size:0.72rem; padding:0.25rem 0.6rem;">
                  Ver Diário Completo ➔
                </button>
              </div>
              <div class="activity-list">
                ${activityRows}
              </div>
            </div>

          </div>

          <!-- RIGHT COLUMN: RUNTIME DETAILS & QUICK ACTIONS -->
          <div style="display:flex; flex-direction:column; gap:1.35rem;">
            
            <!-- CARD: AGENT RUNTIME EXECUTIVE DETAILS -->
            <div class="card-box">
              <div class="card-box-header">
                <div class="card-box-title">
                  <span>🧠 Agent Runtime Executive Status</span>
                </div>
                <span class="badge-success" style="font-size:0.7rem; padding:0.1rem 0.45rem; border-radius:4px;">
                  ONLINE
                </span>
              </div>
              <div>
                <div class="runtime-row">
                  <span class="runtime-label">Orquestrador Mestre:</span>
                  <span class="runtime-val" style="color:var(--color-brand-primary);">${data.agent_runtime.orchestrator}</span>
                </div>
                <div class="runtime-row">
                  <span class="runtime-label">Motor Cognitivo:</span>
                  <span class="runtime-val">${data.agent_runtime.active_model}</span>
                </div>
                <div class="runtime-row">
                  <span class="runtime-label">Auditora Independente:</span>
                  <span class="runtime-val">${data.agent_runtime.verification_engine}</span>
                </div>
                <div class="runtime-row">
                  <span class="runtime-label">Modo Operacional:</span>
                  <span class="runtime-val">${data.agent_runtime.operational_mode}</span>
                </div>
                <div class="runtime-row">
                  <span class="runtime-label">Fronteira de Execução:</span>
                  <span class="runtime-val" style="color:var(--color-status-warning);">${data.agent_runtime.execution_boundary}</span>
                </div>
                <div class="runtime-row">
                  <span class="runtime-label">Invariante de Confiança:</span>
                  <span class="runtime-val" style="color:var(--color-status-success);">${data.agent_runtime.confidence_score}</span>
                </div>
              </div>
            </div>

            <!-- CARD: KNOWLEDGE BASE & CMDB SNAPSHOT -->
            <div class="card-box">
              <div class="card-box-header">
                <div class="card-box-title">
                  <span>🏛️ Base de Conhecimento & CMDB</span>
                </div>
                <button id="btn-view-cmdb" class="btn-po btn-po-secondary" style="font-size:0.72rem; padding:0.25rem 0.6rem;">
                  Consultar ➔
                </button>
              </div>
              <div style="display:grid; grid-template-columns:1fr 1fr; gap:0.75rem;">
                <div style="background-color:var(--color-bg-card); padding:0.75rem; border-radius:var(--radius-md); border:1px solid var(--color-border-subtle);">
                  <div style="font-size:0.7rem; color:var(--color-text-muted);">Autoridades / Pessoas:</div>
                  <div style="font-size:1.35rem; font-weight:700; color:var(--color-text-main); margin-top:0.2rem;">
                    ${data.kpis.cmdb_authorities}
                  </div>
                </div>
                <div style="background-color:var(--color-bg-card); padding:0.75rem; border-radius:var(--radius-md); border:1px solid var(--color-border-subtle);">
                  <div style="font-size:0.7rem; color:var(--color-text-muted);">Componentes Mapeados:</div>
                  <div style="font-size:1.35rem; font-weight:700; color:var(--color-text-main); margin-top:0.2rem;">
                    ${data.kpis.cmdb_components}
                  </div>
                </div>
              </div>
            </div>

            <!-- CARD: QUICK ACTIONS -->
            <div class="card-box">
              <div class="card-box-header">
                <div class="card-box-title">
                  <span>🚀 Ações Rápidas de Operação</span>
                </div>
              </div>
              <div class="quick-action-btn-row">
                <div class="quick-action-tile" id="act-open-chat">
                  <span class="quick-action-icon">⚡</span>
                  <div>
                    <div class="quick-action-text">Prompt Zeus</div>
                    <div style="font-size:0.68rem; color:var(--color-text-muted);">Chat Dual-Interface</div>
                  </div>
                </div>
                <div class="quick-action-tile" id="act-open-incidents">
                  <span class="quick-action-icon">🚨</span>
                  <div>
                    <div class="quick-action-text">Incidentes runs/</div>
                    <div style="font-size:0.68rem; color:var(--color-text-muted);">Scorecards RCA</div>
                  </div>
                </div>
                <div class="quick-action-tile" id="act-open-telemetry">
                  <span class="quick-action-icon">📈</span>
                  <div>
                    <div class="quick-action-text">Telemetria MCP</div>
                    <div style="font-size:0.68rem; color:var(--color-text-muted);">Provedores de métricas</div>
                  </div>
                </div>
                <div class="quick-action-tile" id="act-open-git">
                  <span class="quick-action-icon">🔀</span>
                  <div>
                    <div class="quick-action-text">Governança Git</div>
                    <div style="font-size:0.68rem; color:var(--color-text-muted);">Commits & Diffs</div>
                  </div>
                </div>
              </div>
            </div>

          </div>

        </div>
      </div>
    `;

    this.bindEvents();
  }

  bindEvents() {
    // Redirecionamentos de KPIs e Botões
    const route = (tab) => store.setTab(tab);

    this.container.querySelector('#btn-quick-open-chat')?.addEventListener('click', () => route('chat'));
    this.container.querySelector('#kpi-to-agents')?.addEventListener('click', () => route('runtime'));
    this.container.querySelector('#kpi-to-workflows')?.addEventListener('click', () => route('workflows'));
    this.container.querySelector('#kpi-to-incidents')?.addEventListener('click', () => route('incidents'));
    this.container.querySelector('#kpi-to-governance')?.addEventListener('click', () => route('governance'));
    this.container.querySelector('#btn-view-all-journals')?.addEventListener('click', () => route('journal'));
    this.container.querySelector('#btn-view-cmdb')?.addEventListener('click', () => route('cmdb'));

    this.container.querySelector('#act-open-chat')?.addEventListener('click', () => route('chat'));
    this.container.querySelector('#act-open-incidents')?.addEventListener('click', () => route('incidents'));
    this.container.querySelector('#act-open-telemetry')?.addEventListener('click', () => route('telemetry'));
    this.container.querySelector('#act-open-git')?.addEventListener('click', () => route('git'));
  }
}

