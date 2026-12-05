#!/usr/bin/env python3
"""
postmortem_action_tracker.py - Rastreador de Action Items e Lições Aprendidas de Postmortems
Antigravity OS - SRE Observability Tooling (Tier-0 Safe / Governança SRE)

Varre recursivamente o acervo de postmortems em docs/postmortems/*.md, extrai todas as
ações corretivas/preventivas, identifica pendências, squads devedoras, prazos e itens
atrasados em relação à data atual, gerando um dashboard executivo para a Governança SRE.
"""

import os
import sys
import re
import json
import argparse
from datetime import datetime

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
POSTMORTEMS_DIR = os.path.join(WORKSPACE_ROOT, 'docs', 'postmortems')

CURRENT_DATE = datetime(2026, 9, 17)

def extract_frontmatter(content):
    meta = {}
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            fm_text = parts[1]
            for line in fm_text.splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta

def parse_postmortem_actions(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        return []

    basename = os.path.basename(filepath)
    fm = extract_frontmatter(content)
    incident_id = fm.get("id", basename.replace(".md", ""))
    incident_title = fm.get("title", incident_id)
    incident_date = fm.get("date", "")

    actions = []

    # Find Action Items section
    # Match headers like "## 6. Action Items", "## Lições Aprendidas & Action Items", etc.
    ai_match = re.search(r'##\s+.*?Action Items.*?\n(.*?)(?=\n##\s+|$)', content, re.DOTALL | re.IGNORECASE)
    if not ai_match:
        # Fallback to "Plano de Ação"
        ai_match = re.search(r'##\s+.*?Plano de Ação.*?\n(.*?)(?=\n##\s+|$)', content, re.DOTALL | re.IGNORECASE)

    if not ai_match:
        return []

    section_text = ai_match.group(1)

    # Case A: Markdown Table
    # Looks for lines with | Prioridade | Ação | Responsável | Prazo | [Status]
    table_lines = [l.strip() for l in section_text.splitlines() if l.strip().startswith('|') and l.strip().endswith('|')]
    if len(table_lines) >= 3:
        header = [c.strip().lower() for c in table_lines[0].strip('|').split('|')]
        for line in table_lines[2:]:
            cols = [c.strip() for c in line.strip('|').split('|')]
            if len(cols) >= 3:
                prio = cols[0].replace('*', '').strip()
                action_text = cols[1].replace('*', '').strip()
                owner = cols[2].replace('*', '').strip()
                deadline = cols[3].replace('*', '').strip() if len(cols) > 3 else "N/D"
                status_raw = cols[4].strip() if len(cols) > 4 else ""

                status = "PENDENTE"
                if "conclu" in status_raw.lower() or "conclu" in action_text.lower():
                    status = "CONCLUÍDO"
                elif "delegad" in status_raw.lower() or "delegad" in action_text.lower() or "k8s" in owner.lower():
                    status = "DELEGADO"
                elif "andamento" in status_raw.lower():
                    status = "EM ANDAMENTO"

                actions.append({
                    "incident_id": incident_id,
                    "incident_title": incident_title,
                    "action": action_text,
                    "priority": prio or "MÉDIA",
                    "owner": owner or "SRE",
                    "deadline": deadline,
                    "status": status,
                    "file": basename
                })

    # Case B: Numbered / Bullet list with tags (e.g. 1. **[Delegado - K8s]** Ação...)
    list_items = re.findall(r'(?:^\s*[\d\*\-]+\.?\s*)(.+)', section_text, re.MULTILINE)
    for item in list_items:
        if item.startswith('|') or len(item) < 10:
            continue
        tag_match = re.search(r'\[([^\]]+)\]', item)
        tag = tag_match.group(1) if tag_match else ""
        clean_text = re.sub(r'\[[^\]]+\]', '', item).replace('*', '').strip()

        status = "PENDENTE"
        owner = "SRE"
        prio = "MÉDIA"

        tag_lower = tag.lower()
        if "conclu" in tag_lower:
            status = "CONCLUÍDO"
        elif "delegad" in tag_lower:
            status = "DELEGADO"
            if "-" in tag:
                owner = tag.split("-")[-1].strip()
        elif "pendente" in tag_lower:
            status = "PENDENTE"
            if "-" in tag:
                owner = tag.split("-")[-1].strip()

        # Check if already added via table
        if not any(a["action"] == clean_text for a in actions):
            actions.append({
                "incident_id": incident_id,
                "incident_title": incident_title,
                "action": clean_text,
                "priority": prio,
                "owner": owner,
                "deadline": "Em aberto",
                "status": status,
                "file": basename
            })

    return actions

def scan_all_postmortems():
    all_actions = []
    if not os.path.exists(POSTMORTEMS_DIR):
        return []

    for item in sorted(os.listdir(POSTMORTEMS_DIR)):
        if item.endswith('.md') and not item.endswith('.redacted'):
            fpath = os.path.join(POSTMORTEMS_DIR, item)
            acts = parse_postmortem_actions(fpath)
            all_actions.extend(acts)

    return all_actions

def print_dashboard(actions, status_filter=None, squad_filter=None):
    filtered = actions
    if status_filter and status_filter.upper() != "ALL":
        filtered = [a for a in filtered if a["status"].upper() == status_filter.upper()]
    if squad_filter:
        filtered = [a for a in filtered if squad_filter.lower() in a["owner"].lower()]

    total = len(actions)
    done = sum(1 for a in actions if a["status"] == "CONCLUÍDO")
    pending = sum(1 for a in actions if a["status"] == "PENDENTE")
    delegated = sum(1 for a in actions if a["status"] == "DELEGADO")

    print(f"\n📋 SRE POSTMORTEM ACTION TRACKER — DASHBOARD EXECUTIVO")
    print(f"Data Base: 2026-09-17 | Total de Postmortems Auditados: {len(set(a['file'] for a in actions))}")
    print(f"Total de Ações: {total} | 🟢 Concluídas: {done} | ⏳ Pendentes: {pending} | 🤝 Delegadas a Terceiros: {delegated}")
    print("=" * 105)
    print(f"| {'Incidente':<20} | {'Status':<12} | {'Prioridade':<10} | {'Responsável':<20} | {'Ação Preventiva':<32} |")
    print("-" * 105)

    for a in filtered:
        status_badge = f"[{a['status']}]"
        inc_short = a['incident_id'][:20]
        act_short = a['action'][:32] + ("..." if len(a['action']) > 32 else "")
        owner_short = a['owner'][:20]
        prio_short = a['priority'][:10]
        print(f"| {inc_short:<20} | {status_badge:<12} | {prio_short:<10} | {owner_short:<20} | {act_short:<32} |")

    print("=" * 105)
    print(f"Exibindo {len(filtered)} de {total} itens de ação.\n")

def main():
    parser = argparse.ArgumentParser(description="Rastreador de Action Items de Postmortems")
    parser.add_argument("--status", choices=["all", "pending", "concluído", "concluido", "delegado"], default="all", help="Filtro por status")
    parser.add_argument("--squad", type=str, help="Filtro por squad ou responsável")
    parser.add_argument("--json", action="store_true", help="Retorna os dados em formato JSON")
    args = parser.parse_args()

    actions = scan_all_postmortems()

    if args.json:
        print(json.dumps(actions, indent=2, ensure_ascii=False))
    else:
        status_filter = args.status
        if status_filter == "concluido":
            status_filter = "CONCLUÍDO"
        print_dashboard(actions, status_filter=status_filter, squad_filter=args.squad)

if __name__ == "__main__":
    main()
