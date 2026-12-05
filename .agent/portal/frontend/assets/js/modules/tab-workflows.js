/**
 * tab-workflows.js - Catálogo de Workflows & Execuções Operacionais do Antigravity OS
 */

import { store } from '../store.js?v=20261101_9';

export class TabWorkflows {
  constructor(containerEl) {
    this.container = containerEl;
    this.currentSearch = '';

    store.subscribe((event, state) => {
      if (['WORKFLOWS_UPDATED', 'TAB_CHANGED'].includes(event) && state.activeTab === 'workflows') {
        this.render(state);
      }
    });
  }

  render(state) {
    const workflows = state.workflowsList || [];

    const filtered = workflows.filter(w => {
      return (w.title + ' ' + w.summary + ' ' + w.id).toLowerCase().includes(this.currentSearch.toLowerCase());
    });

    this.container.innerHTML = `
      <div style="max-width: 1280px; margin: 0 auto; display: flex; flex-direction: column; gap: 1.25rem;">
        <!-- Header -->
        <div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:1rem; padding-bottom:1rem; border-bottom:1px solid var(--color-border);">
          <div>
            <h2 style="font-size:1.2rem; font-weight:700; color:var(--color-text-main);">
              🔄 Workflows & Slash Commands
            </h2>
            <div style="font-size:0.8rem; color:var(--color-text-muted); margin-top:0.2rem;">
              Catálogo de ${workflows.length} procedimentos operacionais padronizados do Antigravity OS.
            </div>
          </div>
          <div>
            <input type="text" id="input-search-workflows" class="prompt-textarea" style="min-height:36px; height:36px; padding:0.35rem 0.75rem; width:260px; font-size:0.8rem;" placeholder="Buscar workflow ou comando..." value="${this.currentSearch}" />
          </div>
        </div>

        <!-- Workflows Grid -->
        <div class="providers-grid">
          ${filtered.map(wf => `
            <div class="provider-card">
              <div style="display:flex; justify-content:space-between; align-items:center;">
                <span style="font-weight:700; font-size:0.95rem; color:var(--color-text-main);">${wf.title}</span>
                <span class="badge-neutral" style="font-size:0.68rem; padding:0.1rem 0.4rem; border-radius:4px;">
                  /${wf.id}
                </span>
              </div>
              <div style="font-size:0.8rem; color:var(--color-text-muted); line-height:1.4; flex:1;">
                ${wf.summary}
              </div>
              <div style="display:flex; justify-content:space-between; align-items:center; padding-top:0.65rem; border-top:1px solid var(--color-border-subtle);">
                <code style="font-size:0.7rem; color:var(--color-brand-primary); font-family:var(--font-family-mono);">${wf.filename}</code>
                <button class="btn-po btn-po-secondary btn-exec-wf" data-wf="/${wf.id} " style="font-size:0.72rem; padding:0.25rem 0.6rem;">
                  ⚡ Disparar
                </button>
              </div>
            </div>
          `).join('')}
        </div>
      </div>
    `;

    this.bindEvents();
  }

  bindEvents() {
    const searchInput = this.container.querySelector('#input-search-workflows');
    searchInput?.addEventListener('input', (e) => {
      this.currentSearch = e.target.value;
      this.render(store.state);
      this.container.querySelector('#input-search-workflows')?.focus();
    });

    this.container.querySelectorAll('.btn-exec-wf').forEach(btn => {
      btn.addEventListener('click', () => {
        const cmd = btn.getAttribute('data-wf');
        store.setTab('chat');
        setTimeout(() => {
          const textarea = document.querySelector('#prompt-textarea');
          if (textarea) {
            textarea.value = cmd;
            textarea.focus();
          }
        }, 100);
      });
    });
  }
}

