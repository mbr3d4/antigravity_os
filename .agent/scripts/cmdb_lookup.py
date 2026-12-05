#!/usr/bin/env python3
"""
cmdb_lookup.py - Localizador Rápido e Otimizado de Entidades do CMDB LabPlatform
Antigravity OS - SRE Observability Tooling (Tier-0 Safe / Read-Only)

Permite buscas instantâneas (<50ms) por Componentes, Squads, Pessoas, Canais Slack
e Políticas de Escalonamento em .agent/knowledge/cmdb/, economizando mais de 98%
de tokens no contexto do LLM ao evitar leitura de arquivos YAML monolíticos.
"""

import os
import sys
import yaml
import json
import argparse
import re

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CMDB_DIR = os.path.join(WORKSPACE_ROOT, '.agent', 'knowledge', 'cmdb')

def load_yaml(filename):
    path = os.path.join(CMDB_DIR, filename)
    if not os.path.exists(path):
        return {}
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f) or {}
    except Exception as e:
        print(f"⚠️ Erro ao carregar {filename}: {e}", file=sys.stderr)
        return {}

def search_components(query, components_data):
    results = []
    comps = components_data.get("components", {})
    query_lower = query.lower()
    for name, data in comps.items():
        if query_lower in name.lower() or query_lower in str(data.get("description", "")).lower() or query_lower in str(data.get("team", "")).lower():
            results.append({
                "type": "Componente",
                "name": name,
                "team": data.get("team", "N/D"),
                "support_channel": data.get("support_channel", "N/D"),
                "segment": data.get("segment", "N/D"),
                "description": data.get("description", ""),
                "dependencies": data.get("dependencies", [])
            })
    return results

def search_teams(query, teams_data):
    results = []
    teams = teams_data.get("teams", {})
    query_lower = query.lower()
    for name, data in teams.items():
        display_name = data.get("name", name)
        desc = data.get("description", "")
        manager = data.get("manager", "")
        if query_lower in name.lower() or query_lower in display_name.lower() or query_lower in desc.lower() or query_lower in manager.lower():
            results.append({
                "type": "Squad/Time",
                "id": name,
                "name": display_name,
                "manager": manager,
                "description": desc
            })
    return results

def search_people(query, people_data):
    results = []
    people = people_data.get("people", {})
    query_lower = query.lower()
    for username, data in people.items():
        name = data.get("name", username)
        role = data.get("role", "")
        team = data.get("team", "")
        email = data.get("email", "")
        if query_lower in username.lower() or query_lower in name.lower() or query_lower in role.lower() or query_lower in team.lower():
            results.append({
                "type": "Pessoa/SRE",
                "username": username,
                "name": name,
                "role": role,
                "team": team,
                "email": email
            })
    return results

def search_channels(query, channels_data):
    results = []
    channels = channels_data.get("channels", {})
    query_lower = query.lower()
    for ch_name, data in channels.items():
        env = data.get("environment", "")
        purpose = data.get("purpose", "")
        lead = data.get("lead", "")
        tier = data.get("tier", "")
        if query_lower in ch_name.lower() or query_lower in purpose.lower() or query_lower in lead.lower() or query_lower in env.lower():
            results.append({
                "type": "Canal Slack",
                "channel": ch_name,
                "env": env,
                "purpose": purpose,
                "lead": lead,
                "tier": tier
            })
    return results

def search_alert_labels(query, alert_data):
    results = []
    labels = alert_data.get("label_taxonomy", {})
    query_lower = query.lower()
    for lbl_name, data in labels.items():
        desc = str(data.get("description", ""))
        cat = str(data.get("category", ""))
        status = str(data.get("status", "active"))
        if query_lower in lbl_name.lower() or query_lower in desc.lower() or query_lower in cat.lower():
            results.append({
                "type": "Label de Alerta",
                "name": lbl_name,
                "category": cat,
                "required": data.get("required", False),
                "type_name": data.get("type", "string"),
                "allowed_values": data.get("allowed_values", []),
                "description": desc,
                "example": data.get("example", ""),
                "status": status,
                "replacement": data.get("replacement", None)
            })
    return results

def search_alert_legacy(query, alert_data):
    results = []
    matrix = alert_data.get("legacy_translation_matrix", [])
    query_lower = query.lower()
    for item in matrix:
        leg = str(item.get("legacy_label", ""))
        v8 = str(item.get("v8_contract", ""))
        action = str(item.get("action", ""))
        if query_lower in leg.lower() or query_lower in v8.lower() or query_lower in action.lower():
            results.append({
                "type": "De-Para Alerta (V1 -> V8)",
                "legacy_label": leg,
                "v8_contract": v8,
                "action": action
            })
    return results

def search_doc_anchors(query, doc_data):
    results = []
    alert_anchors = doc_data.get("alert_anchors", {})
    query_lower = query.lower()
    for anc, url in alert_anchors.items():
        if query_lower in anc.lower() or query_lower in url.lower():
            results.append({
                "type": "Âncora de Alerta (Doc)",
                "anchor": anc,
                "url": url,
                "category": "Alerta / Runbook"
            })
    return results



def print_table_format(results):
    if not results:
        print("🔍 Nenhuma entidade encontrada com os critérios informados.")
        return
        
    print(f"\n🏛️ CMDB LOOKUP RESULTS ({len(results)} encontrada(s)):")
    print("=" * 80)
    for r in results:
        rtype = r.get("type", "Entidade")
        if rtype == "Componente":
            print(f"📦 [COMPONENTE] {r['name']}")
            print(f"   • Squad/Team: {r['team']} | Canal: {r['support_channel']} | Segmento: {r['segment']}")
            if r['description']:
                print(f"   • Descrição: {r['description']}")
            if r['dependencies']:
                print(f"   • Dependências: {', '.join(r['dependencies'])}")
        elif rtype == "Squad/Time":
            print(f"👥 [SQUAD/TIME] {r['name']} (id: `{r['id']}`)")
            print(f"   • Lead/Manager: {r['manager']}")
            if r['description']:
                print(f"   • Escopo: {r['description']}")
        elif rtype == "Pessoa/SRE":
            print(f"👤 [PESSOA/SRE] {r['name']} (@{r['username']})")
            print(f"   • Cargo: {r['role']} | Time: {r['team']}")
            if r['email']:
                print(f"   • Contato: {r['email']}")
        elif rtype == "Canal Slack":
            print(f"💬 [CANAL SLACK] #{r['channel']} [{r['env']}] Tier: {r['tier']}")
            print(f"   • Finalidade: {r['purpose']}")
            if r['lead']:
                print(f"   • Lead/Referência: {r['lead']}")
        elif rtype == "Label de Alerta":
            req_str = "OBRIGATÓRIO" if r['required'] else "OPCIONAL"
            status_badge = f"[{r['status'].upper()}]"
            print(f"🏷️ [LABEL ALERTA] `{r['name']}` ({status_badge} - {req_str})")
            print(f"   • Categoria: {r['category']} | Tipo: {r['type_name']}")
            print(f"   • Descrição: {r['description']}")
            if r['allowed_values']:
                print(f"   • Valores permitidos: {', '.join(r['allowed_values'])}")
            if r['example']:
                print(f"   • Exemplo: `{r['example']}`")
            if r['replacement']:
                print(f"   • ⚠️ Substituição recomendada (V8): `{r['replacement']}`")
        elif rtype == "De-Para Alerta (V1 -> V8)":
            print(f"🔄 [DE-PARA V8] Legado: `{r['legacy_label']}` ➔ V8: `{r['v8_contract']}`")
            print(f"   • Ação Requerida: {r['action']}")
        elif rtype == "Âncora de Alerta (Doc)":
            print(f"📖 [DOC / RUNBOOK] Âncora: `{r['anchor']}`")
            print(f"   • URL Canônica: {r['url']}")
            print(f"   • Categoria: {r['category']}")
        print("-" * 80)

def print_alert_rules():
    print("""
📜 REGIMENTO INTERNO DE GOVERNANÇA DE ALERTAS SRE (CONTRATO V8)
================================================================================
🏛️ 4 PILARES DO CONTRATO:
  1. Contexto:        lab-app_app, namespace, pod, node, cluster (Onde & O Quê)
  2. Classificação:   priority (P1-P4), lab-app_severity (critical, warning, info, vulnerability)
  3. Responsabilidade: responder_team (Squad/Time oficial no CMDB)
  4. Política Entrega: delivery_policy (oncall, internal, executive), notification_template (observability)

🛡️ KUSTOMIZE SAFETY RULES (JSON6902):
  • Todo patch em /spec/groups/0/rules/N/expr DEVE ter um 'op: test' prévio verificando o alert!
  • Proibido 'op: replace' no path raiz (/spec/templates/0/values/alerts_settings).
  • Divergências intencionais entre PRD e STG/DEV devem ser respeitadas.

📊 PROMQL ENGINEERING (CASSANDRA PROTOCOL):
  • Proibição de Blind Queries: validar sempre existência em data/metrics_catalog/.
  • Proibição de redundância: links do Grafana Explore DEVEM ter queries de drill-down (topk, status HTTP).
  • Calibração contra Drift de Capacidade: avaliar percentis dos últimos 7 a 30 dias.
================================================================================
Base de dados completa em: .agent/knowledge/cmdb/alert_governance.yaml
""")

def main():
    parser = argparse.ArgumentParser(description="CMDB Lookup & Alert Governance - Antigravity OS")
    parser.add_argument("query", nargs="?", default="", help="Termo genérico para busca em todas as entidades")
    parser.add_argument("--component", "-c", type=str, help="Busca restrita a componentes")
    parser.add_argument("--squad", "-s", type=str, help="Busca restrita a squads/times")
    parser.add_argument("--person", "-p", type=str, help="Busca restrita a pessoas/colaboradores")
    parser.add_argument("--channel", type=str, help="Busca restrita a canais Slack")
    parser.add_argument("--alert-label", type=str, help="Busca restrita a labels de alertas no CMDB")
    parser.add_argument("--alert-de-para", type=str, help="Consulta de de-para de labels legadas para V8")
    parser.add_argument("--doc-anchor", type=str, help="Busca restrita a âncoras e runbooks de alertas na documentação")
    parser.add_argument("--alert-rules", action="store_true", help="Exibe o resumo do regimento interno de alertas V8")
    parser.add_argument("--json", action="store_true", help="Retorna os dados em formato JSON")
    args = parser.parse_args()

    if args.alert_rules:
        print_alert_rules()
        sys.exit(0)

    all_results = []
    
    if args.component:
        c_data = load_yaml("components.yaml")
        all_results.extend(search_components(args.component, c_data))
    elif args.squad:
        t_data = load_yaml("teams.yaml")
        all_results.extend(search_teams(args.squad, t_data))
    elif args.person:
        p_data = load_yaml("people.yaml")
        all_results.extend(search_people(args.person, p_data))
    elif args.channel:
        ch_data = load_yaml("slack_channels.yaml")
        all_results.extend(search_channels(args.channel, ch_data))
    elif args.alert_label:
        a_data = load_yaml("alert_governance.yaml")
        all_results.extend(search_alert_labels(args.alert_label, a_data))
    elif args.alert_de_para:
        a_data = load_yaml("alert_governance.yaml")
        all_results.extend(search_alert_legacy(args.alert_de_para, a_data))
    elif args.doc_anchor:
        d_data = load_yaml("doc_anchors.yaml")
        all_results.extend(search_doc_anchors(args.doc_anchor, d_data))
    elif args.query:
        c_data = load_yaml("components.yaml")
        t_data = load_yaml("teams.yaml")
        p_data = load_yaml("people.yaml")
        ch_data = load_yaml("slack_channels.yaml")
        a_data = load_yaml("alert_governance.yaml")
        d_data = load_yaml("doc_anchors.yaml")
        
        all_results.extend(search_components(args.query, c_data))
        all_results.extend(search_teams(args.query, t_data))
        all_results.extend(search_people(args.query, p_data))
        all_results.extend(search_channels(args.query, ch_data))
        all_results.extend(search_alert_labels(args.query, a_data))
        all_results.extend(search_alert_legacy(args.query, a_data))
        all_results.extend(search_doc_anchors(args.query, d_data))
    else:
        parser.print_help()
        sys.exit(0)

    if args.json:
        print(json.dumps(all_results, indent=2, ensure_ascii=False))
    else:
        print_table_format(all_results)


if __name__ == "__main__":
    main()
