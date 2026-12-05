import os
import sys
import json
import subprocess
from datetime import datetime, timezone

def scan_incidents(workspace_root):
    runs_dir = os.path.join(workspace_root, 'runs')
    if not os.path.exists(runs_dir):
        return

    print("⚡ [ZEUS WATCHDOG] Iniciando varredura por incidentes estagnados...")
    for item in os.listdir(runs_dir):
        if item.startswith('INC-'):
            inc_dir = os.path.join(runs_dir, item)
            state_file = os.path.join(inc_dir, 'state.json')
            if os.path.exists(state_file):
                check_timeout(inc_dir, state_file)

def check_timeout(inc_dir, state_file):
    try:
        with open(state_file, 'r', encoding='utf-8') as f:
            state = json.load(f)
            
        if 'state_machine' not in state:
            print(f"⚠️ [ZEUS] Schema legado em {state_file}. Execute migrate_schema.py.")
            return
            
        current_state = state['state_machine']['current']
        
        # Ignora incidentes fechados
        if current_state in ['RESOLVED', 'CLOSED', 'POSTMORTEM']:
            return
            
        history = state['state_machine']['history']
        
        # O tempo na transição atual é desde o último exited_at ou (se não houver) o tempo de início simulado
        # Para simplificar no teste, usaremos o modified time do arquivo se history for vazio
        if history:
            last_transition_time_str = history[-1]['exited_at']
            last_transition_time = datetime.fromisoformat(last_transition_time_str)
        else:
            mtime = os.path.getmtime(state_file)
            last_transition_time = datetime.fromtimestamp(mtime, tz=timezone.utc)
            
        now = datetime.now(timezone.utc)
        diff_hours = (now - last_transition_time).total_seconds() / 3600
        
        # Timeout Rule: 4 horas travado na mesma fase
        if diff_hours > 4:
            print(f"⚠️ [ZEUS] Alerta: O incidente {state['entity_id']} está na fase {current_state} há {diff_hours:.1f} horas!")
            
            # Automação de mitigação de timeout: Notificar feed
            script_dir = os.path.dirname(os.path.abspath(__file__))
            subprocess.run(["python3", os.path.join(script_dir, "activity_feed.py"), inc_dir, "⚡ Zeus", "WATCHDOG_ALERT", f"Incidente travado em {current_state} por timeout (>4h)"])
    except Exception as e:
        print(f"Erro ao processar {state_file}: {e}")

if __name__ == "__main__":
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    scan_incidents(root)
