/**
 * command-console.js - Console Air-Gapped com Barreira de Segurança Tier-0
 * Garante que nenhuma operação mutante ou destrutiva seja executada automaticamente.
 */

import { store } from '../store.js?v=20261101_9';

export class CommandConsole {
  constructor(containerEl) {
    this.container = containerEl;
    this.render();

    store.subscribe((event, state) => {
      if (['COMMAND_STAGED', 'COMMAND_EXECUTED'].includes(event)) {
        this.updateState(state);
      }
    });
  }

  render() {
    this.container.innerHTML = `
      <div class="cockpit-console">
        <div id="console-guard-badge" class="console-guard-badge badge-neutral">
          [ ⚪ CONSOLE PRONTO ]
        </div>

        <div class="console-input-wrap">
          <span class="console-prompt-sym">sre@olympus:$</span>
          <input type="text" id="console-input" class="console-input" placeholder="Digite ou clique em '⚡ Estagiar' em qualquer comando do Zeus..." autocomplete="off" />
        </div>

        <div class="console-actions">
          <button id="btn-copy-cmd" class="btn-po btn-po-secondary" title="Copiar para área de transferência">
            📋 Copiar
          </button>
          <button id="btn-run-cmd" class="btn-po btn-po-primary" disabled>
            ⚡ Executar Read-Only
          </button>
          <button id="btn-clear-cmd" class="btn-po btn-po-secondary" title="Limpar console">
            ✖
          </button>
        </div>
      </div>

      <!-- MODAL DE SAÍDA DO TERMINAL -->
      <div id="terminal-modal" class="modal-overlay hidden">
        <div class="modal-card">
          <div class="modal-header">
            <div style="font-weight:700; font-family:var(--font-family-mono); font-size:0.9rem;">
              💻 Saída da Execução (Read-Only)
            </div>
            <button id="btn-close-terminal" class="btn-icon">✖</button>
          </div>
          <div class="modal-body">
            <pre id="terminal-output-text" style="font-family:var(--font-family-mono); font-size:0.8rem; color:#38bdf8; background:#030712; padding:1rem; border-radius:6px; overflow-x:auto; white-space:pre-wrap;"></pre>
          </div>
        </div>
      </div>
    `;

    this.inputEl = this.container.querySelector('#console-input');
    this.badgeEl = this.container.querySelector('#console-guard-badge');
    this.runBtn = this.container.querySelector('#btn-run-cmd');
    this.copyBtn = this.container.querySelector('#btn-copy-cmd');
    this.clearBtn = this.container.querySelector('#btn-clear-cmd');
    this.modalEl = this.container.querySelector('#terminal-modal');
    this.outputTextEl = this.container.querySelector('#terminal-output-text');
    this.closeModalBtn = this.container.querySelector('#btn-close-terminal');

    this.bindEvents();
  }

  bindEvents() {
    this.inputEl.addEventListener('input', (e) => {
      store.stageCommand(e.target.value);
    });

    this.copyBtn.addEventListener('click', () => {
      const val = this.inputEl.value.trim();
      if (val) {
        navigator.clipboard.writeText(val);
        this.copyBtn.textContent = '✅ Copiado!';
        setTimeout(() => { this.copyBtn.textContent = '📋 Copiar'; }, 2000);
      }
    });

    this.clearBtn.addEventListener('click', () => {
      this.inputEl.value = '';
      store.stageCommand('');
    });

    this.runBtn.addEventListener('click', async () => {
      const val = this.inputEl.value.trim();
      if (!val) return;

      this.runBtn.disabled = true;
      this.runBtn.textContent = '⏳ Executando...';

      const res = await store.executeReadOnlyCommand(val);
      this.runBtn.textContent = '⚡ Executar Read-Only';
      this.runBtn.disabled = false;

      // Exibe saída no modal
      this.outputTextEl.textContent = store.state.lastLogOutput || (res.success ? 'Executado com sucesso (sem saída).' : `Falha: ${res.error}`);
      this.modalEl.classList.remove('hidden');
    });

    this.closeModalBtn.addEventListener('click', () => {
      this.modalEl.classList.add('hidden');
    });
  }

  updateState(state) {
    if (this.inputEl.value !== state.stagedCommand) {
      this.inputEl.value = state.stagedCommand || '';
    }

    const cls = state.commandClassification;
    if (!cls || !state.stagedCommand) {
      this.badgeEl.className = 'console-guard-badge badge-neutral';
      this.badgeEl.textContent = '[ ⚪ CONSOLE PRONTO ]';
      this.runBtn.disabled = true;
      this.runBtn.className = 'btn-po btn-po-primary';
      this.runBtn.textContent = '⚡ Executar Read-Only';
      return;
    }

    this.badgeEl.className = `console-guard-badge ${cls.badge_class}`;
    this.badgeEl.textContent = cls.badge;

    if (cls.tier === 'TIER_0') {
      this.runBtn.disabled = true;
      this.runBtn.className = 'btn-po btn-po-danger';
      this.runBtn.textContent = '🔒 BLOQUEIO TIER-0';
      this.runBtn.title = 'Operação mutante/destrutiva. Execução direta terminantemente proibida pelo Kernel. Copie para rodar manualmente.';
    } else if (cls.allowed_auto_run) {
      this.runBtn.disabled = false;
      this.runBtn.className = 'btn-po btn-po-primary';
      this.runBtn.textContent = '⚡ Executar Read-Only';
      this.runBtn.title = 'Comando seguro para diagnóstico em tempo real.';
    } else {
      this.runBtn.disabled = true;
      this.runBtn.className = 'btn-po btn-po-secondary';
      this.runBtn.textContent = '⚠️ Requer Revisão';
      this.runBtn.title = cls.reason;
    }
  }
}

