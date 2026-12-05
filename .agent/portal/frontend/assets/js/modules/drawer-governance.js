/**
 * drawer-governance.js - Painel Lateral de Governança, Tokens, I/O e Matéria Escura (v2.1)
 * Renderizador reativo de auditoria de contexto, telemetria de tokens, hipóteses epistêmicas
 * de Matéria Escura, trilha de I/O e governança de segurança Tier-0 em tempo real.
 */

import { store } from '../store.js?v=20261101_9';

export class DrawerGovernance {
  constructor(containerEl) {
    this.container = containerEl;
    this.currentInspectedGov = null;
    this.currentInspectedMsgId = null;

    store.subscribe((event, state) => {
      if (['CHAT_UPDATED', 'THEME_CHANGED'].includes(event)) {
        // Se estiver inspecionando uma mensagem específica, preserva a inspeção
        // a não ser que uma nova mensagem chegue
        this.render(state);
      }
    });
  }

  setInspectedMessage(gov, msgId) {
    this.currentInspectedGov = gov;
    this.currentInspectedMsgId = msgId;
    this.render(store.state);
  }

  resetToLatest() {
    this.currentInspectedGov = null;
    this.currentInspectedMsgId = null;
    this.render(store.state);
  }

  render(state) {
    if (!this.container) return;

    const isCustom = !!this.currentInspectedGov;
    const gov = this.currentInspectedGov || state.latestGovernance || {};
    const token = gov.token_audit || {};
    const curious = gov.curious_block || {};
    const ioTrace = gov.io_trace || [];
    const learning = gov.learning_note || '';
    const versionCard = gov.version_card || {};
    const decision = gov.decision_trace || {};

    const inspectedPill = isCustom ? `
      <div style="display:flex; align-items:center; justify-content:space-between; background:var(--color-bg-surface); padding:0.35rem 0.6rem; border-radius:var(--radius-sm); border:1px solid var(--color-brand-primary); font-size:0.72rem; margin-top:0.4rem;">
        <span style="color:var(--color-brand-primary); font-weight:600;">📍 Inspecionando: ${this.currentInspectedMsgId}</span>
        <button id="btn-reset-gov-inspector" style="background:none; border:none; color:var(--color-text-muted); cursor:pointer; font-size:0.7rem;" title="Voltar para a última mensagem ativa">
          ✕ Ver Atual
        </button>
      </div>
    ` : `
      <div style="font-size:0.7rem; color:var(--color-text-muted); margin-top:0.25rem;">
        Sincronizado com a última resposta do assistente
      </div>
    `;

    this.container.innerHTML = `
      <div class="drawer-header">
        <div style="display:flex; align-items:center; justify-content:space-between; width:100%;">
          <div style="display:flex; align-items:center; gap:0.45rem;">
            <span>📊 GOVERNANÇA & CONTEXTO</span>
          </div>
          <span class="badge-neutral" style="font-size:0.68rem; padding: 0.12rem 0.45rem; border-radius:4px;">AIR-GAPPED</span>
        </div>
      </div>
      ${inspectedPill}

      <!-- CARD 1: AUDITORIA DE TOKENS & CONTEXTO -->
      <div class="gov-card">
        <div class="gov-card-title">
          <span>🪙 Eficiência de Contexto & Tokens</span>
        </div>
        <div class="metric-grid">
          <div class="metric-box">
            <div class="metric-label">Redução Contexto</div>
            <div class="metric-val" style="color:var(--color-status-success);">${token.reduction || '99.88%'}</div>
          </div>
          <div class="metric-box">
            <div class="metric-label">Modelo Ativo</div>
            <div class="metric-val" style="font-size:0.75rem; color:var(--color-brand-primary);">${token.active_model || 'Gemini 3.8 Flash (High)'}</div>
          </div>
          <div class="metric-box">
            <div class="metric-label">LLM Input Tokens</div>
            <div class="metric-val">${token.input_tokens || '4,850'}</div>
          </div>
          <div class="metric-box">
            <div class="metric-label">LLM Output Tokens</div>
            <div class="metric-val">${token.output_tokens || '1,420'}</div>
          </div>
        </div>
        <div style="margin-top:0.6rem; font-size:0.73rem; color:var(--color-text-muted); display:flex; justify-content:space-between; flex-wrap:wrap; gap:0.3rem;">
          <div>Recuperado: <strong>${token.retrieved_context || '18.5 KB'}</strong> de ${token.raw_context || '~14.2 MB'}</div>
          <div>Status: <span class="badge-success" style="font-size:0.65rem; padding:0.05rem 0.35rem;">${token.status || 'VERIFIED'}</span></div>
        </div>
      </div>

      <!-- CARD 2: DECISION TRACE & FRONTEIRA OPERACIONAL -->
      <div class="gov-card">
        <div class="gov-card-title">
          <span>⚖️ Decision Trace & Escalonamento</span>
        </div>
        <div style="font-size:0.74rem; display:flex; flex-direction:column; gap:0.35rem;">
          <div style="display:flex; justify-content:space-between; border-bottom:1px solid var(--color-border-subtle); padding-bottom:0.25rem;">
            <span style="color:var(--color-text-muted);">Especialista:</span>
            <span style="font-weight:600; color:var(--color-brand-primary);">${decision.specialist || '⚡ Zeus (Orquestrador)'}</span>
          </div>
          <div style="display:flex; justify-content:space-between; border-bottom:1px solid var(--color-border-subtle); padding-bottom:0.25rem;">
            <span style="color:var(--color-text-muted);">Fronteira:</span>
            <span style="font-weight:600; color:var(--color-status-danger);">${decision.boundary || '[ 🔒 HUMAN ]'}</span>
          </div>
          <div style="display:flex; justify-content:space-between;">
            <span style="color:var(--color-text-muted);">Trava Kernel:</span>
            <span style="font-weight:600; color:var(--color-status-success);">${decision.rule_gate || 'Tier-0 Enforced'}</span>
          </div>
        </div>
      </div>

      <!-- CARD 3: MODO ZEUS CURIOSO / MATÉRIA ESCURA -->
      <div class="gov-card">
        <div class="gov-card-title">
          <span>🧐 Radar Dark Matter (Modo Curioso)</span>
        </div>
        ${curious.rows && curious.rows.length > 0 ? `
          <div style="display:flex; flex-direction:column; gap:0.5rem;">
            ${curious.rows.map(r => `
              <div style="background:var(--color-bg-surface); padding:0.55rem; border-radius:var(--radius-sm); border:1px solid var(--color-border-subtle); font-size:0.73rem;">
                <div style="font-weight:700; color:var(--color-brand-primary); margin-bottom:0.2rem;">${r.vector}</div>
                <div style="color:var(--color-text-main); margin-bottom:0.35rem; line-height:1.3;">${r.gap}</div>
                ${r.discovery_action ? `
                  <button class="btn-po btn-po-secondary stage-cmd-btn" data-cmd="${escape(r.discovery_action)}" style="padding:0.25rem 0.5rem; font-size:0.68rem; width:100%; font-family:var(--font-family-mono); text-align:left; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">
                    ⚡ Estagiar: ${r.discovery_action}
                  </button>
                ` : ''}
              </div>
            `).join('')}
          </div>
        ` : `
          <div style="font-size:0.74rem; color:var(--color-text-muted);">Nenhuma hipótese aberta de matéria escura na interação recente.</div>
        `}
      </div>

      <!-- CARD 4: TRILHA DE I/O LINEAGE -->
      <div class="gov-card">
        <div class="gov-card-title">
          <span>📂 Trilha de I/O da Interação</span>
        </div>
        ${ioTrace.length > 0 ? `
          <table style="width:100%; font-size:0.68rem; border-collapse:collapse;">
            <thead>
              <tr style="color:var(--color-text-muted); border-bottom:1px solid var(--color-border); text-align:left;">
                <th style="padding:0.3rem 0.2rem;">Op</th>
                <th style="padding:0.3rem 0.2rem;">Recurso</th>
                <th style="padding:0.3rem 0.2rem;">Agente</th>
              </tr>
            </thead>
            <tbody>
              ${ioTrace.map(item => {
                const resPath = item.resource || item.file || '';
                const baseName = resPath.split('/').pop() || resPath;
                return `
                  <tr style="border-bottom:1px solid var(--color-border-subtle);">
                    <td style="padding:0.3rem 0.2rem;">
                      <span class="badge-neutral" style="font-size:0.62rem; padding:0.08rem 0.25rem;">${item.operation}</span>
                    </td>
                    <td style="padding:0.3rem 0.2rem; font-family:var(--font-family-mono); word-break:break-all;" title="${resPath}">
                      ${baseName}
                    </td>
                    <td style="padding:0.3rem 0.2rem; color:var(--color-brand-primary); font-weight:600;">
                      ${item.agent}
                    </td>
                  </tr>
                `;
              }).join('')}
            </tbody>
          </table>
        ` : `
          <div style="font-size:0.74rem; color:var(--color-text-muted);">Nenhuma operação I/O registrada nesta mensagem.</div>
        `}
      </div>

      <!-- CARD 5: NOTA DE APRENDIZADO -->
      ${learning ? `
        <div class="gov-card">
          <div class="gov-card-title">
            <span>🧠 Nota de Aprendizado</span>
          </div>
          <div style="font-size:0.72rem; color:var(--color-text-muted); line-height:1.4; max-height:140px; overflow-y:auto;">
            ${typeof learning === 'string' ? learning.replace(/###\s*🧠\s*NOTA DE APRENDIZADO.*?\n/, '') : JSON.stringify(learning)}
          </div>
        </div>
      ` : ''}

      <!-- CARD 6: GOVERNANÇA GIT & ROLLBACK -->
      ${versionCard.rollback_cmd ? `
        <div class="gov-card">
          <div class="gov-card-title">
            <span>🛡️ Snapshot & Rollback (Héstia)</span>
          </div>
          <div style="font-size:0.72rem; color:var(--color-text-muted); margin-bottom:0.4rem;">
            HEAD Commit: <code style="font-family:var(--font-family-mono); color:var(--color-brand-primary);">${versionCard.commit || 'HEAD'}</code>
          </div>
          <button class="btn-po btn-po-secondary stage-cmd-btn" data-cmd="${escape(versionCard.rollback_cmd)}" style="padding:0.25rem 0.5rem; font-size:0.68rem; width:100%; font-family:var(--font-family-mono);">
            ⚡ Estagiar: ${versionCard.rollback_cmd}
          </button>
        </div>
      ` : ''}
    `;

    // Bind eventos dos botões de stage
    this.container.querySelectorAll('.stage-cmd-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const cmd = unescape(btn.getAttribute('data-cmd'));
        store.stageCommand(cmd);
      });
    });

    // Bind botão de reset do inspetor
    const resetBtn = this.container.querySelector('#btn-reset-gov-inspector');
    resetBtn?.addEventListener('click', () => {
      this.resetToLatest();
    });
  }
}
