/**
 * tab-governance.js - Políticas de Governança, Invariantes do Kernel & Segurança Tier-0
 */

import { store } from '../store.js?v=20261101_9';

export class TabGovernance {
  constructor(containerEl) {
    this.container = containerEl;

    store.subscribe((event, state) => {
      if (['POLICIES_UPDATED', 'TAB_CHANGED'].includes(event) && state.activeTab === 'governance') {
        this.render(state);
      }
    });
  }

  render(state) {
    const policies = state.policiesList || [];

    this.container.innerHTML = `
      <div style="max-width: 1280px; margin: 0 auto; display: flex; flex-direction: column; gap: 1.35rem;">
        <!-- Header -->
        <div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:1rem; padding-bottom:1rem; border-bottom:1px solid var(--color-border);">
          <div>
            <h2 style="font-size:1.2rem; font-weight:700; color:var(--color-text-main);">
              🛡️ Governança Operacional & Kernel Tier-0
            </h2>
            <div style="font-size:0.8rem; color:var(--color-text-muted); margin-top:0.2rem;">
              Supervisão de conformidade estrita, limites de execução air-gapped e auditoria independente.
            </div>
          </div>
          <span class="badge-success" style="padding:0.2rem 0.6rem; border-radius:999px; font-size:0.75rem;">
            ● 100% DAS POLÍTICAS ATIVAS
          </span>
        </div>

        <!-- 3 CARDS DE INVARIANTES -->
        <div style="display:grid; grid-template-columns:repeat(3, 1fr); gap:1.15rem;">
          <div class="card-box">
            <div class="card-box-header">
              <div class="card-box-title">
                <span>🔒 Fronteira Air-Gapped</span>
              </div>
              <span class="badge-danger" style="font-size:0.68rem; padding:0.1rem 0.4rem; border-radius:4px;">TIER-0</span>
            </div>
            <div style="font-size:0.8rem; color:var(--color-text-muted); line-height:1.45;">
              Nenhum agente ou processo web possui autorização para executar comandos destrutivos ou mutantes (ex: <code>kubectl apply</code>, <code>delete</code>, <code>helm</code>). O operador humano retém 100% da autoridade de execução.
            </div>
          </div>

          <div class="card-box">
            <div class="card-box-header">
              <div class="card-box-title">
                <span>⚖️ Auditoria Aletheia (IVP)</span>
              </div>
              <span class="badge-zeus" style="font-size:0.68rem; padding:0.1rem 0.4rem; border-radius:4px;">VERIFICAÇÃO</span>
            </div>
            <div style="font-size:0.8rem; color:var(--color-text-muted); line-height:1.45;">
              Todo diagnóstico técnico ou remediação de incidente exige Scorecard Oficial de RCA emitido por Aletheia com Triple Score (Confidence, Evidence e Verification Score 1.0).
            </div>
          </div>

          <div class="card-box">
            <div class="card-box-header">
              <div class="card-box-title">
                <span>🔑 Zero Plaintext Secrets</span>
              </div>
              <span class="badge-warning" style="font-size:0.68rem; padding:0.1rem 0.4rem; border-radius:4px;">GITLEAKS</span>
            </div>
            <div style="font-size:0.8rem; color:var(--color-text-muted); line-height:1.45;">
              Gate de segurança permanente com Gitleaks bloqueando qualquer tentativa de commitar senhas, tokens ou webhooks em texto claro nos manifests e repositórios.
            </div>
          </div>
        </div>

        <!-- LISTA DE POLÍTICAS DO KERNEL -->
        <div class="card-box">
          <div class="card-box-header">
            <div class="card-box-title">
              <span>📜 Políticas Ativas no Kernel (.agent/kernel/policies/)</span>
            </div>
          </div>
          <div style="display:flex; flex-direction:column; gap:0.65rem;">
            ${policies.map(pol => `
              <div class="activity-row" style="background-color:var(--color-bg-card); padding:0.85rem 1rem;">
                <div>
                  <div style="font-weight:700; color:var(--color-text-main); font-size:0.9rem;">${pol.title}</div>
                  <div style="font-size:0.75rem; color:var(--color-text-muted); font-family:var(--font-family-mono); margin-top:0.15rem;">
                    Arquivo: .agent/kernel/policies/${pol.filename}
                  </div>
                </div>
                <span class="badge-warning" style="font-size:0.72rem; padding:0.15rem 0.5rem; border-radius:4px;">
                  ${pol.badge}
                </span>
              </div>
            `).join('')}
          </div>
        </div>
      </div>
    `;
  }
}

