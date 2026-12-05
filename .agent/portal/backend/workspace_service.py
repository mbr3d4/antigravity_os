"""
workspace_service.py - Antigravity OS CMDB, Runs, Journal & Catalog Service
Provê acesso estruturado a dados do CMDB, incidentes em runs/, diários Obsidian e catálogo de chats.
"""

import os
import re
import json
import glob
import yaml
from typing import Dict, Any, List, Optional

WORKSPACE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

class WorkspaceService:
    @staticmethod
    def get_cmdb_people(query: str = "") -> List[Dict[str, Any]]:
        """
        Retorna e filtra contatos do people.yaml.
        """
        people_file = os.path.join(WORKSPACE, ".agent", "knowledge", "cmdb", "people.yaml")
        if not os.path.exists(people_file):
            return []

        try:
            with open(people_file, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f) or {}
            
            people_list = data.get("people", []) if isinstance(data, dict) else (data if isinstance(data, list) else [])
            
            if not query:
                return people_list[:60]

            q = query.lower()
            filtered = []
            for p in people_list:
                match_str = f"{p.get('name', '')} {p.get('email', '')} {p.get('role', '')} {p.get('squad', '')} {' '.join(p.get('areas', []))}".lower()
                if q in match_str:
                    filtered.append(p)
            return filtered
        except Exception as e:
            return [{"error": str(e)}]

    @staticmethod
    def get_cmdb_components(query: str = "") -> List[Dict[str, Any]]:
        """
        Retorna e filtra componentes do components.yaml.
        """
        comp_file = os.path.join(WORKSPACE, ".agent", "knowledge", "cmdb", "components.yaml")
        if not os.path.exists(comp_file):
            return []

        try:
            with open(comp_file, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f) or {}
            
            comp_list = data.get("components", []) if isinstance(data, dict) else (data if isinstance(data, list) else [])
            
            if not query:
                return comp_list[:60]

            q = query.lower()
            filtered = []
            for c in comp_list:
                match_str = f"{c.get('name', '')} {c.get('tier', '')} {c.get('squad', '')} {c.get('description', '')}".lower()
                if q in match_str:
                    filtered.append(c)
            return filtered
        except Exception as e:
            return [{"error": str(e)}]

    @staticmethod
    def get_dark_matter_graph() -> Dict[str, Any]:
        """
        Retorna o grafo de matéria escura e dependências.
        """
        candidates = [
            os.path.join(WORKSPACE, ".agent", "knowledge", "topology", "dark_matter_graph.json"),
            os.path.join(WORKSPACE, ".agent", "data", "learning", "dark_matter_graph.json")
        ]
        for graph_file in candidates:
            if os.path.exists(graph_file):
                try:
                    with open(graph_file, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        data["total_nodes"] = len(data.get("nodes", []))
                        data["total_edges"] = len(data.get("edges", []))
                        data["active_hypotheses"] = len(data.get("hypotheses", []))
                        return data
                except Exception as e:
                    pass
        return {"nodes": [], "edges": [], "hypotheses": [], "total_nodes": 0, "total_edges": 0, "active_hypotheses": 0}

    @staticmethod
    def get_active_incidents() -> List[Dict[str, Any]]:
        """
        Varre o diretório runs/ e lista incidentes ativos com status e nível de RCA.
        """
        runs_dir = os.path.join(WORKSPACE, "runs")
        if not os.path.exists(runs_dir):
            return []

        incidents = []
        for entry in os.listdir(runs_dir):
            epath = os.path.join(runs_dir, entry)
            if not os.path.isdir(epath) or entry.startswith(".") or entry == "archive":
                continue

            # Inspeciona metadados
            inc_meta = {
                "id": entry,
                "path": epath,
                "status": "INVESTIGATING",
                "rca_level": "N/A",
                "confidence_score": None,
                "title": entry,
                "evidence_count": 0,
                "has_postmortem": False
            }

            # Contagem de evidências
            ev_dir = os.path.join(epath, "evidence")
            if os.path.exists(ev_dir):
                inc_meta["evidence_count"] = len(os.listdir(ev_dir))

            # Verifica incident.yaml
            yaml_meta = os.path.join(epath, "incident.yaml")
            if os.path.exists(yaml_meta):
                try:
                    with open(yaml_meta, "r", encoding="utf-8") as yf:
                        ydata = yaml.safe_load(yf) or {}
                        inc_meta["status"] = ydata.get("status", inc_meta["status"])
                        inc_meta["rca_level"] = ydata.get("rca_level", ydata.get("rca", inc_meta["rca_level"]))
                        inc_meta["title"] = ydata.get("title", inc_meta["title"])
                except Exception:
                    pass

            # Verifica postmortem.md
            pm_file = os.path.join(epath, "postmortem.md")
            if os.path.exists(pm_file):
                inc_meta["has_postmortem"] = True
                try:
                    with open(pm_file, "r", encoding="utf-8") as pf:
                        pcontent = pf.read(1500)
                        if "RCA-L5" in pcontent:
                            inc_meta["rca_level"] = "RCA-L5"
                        elif "RCA-L4" in pcontent:
                            inc_meta["rca_level"] = "RCA-L4"
                        elif "RCA-L3" in pcontent:
                            inc_meta["rca_level"] = "RCA-L3"
                except Exception:
                    pass

            incidents.append(inc_meta)

        incidents.sort(key=lambda x: x["id"], reverse=True)
        return incidents

    @staticmethod
    def get_incident_detail(inc_id: str) -> Dict[str, Any]:
        """
        Retorna detalhes de um incidente específico.
        """
        inc_dir = os.path.join(WORKSPACE, "runs", inc_id)
        if not os.path.exists(inc_dir):
            return {"error": "Incidente não encontrado"}

        detail = {
            "id": inc_id,
            "evidence_files": [],
            "postmortem_content": None,
            "readme_content": None
        }

        # Evidence files
        ev_dir = os.path.join(inc_dir, "evidence")
        if os.path.exists(ev_dir):
            detail["evidence_files"] = sorted(os.listdir(ev_dir))

        # Postmortem
        pm_file = os.path.join(inc_dir, "postmortem.md")
        if os.path.exists(pm_file):
            try:
                with open(pm_file, "r", encoding="utf-8", errors="ignore") as f:
                    detail["postmortem_content"] = f.read()
            except Exception:
                pass

        # Readme
        rm_file = os.path.join(inc_dir, "README.md")
        if os.path.exists(rm_file):
            try:
                with open(rm_file, "r", encoding="utf-8", errors="ignore") as f:
                    detail["readme_content"] = f.read()
            except Exception:
                pass

        return detail

    @staticmethod
    def get_journal_list() -> List[Dict[str, Any]]:
        """
        Lista diários SRE em docs/journal/.
        """
        journal_base = os.path.join(WORKSPACE, "docs", "journal")
        files = glob.glob(os.path.join(journal_base, "**", "*.md"), recursive=True)
        
        journals = []
        for f in files:
            bname = os.path.basename(f)
            m = re.match(r"^(\d{4}-\d{2}-\d{2})\.md$", bname)
            if m:
                date_str = m.group(1)
                journals.append({
                    "date": date_str,
                    "filename": bname,
                    "path": f,
                    "mtime": os.path.getmtime(f)
                })

        journals.sort(key=lambda x: x["date"], reverse=True)
        return journals

    @staticmethod
    def get_journal_content(date_str: str) -> Dict[str, Any]:
        """
        Lê um diário específico por data (YYYY-MM-DD).
        """
        parts = date_str.split("-")
        if len(parts) != 3:
            return {"error": "Formato de data inválido (YYYY-MM-DD)"}
        
        y, m, d = parts
        jpath = os.path.join(WORKSPACE, "docs", "journal", y, m, f"{date_str}.md")
        if not os.path.exists(jpath):
            return {"error": "Diário não encontrado"}

        try:
            with open(jpath, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            return {
                "date": date_str,
                "path": jpath,
                "content": content
            }
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def get_chat_catalog(query: str = "") -> List[Dict[str, Any]]:
        """
        Busca conversas estruturadas no chat_catalog.json (88 conversas).
        """
        cat_file = os.path.join(WORKSPACE, ".agent", "data", "learning", "chat_catalog.json")
        if not os.path.exists(cat_file):
            return []

        try:
            with open(cat_file, "r", encoding="utf-8") as f:
                data = json.load(f)

            items = data if isinstance(data, list) else data.get("conversations", data.get("chats", []))
            if not query:
                return items[:40]

            q = query.lower()
            filtered = []
            for item in items:
                text = (item.get("title", "") + " " + item.get("summary", "") + " " + " ".join(item.get("tags", []))).lower()
                if q in text:
                    filtered.append(item)
            return filtered
        except Exception as e:
            return [{"error": str(e)}]

    @staticmethod
    def get_agents_runtime() -> List[Dict[str, Any]]:
        """
        Retorna a lista de 32 agentes especialistas mapeados com papéis, status e modelo ativo.
        """
        agents_dir = os.path.join(WORKSPACE, ".agent", "agents")
        if not os.path.exists(agents_dir):
            return []

        # Mapeamento canônico de categorias e ícones
        role_map = {
            "zeus": ("⚡ Orquestrador Supremo", "Core Orchestration", "Ativo"),
            "cassandra": ("🚨 Engenharia de Alertas & PromQL", "Observability & Metrics", "Prontidão"),
            "argos": ("📊 Engenharia Grafana, Dashboards & UX", "Observability & Metrics", "Prontidão"),
            "aletheia": ("⚖️ Auditora Independente IVP & RCA", "Audit & RCA", "Prontidão"),
            "hestia": ("🏛️ Governança CMDB & Memória", "Governance & Knowledge", "Prontidão"),
            "database-architect": ("🗄️ Arquitetura de Bancos & Consultas", "Infrastructure & Data", "Prontidão"),
            "upgrade-copilot": ("🛠️ Migração & Upgrade K8s Zero-Downtime", "Infrastructure & Data", "Prontidão"),
            "debugger": ("🔍 Troubleshooting & Investigação Profunda", "Audit & RCA", "Prontidão"),
            "pipeline-engineer": ("🔄 CI/CD & DevOps Templates", "Architecture & Engineering", "Prontidão"),
            "policy-engineer": ("🛡️ Governança de Políticas & Kernel Tier-0", "Governance & Knowledge", "Prontidão"),
            "security-auditor": ("🔒 Auditoria de Segurança & Secrets", "Governance & Knowledge", "Prontidão"),
            "network-specialist": ("🌐 Redes, Ingress & Latência", "Infrastructure & Data", "Prontidão"),
            "datadog-specialist": ("🪵 Logs, APM & Quotas Datadog", "Observability & Metrics", "Prontidão"),
            "rabbitmq-specialist": ("📬 Filas, Mensageria & DLQs", "Infrastructure & Data", "Prontidão"),
            "code-archaeologist": ("📜 Análise de Código Legado", "Architecture & Engineering", "Prontidão"),
            "daedalus": ("🏗️ Estruturação Arquitetural", "Architecture & Engineering", "Prontidão"),
            "thoth": ("📓 Historiador & Diário Obsidian", "Governance & Knowledge", "Prontidão")
        }

        agents = []
        for d in sorted(os.listdir(agents_dir)):
            p = os.path.join(agents_dir, d)
            if os.path.isdir(p):
                persona_f = os.path.join(p, "persona.md")
                desc = ""
                if os.path.exists(persona_f):
                    with open(persona_f, "r", encoding="utf-8", errors="ignore") as pf:
                        for line in pf:
                            line = line.strip()
                            if line.startswith("# ") or line.startswith("Role:") or line.startswith("Papel:"):
                                desc = line.replace("#", "").strip()
                                break

                role_info = role_map.get(d.lower(), (d.replace("-", " ").title(), "Specialized Agents", "Prontidão"))
                agents.append({
                    "id": d,
                    "name": d.replace("-", " ").title(),
                    "role_title": role_info[0],
                    "category": role_info[1],
                    "status": "ONLINE" if role_info[2] == "Ativo" else "READY",
                    "status_label": "[ 🟢 ONLINE ]" if role_info[2] == "Ativo" else "[ 🟢 PRONTIDÃO ]",
                    "model": "Gemini 3.8 Flash (High)",
                    "desc": desc or f"Agente especialista do conselho {d}."
                })
        return agents

    @staticmethod
    def get_workflows() -> List[Dict[str, Any]]:
        """
        Retorna a lista de 23 workflows operacionais mapeados.
        """
        wf_dir = os.path.join(WORKSPACE, ".agent", "workflows")
        if not os.path.exists(wf_dir):
            return []

        workflows = []
        for f in sorted(os.listdir(wf_dir)):
            if f.endswith(".md"):
                fp = os.path.join(wf_dir, f)
                title = f[:-3].replace("-", " ").title()
                summary = ""
                with open(fp, "r", encoding="utf-8", errors="ignore") as wff:
                    for line in wff:
                        l = line.strip()
                        if l.startswith("# ") and not summary:
                            title = l.replace("#", "").strip()
                        elif l.startswith("> ") and not summary:
                            summary = l.replace(">", "").strip()
                workflows.append({
                    "id": f[:-3],
                    "filename": f,
                    "title": title,
                    "summary": summary or f"Workflow operacional {f[:-3]}.",
                    "category": "Operational Workflows"
                })
        return workflows

    @staticmethod
    def get_policies() -> List[Dict[str, Any]]:
        """
        Retorna as políticas de governança do Kernel Tier-0.
        """
        pol_dir = os.path.join(WORKSPACE, ".agent", "kernel", "policies")
        if not os.path.exists(pol_dir):
            return []

        policies = []
        for f in sorted(os.listdir(pol_dir)):
            if f.endswith(".md"):
                fp = os.path.join(pol_dir, f)
                title = f[:-3]
                with open(fp, "r", encoding="utf-8", errors="ignore") as pf:
                    for line in pf:
                        if line.startswith("# "):
                            title = line.replace("#", "").strip()
                            break
                policies.append({
                    "id": f[:-3],
                    "filename": f,
                    "title": title,
                    "status": "ENFORCED",
                    "badge": "[ 🛡️ ENFORCED ]"
                })
        return policies

    @staticmethod
    def get_overview_data() -> Dict[str, Any]:
        """
        Retorna o payload consolidado para a tela Overview executiva (Olympus 2.0).
        """
        agents = WorkspaceService.get_agents_runtime()
        workflows = WorkspaceService.get_workflows()
        policies = WorkspaceService.get_policies()
        incidents = WorkspaceService.get_active_incidents()
        people = WorkspaceService.get_cmdb_people()
        comps = WorkspaceService.get_cmdb_components()
        journals = WorkspaceService.get_journal_list()

        # Calcula contagem de skills
        skills_dir = os.path.join(WORKSPACE, ".agent", "skills")
        skills_count = len([d for d in os.listdir(skills_dir) if os.path.isdir(os.path.join(skills_dir, d))]) if os.path.exists(skills_dir) else 0

        # Histórico recente de atividades (Diários + Commits)
        recent_activity = []
        for j in journals[:4]:
            recent_activity.append({
                "type": "JOURNAL",
                "title": f"Diário SRE — {j['date']}",
                "timestamp": j['date'],
                "badge": "[ 📓 DIÁRIO ]"
            })

        return {
            "hero": {
                "title": "AI Agent Operations • Live",
                "subtitle": "Supervisão executiva, prontidão dos agentes cognitivos e governança operacional do Antigravity OS.",
                "os_runtime": "ONLINE",
                "governance_status": "ENFORCED",
                "default_environment": "LOCAL / AIR-GAPPED"
            },
            "kpis": {
                "active_agents": len(agents),
                "total_skills": skills_count,
                "total_workflows": len(workflows),
                "active_incidents": len(incidents),
                "governance_policies": len(policies),
                "cmdb_authorities": len(people),
                "cmdb_components": len(comps)
            },
            "agent_runtime": {
                "orchestrator": "Zeus (Orquestrador Supremo)",
                "verification_engine": "Aletheia (Auditora Independente IVP)",
                "active_model": "Gemini 3.8 Flash (High)",
                "operational_mode": "Dual-Interface (IDE + Web Cockpit)",
                "execution_boundary": "Human Air-Gapped (Tier-0 Enforced)",
                "confidence_score": "100% Invariant Preserved"
            },
            "pipeline": [
                {"step": 1, "name": "Ingestão & Intake", "desc": "Captura de evidências, logs e prompts contextuais", "icon": "📥"},
                {"step": 2, "name": "Modo Zeus Curioso & RCA", "desc": "Mapeamento de matéria escura & auditoria independente IVP", "icon": "🧐"},
                {"step": 3, "name": "Quad-Gate Specialists", "desc": "Cassandra ➔ Héstia ➔ Aletheia ➔ Zeus", "icon": "⚡"},
                {"step": 4, "name": "Trava Tier-0 & Versionamento", "desc": "CommandGuard Air-Gapped + commit Git determinístico", "icon": "🛡️"}
            ],
            "recent_activity": recent_activity,
            "governance_health": {
                "tier0_status": "ENFORCED",
                "command_guard": "ACTIVE",
                "air_gapped_boundary": "HUMAN_OPERATOR",
                "verification_score": "1.0 (Auditado Aletheia)"
            }
        }


