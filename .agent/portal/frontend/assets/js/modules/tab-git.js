/**
 * tab-git.js - Inspetor de Git, Repositórios & Diff Visual
 */

import { store } from '../store.js?v=20261101_9';

export class TabGit {
  constructor(containerEl) {
    this.container = containerEl;
    store.subscribe((event, state) => {
      if (['GIT_UPDATED', 'TAB_CHANGED'].includes(event) && state.activeTab === 'git') {
        this.render(state);
      }
    });
  }

  render(state) {
    const git = state.gitOverview || { branch: 'main', commit_hash: '---', changed_files: [], recent_commits: [] };

    this.container.innerHTML = `
      <div style="max-width: 950px; margin: 0 auto; display:flex; flex-direction:column; gap:1.5rem;">
        <div style="display:flex; align-items:center; justify-content:space-between; padding-bottom:0.75rem; border-bottom:1px solid var(--color-border);">
          <div>
            <h2 style="font-size:1.25rem; font-weight:700;">🔀 Git & Repositórios (Inspeção Visual)</h2>
            <div style="font-size:0.8rem; color:var(--color-text-muted);">
              Branch: <strong>${git.branch}</strong> · Commit: <code>${git.commit_hash}</code>
            </div>
          </div>
          <button id="btn-refresh-git" class="btn-po btn-po-secondary">🔄 Atualizar Status</button>
        </div>

        <!-- OVERVIEW CARDS -->
        <div class="metric-grid" style="grid-template-columns: repeat(3, 1fr);">
          <div class="metric-box">
            <div class="metric-label">Branch Ativa</div>
            <div class="metric-val" style="color:var(--color-brand-primary);">${git.branch}</div>
          </div>
          <div class="metric-box">
            <div class="metric-label">Hash HEAD</div>
            <div class="metric-val" style="font-family:var(--font-family-mono); font-size:0.9rem;">${git.commit_hash}</div>
          </div>
          <div class="metric-box">
            <div class="metric-label">Arquivos Modificados</div>
            <div class="metric-val" style="color:${git.total_changed > 0 ? 'var(--color-status-warning)' : 'var(--color-status-success)'};">
              ${git.total_changed || 0}
            </div>
          </div>
        </div>

        <!-- CHANGED FILES -->
        <div class="gov-card">
          <div class="gov-card-title">
            <span>📝 Arquivos com Alterações Pendentes</span>
          </div>
          ${git.changed_files && git.changed_files.length > 0 ? `
            <div style="display:flex; flex-direction:column; gap:0.4rem;">
              ${git.changed_files.map(f => `
                <div style="display:flex; align-items:center; justify-content:space-between; padding:0.4rem 0.6rem; background:var(--color-bg-surface); border-radius:4px; font-size:0.8rem;">
                  <div style="display:flex; align-items:center; gap:0.5rem;">
                    <span class="badge-neutral" style="font-family:var(--font-family-mono); padding:0.1rem 0.35rem; font-size:0.7rem;">${f.state}</span>
                    <span style="font-family:var(--font-family-mono);">${f.path}</span>
                  </div>
                  <button class="btn-po btn-po-secondary btn-view-diff" data-path="${f.path}" style="padding:0.2rem 0.6rem; font-size:0.75rem;">
                    📄 Ver Diff
                  </button>
                </div>
              `).join('')}
            </div>
          ` : `
            <div style="color:var(--color-text-muted); font-size:0.85rem;">Working tree limpa. Nenhuma alteração pendente.</div>
          `}
        </div>

        <!-- RECENT COMMITS -->
        <div class="gov-card">
          <div class="gov-card-title">
            <span>📜 Histórico Recente de Commits</span>
          </div>
          <div style="display:flex; flex-direction:column; gap:0.5rem;">
            ${(git.recent_commits || []).map(c => `
              <div style="display:flex; align-items:center; justify-content:space-between; padding:0.4rem 0.6rem; background:var(--color-bg-surface); border-radius:4px; font-size:0.8rem;">
                <div style="display:flex; align-items:center; gap:0.6rem;">
                  <code style="color:var(--color-brand-primary); font-weight:700;">${c.hash}</code>
                  <span>${c.message}</span>
                </div>
                <div style="color:var(--color-text-subtle); font-size:0.75rem;">${c.time}</div>
              </div>
            `).join('')}
          </div>
        </div>
      </div>

      <!-- MODAL DE DIFF -->
      <div id="diff-modal" class="modal-overlay hidden">
        <div class="modal-card">
          <div class="modal-header">
            <h3 id="diff-modal-title" style="font-size:0.95rem; font-weight:700; font-family:var(--font-family-mono);">Diff</h3>
            <button id="btn-close-diff" class="btn-icon">✖</button>
          </div>
          <div class="modal-body">
            <pre id="diff-content" style="background:#030712; color:#38bdf8; font-family:var(--font-family-mono); font-size:0.75rem; padding:1rem; border-radius:6px; overflow-x:auto; white-space:pre-wrap;"></pre>
          </div>
        </div>
      </div>
    `;

    // Eventos
    this.container.querySelector('#btn-refresh-git')?.addEventListener('click', () => {
      store.fetchGitOverview();
    });

    const diffModal = this.container.querySelector('#diff-modal');
    const diffTitle = this.container.querySelector('#diff-modal-title');
    const diffContent = this.container.querySelector('#diff-content');
    const closeDiff = this.container.querySelector('#btn-close-diff');

    closeDiff?.addEventListener('click', () => diffModal.classList.add('hidden'));

    this.container.querySelectorAll('.btn-view-diff').forEach(btn => {
      btn.addEventListener('click', async () => {
        const path = btn.getAttribute('data-path');
        diffTitle.textContent = `git diff: ${path}`;
        diffContent.textContent = 'Carregando diff...';
        diffModal.classList.remove('hidden');

        try {
          const res = await fetch(`/api/v1/git/diff?path=${encodeURIComponent(path)}`);
          const data = await res.json();
          diffContent.textContent = data.diff || 'Nenhuma diferença encontrada.';
        } catch (e) {
          diffContent.textContent = `Erro ao carregar diff: ${e.message}`;
        }
      });
    });
  }
}

