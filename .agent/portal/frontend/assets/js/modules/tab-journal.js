/**
 * tab-journal.js - Leitor de Diário SRE Obsidian & Catálogo de 88 Conversas
 */

import { store } from '../store.js?v=20261101_9';

export class TabJournal {
  constructor(containerEl) {
    this.container = containerEl;
    this.currentView = 'journal'; // 'journal' | 'catalog'
    store.subscribe((event, state) => {
      if (['JOURNALS_UPDATED', 'CATALOG_UPDATED', 'TAB_CHANGED'].includes(event) && state.activeTab === 'journal') {
        this.render(state);
      }
    });
  }

  render(state) {
    const isJournal = this.currentView === 'journal';
    const journals = state.journals || [];
    const chats = state.chatsCatalog || [];

    this.container.innerHTML = `
      <div style="max-width: 950px; margin: 0 auto; display:flex; flex-direction:column; gap:1.5rem;">
        <div style="display:flex; align-items:center; justify-content:space-between; padding-bottom:0.75rem; border-bottom:1px solid var(--color-border);">
          <div>
            <h2 style="font-size:1.25rem; font-weight:700;">📓 Diário SRE Obsidian & Memória @chat</h2>
            <div style="font-size:0.8rem; color:var(--color-text-muted);">
              Preservação operacional contínua sem amnésia
            </div>
          </div>
          <div style="display:flex; gap:0.5rem;">
            <button id="btn-toggle-journal" class="btn-po ${isJournal ? 'btn-po-primary' : 'btn-po-secondary'}">
              📓 Diários SRE (${journals.length})
            </button>
            <button id="btn-toggle-catalog" class="btn-po ${!isJournal ? 'btn-po-primary' : 'btn-po-secondary'}">
              💬 Catálogo @chat (${chats.length || 88})
            </button>
          </div>
        </div>

        ${isJournal ? `
          <!-- LISTA DE DIÁRIOS OBSIDIAN -->
          <div style="display:grid; grid-template-columns: 240px 1fr; gap:1.25rem; height: calc(100vh - 250px);">
            <div style="overflow-y:auto; display:flex; flex-direction:column; gap:0.4rem; padding-right:0.5rem;">
              ${journals.map((j, idx) => `
                <button class="btn-po btn-po-secondary btn-select-journal ${idx === 0 ? 'active' : ''}" data-date="${j.date}" style="text-align:left; font-size:0.8rem; padding:0.5rem 0.75rem; display:flex; justify-content:space-between;">
                  <span>📅 ${j.date}</span>
                  <span style="font-size:0.7rem; color:var(--color-text-subtle);">${j.filename}</span>
                </button>
              `).join('')}
            </div>

            <div class="gov-card" style="overflow-y:auto; padding:1.25rem; background:var(--color-bg-surface);">
              <div id="journal-viewer-header" style="font-weight:700; font-size:1rem; margin-bottom:1rem; border-bottom:1px solid var(--color-border); padding-bottom:0.5rem;">
                Selecione um diário à esquerda
              </div>
              <pre id="journal-viewer-content" style="font-size:0.8rem; font-family:var(--font-family-base); color:var(--color-text-main); white-space:pre-wrap; line-height:1.6;"></pre>
            </div>
          </div>
        ` : `
          <!-- CATÁLOGO @CHAT (88 CONVERSAS) -->
          <div style="display:flex; flex-direction:column; gap:1rem;">
            <div style="display:flex; gap:0.75rem;">
              <input type="text" id="chat-search-input" class="console-input" style="background:var(--color-bg-card); border:1px solid var(--color-border); padding:0.5rem 1rem; border-radius:6px; font-family:var(--font-family-base); color:var(--color-text-main);" placeholder="Buscar por tópico, incidente, título ou tecnologia nas 88 conversas..." />
              <button id="btn-do-chat-search" class="btn-po btn-po-primary">🔍 Buscar Sessões</button>
            </div>

            <div style="display:flex; flex-direction:column; gap:0.75rem; max-height: calc(100vh - 300px); overflow-y:auto;">
              ${chats.map(c => `
                <div class="gov-card" style="display:flex; align-items:center; justify-content:space-between; padding:0.75rem 1rem;">
                  <div style="display:flex; flex-direction:column; gap:0.25rem;">
                    <div style="display:flex; align-items:center; gap:0.5rem;">
                      <span style="font-weight:700; font-size:0.9rem; color:var(--color-brand-primary);">${c.title || 'Sessão sem título'}</span>
                      <code style="font-size:0.7rem; color:var(--color-text-subtle);">${(c.conversation_id || c.id || '').slice(0, 8)}...</code>
                    </div>
                    <div style="font-size:0.75rem; color:var(--color-text-muted);">${c.summary || ''}</div>
                    ${c.tags ? `
                      <div style="display:flex; gap:0.25rem; margin-top:0.25rem;">
                        ${c.tags.map(t => `<span class="badge-neutral" style="font-size:0.65rem; padding:0.05rem 0.3rem;">${t}</span>`).join('')}
                      </div>
                    ` : ''}
                  </div>
                  <button class="btn-po btn-po-secondary btn-switch-chat" data-id="${c.conversation_id || c.id}">
                    ⚡ Conectar no Cockpit
                  </button>
                </div>
              `).join('')}
            </div>
          </div>
        `}
      </div>
    `;

    // Eventos de toggle
    this.container.querySelector('#btn-toggle-journal')?.addEventListener('click', () => {
      this.currentView = 'journal';
      store.fetchJournals();
    });

    this.container.querySelector('#btn-toggle-catalog')?.addEventListener('click', () => {
      this.currentView = 'catalog';
      store.fetchChatsCatalog();
    });

    // Leitor de Diário
    if (isJournal) {
      const headerEl = this.container.querySelector('#journal-viewer-header');
      const contentEl = this.container.querySelector('#journal-viewer-content');

      const loadJournal = async (dateStr) => {
        headerEl.textContent = `📅 Diário SRE: ${dateStr}`;
        contentEl.textContent = 'Carregando diário...';
        try {
          const res = await fetch(`/api/v1/journal/${dateStr}`);
          const data = await res.json();
          contentEl.textContent = data.content || 'Nenhum conteúdo.';
        } catch (e) {
          contentEl.textContent = `Erro carregando diário: ${e.message}`;
        }
      };

      this.container.querySelectorAll('.btn-select-journal').forEach(btn => {
        btn.addEventListener('click', () => {
          this.container.querySelectorAll('.btn-select-journal').forEach(b => b.classList.remove('active'));
          btn.classList.add('active');
          loadJournal(btn.getAttribute('data-date'));
        });
      });

      // Carrega o primeiro por padrão
      if (journals.length > 0) {
        loadJournal(journals[0].date);
      }
    } else {
      // Busca em chats
      const searchInput = this.container.querySelector('#chat-search-input');
      const doSearch = () => {
        store.fetchChatsCatalog(searchInput.value.trim());
      };

      this.container.querySelector('#btn-do-chat-search')?.addEventListener('click', doSearch);
      searchInput?.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') doSearch();
      });

      this.container.querySelectorAll('.btn-switch-chat').forEach(btn => {
        btn.addEventListener('click', () => {
          const id = btn.getAttribute('data-id');
          store.state.currentConvId = id;
          store.setTab('chat');
          store.fetchChatStream();
        });
      });
    }
  }
}

