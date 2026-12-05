#!/usr/bin/env python3
"""
build_dashboard.py - Master Assembler do Dashboard V2
Antigravity OS — Agent Runtime & SRE Operations
Em estrita conformidade com a Regra 18 (Decomposition & Master Assembler Law).
"""

import os
import sys
import json
import shutil

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
WORKSPACE = os.path.abspath(os.path.join(CURRENT_DIR, '..', '..', '..'))
DASHBOARDS_DIR = os.path.join(WORKSPACE, '.agent', 'observability', 'dashboards')
OUTPUT_FILE = os.path.join(DASHBOARDS_DIR, 'antigravity_agent_runtime.json')
BACKUP_FILE = os.path.join(DASHBOARDS_DIR, 'antigravity_agent_runtime.json.bak')

# Adiciona o diretório atual ao sys.path para import dos módulos
sys.path.insert(0, CURRENT_DIR)

from modules.base import get_base_dashboard
from modules.row_health import get_row_health
from modules.row_epistemic import get_row_epistemic
from modules.row_tokens import get_row_tokens
from modules.row_orchestration import get_row_orchestration
from modules.row_incidents import get_row_incidents

def assemble_dashboard():
    dashboard = get_base_dashboard()
    panels_list = []
    
    row_generators = [
        get_row_health,
        get_row_epistemic,
        get_row_tokens,
        get_row_orchestration,
        get_row_incidents
    ]

    current_y = 0
    next_id = 1

    for row_idx, gen in enumerate(row_generators):
        row, row_panels = gen()
        
        # Atribui ID e posição únicos para a Row (100, 200, 300, 400, 500)
        row["id"] = (row_idx + 1) * 100
        row["gridPos"] = {"h": 1, "w": 24, "x": 0, "y": current_y}
        panels_list.append(row)
        current_y += 1

        # Layout horizontal com wrapping automático para largura 24
        line_x = 0
        line_max_h = 0
        line_panels = []

        for p in row_panels:
            p_w = p["gridPos"].get("w", 6)
            p_h = p["gridPos"].get("h", 4)
            
            if line_x + p_w > 24:
                # Quebra de linha horizontal
                for lp in line_panels:
                    lp["gridPos"]["h"] = line_max_h
                current_y += line_max_h
                line_x = 0
                line_max_h = 0
                line_panels = []

            p["id"] = next_id
            next_id += 1
            p["gridPos"]["x"] = line_x
            p["gridPos"]["y"] = current_y
            p["gridPos"]["w"] = p_w
            p["gridPos"]["h"] = p_h

            line_x += p_w
            line_max_h = max(line_max_h, p_h)
            line_panels.append(p)
            panels_list.append(p)

        if line_panels:
            for lp in line_panels:
                lp["gridPos"]["h"] = line_max_h
            current_y += line_max_h

    dashboard["panels"] = panels_list

    # Validacao de Schema JSON
    json_str = json.dumps(dashboard, indent=2, ensure_ascii=False)
    try:
        validated = json.loads(json_str)
        assert "panels" in validated
        assert len(validated["panels"]) > 0
    except Exception as e:
        print(f"[ERRO] Falha de validação do schema JSON: {e}")
        sys.exit(1)

    # Backup do arquivo anterior
    if os.path.isfile(OUTPUT_FILE):
        shutil.copyfile(OUTPUT_FILE, BACKUP_FILE)
        print(f"[BACKUP] Criado backup em {BACKUP_FILE}")

    # Escrita do Dashboard compilado
    os.makedirs(DASHBOARDS_DIR, exist_ok=True)
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write(json_str + '\n')

    print(f"[SUCESSO] Dashboard compilado com sucesso em {OUTPUT_FILE}")
    print(f"[METROLOGIA] Total de Rows e Painéis: {len(panels_list)} (Painéis 1 a {next_id - 1})")
    print(f"[METROLOGIA] Altura vertical total (gridPos.y): {current_y} unidades")
    return True

if __name__ == '__main__':
    assemble_dashboard()
