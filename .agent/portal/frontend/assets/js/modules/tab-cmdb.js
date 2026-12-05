/**
 * tab-cmdb.js - Consulta Institucional CMDB & Topologia de Dependências
 */

import { store } from '../store.js?v=20261101_9';

export class TabCmdb {
  constructor(containerEl) {
    this.container = containerEl;
    this.currentView = 'people'; // 'people' | 'components'
    store.subscribe((event, state) => {
      if (['CMDB_PEOPLE_UPDATED', 'CMDB_COMPONENTS_UPDATED', 'TAB_CHANGED'].includes(event) && state.activeTab === 'cmdb') {
        this.render(state);
      }
    });
  }

  render(state) {
    const isPeople = this.currentView === 'people';
    const items = isPeople ? (state.cmdbPeople || []) : (state.cmdbComponents || []);

    this.container.innerHTML = `
      <div style="max-width: 950px; margin: 0 auto; display:flex; flex-direction:column; gap:1.5rem;">
        <div style="display:flex; align-items:center; justify-content:space-between; padding-bottom:0.75rem; border-bottom:1px solid var(--color-border);">
          <div>
            <h2 style="font-size:1.25rem; font-weight:700;">🏛️ CMDB & Topologia Institucional</h2>
            <div style="font-size:0.8rem; color:var(--color-text-muted);">
              Consulta a Squads, Pessoas, Componentes e Políticas de Escalonamento
            </div>
          </div>
          <div style="display:flex; gap:0.5rem;">
            <button id="btn-toggle-people" class="btn-po ${isPeople ? 'btn-po-primary' : 'btn-po-secondary'}">
              👥 Pessoas (180+)
            </button>
            <button id="btn-toggle-comps" class="btn-po ${!isPeople ? 'btn-po-primary' : 'btn-po-secondary'}">
              🧱 Componentes
            </button>
          </div>
        </div>

        <!-- SEARCH BAR -->
        <div style="display:flex; gap:0.75rem;">
          <input type="text" id="cmdb-search-input" class="console-input" style="background:var(--color-bg-card); border:1px solid var(--color-border); padding:0.5rem 1rem; border-radius:6px; font-family:var(--font-family-base); color:var(--color-text-main);" placeholder="Buscar por nome, squad, e-mail ou tier..." />
          <button id="btn-do-search" class="btn-po btn-po-primary">🔍 Buscar</button>
        </div>

        <!-- LIST OF ITEMS -->
        <div style="display:grid; grid-template-columns:repeat(auto-fill, minmax(280px, 1fr)); gap:1rem;">
          ${items.map(item => {
            if (isPeople) {
              return `
                <div class="gov-card" style="display:flex; flex-direction:column; justify-content:space-between;">
                  <div>
                    <div style="font-weight:700; font-size:0.95rem; color:var(--color-brand-primary);">${item.name || 'Sem nome'}</div>
                    <div style="font-size:0.75rem; color:var(--color-text-muted); margin-bottom:0.4rem;">${item.role || 'Papel não informado'}</div>
                    <div style="font-size:0.8rem; margin-bottom:0.25rem;">Squad: <strong>${item.squad || 'Geral'}</strong></div>
                    <div style="font-size:0.75rem; color:var(--color-text-subtle);">${item.email || ''}</div>
                  </div>
                  ${item.areas ? `
                    <div style="margin-top:0.6rem; display:flex; flex-wrap:wrap; gap:0.25rem;">
                      ${item.areas.map(a => `<span class="badge-neutral" style="font-size:0.65rem; padding:0.1rem 0.35rem; border-radius:3px;">${a}</span>`).join('')}
                    </div>
                  ` : ''}
                </div>
              `;
            } else {
              return `
                <div class="gov-card">
                  <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:0.4rem;">
                    <span style="font-weight:700; font-size:0.95rem; color:var(--color-brand-primary);">${item.name || 'Componente'}</span>
                    <span class="badge-neutral" style="font-size:0.7rem; padding:0.1rem 0.4rem;">${item.tier || 'Tier-?'}</span>
                  </div>
                  <div style="font-size:0.8rem; margin-bottom:0.4rem;">Squad: <strong>${item.squad || 'Não mapeada'}</strong></div>
                  <div style="font-size:0.75rem; color:var(--color-text-muted);">${item.description || ''}</div>
                </div>
              `;
            }
          }).join('')}
        </div>
      </div>
    `;

    // Eventos
    this.container.querySelector('#btn-toggle-people')?.addEventListener('click', () => {
      this.currentView = 'people';
      store.fetchCmdbPeople();
    });

    this.container.querySelector('#btn-toggle-comps')?.addEventListener('click', () => {
      this.currentView = 'components';
      store.fetchCmdbComponents();
    });

    const searchInput = this.container.querySelector('#cmdb-search-input');
    const doSearch = () => {
      const q = searchInput.value.trim();
      if (this.currentView === 'people') {
        store.fetchCmdbPeople(q);
      } else {
        store.fetchCmdbComponents(q);
      }
    };

    this.container.querySelector('#btn-do-search')?.addEventListener('click', doSearch);
    searchInput?.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') doSearch();
    });
  }
}

