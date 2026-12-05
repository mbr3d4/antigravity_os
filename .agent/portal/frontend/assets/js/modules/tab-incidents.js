/**
 * tab-incidents.js - Gestor de Incidentes & Scorecards RCA Aletheia
 */

import { store } from '../store.js?v=20261101_9';

export class TabIncidents {
  constructor(containerEl) {
    this.container = containerEl;
    store.subscribe((event, state) => {
      if (['INCIDENTS_UPDATED', 'TAB_CHANGED'].includes(event) && state.activeTab === 'incidents') {
        this.render(state);
      }
    });
  }

  render(state) {
    const incidents = state.incidents || [];

    this.container.innerHTML = `
      <div style="max-width: 950px; margin: 0 auto; display:flex; flex-direction:column; gap:1.5rem;">
        <div style="display:flex; align-items:center; justify-content:space-between; padding-bottom:0.75rem; border-bottom:1px solid var(--color-border);">
          <div>
            <h2 style="font-size:1.25rem; font-weight:700;">🚨 Incidentes Operacionais & RCA Aletheia</h2>
            <div style="font-size:0.8rem; color:var(--color-text-muted);">
              Total de <strong>${incidents.length}</strong> casos catalogados no diretório <code>runs/</code>
            </div>
          </div>
          <button id="btn-refresh-incidents" class="btn-po btn-po-secondary">🔄 Atualizar Incidentes</button>
        </div>

        <!-- LISTA DE INCIDENTES -->
        <div style="display:flex; flex-direction:column; gap:0.75rem;">
          ${incidents.map(inc => {
            const rcaClass = inc.rca_level === 'RCA-L5' ? 'badge-success' : (inc.rca_level === 'RCA-L4' || inc.rca_level === 'RCA-L3' ? 'badge-warning' : 'badge-neutral');
            const statusClass = inc.status === 'RESOLVED' ? 'badge-success' : (inc.status.includes('MITIGAT') ? 'badge-warning' : 'badge-danger');
            
            return `
              <div class="gov-card" style="display:flex; align-items:center; justify-content:space-between; padding:0.85rem 1.25rem;">
                <div style="display:flex; flex-direction:column; gap:0.25rem;">
                  <div style="display:flex; align-items:center; gap:0.6rem;">
                    <span style="font-weight:700; font-family:var(--font-family-mono); font-size:0.9rem; color:var(--color-brand-primary);">
                      ${inc.id}
                    </span>
                    <span class="${statusClass}" style="font-size:0.7rem; padding:0.15rem 0.5rem; border-radius:4px;">
                      ${inc.status}
                    </span>
                    <span class="${rcaClass}" style="font-size:0.7rem; padding:0.15rem 0.5rem; border-radius:4px; font-weight:700;">
                      ${inc.rca_level}
                    </span>
                  </div>
                  <div style="font-size:0.8rem; color:var(--color-text-muted);">
                    ${inc.title !== inc.id ? inc.title : 'Caso operacional registrado para auditoria forense.'}
                  </div>
                  <div style="font-size:0.75rem; color:var(--color-text-subtle);">
                    📁 Evidências: <strong>${inc.evidence_count}</strong> arquivos · Postmortem: <strong>${inc.has_postmortem ? '✅ Disponível' : '❌ Pendente'}</strong>
                  </div>
                </div>

                <div style="display:flex; gap:0.5rem;">
                  <button class="btn-po btn-po-secondary btn-view-inc" data-id="${inc.id}">
                    🔍 Detalhes
                  </button>
                  <button class="btn-po btn-po-secondary btn-copy-run" data-path="runs/${inc.id}">
                    📋 Copiar Caminho
                  </button>
                </div>
              </div>
            `;
          }).join('')}
        </div>
      </div>

      <!-- MODAL DETALHE DE INCIDENTE -->
      <div id="inc-modal" class="modal-overlay hidden">
        <div class="modal-card">
          <div class="modal-header">
            <h3 id="inc-modal-title" style="font-size:1rem; font-weight:700;">Detalhes do Incidente</h3>
            <button id="btn-close-inc-modal" class="btn-icon">✖</button>
          </div>
          <div id="inc-modal-body" class="modal-body" style="font-size:0.85rem; line-height:1.6;">
            Carregando...
          </div>
        </div>
      </div>
    `;

    // Eventos
    this.container.querySelector('#btn-refresh-incidents')?.addEventListener('click', () => {
      store.fetchIncidents();
    });

    this.container.querySelectorAll('.btn-copy-run').forEach(btn => {
      btn.addEventListener('click', () => {
        const p = btn.getAttribute('data-path');
        navigator.clipboard.writeText(p);
        btn.textContent = '✅ Copiado!';
        setTimeout(() => { btn.textContent = '📋 Copiar Caminho'; }, 2000);
      });
    });

    const modal = this.container.querySelector('#inc-modal');
    const modalTitle = this.container.querySelector('#inc-modal-title');
    const modalBody = this.container.querySelector('#inc-modal-body');
    const closeModal = this.container.querySelector('#btn-close-inc-modal');

    closeModal?.addEventListener('click', () => modal.classList.add('hidden'));

    this.container.querySelectorAll('.btn-view-inc').forEach(btn => {
      btn.addEventListener('click', async () => {
        const id = btn.getAttribute('data-id');
        modalTitle.textContent = `🚨 Incidente: ${id}`;
        modalBody.innerHTML = 'Carregando arquivos de evidência...';
        modal.classList.remove('hidden');

        try {
          const res = await fetch(`/api/v1/incidents/${id}`);
          const data = await res.json();
          modalBody.innerHTML = `
            <div style="margin-bottom:1rem;">
              <h4 style="font-weight:700; margin-bottom:0.4rem;">Arquivos de Evidência (${data.evidence_files.length}):</h4>
              ${data.evidence_files.length > 0 ? `
                <ul style="padding-left:1.2rem; font-family:var(--font-family-mono); font-size:0.8rem; color:#38bdf8;">
                  ${data.evidence_files.map(f => `<li>${f}</li>`).join('')}
                </ul>
              ` : '<p style="color:var(--color-text-muted);">Nenhum arquivo em evidence/ ainda.</p>'}
            </div>
            ${data.postmortem_content ? `
              <div>
                <h4 style="font-weight:700; margin-bottom:0.4rem;">Postmortem:</h4>
                <pre style="background:var(--color-bg-surface); padding:1rem; border-radius:6px; max-height:300px; overflow-y:auto; font-size:0.75rem; white-space:pre-wrap;">${data.postmortem_content}</pre>
              </div>
            ` : ''}
          `;
        } catch (e) {
          modalBody.innerHTML = `<p style="color:var(--color-status-danger);">Erro carregando detalhes: ${e.message}</p>`;
        }
      });
    });
  }
}

