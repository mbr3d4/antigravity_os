#!/usr/bin/env python3
"""Migra state.json de schema v1 para v2 com campos de learning loop."""
import os
import json
import glob

SCHEMA_VERSION = 2
WORKSPACE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS_DIR = os.path.join(WORKSPACE_DIR, "..", "runs")

def migrate_file(path):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            state = json.load(f)
    except Exception as e:
        print(f"Erro lendo {path}: {e}")
        return

    if state.get('schema_version', 1) >= SCHEMA_VERSION:
        print(f"✅ Já na versão {SCHEMA_VERSION}: {path}")
        return

    # Migração v1 → v2
    if 'state_machine' not in state:
        state['state_machine'] = {
            "current": state.pop('status', 'UNKNOWN'),
            "history": []
        }
    
    if 'diagnosis' not in state:
        state['diagnosis'] = {
            "initial": { "cause": "unknown", "confidence": 0.0 },
            "final": { "cause": "unknown", "confidence": 0.0, "confirmed": False }
        }
        
    if 'learning_validation' not in state:
        state['learning_validation'] = {
            "pattern_helped": False,
            "new_pattern_discovered": False
        }

    state['schema_version'] = SCHEMA_VERSION

    with open(path, 'w', encoding='utf-8') as f:
        json.dump(state, f, indent=2, ensure_ascii=False)
    print(f"🔄 Migrado: {path}")

if __name__ == "__main__":
    state_files = glob.glob(os.path.join(RUNS_DIR, "**", "state.json"), recursive=True)
    if not state_files:
        print(f"Nenhum state.json encontrado em {RUNS_DIR}")
        
    for f in state_files:
        migrate_file(f)
