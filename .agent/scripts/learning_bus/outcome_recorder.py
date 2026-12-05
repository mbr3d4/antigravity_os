import os
import json
import uuid
import datetime
import argparse

WORKSPACE = "/home/marcelo/Documentos/antigravity-os-lab"
EVENTS_FILE = os.path.join(WORKSPACE, "data/learning/events.jsonl")

def record_event(incident_id, incident_type, strategy, tools, knowledge, outcome, evidence):
    """
    Persiste um evento durável de aprendizado operacional assim que um incidente é fechado.
    """
    event = {
        "event_id": f"EVT-{uuid.uuid4().hex[:8]}",
        "incident_id": incident_id,
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "incident_type": incident_type,
        "strategy": strategy,
        "tools_used": tools,  # list of dicts: {"tool": "name", "context": "...", "useful": bool, "time": 0}
        "knowledge_used": knowledge, # list of dicts: {"knowledge_id": "...", "useful": bool}
        "outcome": outcome, # dict: {"resolved": bool, "mttr": int}
        "evidence": evidence # dict: {"quality_score": float, "confidence": float}
    }
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(EVENTS_FILE), exist_ok=True)
    
    with open(EVENTS_FILE, "a") as f:
        f.write(json.dumps(event) + "\n")
        
    print(f"Learning Event Persisted: {event['event_id']}")
    return event["event_id"]

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--incident-id", required=True)
    parser.add_argument("--incident-type", required=True)
    parser.add_argument("--strategy", required=True)
    parser.add_argument("--tools", default="[]")
    parser.add_argument("--knowledge", default="[]")
    parser.add_argument("--outcome", default='{"resolved": false, "mttr": 0}')
    parser.add_argument("--evidence", default='{"quality_score": 0.0, "confidence": 0.0}')
    
    args = parser.parse_args()
    
    try:
        tools_list = json.loads(args.tools)
        knowledge_list = json.loads(args.knowledge)
        outcome_dict = json.loads(args.outcome)
        evidence_dict = json.loads(args.evidence)
        
        record_event(
            incident_id=args.incident_id,
            incident_type=args.incident_type,
            strategy=args.strategy,
            tools=tools_list,
            knowledge=knowledge_list,
            outcome=outcome_dict,
            evidence=evidence_dict
        )
    except Exception as e:
        print(f"Error persisting event: {e}")
