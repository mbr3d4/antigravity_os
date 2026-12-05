/**
 * tab-settings.js - Configurações, Contexto de Ambiente & Estado do Sistema (Olympus 2.0)
 */

import { store } from '../store.js?v=20261101_9';

export class TabSettings {
  constructor(containerEl) {
    this.container = containerEl;

    store.subscribe((event, state) => {
      if (['THEME_CHANGED', 'ENV_CHANGED', 'TAB_CHANGED'].includes(event) && state.activeTab === 'settings') {
        this.render(state);
      }
    });
  }

  render(state) {
    const currentEnv = state.environmentContext || 'air-gapped';
    const currentTheme = state.theme || 'dark';

    this.container.innerHTML = `
      <div style="max-width: 1000px; margin: 0 auto; display: flex; flex-direction: column; gap: 1.35rem;">
        <!-- Header -->
        <div style="padding-bottom:1rem; border-bottom:1px solid var(--color-border);">
          <h2 style="font-size:1.2rem; font-weight:700; color:var(--color-text-main);">
            ⚙️ Configurações & Estado do Sistema
          </h2>
          <div style="font-size:0.8rem; color:var(--color-text-muted); margin-top:0.2rem;">
            Ajuste de contexto operacional, preferências visuais e controle do motor Olympus.
          </div>
        </div>

        <!-- AMBIENTE OPERACIONAL (AGNÓSTICO) -->
        <div class="card-box">
          <div class="card-box-header">
            <div class="card-box-title">
              <span>🌐 Contexto de Ambiente Operacional</span>
            </div>
            <span class="badge-neutral" style="font-size:0.7rem; padding:0.1rem 0.4rem; border-radius:4px;">100% Agnóstico</span>
          </div>
          <div style="font-size:0.825rem; color:var(--color-text-muted); line-height:1.45;">
            O Antigravity OS não assume Staging nem Produção como padrão nativo. Selecione abaixo o contexto em que você deseja operar nesta sessão:
          </div>
          <div style="display:grid; grid-template-columns:repeat(2, 1fr); gap:0.75rem; margin-top:0.5rem;">
            <label class="quick-action-tile" style="cursor:pointer; border-color:${currentEnv === 'air-gapped' ? 'var(--color-brand-primary)' : 'var(--color-border)'}">
              <input type="radio" name="opt-env" value="air-gapped" ${currentEnv === 'air-gapped' ? 'checked' : ''} style="margin-right:0.5rem;" />
              <div>
                <div style="font-weight:700; font-size:0.85rem;">LOCAL / AIR-GAPPED (Padrão)</div>
                <div style="font-size:0.72rem; color:var(--color-text-muted);">Sem conexões externas ativas. Máxima segurança.</div>
              </div>
            </label>
            <label class="quick-action-tile" style="cursor:pointer; border-color:${currentEnv === 'none' ? 'var(--color-brand-primary)' : 'var(--color-border)'}">
              <input type="radio" name="opt-env" value="none" ${currentEnv === 'none' ? 'checked' : ''} style="margin-right:0.5rem;" />
              <div>
                <div style="font-weight:700; font-size:0.85rem;">NOT SELECTED</div>
                <div style="font-size:0.72rem; color:var(--color-text-muted);">Nenhum cluster associado à sessão.</div>
              </div>
            </label>
            <label class="quick-action-tile" style="cursor:pointer; border-color:${currentEnv === 'stg' ? 'var(--color-brand-primary)' : 'var(--color-border)'}">
              <input type="radio" name="opt-env" value="stg" ${currentEnv === 'stg' ? 'checked' : ''} style="margin-right:0.5rem;" />
              <div>
                <div style="font-weight:700; font-size:0.85rem;">STAGING</div>
                <div style="font-size:0.72rem; color:var(--color-text-muted);">Ambiente de homologação Lab Platform.</div>
              </div>
            </label>
            <label class="quick-action-tile" style="cursor:pointer; border-color:${currentEnv === 'prd' ? 'var(--color-brand-primary)' : 'var(--color-border)'}">
              <input type="radio" name="opt-env" value="prd" ${currentEnv === 'prd' ? 'checked' : ''} style="margin-right:0.5rem;" />
              <div>
                <div style="font-weight:700; font-size:0.85rem;">PRODUCTION</div>
                <div style="font-size:0.72rem; color:var(--color-text-muted);">Modo de vigilância e triagem em Produção.</div>
              </div>
            </label>
          </div>
        </div>

        <!-- TEMA VISUAL -->
        <div class="card-box">
          <div class="card-box-header">
            <div class="card-box-title">
              <span>🌓 Preferências de Tema Visual</span>
            </div>
            <span class="badge-neutral" style="font-size:0.7rem; padding:0.1rem 0.4rem; border-radius:4px;">PO-UI / Animalia</span>
          </div>
          <div style="display:flex; gap:1rem; align-items:center;">
            <button id="btn-set-dark" class="btn-po ${currentTheme === 'dark' ? 'btn-po-primary' : 'btn-po-secondary'}">
              🌙 Dark Mode (War Room)
            </button>
            <button id="btn-set-light" class="btn-po ${currentTheme === 'light' ? 'btn-po-primary' : 'btn-po-secondary'}">
              ☀️ Light Mode (PO-UI Padrão)
            </button>
          </div>
        </div>

        <!-- MANUTENÇÃO & HIGIENIZAÇÃO -->
        <div class="card-box">
          <div class="card-box-header">
            <div class="card-box-title">
              <span>🧹 Manutenção de Dados do Portal</span>
            </div>
          </div>
          <div style="display:flex; justify-content:space-between; align-items:center;">
            <div>
              <div style="font-weight:600; font-size:0.85rem; color:var(--color-text-main);">Limpar Histórico Local de Testes do Portal</div>
              <div style="font-size:0.72rem; color:var(--color-text-muted);">Limpa apenas o arquivo portal_chat_history.jsonl sem afetar o transcript mestre da IDE.</div>
            </div>
            <button id="btn-clear-portal-history" class="btn-po btn-po-danger" style="font-size:0.75rem;">
              🧹 Limpar Mensagens Locais
            </button>
          </div>
        </div>
      </div>
    `;

    this.bindEvents();
  }

  bindEvents() {
    this.container.querySelectorAll('input[name="opt-env"]').forEach(radio => {
      radio.addEventListener('change', (e) => {
        const val = e.target.value;
        store.setEnvironmentContext(val);
        // Atualiza o select do topo
        const topSel = document.querySelector('#select-env-context');
        if (topSel) topSel.value = val;
      });
    });

    this.container.querySelector('#btn-set-dark')?.addEventListener('click', () => {
      store.setTheme('dark');
    });

    this.container.querySelector('#btn-set-light')?.addEventListener('click', () => {
      store.setTheme('light');
    });

    this.container.querySelector('#btn-clear-portal-history')?.addEventListener('click', async () => {
      await fetch('/api/v1/chat/clear-portal', { method: 'POST' });
      await store.fetchChatStream();
      alert('Histórico local de testes do portal limpo com sucesso!');
    });
  }
}

