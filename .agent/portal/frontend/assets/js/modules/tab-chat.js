/**
 * tab-chat.js - Visualizador de Histórico de Conversas & Painel de Governança (v2.3)
 * Modo Histórico Operacional: Exibe a íntegra das mensagens trocadas na IDE em Markdown rico,
 * permitindo inspeção de comandos, blocos de código com [⚡ Estagiar] e painel lateral
 * de Governança, Tokens, Matéria Escura e Lineage Trace em tempo real.
 */

import { store } from '../store.js?v=20261101_9';
import { DrawerGovernance } from './drawer-governance.js?v=20261101_9';

export class TabChat {
  constructor(containerEl) {
    this.container = containerEl;
    this.isShellRendered = false;
    this.lastMessagesSignature = '';
    this.lastHighlightedId = null;
    this.drawerGovernance = null;

    store.subscribe((event, state) => {
      if (state.activeTab === 'chat') {
        if (event === 'TAB_CHANGED') {
          this.renderFull(state);
        } else if (event === 'CHAT_UPDATED') {
          this.updateMessagesOnly(state, false);
        }
      }
    });
  }

  render(state) {
    this.renderFull(state);
  }

  renderFull(state) {
    this.container.innerHTML = `
      <div class="chat-unified-container">
        <!-- COLUNA PRINCIPAL: FLUXO DE CONVERSA (HISTÓRICO) -->
        <div class="chat-main-pane">
          <!-- Header Fixo da Conversa -->
          <div class="chat-top-bar">
            <div>
              <div style="display:flex; align-items:center; gap:0.6rem;">
                <h2 style="font-size:1.1rem; font-weight:700;">📜 Histórico de Conversas & Governança</h2>
                <span class="badge-success" style="font-size:0.7rem; padding:0.1rem 0.45rem; border-radius:999px;">
                  🌉 Sincronizado com IDE
                </span>
              </div>
              <div style="font-size:0.74rem; color:var(--color-text-muted); margin-top:0.15rem;">
                Sessão Ativa: <code style="font-family:var(--font-family-mono); color:var(--color-brand-primary);">${state.currentConvId || 'Ativa'}</code>
              </div>
            </div>
            <div style="display:flex; align-items:center; gap:0.5rem;">
              <button id="btn-refresh-chat" class="btn-po btn-po-secondary" style="font-size:0.72rem; padding:0.35rem 0.65rem;">
                🔄 Atualizar Histórico
              </button>
            </div>
          </div>

          <!-- Viewport Dedicado de Mensagens (Scrollable) -->
          <div id="chat-messages-stream" class="chat-messages-viewport">
            <!-- Conteúdo injetado por updateMessagesOnly -->
          </div>

          <!-- FOOTER INFORMATIVO DO VISUALIZADOR DE HISTÓRICO -->
          <div class="chat-viewer-footer">
            <div style="display:flex; align-items:center; gap:0.5rem;">
              <span class="tunnel-dot online"></span>
              <span style="font-size:0.74rem; color:var(--color-text-muted);">
                <strong>Modo Histórico Operacional:</strong> Leitura e auditoria em tempo real das mensagens trocadas na IDE.
              </span>
            </div>
            <div style="font-size:0.72rem; color:var(--color-brand-primary);">
              💡 Para enviar novas instruções ou diagnósticos, utilize o chat mestre da IDE Antigravity.
            </div>
          </div>
        </div>

        <!-- COLUNA LATERAL CONTEXTUAL: GOVERNANÇA, TOKENS & MATÉRIA ESCURA -->
        <div id="chat-context-drawer-panel" class="chat-context-drawer">
          <!-- Renderizado por DrawerGovernance -->
        </div>
      </div>
    `;

    // Instancia o painel lateral de governança na coluna direita
    const drawerContainer = this.container.querySelector('#chat-context-drawer-panel');
    if (drawerContainer) {
      this.drawerGovernance = new DrawerGovernance(drawerContainer);
      this.drawerGovernance.render(state);
    }

    this.bindStudioEvents();
    this.isShellRendered = true;
    this.updateMessagesOnly(state, true);
  }

  updateMessagesOnly(state, force = false) {
    const streamContainer = this.container.querySelector('#chat-messages-stream');
    if (!streamContainer) {
      this.renderFull(state);
      return;
    }

    const chatData = state.chatData || { messages: [] };
    const messages = (chatData.messages || []).filter(m => {
      const txt = (m.clean_content || m.content || '').trim();
      return txt.length > 0;
    });

    // Assinatura única da lista de mensagens
    const lastMsg = messages[messages.length - 1];
    const signature = `${messages.length}_${lastMsg?.id || ''}_${lastMsg?.timestamp || ''}`;
    if (!force && signature === this.lastMessagesSignature) {
      return; // Zero mutação no DOM se nada mudou
    }
    this.lastMessagesSignature = signature;

    if (messages.length === 0) {
      streamContainer.innerHTML = `
        <div style="text-align:center; padding:3rem 1rem; color:var(--color-text-muted);">
          <div style="font-size:2.5rem; margin-bottom:1rem;">📜</div>
          <h3>Nenhuma mensagem sincronizada nesta sessão</h3>
          <p style="font-size:0.85rem; margin-top:0.5rem;">Inicie uma interação na IDE Antigravity para visualizar o histórico e a telemetria aqui.</p>
        </div>
      `;
      return;
    }

    const messagesHtml = messages.map((msg, idx) => {
      const isUser = msg.role === 'user';
      const isPortal = msg.origin === 'PORTAL';
      const author = msg.author || (isUser ? '👤 Marcelo Breda' : '⚡ Zeus (Orquestrador Supremo)');
      const cleanContent = isUser ? (msg.content || '') : (msg.clean_content || msg.content || '');

      let timeBadge = '';
      if (msg.timestamp) {
        try {
          const dt = new Date(msg.timestamp);
          const timeStr = isNaN(dt.getTime()) ? msg.timestamp : dt.toLocaleTimeString('pt-BR');
          timeBadge = `<span>🕒 ${timeStr}</span>`;
        } catch (e) {
          timeBadge = '';
        }
      }

      const originBadge = isPortal
        ? '<span class="badge-zeus" style="padding:0.08rem 0.4rem; border-radius:4px; font-size:0.65rem;">🌐 Portal Web</span>'
        : '<span class="badge-neutral" style="padding:0.08rem 0.4rem; border-radius:4px; font-size:0.65rem;">💻 IDE Antigravity</span>';

      const inspectGovBtn = (!isUser && msg.governance) ? `
        <button class="btn-inspect-msg" data-msg-idx="${idx}" title="Inspecionar tokens, matéria escura e I/O desta resposta no painel lateral" style="background:none; border:1px solid var(--color-border); color:var(--color-text-muted); border-radius:4px; font-size:0.65rem; padding:0.1rem 0.4rem; cursor:pointer; margin-left:0.4rem;">
          📊 Inspecionar
        </button>
      ` : '';

      const formatted = this.formatMarkdown(cleanContent);

      return `
        <div class="chat-message" data-msg-id="${msg.id || idx}">
          <div class="chat-bubble ${isUser ? 'user' : ''} ${isPortal ? 'portal-origin' : ''}">
            <div class="chat-author" style="justify-content: space-between; flex-wrap: wrap;">
              <div style="display:flex; align-items:center; gap:0.45rem;">
                <span>${author}</span>
                ${originBadge}
                ${inspectGovBtn}
              </div>
              <div style="font-size:0.72rem; font-weight:normal; color:var(--color-text-subtle);">
                ${timeBadge}
              </div>
            </div>
            <div class="chat-content">
              ${formatted}
            </div>
          </div>
        </div>
      `;
    }).join('');

    streamContainer.innerHTML = messagesHtml;
    this.bindMessageButtons(streamContainer, messages);
    this.scrollToBottom();

    // Atualiza a gaveta lateral para refletir a última governança disponível
    if (this.drawerGovernance && !this.drawerGovernance.currentInspectedGov) {
      this.drawerGovernance.render(state);
    }
  }

  scrollToBottom() {
    requestAnimationFrame(() => {
      const streamContainer = this.container.querySelector('#chat-messages-stream');
      if (streamContainer) {
        streamContainer.scrollTop = streamContainer.scrollHeight;
      }
    });
  }

  bindStudioEvents() {
    const refreshBtn = this.container.querySelector('#btn-refresh-chat');
    refreshBtn?.addEventListener('click', async () => {
      refreshBtn.textContent = '⏳...';
      await store.fetchChatStream();
      this.updateMessagesOnly(store.state, true);
      this.drawerGovernance?.render(store.state);
      refreshBtn.textContent = '🔄 Atualizar Histórico';
    });
  }

  bindMessageButtons(container, messages = []) {
    // 1. Botões de estagiar comando
    container.querySelectorAll('.stage-cmd-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const cmd = unescape(btn.getAttribute('data-cmd'));
        store.stageCommand(cmd);
      });
    });

    // 2. Botões de copiar comando
    container.querySelectorAll('.copy-cmd-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const cmd = unescape(btn.getAttribute('data-cmd'));
        navigator.clipboard.writeText(cmd).then(() => {
          const orig = btn.textContent;
          btn.textContent = '✅ Copiado';
          setTimeout(() => { btn.textContent = orig; }, 1500);
        });
      });
    });

    // 3. Botões de inspecionar governança de mensagem específica
    container.querySelectorAll('.btn-inspect-msg').forEach(btn => {
      btn.addEventListener('click', () => {
        const idx = parseInt(btn.getAttribute('data-msg-idx'), 10);
        const targetMsg = messages[idx];
        if (targetMsg && targetMsg.governance && this.drawerGovernance) {
          this.drawerGovernance.setInspectedMessage(targetMsg.governance, targetMsg.id || `#${idx}`);
        }
      });
    });
  }

  escapeHtml(str) {
    if (!str) return '';
    return str
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  }

  formatMarkdown(content) {
    if (!content) return '';

    let html = content;
    const tokens = [];

    // 1. Isola blocos de código (```lang ... ```)
    html = html.replace(/```([a-zA-Z0-9_-]*)\n([\s\S]*?)```/g, (match, lang, code) => {
      const trimmed = code.trim();
      const escapedCmd = escape(trimmed);
      const isSingleLine = !trimmed.includes('\n');
      const canStage = ['bash', 'sh', 'shell', 'promql'].includes((lang || '').toLowerCase()) || isSingleLine;

      const blockHtml = `
        <div class="code-block-wrapper">
          <div class="code-header">
            <span class="code-lang">${lang || 'text'}</span>
            <div class="code-actions">
              ${canStage ? `<button class="btn-po btn-po-secondary stage-cmd-btn" data-cmd="${escapedCmd}" title="Carregar no Console Air-Gapped">⚡ Estagiar</button>` : ''}
              <button class="btn-po btn-po-secondary copy-cmd-btn" data-cmd="${escapedCmd}">📋</button>
            </div>
          </div>
          <pre class="code-body"><code>${this.escapeHtml(trimmed)}</code></pre>
        </div>
      `;
      const token = `@@TOKEN_BLOCK_${tokens.length}@@`;
      tokens.push(blockHtml);
      return token;
    });

    // 2. Isola inline code (`...`)
    html = html.replace(/`([^`\n]+)`/g, (match, code) => {
      const token = `@@TOKEN_BLOCK_${tokens.length}@@`;
      tokens.push(`<code class="inline-code">${this.escapeHtml(code)}</code>`);
      return token;
    });

    // 3. ESCAPA HTML NO RESTANTE DO TEXTO
    html = this.escapeHtml(html);

    // 4. Renderiza Tabelas Markdown
    html = this.parseMarkdownTables(html);

    // 5. Renderiza GitHub Alerts (> [!TIP], > [!WARNING], > [!IMPORTANT], > [!NOTE])
    html = html.replace(
      /(?:^|\n)&gt;\s*\[!(TIP|WARNING|IMPORTANT|NOTE)\]\s*\n((?:&gt;.*(?:\n|$))+)/gi,
      (match, type, bodyLines) => {
        const cleanBody = bodyLines
          .split('\n')
          .map(l => l.replace(/^&gt;\s?/, ''))
          .join('<br/>')
          .trim();
        const lower = type.toLowerCase();
        const icons = { tip: '💡 DICA', warning: '⚠️ ATENÇÃO', important: '🟣 IMPORTANTE', note: 'ℹ️ NOTA' };
        return `<div class="gh-alert gh-alert-${lower}"><strong>${icons[lower] || type.toUpperCase()}:</strong><br/>${cleanBody}</div>`;
      }
    );

    // 6. Blockquotes simples (&gt; **SUBTÍTULO**)
    html = html.replace(/^&gt;\s*(.*$)/gim, '<div style="border-left:3px solid var(--color-brand-primary); padding-left:0.75rem; margin:0.4rem 0; color:var(--color-text-muted);">$1</div>');

    // 7. Cabeçalhos
    html = html.replace(/^### (.*$)/gim, '<h3 style="margin:0.9rem 0 0.4rem 0; font-size:0.98rem; color:var(--color-text-main);">$1</h3>');
    html = html.replace(/^## (.*$)/gim, '<h2 style="margin:1rem 0 0.5rem 0; font-size:1.08rem; color:var(--color-text-main);">$1</h2>');
    html = html.replace(/^# (.*$)/gim, '<h1 style="margin:0.4rem 0 0.5rem 0; font-size:1.2rem; color:var(--color-brand-primary);">$1</h1>');

    // 8. Badges Dimensionais Antigravity OS
    html = html.replace(/\[\s*🟢\s*([^\]]+?)\s*\]/g, '<span class="badge-success" style="padding:0.12rem 0.45rem; border-radius:4px; font-size:0.74rem; font-weight:700;">🟢 $1</span>');
    html = html.replace(/\[\s*🛡️\s*([^\]]+?)\s*\]/g, '<span class="badge-warning" style="padding:0.12rem 0.45rem; border-radius:4px; font-size:0.74rem; font-weight:700;">🛡️ $1</span>');
    html = html.replace(/\[\s*🔒\s*([^\]]+?)\s*\]/g, '<span class="badge-danger" style="padding:0.12rem 0.45rem; border-radius:4px; font-size:0.74rem; font-weight:700;">🔒 $1</span>');
    html = html.replace(/\[\s*⚪\s*([^\]]+?)\s*\]/g, '<span class="badge-neutral" style="padding:0.12rem 0.45rem; border-radius:4px; font-size:0.74rem; font-weight:700;">⚪ $1</span>');

    // 9. Negrito e Itálico
    html = html.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    html = html.replace(/\*(.*?)\*/g, '<em>$1</em>');

    // 10. Listas (- item)
    html = html.replace(/^- (.*$)/gim, '<div style="padding-left:0.85rem; margin:0.2rem 0;">• $1</div>');

    // 11. Quebras de linha
    html = html.replace(/\n\n+/g, '<div style="height:0.65rem;"></div>');
    html = html.replace(/\n/g, '<br/>');

    // 12. Restaura tokens seguros
    tokens.forEach((tk, idx) => {
      html = html.replace(`@@TOKEN_BLOCK_${idx}@@`, tk);
    });

    return html;
  }

  parseMarkdownTables(text) {
    const lines = text.split('\n');
    const out = [];
    let i = 0;

    while (i < lines.length) {
      const line = lines[i].trim();
      const nextLine = (lines[i + 1] || '').trim();

      if (line.startsWith('|') && line.endsWith('|') && nextLine.startsWith('|') && nextLine.includes('---')) {
        const headers = line.split('|').slice(1, -1).map(h => h.trim());
        i += 2;
        const rows = [];
        while (i < lines.length && lines[i].trim().startsWith('|') && lines[i].trim().endsWith('|')) {
          const cols = lines[i].trim().split('|').slice(1, -1).map(c => c.trim());
          rows.push(cols);
          i++;
        }

        const thead = `<thead><tr>${headers.map(h => `<th>${h}</th>`).join('')}</tr></thead>`;
        const tbody = `<tbody>${rows.map(r => `<tr>${r.map(c => `<td>${c}</td>`).join('')}</tr>`).join('')}</tbody>`;
        out.push(`<div class="markdown-table-wrapper"><table class="markdown-table">${thead}${tbody}</table></div>`);
      } else {
        out.push(lines[i]);
        i++;
      }
    }

    return out.join('\n');
  }
}
