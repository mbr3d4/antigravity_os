#!/usr/bin/env python3
import sys
import json
import os
from datetime import datetime

# Antigravity OS - Trace CLI
# Exemplo: antigravity-trace.py INC-20260708-01

def load_events(incident_id):
    # Simulated path, in reality would read from Event Bus logs
    run_dir = f"runs/{incident_id}"
    event_log_path = os.path.join(run_dir, "event_log.json")
    
    if not os.path.exists(event_log_path):
        print(f"[TRACE] No physical event log found for {incident_id}. Showing abstract trace:")
        # Mock trace to show formatting
        return [
            {"time": "14:32:01", "event": "INCIDENT_CREATED", "source": "Alertmanager"},
            {"time": "14:32:05", "event": "WORKFLOW_STARTED", "source": "Workflow Engine"},
            {"time": "14:32:15", "event": "CONTEXT_RETRIEVED", "source": "Héstia"},
            {"time": "14:32:20", "event": "STATE_PERSISTED", "source": "Context Manager"},
            {"time": "14:33:00", "event": "HYPOTHESIS_GENERATED", "source": "Bayesian Engine"},
            {"time": "14:34:00", "event": "WAITING_EVIDENCE", "source": "Phase 2 Gate"},
        ]
    
    with open(event_log_path, 'r') as f:
        return json.load(f)

def render_trace(events):
    print("\n⚡ ANTIGRAVITY OS - EVENT TRACE")
    print("=" * 60)
    for evt in events:
        print(f"[{evt['time']}] {evt['event']:<25} ➔  ({evt['source']})")
    print("=" * 60)
    print("Trace Complete.\n")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python antigravity-trace.py <INCIDENT_ID>")
        sys.exit(1)
    
    incident_id = sys.argv[1]
    events = load_events(incident_id)
    render_trace(events)
