/**
 * store.js - Antigravity OS Olympus Web Cockpit Reactive Store
 * Gerenciamento de estado global reativo e sincronização com backend REST/SSE.
 */

class CockpitStore {
  constructor() {
    this.state = {
      activeTab: 'overview',
      theme: localStorage.getItem('olympus_theme') || 'dark',
      environmentContext: localStorage.getItem('olympus_env') || 'air-gapped',
      overviewData: null,
      agentsRuntime: [],
      workflowsList: [],
      policiesList: [],
      telemetryProviders: [],
      currentConvId: null,
      chatData: { active: false, messages: [] },
      latestGovernance: {
        token_audit: null,
        curious_block: null,
        version_card: null,
        io_trace: [],
        learning_note: null
      },
      tunnels: {},
      clusterData: null,
      incidents: [],
      gitOverview: null,
      cmdbPeople: [],
      cmdbComponents: [],
      journals: [],
      chatsCatalog: [],
      stagedCommand: '',
      commandClassification: null,
      lastLogOutput: ''
    };

    this.listeners = [];
  }

  subscribe(listener) {
    this.listeners.push(listener);
    return () => {
      this.listeners = this.listeners.filter(l => l !== listener);
    };
  }

  notify(event) {
    this.listeners.forEach(fn => fn(event, this.state));
  }

  setTab(tabName) {
    this.state.activeTab = tabName;
    this.notify('TAB_CHANGED');
  }

  setTheme(theme) {
    this.state.theme = theme;
    localStorage.setItem('olympus_theme', theme);
    document.documentElement.setAttribute('data-theme', theme);
    this.notify('THEME_CHANGED');
  }

  setEnvironmentContext(env) {
    this.state.environmentContext = env;
    localStorage.setItem('olympus_env', env);
    this.notify('ENV_CHANGED');
  }

  // --- API CALLS ---

  async fetchOverview() {
    try {
      const res = await fetch('/api/v1/overview');
      if (res.ok) {
        this.state.overviewData = await res.json();
        this.notify('OVERVIEW_UPDATED');
      }
    } catch (e) {
      console.error('Erro buscando overview:', e);
    }
  }

  async fetchAgentsRuntime() {
    try {
      const res = await fetch('/api/v1/agents/runtime');
      if (res.ok) {
        this.state.agentsRuntime = await res.json();
        this.notify('AGENTS_UPDATED');
      }
    } catch (e) {
      console.error('Erro buscando runtime de agentes:', e);
    }
  }

  async fetchWorkflows() {
    try {
      const res = await fetch('/api/v1/workflows');
      if (res.ok) {
        this.state.workflowsList = await res.json();
        this.notify('WORKFLOWS_UPDATED');
      }
    } catch (e) {
      console.error('Erro buscando workflows:', e);
    }
  }

  async fetchPolicies() {
    try {
      const res = await fetch('/api/v1/policies');
      if (res.ok) {
        this.state.policiesList = await res.json();
        this.notify('POLICIES_UPDATED');
      }
    } catch (e) {
      console.error('Erro buscando policies:', e);
    }
  }

  async fetchTelemetryProviders() {
    try {
      const res = await fetch('/api/v1/telemetry/providers');
      if (res.ok) {
        this.state.telemetryProviders = await res.json();
        this.notify('PROVIDERS_UPDATED');
      }
    } catch (e) {
      console.error('Erro buscando provedores de telemetria:', e);
    }
  }

  async fetchTunnels() {
    try {
      const res = await fetch('/api/v1/tunnels');
      if (res.ok) {
        this.state.tunnels = await res.json();
        this.notify('TUNNELS_UPDATED');
      }
    } catch (e) {
      console.error('Erro buscando túneis:', e);
    }
  }

  async fetchChatStream() {
    try {
      const url = this.state.currentConvId 
        ? `/api/v1/chat/stream?conv_id=${this.state.currentConvId}`
        : '/api/v1/chat/stream';
      
      const res = await fetch(url);
      if (res.ok) {
        const data = await res.json();
        this.state.chatData = data;
        this.state.currentConvId = data.conversation_id;

        // Atualiza governança com a última mensagem do assistente
        const assistantMsgs = data.messages ? data.messages.filter(m => m.role === 'assistant') : [];
        if (assistantMsgs.length > 0) {
          const last = assistantMsgs[assistantMsgs.length - 1];
          if (last.governance) {
            this.state.latestGovernance = last.governance;
          }
        }
        this.notify('CHAT_UPDATED');
      }
    } catch (e) {
      console.error('Erro buscando chat:', e);
    }
  }

  async fetchClusterData(env = 'stg') {
    try {
      const res = await fetch(`/api/v1/cockpit/cluster?env=${env}`);
      if (res.ok) {
        this.state.clusterData = await res.json();
        this.notify('CLUSTER_UPDATED');
      }
    } catch (e) {
      console.error('Erro buscando dados de cluster:', e);
    }
  }

  async fetchIncidents() {
    try {
      const res = await fetch('/api/v1/incidents');
      if (res.ok) {
        this.state.incidents = await res.json();
        this.notify('INCIDENTS_UPDATED');
      }
    } catch (e) {
      console.error('Erro buscando incidentes:', e);
    }
  }

  async fetchGitOverview() {
    try {
      const res = await fetch('/api/v1/git/overview');
      if (res.ok) {
        this.state.gitOverview = await res.json();
        this.notify('GIT_UPDATED');
      }
    } catch (e) {
      console.error('Erro buscando dados do git:', e);
    }
  }

  async fetchCmdbPeople(query = '') {
    try {
      const res = await fetch(`/api/v1/cmdb/people?q=${encodeURIComponent(query)}`);
      if (res.ok) {
        this.state.cmdbPeople = await res.json();
        this.notify('CMDB_PEOPLE_UPDATED');
      }
    } catch (e) {
      console.error('Erro buscando people:', e);
    }
  }

  async fetchCmdbComponents(query = '') {
    try {
      const res = await fetch(`/api/v1/cmdb/components?q=${encodeURIComponent(query)}`);
      if (res.ok) {
        this.state.cmdbComponents = await res.json();
        this.notify('CMDB_COMPONENTS_UPDATED');
      }
    } catch (e) {
      console.error('Erro buscando componentes:', e);
    }
  }

  async fetchJournals() {
    try {
      const res = await fetch('/api/v1/journal/list');
      if (res.ok) {
        this.state.journals = await res.json();
        this.notify('JOURNALS_UPDATED');
      }
    } catch (e) {
      console.error('Erro buscando diários:', e);
    }
  }

  async fetchChatsCatalog(query = '') {
    try {
      const res = await fetch(`/api/v1/catalog/chats?q=${encodeURIComponent(query)}`);
      if (res.ok) {
        this.state.chatsCatalog = await res.json();
        this.notify('CATALOG_UPDATED');
      }
    } catch (e) {
      console.error('Erro buscando catálogo de chats:', e);
    }
  }

  async stageCommand(cmd) {
    this.state.stagedCommand = cmd;
    try {
      const res = await fetch('/api/v1/command/classify', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ command: cmd })
      });
      if (res.ok) {
        this.state.commandClassification = await res.json();
      }
    } catch (e) {
      console.error('Erro classificando comando:', e);
    }
    this.notify('COMMAND_STAGED');
  }

  async executeReadOnlyCommand(cmd) {
    try {
      const res = await fetch('/api/v1/command/execute-readonly', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ command: cmd })
      });
      const data = await res.json();
      this.state.lastLogOutput = data.stdout || data.stderr || data.error || '';
      this.notify('COMMAND_EXECUTED', data);
      return data;
    } catch (e) {
      this.state.lastLogOutput = `Erro de rede/execução: ${e.message}`;
      this.notify('COMMAND_EXECUTED', { success: false, error: e.message });
      return { success: false, error: e.message };
    }
  }
}

export const store = new CockpitStore();

