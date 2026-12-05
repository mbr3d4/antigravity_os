#!/usr/bin/env python3
import json
import yaml
import sys
import os

def validate_dashboard(configmap_path):
    print(f"🔍 Validating Dashboard: {configmap_path}")
    if not os.path.exists(configmap_path):
        print("❌ PASS REJECTED: Arquivo não encontrado.")
        sys.exit(1)
        
    try:
        with open(configmap_path, 'r', encoding='utf-8') as f:
            cm = yaml.safe_load(f)
    except Exception as e:
        print(f"❌ PASS REJECTED: YAML Inválido - {e}")
        sys.exit(1)
        
    if "data" not in cm:
        print("❌ PASS REJECTED: ConfigMap não possui 'data'.")
        sys.exit(1)
        
    failures = []
    warnings = []
    
    for key, json_str in cm["data"].items():
        if not key.endswith(".json"):
            continue
            
        try:
            dashboard = json.loads(json_str)
        except json.JSONDecodeError as e:
            failures.append(f"JSON Inválido na chave {key}: {e}")
            continue
            
        # Hard Gate: DP-001 - Datasource
        templating = dashboard.get("templating", {}).get("list", [])
        has_ds_var = any(t.get("name") == "datasource" for t in templating)
        if not has_ds_var:
            failures.append(f"Hard Gate DP-001: Ausência de variável de datasource no dashboard {key}.")
            
        # Hard Gate: DP-002 - Tags
        tags = dashboard.get("tags", [])
        if not tags:
            failures.append(f"Hard Gate DP-002: Ausência de tags SRE no dashboard {key}.")
            
        # Hard Gate: DP-003 - Descrição de Mitigação
        panels = dashboard.get("panels", [])
        total_panels = 0
        for panel in panels:
            if panel.get("type") == "row":
                total_panels += len(panel.get("panels", []))
            else:
                total_panels += 1
                if not panel.get("description"):
                    failures.append(f"Hard Gate DP-003: Painel '{panel.get('title')}' não possui descrição.")
                    
        # Guidelines: GD-002
        if total_panels > 12:
            warnings.append(f"Guideline GD-002: Dashboard {key} possui {total_panels} painéis simultâneos (maior que 12).")

    if failures:
        print("\n=== VALIDATION REJECTED ===")
        for f in failures:
            print(f"❌ {f}")
        sys.exit(1)
        
    print("\n=== VALIDATION PASS ===")
    for w in warnings:
        print(f"⚠️ {w}")
        
    print("✅ Dashboard aderente à Governança Visual SRE.")
    sys.exit(0)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python dashboard_validator.py <caminho_para_configmap>")
        sys.exit(1)
    validate_dashboard(sys.argv[1])
