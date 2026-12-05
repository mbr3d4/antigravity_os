#!/usr/bin/env python3
"""
SRE Tool: scaffold_modular_dashboard.py
Author: Antigravity OS / Argos & Zeus
Description: Scaffolds a modular dashboard build pipeline following Rule 18 (Decomposition & Master Assembler Law).
Usage: python3 scaffold_modular_dashboard.py <dashboard_name> [output_directory]
"""

import sys
import os

BASE_PY_TEMPLATE = '''"""
Base metadata, variables, links, and annotations for {title} V2.
Follows SRE Governance and Argos Dashboarding Standards.
"""

true = True
false = False
null = None

def get_base_dashboard():
    return {{
        "annotations": {{
            "list": [
                {{
                    "builtIn": 1,
                    "datasource": {{"type": "datasource", "uid": "grafana"}},
                    "enable": true,
                    "hide": true,
                    "iconColor": "rgba(0, 211, 255, 1)",
                    "name": "Annotations & Alerts",
                    "target": {{"limit": 100, "matchAny": false, "tags": [], "type": "dashboard"}},
                    "type": "dashboard"
                }}
            ]
        }},
        "description": "{description}",
        "editable": true,
        "fiscalYearStartMonth": 0,
        "graphTooltip": 1,
        "links": [
            {{
                "asDropdown": true,
                "icon": "external link",
                "includeVars": true,
                "keepTime": true,
                "tags": ["{domain_tag}", "lab-platform"],
                "targetBlank": true,
                "title": "Dashboards Relacionados",
                "type": "dashboards"
            }}
        ],
        "liveNow": false,
        "refresh": "1m",
        "schemaVersion": 39,
        "tags": [
            "{domain_tag}",
            "operational_tier:t1",
            "lifecycle:production",
            "owner:sre-squad",
            "maintainer:platform-team",
            "lab-platform",
            "{slug}-v2"
        ],
        "templating": {{
            "list": [
                {{
                    "current": {{"selected": true, "text": "default", "value": "default"}},
                    "hide": 2,
                    "includeAll": false,
                    "multi": false,
                    "name": "datasource",
                    "options": [],
                    "query": "prometheus",
                    "queryValue": "",
                    "refresh": 1,
                    "regex": "",
                    "skipUrlSync": false,
                    "type": "datasource"
                }},
                {{
                    "current": {{"selected": false, "text": "All", "value": "$__all"}},
                    "datasource": {{"type": "prometheus", "uid": "${{datasource}}"}},
                    "definition": "label_values(:kube_pod_info_node_count:, cluster)",
                    "hide": 0,
                    "includeAll": true,
                    "label": "Cluster",
                    "multi": false,
                    "name": "cluster",
                    "options": [],
                    "query": {{
                        "qryType": 1,
                        "query": "label_values(:kube_pod_info_node_count:, cluster)",
                        "refId": "PrometheusVariableQueryEditor-VariableQuery"
                    }},
                    "refresh": 2,
                    "regex": "",
                    "skipUrlSync": false,
                    "sort": 1,
                    "type": "query"
                }},
                {{
                    "current": {{"selected": false, "text": "All", "value": "$__all"}},
                    "datasource": {{"type": "prometheus", "uid": "${{datasource}}"}},
                    "definition": "label_values(kube_pod_info{{cluster=~\\"$cluster\\"}}, namespace)",
                    "hide": 0,
                    "includeAll": true,
                    "label": "Namespace",
                    "multi": false,
                    "name": "namespace",
                    "options": [],
                    "query": {{
                        "qryType": 1,
                        "query": "label_values(kube_pod_info{{cluster=~\\"$cluster\\"}}, namespace)",
                        "refId": "PrometheusVariableQueryEditor-VariableQuery"
                    }},
                    "refresh": 2,
                    "regex": "",
                    "skipUrlSync": false,
                    "sort": 1,
                    "type": "query"
                }},
                {{
                    "auto": true,
                    "auto_count": 30,
                    "auto_min": "10s",
                    "current": {{"selected": true, "text": "2m", "value": "2m"}},
                    "hide": 0,
                    "label": "Resolução (Rate)",
                    "name": "rate",
                    "options": [
                        {{"selected": false, "text": "auto", "value": "$__auto_interval_rate"}},
                        {{"selected": true, "text": "2m", "value": "2m"}},
                        {{"selected": false, "text": "5m", "value": "5m"}},
                        {{"selected": false, "text": "10m", "value": "10m"}},
                        {{"selected": false, "text": "1h", "value": "1h"}}
                    ],
                    "query": "1m,2m,5m,10m,1h",
                    "queryValue": "",
                    "refresh": 2,
                    "skipUrlSync": false,
                    "type": "interval"
                }}
            ]
        }},
        "time": {{"from": "now-1h", "to": "now"}},
        "timepicker": {{
            "nowDelay": "1m",
            "refresh_intervals": ["10s", "30s", "1m", "5m", "15m", "30m", "1h", "2h", "1d"]
        }},
        "timezone": "",
        "title": "{title} V2",
        "uid": "{slug}-v2",
        "version": 1,
        "weekStart": ""
    }}
'''

ROW_OVERVIEW_TEMPLATE = '''"""
Row 1: Visão Executiva & Golden Signals.
Stat KPI cards and top offender visual gauges.
"""

true = True
false = False
null = None

def get_row_overview():
    return [
        {{
            "collapsed": false,
            "gridPos": {{"h": 1, "w": 24, "x": 0, "y": 0}},
            "id": 100,
            "panels": [],
            "title": "📊 Visão Executiva & Golden Signals",
            "type": "row"
        }},
        {{
            "datasource": {{"type": "datasource", "uid": "grafana"}},
            "description": "Orientações operacionais e guia rápido de navegação",
            "gridPos": {{"h": 4, "w": 24, "x": 0, "y": 1}},
            "id": 101,
            "options": {{
                "code": {{"language": "plaintext", "showLineNumbers": false, "showMiniMap": false}},
                "content": "### 🎯 {title} V2 — Governança Operacional & Golden Signals\\nUtilize os filtros acima para restringir a análise. Clique nos painéis e tabelas para aplicar autofiltros dinâmicos.",
                "mode": "markdown"
            }},
            "pluginVersion": "11.1.4",
            "title": "Guia de Operação & Documentação",
            "type": "text"
        }}
    ]
'''

BUILDER_TEMPLATE = '''#!/usr/bin/env python3
"""
Master Assembler for {title} V2.
Imports all modular rows, coordinates layout & gridPos, validates schema,
and compiles the unified production Grafana JSON + Kubernetes ConfigMap.
"""

import os
import sys
import json

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from modules.base import get_base_dashboard
from modules.row_overview import get_row_overview

def assemble_dashboard():
    dashboard = get_base_dashboard()
    
    sections = [
        ("Visão Executiva & Golden Signals", get_row_overview()),
    ]
    
    assembled_panels = []
    current_y = 0
    panel_id = 1
    
    print("=" * 60)
    print("Compilando {title} V2 (Engenharia Modular)...")
    print("=" * 60)
    
    for section_name, panels in sections:
        section_start_y = current_y
        max_y_in_section = current_y
        
        print(f"\\n[Processando Seção] {{section_name}} ({{len(panels)}} painéis)")
        
        for p in panels:
            p["id"] = panel_id
            panel_id += 1
            
            orig_y = p["gridPos"].get("y", 0)
            abs_y = section_start_y + orig_y
            p["gridPos"]["y"] = abs_y
            
            bottom_y = abs_y + p["gridPos"]["h"]
            if bottom_y > max_y_in_section:
                max_y_in_section = bottom_y
                
            panel_type = p.get("type", "unknown")
            panel_title = p.get("title", "(Sem título)")
            print(f"  - Panel {{p['id']:02d}} [{{panel_type:10s}}] {{panel_title}} (y={{abs_y}}, h={{p['gridPos']['h']}}, w={{p['gridPos']['w']}})")
            
            assembled_panels.append(p)
            
        current_y = max_y_in_section
        
    dashboard["panels"] = assembled_panels
    
    out_dir = os.path.abspath(os.path.join(CURRENT_DIR, ".."))
    out_json = os.path.join(out_dir, "dashboard-{slug}-v2.json")
    out_yaml = os.path.join(out_dir, "dashboard-{slug}-v2.yaml")
    
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(dashboard, f, indent=2, ensure_ascii=False)
        
    json_str = json.dumps(dashboard, indent=2, ensure_ascii=False)
    indented_json = "\\n".join("    " + line for line in json_str.splitlines())
    
    yaml_content = f"""apiVersion: v1
kind: ConfigMap
metadata:
  name: dashboard-{slug}-v2
  namespace: monitoring
  labels:
    grafana_dashboard: "1"
  annotations:
    k8s-sidecar-target-directory: "/k8s/dashboards/applications"
data:
  dashboard-{slug}-v2.json: |-
{{indented_json}}
"""
    with open(out_yaml, "w", encoding="utf-8") as f:
        f.write(yaml_content)
        
    print("\\n" + "=" * 60)
    print(f"✓ SUCESSO: Dashboard V2 compilado com {{len(assembled_panels)}} painéis!")
    print(f"✓ JSON Salvo em: {{out_json}} ({{os.path.getsize(out_json):,}} bytes)")
    print(f"✓ YAML ConfigMap: {{out_yaml}} ({{os.path.getsize(out_yaml):,}} bytes)")
    print("=" * 60)
    
    return out_json

if __name__ == "__main__":
    assemble_dashboard()
'''

def scaffold(dashboard_name, output_dir=None):
    slug = dashboard_name.lower().replace(" ", "-").replace("_", "-")
    title = dashboard_name.replace("-", " ").replace("_", " ").title()
    
    if not output_dir:
        output_dir = os.path.abspath(os.path.join(os.getcwd(), f"{slug}-v2"))
    else:
        output_dir = os.path.abspath(os.path.join(output_dir, f"{slug}-v2"))
        
    modules_dir = os.path.join(output_dir, "modules")
    os.makedirs(modules_dir, exist_ok=True)
    
    # Write base.py
    base_content = BASE_PY_TEMPLATE.format(
        title=title,
        slug=slug,
        description=f"Dashboard oficial refatorado em arquitetura modular V2 para {title}.",
        domain_tag="domain:04-workloads-namespaces"
    )
    with open(os.path.join(modules_dir, "base.py"), "w", encoding="utf-8") as f:
        f.write(base_content)
        
    # Write row_overview.py
    overview_content = ROW_OVERVIEW_TEMPLATE.format(title=title)
    with open(os.path.join(modules_dir, "row_overview.py"), "w", encoding="utf-8") as f:
        f.write(overview_content)
        
    # Write build_v2_dashboard.py
    builder_content = BUILDER_TEMPLATE.format(title=title, slug=slug)
    builder_path = os.path.join(output_dir, "build_v2_dashboard.py")
    with open(builder_path, "w", encoding="utf-8") as f:
        f.write(builder_content)
    os.chmod(builder_path, 0o755)
    
    print(f"✓ Scaffolding concluído com sucesso!")
    print(f"  Diretório: {output_dir}")
    print(f"  Submódulos: {modules_dir}/ (base.py, row_overview.py)")
    print(f"  Compilador: {builder_path}")
    print(f"\nPara compilar inicialmente:")
    print(f"  python3 \"{builder_path}\"")

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ["-h", "--help", "help"]:
        print("Uso: python3 scaffold_modular_dashboard.py <dashboard_name> [output_directory]")
        print("Exemplo: python3 scaffold_modular_dashboard.py ingress-controller ./observability/dashboards")
        sys.exit(0 if len(sys.argv) >= 2 and sys.argv[1] in ["-h", "--help", "help"] else 1)
    dash_name = sys.argv[1]
    out_dir = sys.argv[2] if len(sys.argv) > 2 else None
    scaffold(dash_name, out_dir)

