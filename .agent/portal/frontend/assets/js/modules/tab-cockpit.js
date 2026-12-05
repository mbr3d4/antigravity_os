/**
 * tab-cockpit.js - Cockpit de Manutenção Kubernetes & Thanos
 */

import { store } from '../store.js?v=20261101_9';

export class TabCockpit {
  constructor(containerEl) {
    this.container = containerEl;
    store.subscribe((event, state) => {
      if (['CLUSTER_UPDATED', 'TUNNELS_UPDATED', 'TAB_CHANGED'].includes(event) && state.activeTab === 'cockpit') {
        this.render(state);
      }
    });
  }

  render(state) {
    const cluster = state.clusterData || { environment: 'STG', pools_summary: {}, recommended_probes: [] };
    const tunnels = state.tunnels || {};
    const pools = cluster.pools_summary || {};

    this.container.innerHTML = `
      <div style="max-width: 950px; margin: 0 auto; display:flex; flex-direction:column; gap:1.5rem;">
        <!-- Header -->
        <div style="display:flex; align-items:center; justify-content:space-between; padding-bottom:0.75rem; border-bottom:1px solid var(--color-border);">
          <div>
            <h2 style="font-size:1.25rem; font-weight:700;">🛠️ Cockpit de Manutenção K8s & Thanos</h2>
            <div style="font-size:0.8rem; color:var(--color-text-muted);">
              Ambiente Ativo: <strong>${cluster.environment || 'STG'}</strong> · Modo: Auditoria Forense
            </div>
          </div>
          <div style="display:flex; gap:0.5rem;">
            <button id="btn-refresh-cockpit" class="btn-po btn-po-secondary">🔄 Atualizar Telemetria</button>
            <button id="btn-run-forensic" class="btn-po btn-po-primary">⚡ Executar Cockpit Forense</button>
          </div>
        </div>

        <!-- TUNNELS STATUS GRID -->
        <div>
          <h3 style="font-size:0.95rem; font-weight:600; margin-bottom:0.75rem; color:var(--color-text-muted); text-transform:uppercase;">
            📡 Túneis Locais de Telemetria
          </h3>
          <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(280px, 1fr)); gap:1rem;">
            ${Object.entries(tunnels).map(([key, info]) => `
              <div class="gov-card" style="display:flex; flex-direction:column; justify-content:space-between;">
                <div>
                  <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:0.4rem;">
                    <span style="font-weight:700; font-size:0.85rem;">${info.label}</span>
                    <span class="${info.badge_class}" style="font-size:0.7rem; padding:0.15rem 0.4rem; border-radius:4px;">
                      ${info.online ? 'ONLINE' : 'OFFLINE'}
                    </span>
                  </div>
                  <div style="font-size:0.75rem; color:var(--color-text-muted);">Porta Local: <code>:${info.port}</code></div>
                  <div style="font-size:0.75rem; color:var(--color-text-subtle); margin-top:0.25rem;">${info.required_for}</div>
                </div>
              </div>
            `).join('')}
          </div>
        </div>

        <!-- POOLS SUMMARY & HARDWARE PARITY -->
        <div class="gov-card">
          <div class="gov-card-title">
            <span>📊 Topologia de Hardware & Capacidade (Janela 27/10)</span>
          </div>
          <div class="metric-grid" style="grid-template-columns: repeat(4, 1fr); margin-bottom:1rem;">
            <div class="metric-box">
              <div class="metric-label">Nós N2D (Ativos)</div>
              <div class="metric-val" style="color:var(--color-status-success);">${pools.n2d_nodes || 12}</div>
            </div>
            <div class="metric-box">
              <div class="metric-label">Nós C3D/C4 (Pivô)</div>
              <div class="metric-val">${pools.c3d_nodes || 0}</div>
            </div>
            <div class="metric-box">
              <div class="metric-label">SchedulingDisabled</div>
              <div class="metric-val" style="color:${(pools.scheduling_disabled || 0) > 0 ? 'var(--color-status-danger)' : 'var(--color-status-success)'};">
                ${pools.scheduling_disabled || 0}
              </div>
            </div>
            <div class="metric-box">
              <div class="metric-label">LimitNOFILE Fix</div>
              <div class="metric-val" style="font-size:0.8rem; color:var(--color-brand-primary);">K8s v1.33-k8s.2</div>
            </div>
          </div>
          <div style="font-size:0.8rem; background:var(--color-bg-surface); padding:0.75rem; border-radius:6px; border:1px solid var(--color-border-subtle); color:var(--color-text-muted);">
            ℹ️ ${cluster.recent_maintenance_note || 'Pivô estratégico mantido em N2D para sustentação de LimitNOFILE.'}
          </div>
        </div>

        <!-- PROBES RECOMENDADOS COM ESTÁGIO DE 1-CLIQUE -->
        <div>
          <h3 style="font-size:0.95rem; font-weight:600; margin-bottom:0.75rem; color:var(--color-text-muted); text-transform:uppercase;">
            ⚡ Comandos de Sondagem & Túneis Recomendados
          </h3>
          <div style="display:flex; flex-direction:column; gap:0.5rem;">
            ${(cluster.recommended_probes || []).map(p => `
              <div style="display:flex; align-items:center; justify-content:space-between; background:var(--color-bg-card); padding:0.6rem 1rem; border-radius:6px; border:1px solid var(--color-border);">
                <div>
                  <div style="font-weight:600; font-size:0.85rem;">${p.label}</div>
                  <code style="font-family:var(--font-family-mono); font-size:0.75rem; color:#38bdf8;">${p.command}</code>
                </div>
                <button class="btn-po btn-po-secondary btn-stage-probe" data-cmd="${escape(p.command)}">
                  ⚡ Estagiar
                </button>
              </div>
            `).join('')}
          </div>
        </div>
      </div>
    `;

    // Events
    this.container.querySelector('#btn-refresh-cockpit')?.addEventListener('click', () => {
      store.fetchClusterData();
      store.fetchTunnels();
    });

    this.container.querySelector('#btn-run-forensic')?.addEventListener('click', () => {
      store.stageCommand('python3 .agent/scripts/sre_maintenance_cockpit.py --env stg --mode forensic');
    });

    this.container.querySelectorAll('.btn-stage-probe').forEach(btn => {
      btn.addEventListener('click', () => {
        const cmd = unescape(btn.getAttribute('data-cmd'));
        store.stageCommand(cmd);
      });
    });
  }
}

