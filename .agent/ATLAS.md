# 🏛️ Atlas do Ecossistema Antigravity SRE
> Mapa completo de todos os agentes, skills, pipelines, regras, memória, ferramentas e protocolos.

---

## 1. 🗺️ Estrutura de Diretórios (`.agent/`)

```
.agent/
├── ARCHITECTURE.md         # Blueprint do sistema
├── README.md               # Entry point
├── agents/                 # 22 personas especializadas
├── skills/                 # 50 módulos de conhecimento
├── workflows/              # 20 slash commands (/incident, /alert-engineering...)
├── rules/                  # Governança global (GEMINI.md, tools.yaml, handbook)
├── scripts/                # 27 scripts de automação Python
├── hooks/                  # Gatilhos automáticos (pre-analyze, indexer)
├── jobs/                   # Jobs periódicos (kubernetes, observability, rabbitmq)
├── memory/                 # Memória persistente (JSON)
├── state/                  # Estado do ecossistema (ecosystem_particularities.json)
├── playbooks/              # Guias diagnósticos
├── topology/               # Inventário do cluster (260KB JSON)
├── runtime/                # Handlers de execução
├── data/                   # Dumps de cluster, catálogos de métricas
└── .shared/                # Assets compartilhados (ui-ux-pro-max)
```

---

## 2. 🤖 Agentes (22 Personas)

### Masters / Orquestradores
| Persona | Símbolo | Arquivo | Papel |
|---|---|---|---|
| **Orchestrator** | ⚡ Zeus | `agents/orchestrator.md` | Coordena multi-agentes, supervisiona execução |
| **Project Planner** | 🦉 Atena | `agents/project-planner.md` | Descoberta, plano de 4 fases, sem código antes da fase 4 |

### SRE Squad (Mitológico)
| Persona | Símbolo | Papel Principal |
|---|---|---|
| **observability-stack** | 👁️ Argus | Prometheus, Alertmanager, Grafana |
| **alert-engineer** | 🔮 Cassandra | Criação e refatoração de alertas |
| **incident-archivist** | 📜 Thoth | Postmortems, 5 Whys, documentação final |
| **compliance-auditor** | ⚖️ Ma'at | Maker-Checker, auditoria de segurança |
| **cloud-architect** | 🏛️ Ptah | Arquitetura cloud, provisionamento |
| **platform-engineer** | 🔨 Hefesto | Kubernetes manifests, Helm |
| **platform-maintainer** | 🚪 Janus | Housekeeping, limpeza estrutural |
| **ingress-specialist** | 🌪️ Éolo | NGINX Ingress, roteamento |
| **workspace-auditor** | 🏛️ Héstia | Governança de diretórios |

### Camadas Futuras (Harness)
| Persona | Símbolo | Papel |
|---|---|---|
| **policy-engine** | 🐺 Anúbis | Validação determinística de manifests |
| **knowledge-freshness** | 🧠 Mnemosine | Verifica obsolescência de KIs |
| **runtime-state** | 🧵 Moiras | State machine de incidentes |
| **evaluation-engine** | 📏 Têmis | Métricas de qualidade de resolução |

### Especialistas de Produto
| Agente | Foco |
|---|---|
| `backend-specialist` | API, lógica de negócio, Node.js |
| `frontend-specialist` | Web UI/UX, React, Next.js |
| `mobile-developer` | iOS, Android, React Native |
| `database-architect` | Schema, SQL, Prisma |
| `debugger` | Root cause analysis (4 fases) |
| `security-auditor` | OWASP, compliance |
| `penetration-tester` | Red team, MITRE ATT&CK |
| `devops-engineer` | CI/CD, Docker, pipelines |
| `performance-optimizer` | Core Web Vitals, profiling |
| `test-engineer` | Estratégias de teste |
| `seo-specialist` | Ranking, E-E-A-T |
| `documentation-writer` | Manuais, docs técnicas |
| `product-manager` / `product-owner` | Requisitos, backlog, MVP |
| `qa-automation-engineer` | E2E, Playwright, CI |
| `code-archaeologist` | Legacy, refactoring |
| `explorer-agent` | Análise exploratória de codebase |
| `postmortem-writer` | Relatórios blameless |
| `game-developer` | Game logic, mecânicas |

---

## 3. 🧩 Skills (50 Módulos)

### SRE & Observabilidade
| Skill | Descrição |
|---|---|
| `activity-logger` | Log JSON versionado de atividades SRE — **obrigatório** em toda tarefa |
| `observability-stack` | Prometheus, Alertmanager, Grafana, regras de alerta |
| `alert-engineer` | Criação de alertas no padrão `novo_modelo_alerta.txt` |
| `incident-archivist` | Postmortems estruturados, 5 Whys, linha do tempo |
| `ingress-management` | NGINX Ingress: análise, evidências, histórico de incidentes |
| `devops-templates` | Padrões DevOps LabPlatform para CI/CD Pipeline |
| `deployment-procedures` | Fluxos de deploy seguro, rollback |
| `bash-linux` | Comandos Linux críticos, scripting |

### Arquitetura & Planejamento
| Skill | Descrição |
|---|---|
| `app-builder` | Orquestrador full-stack, scaffolding completo |
| `architecture` | ADR, trade-offs, decisões de sistema |
| `plan-writing` | Planos de tarefa, dependências, critérios de verificação |
| `brainstorming` | Protocolo Socrático — obrigatório para features complexas |
| `intelligent-routing` | Seleção automática de agente por domínio |
| `parallel-agents` | Padrões de multi-agentes simultâneos |
| `behavioral-modes` | Modos operacionais: brainstorm, implement, debug, ship |

### Frontend & Mobile
| Skill | Descrição |
|---|---|
| `frontend-design` | Design system, UI/UX, tipografia, paletas |
| `react-patterns` | Hooks, composição, performance, TypeScript |
| `nextjs-best-practices` | App Router, Server Components, data fetching |
| `tailwind-patterns` | Tailwind CSS v4, CSS-first config |
| `mobile-design` | Touch interaction, plataformas iOS/Android |
| `game-development` | Game logic, mecânicas de jogo |

### Backend & API
| Skill | Descrição |
|---|---|
| `api-patterns` | REST, GraphQL, tRPC, paginação, versionamento |
| `nodejs-best-practices` | Async, segurança, arquitetura Node |
| `python-patterns` | FastAPI, type hints, estrutura de projeto |
| `database-design` | Schema, indexação, ORM, serverless DB |
| `server-management` | Process management, monitoramento, scaling |

### Qualidade & Segurança
| Skill | Descrição |
|---|---|
| `clean-code` | Padrões globais: sem over-engineering, self-documenting |
| `systematic-debugging` | 4 fases: Detect → Gather → Isolate → Validate |
| `testing-patterns` | Pirâmide Unit > Int > E2E, padrão AAA |
| `webapp-testing` | E2E, Playwright, deep audit |
| `tdd-workflow` | RED-GREEN-REFACTOR |
| `code-review-checklist` | Qualidade, segurança, boas práticas |
| `lint-and-validate` | Linting, validação de schema |
| `vulnerability-scanner` | OWASP 2025, supply chain, surface mapping |
| `red-team-tactics` | MITRE ATT&CK, evasão, relatórios |

### SEO & Performance
| Skill | Descrição |
|---|---|
| `seo-fundamentals` | E-E-A-T, Core Web Vitals, algoritmos Google |
| `geo-fundamentals` | Otimização para IA (ChatGPT, Perplexity) |
| `performance-profiling` | Medição, análise e otimização de performance |
| `mcp-builder` | Model Context Protocol, design de tools |
| `i18n-localization` | Internacionalização, RTL, arquivos de tradução |
| `documentation-templates` | README, API docs, comentários |

---

## 4. 🔄 Workflows (20 Slash Commands)

| Comando | Agente Principal | Propósito |
|---|---|---|
| `/incident` | ⚡ Zeus + 🔮 Cassandra | Pipeline SRE completo: Detect → Gather → Isolate → Remediate → Validate |
| `/alert-engineering` | 🔮 Cassandra | Criação/refatoração pura de alertas e Kustomize |
| `/postmortem` | 📜 Thoth | Gera postmortem blameless após incidente |
| `/audit-security` | ⚖️ Ma'at | Varredura de logs, ResourceQuotas, pipelines |
| `/audit-ingress` | 🌪️ Éolo | Troubleshooting profundo na camada Ingress |
| `/capacity-plan` | 🏛️ Ptah | Redimensionamento de Nodes e Cluster Autoscaler |
| `/upgrade-plan` | 🔨 Hefesto | Arquiteturas de migração/atualização sem downtime |
| `/orchestrate` | ⚡ Zeus | Coordena múltiplos agentes em paralelo |
| `/plan` | 🦉 Atena | Plano em 4 fases — **sem código antes da fase 4** |
| `/brainstorm` | 🦉 Atena | Descoberta socrática estruturada |
| `/create` | `app-builder` | Cria nova aplicação com diálogo interativo |
| `/enhance` | `orchestrator` | Adiciona/atualiza features em app existente |
| `/debug` | `debugger` | Investigação sistemática de problemas |
| `/deploy` | `devops-engineer` | Pre-flight checks e execução de deploy |
| `/test` | `test-engineer` | Geração e execução de testes |
| `/preview` | - | Start/stop/status do servidor local |
| `/status` | - | Status board do projeto e agentes |
| `/standardize` | 🔮 Cassandra | Padroniza alertas Prometheus conforme `novo_modelo_alerta.txt` |
| `/chaos` | 🔨 Hefesto | Simula falhas em sandbox |
| `/ui-ux-pro-max` | `frontend-specialist` | UI com 50 estilos, 21 paletas, 50 fontes |

---

## 5. 🛡️ Rules (Camadas de Governança)

### Hierarquia de Prioridade
```
P0: GEMINI.md (Universal — sempre ativo)
P1: Agent .md (Persona específica)
P2: SKILL.md  (Módulo específico)
```

### GEMINI.md — Regras TIER 0 (Sempre Ativas)
| Regra | Descrição |
|---|---|
| **Classifier de Requests** | Classifica QUESTION / SURVEY / SIMPLE CODE / COMPLEX CODE / DESIGN / SLASH CMD antes de qualquer ação |
| **Intelligent Routing** | Auto-seleciona o agente melhor com base no domínio detectado |
| **Language Handling** | Traduz internamente, responde no idioma do usuário |
| **CI/CD Execution Lock** | `kubectl`, `helm`, `kustomize`, `az` são **PROIBIDOS** direto no terminal |
| **Security Redaction Gate** | Todo `.log`, `.yaml` ou dump DEVE passar pelo `security_redactor.py` antes |
| **Evidence Protocol** | Toda evidência vai para `runs/INC-*/` ou `runs/TASK-*/` — **HARD STOP** se não houver |
| **Ecosystem Awareness** | Antes de propor arquitetura, consultar `ecosystem_manager.py get <context>` |
| **Socratic Gate** | Para features/complexidades → mínimo 3 perguntas estratégicas antes de qualquer código |
| **Workspace Hygiene (Héstia)** | Proibido criar MD/YAML/JSON na raiz do workspace |
| **PVC Protection** | `kubectl delete pvc` é expressamente proibido (Tier 0 blacklist) |
| **Thoth Protocol** | Agentes técnicos NÃO redigem documentação final — delegam ao `incident-archivist` via `state.json` |

### `rules/tools.yaml` — RBAC de Ferramentas
```yaml
chaos_runner.py:      risk_level: CRITICAL  → requer aprovação humana
rbac_checker.py:      risk_level: LOW       → compliance-auditor, policy-engine
runtime_state.py:     risk_level: MEDIUM    → observability, incident-archivist
activity_feed.py:     risk_level: LOW       → todos os agentes (ledger imutável)
sre_housekeeping.py:  risk_level: LOW       → platform-maintainer, orchestrator
```

### `rules/SRE_INTEGRITY_HANDBOOK.md` — Pipeline Diagnóstico Sequencial
```
Fase 1: TOPOLOGIA   → kubectl get po,svc,ingress -A
Fase 2: MÉTRICAS    → Prometheus Query
Fase 3: LOGS        → kubectl logs <pod>
Fase 4: TRIANGULAÇÃO → Topologia + Métricas + Logs = Causa Raiz
```
> **Regra de ouro**: Validar métrica ANTES de pedir log. Validar topologia ANTES de logs.

---

## 6. 🔩 Harness (Camada de Automação)

O Harness é o conjunto de controles que transforma o sistema em um **Autonomous SRE Level-5**.

### 6.1 Confidence Scoring
Em toda tarefa SEV-CRITICAL, o primeiro output interno é:
```json
{"confidence": 0.0-1.0, "evidence_count": int, "missing_data": bool}
```
Se `confidence < 0.60` → **Human Escalation Gate** obrigatório.

### 6.2 Policy Engine (🐺 Anúbis)
Script: `scripts/policy_engine.py`
- Valida YAML/manifests **antes** de qualquer commit
- Bloqueia: `image: latest` em produção, ausência de `resource limits`, `DROP TABLE/DATABASE`
- Fonte de políticas: `.agent/policies.yaml`

### 6.3 Maker-Checker (Independent Verification)
- Soluções de `backend-specialist` / `platform-engineer` são auditadas por `compliance-auditor`
- Detecta alucinações e gaps de segurança antes da entrega

### 6.4 Knowledge Freshness (🧠 Mnemosine)
Script: `scripts/ki_freshness_check.py`
- KIs com > 90 dias são flagrados como **EXPIRED**
- Exige re-validação empírica pelo usuário antes de uso

### 6.5 Adaptive Budget (SEV Levels)
| SEV | Contexto | Modelo |
|---|---|---|
| SEV-CRITICAL | Outage/Degradação | High-Reasoning (máximo) |
| SEV-ACTIVE | Dev/Standard | Standard reasoning |
| SEV-INFORMATIONAL | Docs/Queries | Flash (baixo token) |

---

## 7. 🧠 Memória Persistente (`.agent/memory/`)

### 7.1 `incident-index.json`
- **21 postmortems indexados** (2021–2025)
- Campos: `id`, `date`, `title`, `environment`, `affected_component`, `root_cause_category`, `symptoms[]`, `resolution_summary`
- Gerado automaticamente pelo hook `index_postmortems.py`
- Exemplos de incidentes indexados:
  - Message Broker overload (RabbitMQ) — 2022, 2023, 2024
  - Ingress NGINX ha_break — 2021, 2023, 2024, 2025
  - Node capacity exhaustion (services-w21) — 2025
  - ETCD/cert-manager loop — 2025-08-27
  - Harbor disk pressure — 2025-03-06

### 7.2 `pattern-signatures.json`
- **15 padrões de sintomas → causa raiz** com `confidence_boost`
- Lógica: sintomas observados → match → boost de confiança diagnóstica
- Exemplos:
  ```json
  ["ha_break", "high_cpu", "high_memory"] → node_capacity (boost: +30)
  ["connection_drop", "high_cpu", "high_memory"] → message_broker_overload (boost: +30)
  ["high_cpu", "pod_pending"] → scaling_failure (boost: +20)
  ```

### 7.3 `sre-toolbox.json`
- Biblioteca de comandos validados mapeados por padrão de métrica
- Safety Blackbox: comandos `kubectl delete pvc` e `rm -rf mnesia/*` são **explicitamente proibidos**
- Exemplos de mapeamentos:
  - `rabbitmq_queue_messages_ready` → `rabbitmqctl list_queues`
  - `rabbitmq_node_disk_free_alarm` → `du -sh /opt/bitnami/rabbitmq/.rabbitmq/mnesia/...`

---

## 8. 🔄 State Machine (Runtime)

Script: `scripts/runtime_state.py`  
Gerencia o ciclo de vida de cada incidente/task em `runs/<ID>/state.json`.

### Estados Possíveis
```
NEW → TRIAGING → INVESTIGATING → REMEDIATING → VALIDATING → RESOLVED → POSTMORTEM → CLOSED
```

### Campos do `state.json`
```json
{
  "entity_id": "INC-20260610-001",
  "type": "incident",
  "severity": "SEV-CRITICAL",
  "owner": "⚡ Zeus",
  "state_machine": { "current": "INVESTIGATING", "history": [...] },
  "confidence_score": 0.82,
  "handoff_lock": false,
  "evidence_ledger": ["runs/.../topology.json", "runs/.../logs.txt"],
  "decisions": ["Handoff de Zeus para Thoth: incidente mitigado"],
  "next_action": "Gerar postmortem"
}
```

### Operações CLI
```bash
python runtime_state.py init    <run_dir> <id> <type> <severity> <owner>
python runtime_state.py transition <run_dir> <actor> <new_state>
python runtime_state.py evidence   <run_dir> <actor> <evidence_path>
python runtime_state.py handoff    <run_dir> <actor> <target> <reason> <next_action>
```

---

## 9. 🪝 Hooks (Gatilhos Automáticos)

### `hooks/pre-analyze.py` (Security Redactor)
- Disparado **antes** de qualquer ingestão de arquivo `.log`, `.yaml`, dump de cluster
- Detecta e redige: Private Keys, GCP Service Account JSONs, base64 secrets, tokens, passwords
- Hard Stop se o script estiver ausente

### `hooks/index_postmortems.py` (Postmortem Indexer)
- Varre `docs/postmortems/extracted_text/*.txt`
- Usa heurística por keywords para classificar causa raiz, componente, sintomas e ambiente
- Gera/atualiza `memory/incident-index.json` e `memory/pattern-signatures.json`
- Execução: `python .agent/hooks/index_postmortems.py`

### `hooks/update_topology.py`
- Atualiza o inventário de topologia do cluster em `topology/inventory.json`

---

## 10. 🔧 Scripts de Automação (27 Scripts)

| Script | Propósito |
|---|---|
| `checklist.py` | Auditoria prioritária: Security → Lint → Schema → Tests → UX → SEO |
| `verify_all.py` | Suite completa + Lighthouse + Playwright + Bundle Analysis |
| `security_redactor.py` | Redação automática de segredos em arquivos |
| `policy_engine.py` | Validação determinística de manifests contra `policies.yaml` |
| `ecosystem_manager.py` | CRUD do estado do ecossistema (`get`/`set` key.path) |
| `runtime_state.py` | State machine de incidentes/tasks |
| `watchdog.py` | ⚡ Zeus supervisa incidentes travados > 4h e dispara WATCHDOG_ALERT |
| `activity_feed.py` | Ledger imutável de eventos (todos os agentes escrevem) |
| `session_manager.py` | Gerenciamento de sessões de trabalho |
| `ki_freshness_check.py` | Verifica obsolescência de Knowledge Items (> 90 dias) |
| `rbac_checker.py` | Audita permissões dos agentes via `tools.yaml` |
| `workspace_auditor.py` | Localiza arquivos por keyword, impede órfãos na raiz |
| `sre_housekeeping.py` | Auditoria estrutural do repositório |
| `chaos_runner.py` | Injeção de falhas e stress tests (CRITICAL — requer aprovação) |
| `cross_reference_incidents.py` | Cross-referência entre incidentes históricos |
| `ingress_detect_recent.py` | Detecta padrões recentes no NGINX Ingress |
| `ingress_diff.py` | Diff de configurações Ingress entre estados |
| `generate_grafana_explore_url.py` | Gera URLs de exploração no Grafana |
| `generate_ingress_test_query.py` | Gera queries de teste para Ingress |
| `evaluation_metrics.py` | Métricas de qualidade da resolução (📏 Têmis) |
| `sre_compliance_check.py` | Verificação de compliance SRE |
| `extract_incidents.py` | Extrai dados de incidentes |
| `generate_map.py` | Gera mapa de dependências |
| `test_prometheus_query_template.py` | Testa templates de queries PromQL |

---

## 11. 🌐 State do Ecossistema (`.agent/state/`)

### `ecosystem_particularities.json` (versão 6)
Fonte de verdade sobre particularidades de infra — consultada obrigatoriamente antes de propor arquiteturas:
```json
{
  "environments": {
    "dev": { "infrastructure": "internal", "compute_type": "physical_local_machines", "location": "vSphere" },
    "prd": { "infrastructure": "cloud", "provider": "gcp" }
  },
  "middleware": {
    "rabbitmq": { "clusters": { "dev": "acrobatic-purple-grouse" } }
  },
  "namespaces": { "lab-app": ["istio-system", "keda", "message-broker", ...] },
  "observability": {
    "datadog_rehydration": { "status": "active", "rule": "Usar janela de +/- 15 min para reduzir custo" }
  }
}
```

### `state/cluster-dumps/`
- Dumps de estado do cluster (topology_dev.json, etc.)
- Todos passam pelo `security_redactor.py` antes de uso

---

## 12. 🤝 Como os Agentes se Comunicam (SRE Mesh)

### Handoff Tático (Protocolo Thoth)
Todo agente técnico ao finalizar **DEVE**:
1. Salvar payload em `runs/<TASK-ID>/state.json`
2. Acionar `incident-archivist` para documentação final

### Matriz de Colaboração
| De | Para | Gatilho |
|---|---|---|
| `/incident` | `/postmortem` | Incidente mitigado |
| `/alert-engineering` | `/capacity-plan` | Recurso constante em 100% |
| `/incident` | `/audit-security` | Erros 403 / ResourceQuotas |
| `/capacity-plan` | `/upgrade-plan` | Redimensionamento exige nova versão |
| `/upgrade-plan` | `/alert-engineering` | Nova release precisa de monitoramento |
| `/audit-security` | `/postmortem` | Vazamento de credencial detectado |

### Ledger de Eventos (`activity_feed.py`)
- Todos os agentes escrevem no mesmo ledger imutável
- Formato: `[timestamp] [actor] [event_type] [detail]`
- Tipos de evento: `CREATED`, `STATE_TRANSITION`, `EVIDENCE_ADDED`, `HANDOFF`, `WATCHDOG_ALERT`

---

## 13. 🏁 Anti-Patterns Monitorados (Sabedoria de Postmortems)

Detectados automaticamente por `pattern-signatures.json`:

| Padrão | Sintomas | Causa | Boost |
|---|---|---|---|
| ETCD/cert-manager loop | high_cpu + high_memory + pod_restart | certificate_error | +20 |
| RabbitMQ payload overload | connection_drop + high_cpu + high_memory | message_broker_overload | +30 |
| Node exhaustion | ha_break + pod_pending + pod_restart | node_capacity | +20 |
| Ingress retry storm | ha_break + high_cpu + pod_restart | network_ingress | +30 |
| Scaling failure | high_cpu + pod_pending | scaling_failure | +20 |

---

## 14. 📊 Estatísticas do Sistema

| Dimensão | Valor |
|---|---|
| Agentes totais | 22 |
| Skills totais | 50 |
| Workflows (slash commands) | 20 |
| Scripts de automação | 27 |
| Postmortems indexados na memória | 21 (2021–2025) |
| Padrões de sintomas mapeados | 15 |
| Namespaces monitorados | 11 (lab-app scope) |
| Versão do ecosystem state | v6 |
| Hooks ativos | 3 (pre-analyze, index_postmortems, update_topology) |
