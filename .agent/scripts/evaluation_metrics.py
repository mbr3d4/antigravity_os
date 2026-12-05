import os
import sys
import json
import glob
from datetime import datetime, timezone

def generate_metrics(workspace_root):
    data_dir = os.path.join(workspace_root, '.agent', 'data')
    os.makedirs(data_dir, exist_ok=True)
    metrics_file = os.path.join(data_dir, 'learning_metrics.json')
    runs_dir = os.path.join(workspace_root, 'runs')
    
    total, resolved, handoffs, mttr = 0, 0, 0, []
    policy_denials, ki_hits = 0, 0
    correct_diagnoses, incorrect_diagnoses = 0, 0
    
    for state_file in glob.glob(os.path.join(runs_dir, '**', 'state.json'), recursive=True):
        try:
            with open(state_file, 'r', encoding='utf-8') as f:
                s = json.load(f)
                
            if s.get('schema_version', 1) < 2:
                continue
                
            total += 1
            current = s['state_machine']['current']
            
            if current in ['RESOLVED', 'CLOSED', 'POSTMORTEM']:
                resolved += 1
                history = s['state_machine']['history']
                if len(history) >= 2:
                    t0 = datetime.fromisoformat(history[0]['exited_at'])
                    t1 = datetime.fromisoformat(history[-1]['exited_at'])
                    mttr.append((t1 - t0).total_seconds() / 3600)
                    
            handoffs += len([d for d in s.get('decisions', []) if 'Handoff' in d])
            
            # Extract learning feedback
            diag = s.get('diagnosis', {}).get('final', {})
            if diag.get('confirmed', False):
                correct_diagnoses += 1
            elif diag.get('cause') != 'unknown':
                incorrect_diagnoses += 1
                
        except Exception as e:
            print(f"Erro lendo {state_file}: {e}")
            continue

    for ef in glob.glob(os.path.join(runs_dir, '**', 'events.jsonl'), recursive=True):
        try:
            with open(ef, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        ev = json.loads(line)
                        if ev.get('event') == 'POLICY_DENIED': policy_denials += 1
                        if ev.get('event') == 'KI_HIT':        ki_hits += 1
                    except Exception:
                        continue
        except Exception:
            pass

    resolution_rate = f"{resolved/total*100:.1f}%" if total else "N/A"
    avg_mttr        = f"{sum(mttr)/len(mttr):.1f}h" if mttr else "N/A"

    metrics = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "data_source": "REAL — coletado de runs/",
        "platform_version": "Level 5 (Learning SRE)",
        "slis": {
            "total_runs": total,
            "resolved_rate": resolution_rate,
            "avg_mttr": avg_mttr,
            "total_handoffs": handoffs,
            "policy_denials_total": policy_denials,
            "ki_hits_total": ki_hits,
        },
        "learning": {
            "diagnostics_proven_correct": correct_diagnoses,
            "diagnostics_discarded": incorrect_diagnoses
        },
        "note": "Dados coletados empiricamente. Não mockados."
    }
    
    with open(metrics_file, 'w', encoding='utf-8') as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)
        
    print(f"📏 [TÊMIS REAL] Avaliação empírica compilada. Métricas exportadas para {metrics_file}")

if __name__ == "__main__":
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    generate_metrics(root)
