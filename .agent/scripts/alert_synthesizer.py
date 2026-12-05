#!/usr/bin/env python3
"""
alert_synthesizer.py - Sintetizador & Auditor Holístico de Alertas SRE V8
Antigravity OS - SRE Observability Tooling (Tier-0 Safe / Read-Only)

Cruza automaticamente:
1. CMDB (Componentes, Squads, Pessoas, Políticas de Escalação e Canais Slack)
2. Regimento Interno & Contrato V8 (alert_governance.yaml)
3. Acervo de Incidentes e Postmortems (Causas reais e comandos kubectl de troubleshooting)
4. Dicionário de Métricas PromQL (Drill-down assertivo e Grafana Explore URL)
5. Validação de Documentação e Geração de Runbook (doc_url)
"""

import os
import sys
import yaml
import json
import argparse
import urllib.parse
from datetime import datetime

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CMDB_DIR = os.path.join(WORKSPACE_ROOT, '.agent', 'knowledge', 'cmdb')
RUNBOOKS_DIR = os.path.join(WORKSPACE_ROOT, 'docs', 'runbooks')
POSTMORTEMS_DIR = os.path.join(WORKSPACE_ROOT, 'docs', 'postmortems')

def load_yaml(filepath):
    if not os.path.exists(filepath):
        return {}
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f) or {}
    except Exception as e:
        print(f"⚠️ Erro ao carregar {filepath}: {e}", file=sys.stderr)
        return {}

def get_cmdb_data():
    components = load_yaml(os.path.join(CMDB_DIR, 'components.yaml')).get('components', {})
    teams = load_yaml(os.path.join(CMDB_DIR, 'teams.yaml')).get('teams', {})
    people = load_yaml(os.path.join(CMDB_DIR, 'people.yaml')).get('people', {})
    policies = load_yaml(os.path.join(CMDB_DIR, 'escalation_policies.yaml')).get('policies', {})
    alert_gov = load_yaml(os.path.join(CMDB_DIR, 'alert_governance.yaml'))
    doc_anchors = load_yaml(os.path.join(CMDB_DIR, 'doc_anchors.yaml'))
    return components, teams, people, policies, alert_gov, doc_anchors


def find_related_postmortems(keyword):
    """Varre os postmortems buscando causas e comandos kubectl passados."""
    causes = []
    commands = []
    if not os.path.exists(POSTMORTEMS_DIR):
        return causes, commands

    kw = keyword.lower()
    for root, _, files in os.walk(POSTMORTEMS_DIR):
        for f in files:
            if f.endswith('.md') or f.endswith('.txt'):
                path = os.path.join(root, f)
                try:
                    with open(path, 'r', encoding='utf-8', errors='ignore') as pfile:
                        content = pfile.read()
                        if kw in content.lower():
                            for line in content.splitlines():
                                if 'kubectl' in line and line.strip().startswith('`') or line.strip().startswith('kubectl'):
                                    cmd = line.strip().strip('`')
                                    if cmd not in commands and len(cmd) < 120:
                                        commands.append(cmd)
                                if 'causa raiz' in line.lower() or 'root cause' in line.lower():
                                    cleaned = line.replace('#', '').strip()
                                    if cleaned not in causes and len(cleaned) < 150:
                                        causes.append(cleaned)
                except Exception:
                    pass
    return causes[:3], commands[:3]

def generate_drill_down_query(metric_name, labels_dict=None):
    """Gera query analítica multi-dimensional para drill-down no Grafana Explore."""
    if 'queue' in metric_name or 'rabbitmq' in metric_name:
        return f"topk(10, sum by (vhost, queue) (rate({metric_name}[5m])))"
    elif 'nginx' in metric_name or 'http' in metric_name or 'request' in metric_name:
        return f"topk(10, sum by (status, ingress, namespace) (rate({metric_name}[5m])))"
    elif 'cpu' in metric_name:
        return f"topk(10, sum by (pod, namespace) (rate({metric_name}[5m])))"
    elif 'memory' in metric_name:
        return f"topk(10, sum by (pod, namespace) ({metric_name}))"
    else:
        return f"topk(10, sum by (pod, namespace) (rate({metric_name}[5m])))"

def build_grafana_explore_url(query):
    """Codifica a query de drill-down para o Grafana Explore."""
    left_state = {
        "datasource": "thanos-prod",
        "queries": [
            {
                "refId": "A",
                "expr": query,
                "range": True,
                "instant": False
            }
        ],
        "range": {
            "from": "now-1h",
            "to": "now"
        }
    }
    encoded = urllib.parse.quote(json.dumps(left_state))
    return f"https://${{GRAFANA_ADDRESS}}/explore?orgId=1&left={encoded}"

def synthesize_alert(component_name, alert_symptom, metric_name, threshold, for_duration="5m", priority="P2", severity="warning"):
    components, teams, people, policies, alert_gov, doc_anchors = get_cmdb_data()
    comp_info = components.get(component_name, {})
    
    squad_id = comp_info.get('team', 'sre-team')
    squad_info = teams.get(squad_id, {})
    squad_name = squad_info.get('name', squad_id)
    support_channel = comp_info.get('support_channel', '#sre-alerts')
    
    # Nomenclatura Canônica
    # Prefixo de tecnologia/componente limpo
    tech_prefix = component_name.replace('platform-service-', '').replace('lab-platform-', '').replace('-', '_').title().replace('_', '')
    alert_name = f"{tech_prefix}_{alert_symptom}"
    
    # Namespace inferido
    target_ns = component_name if 'platform-service' in component_name else 'monitoring'
    
    # Busca de inteligência em postmortems
    past_causes, past_commands = find_related_postmortems(tech_prefix)
    
    # Montagem de causas prováveis
    causes_list = past_causes if past_causes else [
        f"Degradação ou indisponibilidade no componente {component_name}.",
        "Saturação de recursos ou contenção de I/O / rede no cluster.",
        "Falha de comunicação de dependências upstream/downstream."
    ]
    
    # Montagem de comandos kubectl
    if not past_commands:
        diag_commands = [
            f"kubectl get pods -n {target_ns} -l app.kubernetes.io/name={component_name} -o wide",
            f"kubectl logs -n {target_ns} -l app.kubernetes.io/name={component_name} --tail=100",
            f"kubectl top pods -n {target_ns}"
        ]
    else:
        diag_commands = past_commands
        if not any(f"-n {target_ns}" in c for c in diag_commands):
            diag_commands.insert(0, f"kubectl get pods -n {target_ns}")

    # Drill-Down PromQL
    drill_query = generate_drill_down_query(metric_name)
    grafana_explore_url = build_grafana_explore_url(drill_query)
    
    # Documentação e Runbook (Resolução Canônica via doc_anchors.yaml)
    alert_anchors = doc_anchors.get("alert_anchors", {})
    runbook_path = os.path.join(RUNBOOKS_DIR, f"{alert_name}.md")
    
    if alert_name in alert_anchors:
        doc_url = alert_anchors[alert_name]
        runbook_exists = True
    elif alert_symptom in alert_anchors:
        doc_url = alert_anchors[alert_symptom]
        runbook_exists = True
    elif metric_name in alert_anchors:
        doc_url = alert_anchors[metric_name]
        runbook_exists = True
    else:
        doc_url = f"https://lab.app/doc/private/operation/processes/operational/monitoring/#{alert_name}"
        runbook_exists = os.path.exists(runbook_path)

    # Construção da Estrutura YAML V8
    yaml_obj = {
        "alert": alert_name,
        "annotations": {
            "summary": f"*[{priority}] [{severity}] {component_name}: {alert_symptom} em {{{{ $labels.namespace }}}}*",
            "description": (
                f"*Contexto:*\n"
                f"O componente {component_name} disparou anomalia de {alert_symptom}.\n"
                f"Valor medido: `{{{{ $value }}}}` (Limiar: `{threshold}`).\n\n"
                f"*Causas Prováveis:*\n" +
                "\n".join([f"- {c}" for c in causes_list]) + "\n\n"
                f"*Diagnóstico Imediato:*\n" +
                "\n".join([f"`{cmd}`" for cmd in diag_commands]) + "\n\n"
                f"*Drill-Down PromQL (Grafana Explore):*\n"
                f"Query analítica: `{drill_query}`\n"
                f"Link direto: <{grafana_explore_url}|Grafana Explore>\n\n"
                f"*Dashboards Recomendados:*\n"
                f"- <https://${{GRAFANA_ADDRESS}}/d/{component_name}|Painel Oficial {component_name}>\n\n"
                f"*Runbook:*\n"
                f"- <{doc_url}|Documentação Operacional>"
            )
        },
        "expr": f"{metric_name} {threshold}",
        "for": for_duration,
        "labels": {
            "lab-app_app": component_name,
            "priority": priority,
            "lab-app_severity": severity,
            "responder_team": squad_id,
            "delivery_policy": "oncall" if priority in ["P1", "P2"] else "internal",
            "notification_template": "observability",
            "doc_url": doc_url
        }
    }

    
    return yaml_obj, runbook_path, runbook_exists, {
        "alert_name": alert_name,
        "component": component_name,
        "squad": squad_name,
        "channel": support_channel,
        "drill_query": drill_query,
        "runbook_exists": runbook_exists
    }

def audit_alert_yaml(filepath):
    """Audita um manifesto PrometheusRule contra o Contrato V8."""
    if not os.path.exists(filepath):
        print(f"❌ Arquivo não encontrado: {filepath}", file=sys.stderr)
        return
        
    data = load_yaml(filepath)
    issues = []
    alerts_found = 0
    
    # Normalização para lidar com listas diretas de alertas ou manifestos PrometheusRule
    if isinstance(data, list):
        groups = [{"name": "root_rules", "rules": data}]
    elif isinstance(data, dict):
        groups = data.get("spec", {}).get("groups", [])
        if not groups and "groups" in data:
            groups = data.get("groups", [])
        if not groups and "alert" in data:
            groups = [{"name": "single_rule", "rules": [data]}]
    else:
        groups = []
        
    for g_idx, group in enumerate(groups):
        g_name = group.get("name", f"group_{g_idx}")
        rules = group.get("rules", [])
        for r_idx, rule in enumerate(rules):

            if "alert" in rule:
                alerts_found += 1
                aname = rule["alert"]
                labels = rule.get("labels", {})
                annotations = rule.get("annotations", {})
                
                # Checagem de 4 Pilares
                if "lab-app_app" not in labels:
                    issues.append({"alert": aname, "group": g_name, "severity": "ERROR", "msg": "Ausência do pilar Contexto: 'lab-app_app' não definida."})
                if "priority" not in labels:
                    issues.append({"alert": aname, "group": g_name, "severity": "ERROR", "msg": "Ausência do pilar Classificação: 'priority' (P1-P4) não definida."})
                if "lab-app_severity" not in labels:
                    issues.append({"alert": aname, "group": g_name, "severity": "ERROR", "msg": "Ausência do pilar Classificação: 'lab-app_severity' não definida."})
                if "responder_team" not in labels:
                    issues.append({"alert": aname, "group": g_name, "severity": "ERROR", "msg": "Ausência do pilar Responsabilidade: 'responder_team' não definida."})
                if "delivery_policy" not in labels:
                    issues.append({"alert": aname, "group": g_name, "severity": "ERROR", "msg": "Ausência do pilar Notificação: 'delivery_policy' não definida."})
                if "notification_template" not in labels:
                    issues.append({"alert": aname, "group": g_name, "severity": "ERROR", "msg": "Ausência de 'notification_template' (ex: observability)."})
                
                # Checagem de labels legadas proibidas
                if "target" in labels:
                    issues.append({"alert": aname, "group": g_name, "severity": "WARNING", "msg": f"Label legada 'target: {labels['target']}' encontrada. Substituir por 'delivery_policy'."})
                if "observability" in labels and labels["observability"] == "true":
                    issues.append({"alert": aname, "group": g_name, "severity": "WARNING", "msg": "Label legada 'observability: true' encontrada. Substituir por 'notification_template: observability'."})
                    
                # Checagem de doc_url
                doc_url = labels.get("doc_url", "")
                if not doc_url:
                    issues.append({"alert": aname, "group": g_name, "severity": "WARNING", "msg": "Label 'doc_url' não informada."})
                elif "#" not in doc_url:
                    issues.append({"alert": aname, "group": g_name, "severity": "WARNING", "msg": f"'doc_url' ({doc_url}) é genérica sem âncora específica #{aname}."})
                    
                # Checagem de Annotations
                if "summary" not in annotations:
                    issues.append({"alert": aname, "group": g_name, "severity": "ERROR", "msg": "Annotation 'summary' ausente."})
                if "description" not in annotations:
                    issues.append({"alert": aname, "group": g_name, "severity": "ERROR", "msg": "Annotation 'description' ausente."})
                    
    print(f"\n🔍 RELATÓRIO DE AUDITORIA DE ALERTAS V8: {filepath}")
    print("=" * 80)
    print(f"📊 Total de Alertas Analisados: {alerts_found}")
    print(f"⚠️ Total de Inconformidades Encontradas: {len(issues)}")
    print("-" * 80)
    for iss in issues:
        badge = "[ 🔴 ERRO ]" if iss["severity"] == "ERROR" else "[ 🟡 AVISO ]"
        print(f"{badge} {iss['alert']} ({iss['group']}): {iss['msg']}")
    print("=" * 80)

def main():
    parser = argparse.ArgumentParser(description="Sintetizador & Auditor Holístico de Alertas SRE V8")
    parser.add_argument("--component", "-c", type=str, help="Nome do componente no CMDB (ex: message-broker)")
    parser.add_argument("--symptom", "-s", type=str, help="Sintoma técnico (ex: QueueMessagesUnconsumed, HighCpu)")
    parser.add_argument("--metric", "-m", type=str, help="Nome da métrica TSDB (ex: rabbitmq_queue_messages)")
    parser.add_argument("--threshold", "-t", type=str, help="Operador e valor do limiar (ex: '> 5000')")
    parser.add_argument("--duration", "-d", type=str, default="5m", help="Duração da anomalia (default: 5m)")
    parser.add_argument("--priority", "-p", type=str, default="P2", choices=["P1", "P2", "P3", "P4"], help="Prioridade do alerta")
    parser.add_argument("--severity", type=str, default="warning", choices=["critical", "warning", "info", "vulnerability"], help="Severidade visual")
    parser.add_argument("--audit", type=str, help="Caminho para arquivo YAML de PrometheusRule para auditoria de conformidade V8")
    parser.add_argument("--output", "-o", type=str, help="Caminho para salvar o YAML gerado")
    parser.add_argument("--generate-runbook", action="store_true", help="Gera automaticamente o scaffold do Runbook em docs/runbooks/ caso não exista")
    
    args = parser.parse_args()
    
    if args.audit:
        audit_alert_yaml(args.audit)
        sys.exit(0)
        
    if not (args.component and args.symptom and args.metric and args.threshold):
        parser.print_help()
        sys.exit(0)
        
    yaml_obj, runbook_path, runbook_exists, meta = synthesize_alert(
        args.component, args.symptom, args.metric, args.threshold,
        args.duration, args.priority, args.severity
    )
    
    print("\n🌩️ SÍNTESE HOLÍSTICA DE ALERTA SRE (CONTRATO V8)")
    print("=" * 80)
    print(f"📦 Componente: {meta['component']} | Squad: {meta['squad']} | Canal: {meta['channel']}")
    print(f"🏷️ Alerta Canônico: {meta['alert_name']}")
    print(f"📊 Drill-Down PromQL: {meta['drill_query']}")
    print(f"📖 Status do Runbook: {'[ 🟢 EXISTE ]' if meta['runbook_exists'] else '[ 🟡 AUSENTE / GERÁVEL ]'}")
    print("=" * 80)
    
    yaml_str = yaml.dump([yaml_obj], sort_keys=False, allow_unicode=True)
    print(yaml_str)
    
    if args.generate_runbook and not runbook_exists:
        os.makedirs(RUNBOOKS_DIR, exist_ok=True)
        runbook_content = f"""# Runbook: {meta['alert_name']}
> **Componente:** `{meta['component']}` • **Squad:** `{meta['squad']}` • **Severidade:** `{args.severity.upper()}`

## 📌 O que é este problema?
Alerta acionado quando a métrica `{args.metric}` ultrapassa o limiar `{args.threshold}` durante `{args.duration}`.

## 🚀 Fluxo SRE para Investigação Avançada
1. **Verificação de Pods e Causa Imediata:**
   ```bash
   kubectl get pods -n {meta['component']} -o wide
   kubectl logs -n {meta['component']} -l app.kubernetes.io/name={meta['component']} --tail=100
   ```
2. **Análise Multi-Dimensional (Drill-Down):**
   Utilizar a query analítica no Grafana Explore:
   ```promql
   {meta['drill_query']}
   ```

## 🛠️ Procedimento de Mitigação e Escalação
- Verificar filas, saturação de nós ou falha de conectividade.
- Se o alerta persistir, acionar o canal `{meta['channel']}` ou o plantonista da squad `{meta['squad']}`.
"""
        with open(runbook_path, 'w', encoding='utf-8') as rf:
            rf.write(runbook_content)
        print(f"\n✅ Scaffold de Runbook gerado com sucesso em: {runbook_path}")

    if args.output:
        with open(args.output, 'w', encoding='utf-8') as out_f:
            out_f.write(yaml_str)
        print(f"💾 Manifesto salvo em: {args.output}")

if __name__ == "__main__":
    main()
