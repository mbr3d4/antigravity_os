import os
import sys
import json
import subprocess
from datetime import datetime, timezone

def get_state_file(run_dir):
    return os.path.join(run_dir, 'state.json')

def init_state(run_dir, entity_id, entity_type="incident", severity="SEV-ACTIVE", owner="System"):
    os.makedirs(run_dir, exist_ok=True)
    state_file = get_state_file(run_dir)
    
    if os.path.exists(state_file):
        print(f"⚠️ Estado já existe para {run_dir}")
        return

    state = {
        "schema_version": 2,
        "entity_id": entity_id,
        "type": entity_type,
        "severity": severity,
        "owner": owner,
        "state_machine": {
            "current": "NEW",
            "history": []
        },
        "diagnosis": {
            "initial": { "cause": "unknown", "confidence": 0.0 },
            "final": { "cause": "unknown", "confidence": 0.0, "confirmed": False }
        },
        "learning_validation": {
            "pattern_helped": False,
            "new_pattern_discovered": False
        },
        "confidence_score": 0.0,
        "handoff_lock": False,
        "evidence_ledger": [],
        "decisions": [],
        "next_action": "Initial triage"
    }

    save_state(state_file, state)
    print(f"🧵 Estado inicializado para {entity_id}")
    log_to_feed(run_dir, owner, "CREATED", f"{entity_type} {entity_id} originado")

def save_state(state_file, state):
    with open(state_file, 'w', encoding='utf-8') as f:
        json.dump(state, f, indent=2, ensure_ascii=False)

def read_state(run_dir):
    state_file = get_state_file(run_dir)
    if not os.path.exists(state_file):
        print(f"❌ Arquivo de estado não encontrado em {run_dir}")
        sys.exit(1)
    with open(state_file, 'r', encoding='utf-8') as f:
        state = json.load(f)
        
    if state.get('schema_version', 1) < 2:
        print(f"❌ Schema desatualizado em {run_dir}. Execute: python .agent/scripts/migrate_schema.py")
        sys.exit(1)
        
    return state

def log_to_feed(run_dir, actor, event_type, detail):
    # Call activity_feed.py
    script_dir = os.path.dirname(os.path.abspath(__file__))
    subprocess.run(["python3", os.path.join(script_dir, "activity_feed.py"), run_dir, actor, event_type, detail])

def transition_state(run_dir, actor, new_state, detail=""):
    state = read_state(run_dir)
    current = state['state_machine']['current']
    
    if current == new_state:
        print("Estado já é o atual.")
        return
        
    state['state_machine']['history'].append({
        "state": current,
        "exited_at": datetime.now(timezone.utc).isoformat()
    })
    state['state_machine']['current'] = new_state
    
    save_state(get_state_file(run_dir), state)
    print(f"🔄 Transição de {current} ➔ {new_state}")
    log_to_feed(run_dir, actor, "STATE_TRANSITION", f"{current} ➔ {new_state}. {detail}")

    if new_state in ["CLOSED", "POSTMORTEM", "RESOLVED"]:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        subprocess.run(["python3", os.path.join(script_dir, "versioning_pipeline.py"), actor, f"Runtime State transitioned to {new_state}"])

def add_evidence(run_dir, actor, evidence_path):
    state = read_state(run_dir)
    if evidence_path not in state['evidence_ledger']:
        state['evidence_ledger'].append(evidence_path)
        save_state(get_state_file(run_dir), state)
        log_to_feed(run_dir, actor, "EVIDENCE_ADDED", f"Anexado: {evidence_path}")
    else:
        print(f"Evidência {evidence_path} já registrada.")

def handoff(run_dir, actor, target_actor, reason, next_action):
    state = read_state(run_dir)
    if state['handoff_lock']:
        print("❌ Handoff negado: Entidade bloqueada.")
        sys.exit(1)
        
    state['owner'] = target_actor
    state['next_action'] = next_action
    state['decisions'].append(f"Handoff de {actor} para {target_actor}: {reason}")
    
    save_state(get_state_file(run_dir), state)
    print(f"🤝 Handoff concluído para {target_actor}")
    log_to_feed(run_dir, actor, "HANDOFF", f"Delegado para {target_actor}. Motivo: {reason}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Comandos: init, transition, evidence, handoff")
        sys.exit(1)
        
    cmd = sys.argv[1]
    run_dir = sys.argv[2]
    
    if cmd == "init":
        # python runtime_state.py init <run_dir> <id> <type> <severity> <owner>
        init_state(run_dir, sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6])
    elif cmd == "transition":
        # python runtime_state.py transition <run_dir> <actor> <new_state> <detail>
        transition_state(run_dir, sys.argv[3], sys.argv[4], sys.argv[5] if len(sys.argv)>5 else "")
    elif cmd == "evidence":
        # python runtime_state.py evidence <run_dir> <actor> <evidence_path>
        add_evidence(run_dir, sys.argv[3], sys.argv[4])
    elif cmd == "handoff":
        # python runtime_state.py handoff <run_dir> <actor> <target_actor> <reason> <next_action>
        handoff(run_dir, sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6])
