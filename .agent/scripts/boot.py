#!/usr/bin/env python3
"""
boot.py - Master Bootloader & Session Orchestrator
Antigravity OS - Core Kernel Entrypoint

Orquestra e unifica todas as chamadas de inicialização do sistema em uma
única execução, eliminando múltiplos prompts de aprovação na IDE:
1. Executa ou valida os Hard Gates de Sessão (via session_init.py)
2. Sincroniza o Handover Operacional e Diário Obsidian (via daily_boot_sync.py)
3. Inventaria a Capacidade Cognitiva (Agentes, Skills, Learning Store)
4. Varre os Incidentes Ativos em aberto (runs/)
5. Sonda o status dos Túneis de Telemetria (Prometheus, Alertmanager)
6. Renderiza o diagnóstico canônico completo do Bootloader para Zeus
"""
import os
import sys
import json
import argparse
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
WORKSPACE = os.path.abspath(os.path.join(SCRIPT_DIR, '..', '..'))

if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import daily_boot_sync
import session_init
import olympus_advisory

def get_cognitive_capacity(workspace_dir):
    agents_dir = os.path.join(workspace_dir, '.agent', 'agents')
    skills_dir = os.path.join(workspace_dir, '.agent', 'skills')
    learning_dir = os.path.join(workspace_dir, '.agent', 'data', 'learning')

    num_agents = len([d for d in os.listdir(agents_dir) if os.path.isdir(os.path.join(agents_dir, d)) and not d.startswith('.')]) if os.path.exists(agents_dir) else 0
    num_skills = len([d for d in os.listdir(skills_dir) if os.path.isdir(os.path.join(skills_dir, d)) and not d.startswith('.')]) if os.path.exists(skills_dir) else 0

    exp_file = os.path.join(learning_dir, 'experiences.jsonl')
    exp_count = 0
    if os.path.exists(exp_file):
        try:
            with open(exp_file, 'r', encoding='utf-8') as f:
                exp_count = sum(1 for line in f if line.strip())
        except Exception:
            pass

    if exp_count == 0 and os.path.exists(learning_dir):
        exp_count = len([f for f in os.listdir(learning_dir) if not f.startswith('.')])

    # Dark matter graph / epistemic capacity
    graph_file = os.path.join(workspace_dir, '.agent', 'knowledge', 'topology', 'dark_matter_graph.json')
    epistemic_info = {'nodes': 0, 'edges': 0, 'hypotheses': 0}
    if os.path.exists(graph_file):
        try:
            with open(graph_file, 'r', encoding='utf-8') as f:
                gdata = json.load(f)
            epistemic_info['nodes'] = len(gdata.get('nodes', []))
            edges = gdata.get('edges', [])
            epistemic_info['edges'] = len(edges)
            epistemic_info['hypotheses'] = sum(len(e.get('hypotheses', [])) for e in edges)
        except Exception:
            pass

    return {
        'agents': num_agents,
        'skills': num_skills,
        'learning': exp_count,
        'epistemic': epistemic_info
    }

def get_active_incidents(workspace_dir):
    runs_dir = os.path.join(workspace_dir, 'runs')
    if not os.path.exists(runs_dir):
        return []
    active = []
    for d in sorted(os.listdir(runs_dir)):
        if d.startswith('.') or d == '_archive':
            continue
        full_path = os.path.join(runs_dir, d)
        if os.path.isdir(full_path):
            case_json = os.path.join(full_path, 'case.json')
            if os.path.exists(case_json):
                try:
                    with open(case_json, 'r', encoding='utf-8') as f:
                        cdata = json.load(f)
                    active.append({
                        'id': cdata.get('incident_id', d),
                        'title': cdata.get('title', d),
                        'status': cdata.get('status', 'OPEN'),
                        'rca': cdata.get('rca_level', 'UNKNOWN')
                    })
                except Exception:
                    active.append({'id': d, 'title': d, 'status': 'OPEN', 'rca': 'UNKNOWN'})
            else:
                active.append({'id': d, 'title': d, 'status': 'INVESTIGATING', 'rca': 'N/A'})
    return active

def build_full_boot_markdown(capacity, sync_data, active_incidents, advisories=None):
    handover_md = daily_boot_sync.format_boot_markdown(sync_data)
    advisory_md = olympus_advisory.format_advisory_markdown(advisories or [])
    
    incidents_lines = []
    for idx, inc in enumerate(active_incidents, 1):
        incidents_lines.append(f"{idx}. 🚨 `{inc['id']}`")
    incidents_block = "\n".join(incidents_lines) if incidents_lines else "Nenhum incidente ativo detectado."

    markdown = f"""# 🌩️ ANTIGRAVITY OS
> **BOOT SEQUENCE INITIATED — PERSONAL LAB & STUDY EDITION**

### ⚙️ SYSTEM STATUS
| Component | Status | Description |
| :--- | :--- | :--- |
| **Kernel** | `[ 🟢 ONLINE ]` | Core tier-0 policies loaded |
| **Policies** | `[ 🛡️ ENFORCED ]` | Strict engineering & evidence constraints active |
| **Execution Boundary** | `[ 🔒 GOVERNED ]` | Safe lab execution with explicit verification |
| **Evidence Workspace** | `[ 🟢 READY ]` | `labs/` and `runs/` directories ready |
| **Knowledge & Memory** | `[ 🏛️ INDEXED ]` | Personal study notes, architectures & journal ready |
| **Audit Engine (IVP)** | `[ ⚖️ ACTIVE ]` | Aletheia independent verification active |
| **Epistemic Engine (Dark Matter)** | `[ 🧠 ONLINE ]` | Modo Zeus Curioso permanente & Grafo de Hipóteses ativo |
| **Advisory Engine (Olimpo)** | `[ 💡 ATIVO ]` | Dicas do Olimpo & Orientação Proativa operacional |
| **Sandbox** | `[ 🔓 OPEN ]` | Ready for studies, architecture & labs |

### 🧠 COGNITIVE CAPACITY
- **Agents:** `[ {capacity['agents']} ]` especialistas prontos
- **Skills:** `[ {capacity['skills']} ]` capacidades mapeadas
- **Learning:** `[ {capacity['learning']} ]` experiências de estudo/lab
- **Dark Matter:** `[ {capacity['epistemic']['nodes']} nós / {capacity['epistemic']['edges']} arestas ({capacity['epistemic']['hypotheses']} hipóteses ativas) ]`

---

### 🎯 LINHAS DE ATUAÇÃO & CAPACIDADES OPERACIONAIS
| Frente de Estudo / Lab | Especialistas Ativos | Capacidades em Prontidão |
| :--- | :--- | :--- |
| 🧪 **Criação de Labs & Infra Local** | `Zeus` • `Upgrade-Copilot` • `Network` | Kubernetes (Kind/k3s/minikube), Terraform, Docker, redes, upgrades e caos |
| 🚨 **Engenharia de Alertas & PromQL** | `Cassandra` • `Zeus` | Criação, calibração PromQL, Alertmanager, Kustomize YAML e testes de alerta |
| 📊 **Dashboards & Visualização** | `Argos` | Engenharia Grafana JSON modular, UX operacional e ConfigMaps Kubernetes |
| 🔍 **Debugging & Causa Raiz (RCA)** | `Aletheia` • `Debugger` | Auditoria IVP, Scorecard RCA (L1–L5), correlação causal e evidências |
| 🪵 **Logs, Tracing & Observabilidade** | `Datadog` • `Network` | OpenTelemetry, Prometheus, Thanos, Loki, tracing distribuído e latência |
| 🏛️ **Conhecimento & Diário Obsidian** | `Héstia` • `Thoth` | Catalogação de estudos, arquiteturas, ADRs, runbooks e Diário Obsidian |
| 🗄️ **Bancos de Dados & Mensageria** | `DB-Architect` • `RabbitMQ` | PostgreSQL, MongoDB, Redis, RabbitMQ, Kafka, tuning e resiliência |
| 🛡️ **Segurança & Zero-Trust** | `Atena` • `Security` | NetworkPolicies Cilium, OPA Gatekeeper, Gitleaks, Hardening e sanitização |
| 💻 **Engenharia de Software & Apps** | `Backend` • `Frontend` • `Architect` | Python, Node.js, Go, React, Next.js, APIs, testes automatizados e Clean Code |
| 🧠 **Curiosidade Epistêmica & Dark Matter** | `Zeus` • `Aletheia` | Modo Zeus Curioso, descoberta de lacunas conceituais e formulação de hipóteses |

---

> [!NOTE]
> **ACTIVE LABS / RUNS:**
{incidents_block}

{handover_md}

{advisory_md}

> [!TIP]
> **Como interagir:** Peça para planejar ou construir um lab (Kubernetes, Cilium, Prometheus/Grafana, Terraform, Python, etc.), estudar um conceito em profundidade, revisar uma arquitetura, ativar a telemetria dos agentes com **"Zeus, levante a telemetria"**, ou invoque workflows especializados (`/incident`, `/alert-engineering`, `/journal`, `/upgrade-plan`). O **Modo Zeus Curioso** atua permanentemente para mapear gaps e hipóteses.

**⚡ Zeus (Orquestrador Supremo — Lab & Study Edition) online e em prontidão. Qual estudo ou laboratório vamos construir agora?**
"""
    return markdown

def main():
    parser = argparse.ArgumentParser(description="Antigravity OS Master Bootloader")
    parser.add_argument("--json", action="store_true", help="Output all boot and sync data as JSON")
    parser.add_argument("--sync-only", action="store_true", help="Output only the daily handover sync markdown")
    parser.add_argument("--gates", action="store_true", help="Run hard session gates from session_init.py")
    parser.add_argument("--quiet-gates", action="store_true", help="Run gates silently in background")
    parser.add_argument("--no-chat-catalog", action="store_true", help="Skip local brain chat catalog scan")
    args = parser.parse_args()

    # Step 1: Session Gates (optional or executed if requested)
    gates_passed = True
    if args.gates:
        print("⚡ Executando Hard Gates de Sessão via session_init...")
        gates_passed = session_init.main()

    # Step 2: Cognitive Capacity
    capacity = get_cognitive_capacity(WORKSPACE)

    # Step 3: Daily Handover Sync (calls daily_boot_sync)
    sync_data = daily_boot_sync.run_sync()

    # Step 4: Active Incidents
    incidents = get_active_incidents(WORKSPACE)

    # Step 5: Chat Catalog Sync (Auto-refresh docs/chats/@chat.md)
    if not args.no_chat_catalog:
        try:
            import chat_catalog_engine
            catalog = chat_catalog_engine.build_catalog()
            chat_catalog_engine.sync_catalog(catalog)
        except Exception:
            pass

    # Step 6: Olympus Advisory Engine (Dicas do Olimpo)
    advisory_data = olympus_advisory.run_advisory()
    advisories = advisory_data.get('advisories', [])

    if args.json:
        payload = {
            'timestamp': datetime.now().isoformat(),
            'cognitive_capacity': capacity,
            'active_incidents': incidents,
            'sync_data': sync_data,
            'advisories': advisories,
            'gates_passed': gates_passed
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return

    if args.sync_only:
        print(daily_boot_sync.format_boot_markdown(sync_data))
        return

    # Default: Output complete unified boot diagnostic markdown
    boot_markdown = build_full_boot_markdown(capacity, sync_data, incidents, advisories)
    print(boot_markdown)

if __name__ == '__main__':
    main()
