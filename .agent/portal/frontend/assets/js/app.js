/**
 * app.js - Orquestrador Principal do Olympus 2.0 — Unified Agent Operations Cockpit
 */

import { store } from './store.js?v=20261101_9';
import { CommandConsole } from './modules/command-console.js?v=20261101_9';

// 11 Módulos da Arquitetura Olympus 2.0
import { TabOverview } from './modules/tab-overview.js?v=20261101_9';
import { TabRuntime } from './modules/tab-runtime.js?v=20261101_9';
import { TabChat } from './modules/tab-chat.js?v=20261101_9';
import { TabIncidents } from './modules/tab-incidents.js?v=20261101_9';
import { TabWorkflows } from './modules/tab-workflows.js?v=20261101_9';
import { TabTelemetry } from './modules/tab-telemetry.js?v=20261101_9';
import { TabCmdb } from './modules/tab-cmdb.js?v=20261101_9';
import { TabGovernance } from './modules/tab-governance.js?v=20261101_9';
import { TabJournal } from './modules/tab-journal.js?v=20261101_9';
import { TabGit } from './modules/tab-git.js?v=20261101_9';
import { TabSettings } from './modules/tab-settings.js?v=20261101_9';

class OlympusApp {
  constructor() {
    this.stageEl = document.getElementById('cockpit-stage');
    this.consoleEl = document.getElementById('cockpit-console-container');
    
    // Console Air-Gapped com barreira Tier-0
    this.console = new CommandConsole(this.consoleEl);

    // Registro dos 11 módulos funcionais
    this.tabInstances = {
      overview: new TabOverview(this.stageEl),
      runtime: new TabRuntime(this.stageEl),
      chat: new TabChat(this.stageEl),
      incidents: new TabIncidents(this.stageEl),
      workflows: new TabWorkflows(this.stageEl),
      telemetry: new TabTelemetry(this.stageEl),
      cmdb: new TabCmdb(this.stageEl),
      governance: new TabGovernance(this.stageEl),
      journal: new TabJournal(this.stageEl),
      git: new TabGit(this.stageEl),
      settings: new TabSettings(this.stageEl)
    };

    // Disponibiliza store para depuração limpa
    this.store = store;

    this.init();
  }

  async init() {
    // 1. Aplica tema e contexto de ambiente
    document.documentElement.setAttribute('data-theme', store.state.theme);
    const envSelect = document.getElementById('select-env-context');
    if (envSelect) {
      envSelect.value = store.state.environmentContext || 'air-gapped';
      envSelect.addEventListener('change', (e) => {
        store.setEnvironmentContext(e.target.value);
      });
    }

    // 2. Bind navegação da sidebar
    document.querySelectorAll('.nav-item').forEach(item => {
      item.addEventListener('click', () => {
        const tab = item.getAttribute('data-tab');
        store.setTab(tab);
      });
    });

    // 3. Atualiza destaque da sidebar quando a aba mudar
    store.subscribe((event, state) => {
      if (event === 'TAB_CHANGED') {
        document.querySelectorAll('.nav-item').forEach(n => {
          if (n.getAttribute('data-tab') === state.activeTab) {
            n.classList.add('active');
          } else {
            n.classList.remove('active');
          }
        });
        if (this.tabInstances[state.activeTab]) {
          this.tabInstances[state.activeTab].render(state);
        }
      }
      if (event === 'ENV_CHANGED' && envSelect) {
        envSelect.value = state.environmentContext;
      }
    });

    // 4. Bind alternância de tema
    document.getElementById('btn-theme-toggle')?.addEventListener('click', () => {
      const nextTheme = store.state.theme === 'dark' ? 'light' : 'dark';
      store.setTheme(nextTheme);
    });

    // 5. Carregamento inicial em paralelo de todos os dados reais do Antigravity OS
    await Promise.all([
      store.fetchOverview(),
      store.fetchAgentsRuntime(),
      store.fetchWorkflows(),
      store.fetchPolicies(),
      store.fetchTelemetryProviders(),
      store.fetchIncidents(),
      store.fetchGitOverview(),
      store.fetchCmdbPeople(),
      store.fetchCmdbComponents(),
      store.fetchJournals(),
      store.fetchChatStream()
    ]);

    // 6. Renderiza a aba inicial: OVERVIEW EXECUTIVO
    this.tabInstances.overview.render(store.state);

    // 7. Polling contínuo de segundo plano (5s) para dados vivos sem reflow destrutivo
    setInterval(() => {
      store.fetchOverview();
      store.fetchTelemetryProviders();
      if (!this.tabInstances.chat?.isSending) {
        store.fetchChatStream();
      }
    }, 5000);
  }
}

document.addEventListener('DOMContentLoaded', () => {
  window.olympusApp = new OlympusApp();
});
