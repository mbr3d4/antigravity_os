# 🔄 Workflows & Slash Commands

Workflows represent standardized procedures for complex tasks. They are invoked via slash commands (e.g., `/create`).

---

## 📋 Available Commands

| Command | Purpose | Primary Agent |
| :--- | :--- | :--- |
| **[`/standardize`](file:///home/marcelo/Documentos/Analise%20alertas/.agent/workflows/standardize.md)** | Padroniza alertas Prometheus conforme o novo modelo. | `orchestrator` |
| **[`/orchestrate`](file:///home/marcelo/Documentos/Analise%20alertas/.agent/workflows/orchestrate.md)** | Coordenada múltiplos agentes para tarefas complexas. | `orchestrator` |
| **[`/plan`](file:///home/marcelo/Documentos/Analise%20alertas/.agent/workflows/plan.md)** | Cria planos de projeto estruturados. | `project-planner` |
| **[`/debug`](file:///home/marcelo/Documentos/Analise%20alertas/.agent/workflows/debug.md)** | Aciona o fluxo de debugging sistemático. | `debugger` |
| **[`/status`](file:///home/marcelo/Documentos/Analise%20alertas/.agent/workflows/status.md)** | Resume o estado atual do projeto e dos agentes. | `orchestrator` |

---

## 🛠️ Extending Workflows
To create a new workflow, add a `.md` file in this directory following the standard YAML frontmatter format:
```yaml
---
description: [Short Summary]
default_llm_tier: [TIER_1 | TIER_2 | TIER_3]
---
```
Ensure steps are clear and utilize existing scripts where possible.
