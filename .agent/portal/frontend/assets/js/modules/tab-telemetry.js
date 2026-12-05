/**
 * tab-telemetry.js - Camada Desacoplada de Telemetria & Provedores MCP (Olympus 2.0)
 */

import { store } from '../store.js?v=20261101_9';

export class TabTelemetry {
  constructor(containerEl) {
    this.container = containerEl;
    this.showCluster = false;

    store.subscribe((event, state) => {
      if (['PROVIDERS_UPDATED', 'TUNNELS_UPDATED', 'TAB_CHANGED'].includes(event) && state.activeTab === 'telemetry') {
        this.render(state);
      }
    });
  }

  render(state) {
    const providers = state.telemetryProviders || [];
    const tunnels = state.tunnels || {};
    const cluster = state.clusterData || {};

    this.container.innerHTML = `
      <div style="max-width: 1280px; margin: 0 auto; display: flex; flex-direction: column; gap: 1.35rem;">
        <!-- Header -->
        <div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:1rem; padding-bottom:1rem; border-bottom:1px solid var(--color-border);">
          <div>
            <h2 style="font-size:1.2rem; font-weight:700; color:var(--color-text-main);">
              📈 Telemetry Provider Layer (MCP-Ready)
            </h2>
            <div style="font-size:0.8rem; color:var(--color-text-muted); margin-top:0.2rem;">
              Interface desacoplada de observabilidade preparada para conexão com servidores Model Context Protocol (Grafana, Prometheus, Loki, Tempo).
            </div>
          </div>
          <div style="display:flex; gap:0.5rem;">
            <button id="btn-toggle-cluster" class="btn-po btn-po-secondary" style="font-size:0.75rem;">
              ${this.showCluster ? '📡 Ver Provedores MCP' : '🛠️ Inspecionar Cluster K8s'}
            </button>
            <button id="btn-refresh-telemetry" class="btn-po btn-po-secondary" style="font-size:0.75rem;">
              🔄 Sincronizar
            </button>
          </div>
        </div>

        ${!this.showCluster ? `
          <!-- PROVEDORES DE TELEMETRIA -->
          <div class="providers-grid">
            ${providers.map(p => {
              const isConnected = p.status === 'CONNECTED';
              return `
                <div class="provider-card">
                  <div style="display:flex; justify-content:space-between; align-items:flex-start;">
                    <div>
                      <div style="font-weight:700; font-size:1rem; color:var(--color-text-main);">${p.name}</div>
                      <div style="font-size:0.75rem; color:var(--color-brand-primary); font-family:var(--font-family-mono); margin-top:0.15rem;">${p.endpoint}</div>
                    </div>
                    <span class="${isConnected ? 'badge-success' : 'badge-neutral'}" style="font-size:0.68rem; padding:0.15rem 0.5rem; border-radius:4px;">
                      ${p.badge}
                    </span>
                  </div>
                  <div style="font-size:0.825rem; color:var(--color-text-muted); line-height:1.4; flex:1;">
                    ${p.desc}
                  </div>
                  <div style="padding-top:0.65rem; border-top:1px solid var(--color-border-subtle); display:flex; justify-content:space-between; align-items:center;">
                    <span style="font-size:0.7rem; color:var(--color-text-subtle);">Tipo: <strong>${p.type}</strong></span>
                    ${isConnected ? `
                      <span class="badge-success" style="font-size:0.68rem; padding:0.1rem 0.4rem; border-radius:4px;">Ativo</span>
                    ` : `
                      <span style="font-size:0.7rem; color:var(--color-text-muted);">Slot Preparado</span>
                    `}
                  </div>
                </div>
              `;
            }).join('')}
          </div>

          <!-- BANNER ARQUITETURAL MCP -->
          <div class="card-box" style="margin-top:0.5rem;">
            <div class="card-box-header">
              <div class="card-box-title">
                <span>🔌 Arquitetura de Provedores Desacoplados</span>
              </div>
              <span class="badge-zeus" style="font-size:0.7rem; padding:0.1rem 0.45rem; border-radius:4px;">MCP Standard</span>
            </div>
            <div style="font-size:0.825rem; color:var(--color-text-muted); line-height:1.5;">
              O Olympus 2.0 não depende de ferramentas fixas de infraestrutura para operar. A camada de telemetria consome dados de qualquer provedor compatível via contrato padronizado. Quando os servidores MCP de Grafana, Loki ou Tempo forem ativados, a interface se conecta automaticamente sem necessidade de alterações no frontend.
            </div>
          </div>
        ` : `
          <!-- INSPEÇÃO SOB DEMANDA DE CLUSTER K8S -->
          <div class="card-box">
            <div class="card-box-header">
              <div class="card-box-title">
                <span>🛠️ Inspeção de Hardware & Cota de Pods (Diagnóstico Especializado)</span>
              </div>
              <span class="badge-neutral" style="font-size:0.7rem; padding:0.1rem 0.45rem; border-radius:4px;">Sob Demanda</span>
            </div>
            <div style="font-size:0.825rem; color:var(--color-text-muted); margin-bottom:1rem;">
              Esta visualização de infraestrutura é mantida para consultas especializadas do time de SRE.
            </div>
            <div style="display:grid; grid-template-columns:repeat(3, 1fr); gap:1rem;">
              <div class="kpi-card">
                <div class="kpi-header"><span>Nós Alocados</span></div>
                <div class="kpi-value">12</div>
                <div class="kpi-trend"><span>● N2D-Standard Staging</span></div>
              </div>
              <div class="kpi-card">
                <div class="kpi-header"><span>Scheduling Status</span></div>
                <div class="kpi-value" style="color:var(--color-status-success);">0</div>
                <div class="kpi-trend"><span>● 0 Nós Desabilitados</span></div>
              </div>
              <div class="kpi-card">
                <div class="kpi-header"><span>LimitNOFILE Policy</span></div>
                <div class="kpi-value" style="color:var(--color-brand-primary);">1.048.576</div>
                <div class="kpi-trend"><span>● K8s v1.33-k8s.2 Homologado</span></div>
              </div>
            </div>
          </div>
        `}
      </div>
    `;

    this.bindEvents();
  }

  bindEvents() {
    this.container.querySelector('#btn-toggle-cluster')?.addEventListener('click', () => {
      this.showCluster = !this.showCluster;
      this.render(store.state);
    });

    this.container.querySelector('#btn-refresh-telemetry')?.addEventListener('click', async () => {
      await Promise.all([
        store.fetchTelemetryProviders(),
        store.fetchTunnels()
      ]);
      this.render(store.state);
    });
  }
}

