# Antigravity Kit Architecture

> Comprehensive AI Agent Capability Expansion Toolkit

---

## 📋 Overview

Antigravity Kit is a modular system consisting of:

- **20 Specialist Agents** - Role-based AI personas
- **36 Skills** - Domain-specific knowledge modules
- **11 Workflows** - Slash command procedures
- **1 Kernel & Runtime** - Antigravity OS Governance and Engine

---

## 🏛️ The Antigravity OS Manifesto (Runtime vs Plugin)

> *"A unidade arquitetural do Antigravity não é o agente. É o runtime."*

O Antigravity abandonou o modelo de "agentes isolados" e evoluiu para um autêntico **Sistema Operacional Cognitivo SRE**. A arquitetura obedece à rígida Separação de Preocupações (Separation of Concerns):

### 1. Infraestrutura Global (Kernel & Runtime)
O núcleo do ecossistema é monolítico e global, residindo nas raízes (`.agent/kernel/` e `.agent/runtime/`).
- **Kernel:** Detém o Tier-0, a governança SRE inviolável, as políticas de segurança (`execution-lock.md`), e os padrões (standards) globais. 
- **Runtime Orientado a Eventos:** O coração do Antigravity. Os agentes não se chamam mutuamente. O Runtime orquestra tudo através de:
  - **Event Bus:** (`events.yaml`) Acionadores globais (ex: `INCIDENT_CREATED`).
  - **Workflow Engine:** Máquinas de estado que definem as etapas de resolução (ex: `incident.workflow.yaml`).
  - **Capability Registry:** (`capabilities.yaml`) Registro abstrato das capacidades dos agentes.
  - **Hook Engine:** Middleware de segurança (ex: Sanitização pré-ingestão de logs).
- **Recursos Compartilhados:** `skills/`, `workflows/`, `memory/`, `state/`, `contracts/` e `telemetry/` pertencem ao ecossistema, servindo a todos os processos.

### 2. O Userspace (Agents como Plugins Desacoplados)
Os Agentes (Zeus, Héstia, Éolo, etc.) operam como **Plugins desidratados** dentro do diretório `.agent/agents/<nome>/`. Eles desconhecem a existência uns dos outros.
Um agente "possui" estritamente:
- `persona.md` (Sua identidade, virtudes, tom de voz)
- `prompts/` e `capabilities.yaml` (As capacidades que ele expõe para o Registry)
- `knowledge/` (Excepcionalmente, conhecimento de domínio 100% isolado)

Ao criar um novo agente, você não duplica regras do kubernetes ou CI/CD; você apenas pluga uma nova `persona.md` e o *Antigravity OS* fornece todo o restante da governança e execução.

---

## 🌐 Standard Labapp Namespaces

The following namespaces are defined as the standard scope for **lab-app** SRE and Observability tasks:
- `istio-system`
- `keda`
- `network-monitor-exporter`
- `message-broker`
- `metrics-stack`
- `webhook-service`
- `k8s-logs2`
- `monitoring`
- `monitoring`
- `lab-app-system`
- `kube-system` (Infrastructure scope)

All SRE tasks (alerts, metrics, diagnostics) should prioritize and filter results by these namespaces when working on "lab-app" context.

---

## 📜 SRE Activity Logging (Mandatory)

Para todas as tarefas de **Engenharia de Alertas**, **Resolução de Incidentes** e **Diagnóstico de Problemas**, é OBRIGATÓRIO o uso da skill `activity-logger`.

- **Objetivo**: Garantir a continuidade do trabalho entre diferentes SREs do time.
- **Formato**: Logs JSON versionados em `activities/{id}/`.
- **Regra**: Cada avanço significativo deve ser registrado com `executor`, `findings`, `where_it_stopped` e `next_steps`.

---

## 📡 SRE Observability Governance

A confiabilidade dos diagnósticos e alertas depende da integridade dos dados de métricas (labels e dimensões).

### 1. Hierarquia do Data Lake (Metrics Catalog)
Localizado em `data/metrics_catalog/`, o catálogo segue a taxonomia:
`data/metrics_catalog/<environment>/<exporter>/<metric_name>.json`

- **Environment**: `dev`, `stg` ou `prd`.
- **Exporter**: Nome do recurso (ex: `rabbitmq`, `ingress-nginx`, `node-exporter`).
- **Metric JSON**: Contém labels reais capturadas via sonda viva.

### 2. Staleness Policy (Frescor do Dado)
- **Limiar**: 30 dias.
- **Regra**: Métricas `REQUIRED` com JSONs mais antigos que 30 dias acionam um **STALENESS WARNING** ou **HARD GATE**, exigindo re-coleta.

### 3. Hard Gate de Integridade
Nenhum agente especialista tem permissão para formular queries PromQL para métricas marcadas como `REQUIRED` no `observability-map.yaml` se o JSON de labels correspondente não existir localmente. O workflow DEVE ser travado com instruções de coleta.

---

## 🛡️ SRE Toolbox & Safety Patterns

O sistema utiliza uma biblioteca de comandos validados (`.agent/memory/sre-toolbox.json`) para enriquecer diagnósticos e automações.

### 1. Diagnostic Mapping
Comandos de investigação profunda são mapeados para padrões de métricas. Quando uma métrica entra em anomalia, o sistema recupera o comando específico extraído do histórico de sucessos.

### 2. Tier 0 Execution Lock (PVC Protection)
- **Regra de Ouro**: É expressamente proibida a sugestão ou execução autônoma de comandos de remoção de PVCs (`kubectl delete pvc`).
- **Restarts**: Comandos de `rollout restart` e gerenciamento de app (start/stop) são permitidos para recuperação rápida em ambientes de não-produção (DEV/STG).

---

## 🏗️ Directory Structure

```plaintext
.agent/
├── README.md                # 👈 Main Entry Point & Quick Start
├── ARCHITECTURE.md          # System Design & Taxonomy
├── agents/                  # Specialist AI Personas (with README.md index)
├── skills/                  # Domain Knowledge Packages (with INDEX.md)
├── workflows/               # Standardized Procedures (with README.md)
├── rules/                   # Global Rules & Operational Modes
└── scripts/                 # Validation & Automation (with README.md)

```

---

## 🤖 Agents (20)

Specialist AI personas for different domains.

| Agent | Focus | Skills Used |
| ----- | ----- | ----------- |
| `orchestrator` | Multi-agent coordination | parallel-agents, behavioral-modes |
| `project-planner` | Discovery, task planning | brainstorming, plan-writing, architecture |
| `frontend-specialist` | Web UI/UX | frontend-design, react-patterns, tailwind-patterns |
| `backend-specialist` | API, business logic | api-patterns, nodejs-best-practices, database-design |
| `database-architect` | Schema, SQL | database-design, prisma-expert |
| `mobile-developer` | iOS, Android, RN | mobile-design |
| `game-developer` | Game logic, mechanics | game-development |
| `devops-engineer` | CI/CD, Docker | deployment-procedures, docker-expert |
| `security-auditor` | Security compliance | vulnerability-scanner, red-team-tactics |
| `penetration-tester` | Offensive security | red-team-tactics |
| `test-engineer` | Testing strategies | testing-patterns, tdd-workflow, webapp-testing |
| `debugger` | Root cause analysis | systematic-debugging |
| `performance-optimizer` | Speed, Web Vitals | performance-profiling |
| `seo-specialist` | Ranking, visibility | seo-fundamentals, geo-fundamentals |
| `documentation-writer` | Manuals, docs | documentation-templates |
| `product-manager` | Requirements, user stories | plan-writing, brainstorming |
| `product-owner` | Strategy, backlog, MVP | plan-writing, brainstorming |
| `qa-automation-engineer` | E2E testing, CI pipelines | webapp-testing, testing-patterns |
| `code-archaeologist` | Legacy code, refactoring | clean-code, code-review-checklist |
| `explorer-agent` | Codebase analysis | - |

---

## 🧩 Skills (36)

Modular knowledge domains that agents can load on-demand. based on task context.

### Frontend & UI

| Skill | Description |
| ----- | ----------- |
| `react-patterns` | React hooks, state, performance |
| `nextjs-best-practices` | App Router, Server Components |
| `tailwind-patterns` | Tailwind CSS v4 utilities |
| `frontend-design` | UI/UX patterns, design systems |
| `ui-ux-pro-max` | 50 styles, 21 palettes, 50 fonts |

### Backend & API

| Skill | Description |
| ----- | ----------- |
| `api-patterns` | REST, GraphQL, tRPC |
| `nestjs-expert` | NestJS modules, DI, decorators |
| `nodejs-best-practices` | Node.js async, modules |
| `python-patterns` | Python standards, FastAPI |

### Database

| Skill | Description |
| ----- | ----------- |
| `database-design` | Schema design, optimization |
| `prisma-expert` | Prisma ORM, migrations |

### TypeScript/JavaScript

| Skill | Description |
| ----- | ----------- |
| `typescript-expert` | Type-level programming, performance |

### Cloud & Infrastructure

| Skill | Description |
| ----- | ----------- |
| `docker-expert` | Containerization, Compose |
| `deployment-procedures` | CI/CD, deploy workflows |
| `server-management` | Infrastructure management |
| `activity-logger` | SRE Activity JSON Logging (Mandatory) |
| `observability-stack` | Prometheus, Alertmanager, Grafana |
| `alert-engineer` | SRE Alert Creation & Routing |
| `incident-archivist` | Postmortems & 5 Whys |

### Testing & Quality

| Skill | Description |
| ----- | ----------- |
| `testing-patterns` | Jest, Vitest, strategies |
| `webapp-testing` | E2E, Playwright |
| `tdd-workflow` | Test-driven development |
| `code-review-checklist` | Code review standards |
| `lint-and-validate` | Linting, validation |

### Security

| Skill | Description |
| ----- | ----------- |
| `vulnerability-scanner` | Security auditing, OWASP |
| `red-team-tactics` | Offensive security |

### Architecture & Planning

| Skill | Description |
| ----- | ----------- |
| `app-builder` | Full-stack app scaffolding |
| `architecture` | System design patterns |
| `plan-writing` | Task planning, breakdown |
| `brainstorming` | Socratic questioning |

### Mobile

| Skill | Description |
| ----- | ----------- |
| `mobile-design` | Mobile UI/UX patterns |

### Game Development

| Skill | Description |
| ----- | ----------- |
| `game-development` | Game logic, mechanics |

### SEO & Growth

| Skill | Description |
| ----- | ----------- |
| `seo-fundamentals` | SEO, E-E-A-T, Core Web Vitals |
| `geo-fundamentals` | GenAI optimization |

### Shell/CLI

| Skill | Description |
| ----- | ----------- |
| `bash-linux` | Linux commands, scripting |
| `powershell-windows` | Windows PowerShell |

### Other

| Skill | Description |
| ----- | ----------- |
| `clean-code` | Coding standards (Global) |
| `behavioral-modes` | Agent personas |
| `parallel-agents` | Multi-agent patterns |
| `mcp-builder` | Model Context Protocol |
| `documentation-templates` | Doc formats |
| `i18n-localization` | Internationalization |
| `performance-profiling` | Web Vitals, optimization |
| `systematic-debugging` | Troubleshooting |

---

## 🔄 Workflows (11)

Slash command procedures. Invoke with `/command`.

| Command | Description |
| ------- | ----------- |
| `/brainstorm` | Socratic discovery |
| `/create` | Create new features |
| `/debug` | Debug issues |
| `/deploy` | Deploy application |
| `/enhance` | Improve existing code |
| `/orchestrate` | Multi-agent coordination |
| `/plan` | Task breakdown |
| `/preview` | Preview changes |
| `/status` | Check project status |
| `/test` | Run tests |
| `/ui-ux-pro-max` | Design with 50 styles |

---

## 🎯 Skill Loading Protocol

```plaintext
User Request → Skill Description Match → Load SKILL.md
                                            ↓
                                    Read references/
                                            ↓
                                    Read scripts/
```

### Skill Structure

```plaintext
skill-name/
├── SKILL.md           # (Required) Metadata & instructions
├── scripts/           # (Optional) Python/Bash scripts
├── references/        # (Optional) Templates, docs
└── assets/            # (Optional) Images, logos
```

### Enhanced Skills (with scripts/references)

| Skill | Files | Coverage |
| ----- | ----- | -------- |
| `typescript-expert` | 5 | Utility types, tsconfig, cheatsheet |
| `ui-ux-pro-max` | 27 | 50 styles, 21 palettes, 50 fonts |
| `app-builder` | 20 | Full-stack scaffolding |

---

## � Scripts (2)

Master validation scripts that orchestrate skill-level scripts.

### Master Scripts

| Script | Purpose | When to Use |
| ------ | ------- | ----------- |
| `checklist.py` | Priority-based validation (Core checks) | Development, pre-commit |
| `verify_all.py` | Comprehensive verification (All checks) | Pre-deployment, releases |

### Usage

```bash
# Quick validation during development
python .agent/scripts/checklist.py .

# Full verification before deployment
python .agent/scripts/verify_all.py . --url http://localhost:3000
```

### What They Check

**checklist.py** (Core checks):

- Security (vulnerabilities, secrets)
- Code Quality (lint, types)
- Schema Validation
- Test Suite
- UX Audit
- SEO Check

**verify_all.py** (Full suite):

- Everything in checklist.py PLUS:
- Lighthouse (Core Web Vitals)
- Playwright E2E
- Bundle Analysis
- Mobile Audit
- i18n Check

For details, see [scripts/README.md](scripts/README.md)

---

## 📊 Statistics

| Metric | Value |
| ------ | ----- |
| **Total Agents** | 20 |
| **Total Skills** | 36 |
| **Total Workflows** | 11 |
| **Total Scripts** | 2 (master) + 18 (skill-level) |
| **Coverage** | ~90% web/mobile development |

---

## 🔗 Quick Reference

| Need | Agent | Skills | Document Reference |
| ---- | ----- | ------ | ------------------ |
| Doc Index | `orchestrator` | - | [PROJECT_DOCS_GUIDE.md](file:///home/marcelo/Documentos/Analise%20alertas/PROJECT_DOCS_GUIDE.md) |
| System Entry | - | - | [.agent/README.md](file:///home/marcelo/Documentos/Analise%20alertas/.agent/README.md) |
| Web App | `frontend-specialist` | `react-patterns`, `nextjs-best-practices` | [instruções_novo_dashboard.txt](file:///home/marcelo/Documentos/Analise%20alertas/docs/instruções_novo_dashboard.txt) |
| API | `backend-specialist` | `api-patterns`, `nodejs-best-practices` | [api-patterns/SKILL.md](file:///home/marcelo/Documentos/Analise%20alertas/.agent/skills/api-patterns/SKILL.md) |
| Mobile | `mobile-developer` | `mobile-design` | [mobile-design/SKILL.md](file:///home/marcelo/Documentos/Analise%20alertas/.agent/skills/mobile-design/SKILL.md) |
| Database | `database-architect` | `database-design` | [database-design/SKILL.md](file:///home/marcelo/Documentos/Analise%20alertas/.agent/skills/database-design/SKILL.md) |
| Security | `security-auditor` | `vulnerability-scanner` | [vulnerability-scanner/SKILL.md](file:///home/marcelo/Documentos/Analise%20alertas/.agent/skills/vulnerability-scanner/SKILL.md) |
| Testing | `test-engineer` | `testing-patterns`, `webapp-testing` | [testing-patterns/SKILL.md](file:///home/marcelo/Documentos/Analise%20alertas/.agent/skills/testing-patterns/SKILL.md) |
| Debug | `debugger` | `systematic-debugging` | [systematic-debugging/SKILL.md](file:///home/marcelo/Documentos/Analise%20alertas/.agent/skills/systematic-debugging/SKILL.md) |
| Plan | `project-planner` | `brainstorming`, `plan-writing` | [plan-writing/SKILL.md](file:///home/marcelo/Documentos/Analise%20alertas/.agent/skills/plan-writing/SKILL.md) |

