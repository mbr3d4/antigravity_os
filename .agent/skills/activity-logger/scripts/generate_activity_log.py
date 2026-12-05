import json
import os
import datetime
import argparse
from pathlib import Path

def generate_log(activity_id, domain, executor, summary, workflow, steps, action, findings, stopped_at, next_steps, impacted_files, notes):
    now = datetime.datetime.now()
    timestamp = now.strftime("%d/%m/%Y %H:%M:%S")
    
    activity_dir = Path(f"activities/{activity_id}")
    activity_dir.mkdir(parents=True, exist_ok=True)
    
    filepath = activity_dir / f"{activity_id}_log.json"
    
    if filepath.exists():
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (json.JSONDecodeError, IOError):
            # If file is corrupted, start fresh (or you could handle this differently)
            data = None
            
    if not filepath.exists() or not data:
        data = {
            "activity_id": activity_id,
            "executor": executor,
            "activity_domain": domain,
            "task_summary": summary,
            "history": []
        }
    
    step_sequence = len(data.get("history", [])) + 1
    
    new_step = {
        "timestamp": timestamp,
        "step_sequence": step_sequence,
        "details": {
            "workflow_followed": workflow,
            "workflow_execution_steps": steps if steps else [],
            "action_taken": action,
            "findings": findings,
            "where_it_stopped": stopped_at,
            "next_steps": next_steps
        },
        "impacted_files": impacted_files if impacted_files else [],
        "collaboration_notes": notes
    }
    
    data["history"].append(new_step)
    
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"Log updated: {filepath} (Step {step_sequence})")
    return str(filepath)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate SRE Activity Log JSON")
    parser.add_argument("--id", required=True, help="Activity ID")
    parser.add_argument("--domain", required=True, choices=["alert-engineering", "investigation", "resolution"], help="Activity Domain")
    parser.add_argument("--executor", default="agent", help="Executor name")
    parser.add_argument("--summary", required=True, help="Natural language summary")
    parser.add_argument("--workflow", default="", help="Workflow followed link")
    parser.add_argument("--steps", nargs="*", help="Detailed workflow execution steps")
    parser.add_argument("--action", required=True, help="Action taken")
    parser.add_argument("--findings", default="", help="Technical findings")
    parser.add_argument("--stopped", required=True, help="Where it stopped")
    parser.add_argument("--next", required=True, help="Next steps")
    parser.add_argument("--files", nargs="*", help="Impacted files")
    parser.add_argument("--notes", default="", help="Collaboration notes")
    
    args = parser.parse_args()
    
    generate_log(
        args.id, args.domain, args.executor, args.summary, 
        args.workflow, args.steps,
        args.action, args.findings, args.stopped, args.next, 
        args.files, args.notes
    )

