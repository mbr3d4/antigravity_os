/**
 * tab-runtime.js - Catálogo & Gestão dos 32 Agentes Especialistas do Antigravity OS
 */

import { store } from '../store.js?v=20261101_9';

export class TabRuntime {
  constructor(containerEl) {
    this.container = containerEl;
    this.currentSearch = '';
    this.currentCategory = 'ALL';

    store.subscribe((event, state) => {
      if (['AGENTS_UPDATED', 'TAB_CHANGED'].includes(event) && state.activeTab === 'runtime') {
        this.render(state);
      }
    });
  }

  render(state) {
    const agents = state.agentsRuntime || [];

    const categories = ['ALL', 'Core Orchestration', 'Observability & Metrics', 'Audit & RCA', 'Governance & Knowledge', 'Infrastructure & Data', 'Architecture & Engineering'];

    const filtered = agents.filter(a => {
      const matchCat = this.currentCategory === 'ALL' || a.category === this.currentCategory;
      const matchText = (a.name + ' ' + a.role_title + ' ' + a.desc).toLowerCase().includes(this.currentSearch.toLowerCase());
      return matchCat && matchText;
    });

    this.container.innerHTML = `
      <div style="max-width: 1280px; margin: 0 auto; display: flex; flex-direction: column; gap: 1.25rem;">
        <!-- Header -->
        <div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:1rem; padding-bottom:1rem; border-bottom:1px solid var(--color-border);">
          <div>
            <h2 style="font-size:1.2rem; font-weight:700; color:var(--color-text-main);">
              🧠 Agent Runtime & Conselho de Especialistas
            </h2>
            <div style="font-size:0.8rem; color:var(--color-text-muted); margin-top:0.2rem;">
              Supervisão de ${agents.length} agentes cognitivos autônomos prontos para atuação coordenada.
            </div>
          </div>
          <div style="display:flex; gap:0.5rem; align-items:center;">
            <input type="text" id="input-search-agents" class="prompt-textarea" style="min-height:36px; height:36px; padding:0.35rem 0.75rem; width:260px; font-size:0.8rem;" placeholder="Buscar agente ou papel..." value="${this.currentSearch}" />
          </div>
        </div>

        <!-- Filter Tags -->
        <div style="display:flex; gap:0.4rem; flex-wrap:wrap;">
          ${categories.map(cat => `
            <button class="btn-tag btn-cat-filter ${this.currentCategory === cat ? 'active' : ''}" data-cat="${cat}" style="${this.currentCategory === cat ? 'background-color:var(--color-brand-primary); color:white; border-color:var(--color-brand-primary);' : ''}">
              ${cat === 'ALL' ? 'Todos os Agentes' : cat}
            </button>
          `).join('')}
        </div>

        <!-- Agents Grid -->
        <div class="agents-grid">
          ${filtered.map(ag => `
            <div class="agent-card">
              <div class="agent-card-header">
                <div>
                  <div class="agent-name">${ag.name}</div>
                  <div class="agent-role-title">${ag.role_title}</div>
                </div>
                <span class="badge-success" style="font-size:0.68rem; padding:0.1rem 0.4rem; border-radius:4px;">
                  ${ag.status}
                </span>
              </div>
              <div class="agent-desc">
                ${ag.desc}
              </div>
              <div class="agent-footer">
                <span style="font-size:0.7rem; color:var(--color-text-muted); font-family:var(--font-family-mono);">
                  ${ag.model}
                </span>
                <button class="btn-po btn-po-secondary btn-interact-specialist" data-specialist="${ag.id}" style="font-size:0.72rem; padding:0.25rem 0.6rem;">
                  ⚡ Interagir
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
    const searchInput = this.container.querySelector('#input-search-agents');
    searchInput?.addEventListener('input', (e) => {
      this.currentSearch = e.target.value;
      this.render(store.state);
      this.container.querySelector('#input-search-agents')?.focus();
    });

    this.container.querySelectorAll('.btn-cat-filter').forEach(btn => {
      btn.addEventListener('click', () => {
        this.currentCategory = btn.getAttribute('data-cat');
        this.render(store.state);
      });
    });

    this.container.querySelectorAll('.btn-interact-specialist').forEach(btn => {
      btn.addEventListener('click', () => {
        const specId = btn.getAttribute('data-specialist');
        // Muda para a aba de chat
        store.setTab('chat');
        // Pré-seleciona especialista se existir no dropdown
        setTimeout(() => {
          const sel = document.querySelector('#select-specialist');
          if (sel) {
            // Encontra opção correspondente
            for (let opt of sel.options) {
              if (opt.value.toLowerCase() === specId.toLowerCase()) {
                sel.value = opt.value;
                break;
              }
            }
          }
        }, 100);
      });
    });
  }
}

