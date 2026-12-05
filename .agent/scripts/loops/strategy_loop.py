import os
import json
import argparse

WORKSPACE = "/home/marcelo/Documentos/antigravity-os-lab"
REGISTRY_FILE = os.path.join(WORKSPACE, ".agent/registry/strategy_performance.json")

def run_strategy_loop(events_file):
    if not os.path.exists(events_file):
        print(f"Events file {events_file} not found.")
        return
        
    registry = {"strategies": {}}
    if os.path.exists(REGISTRY_FILE):
        with open(REGISTRY_FILE, "r") as f:
            registry = json.load(f)
            
    strategies = registry.setdefault("strategies", {})
    
    # Process events
    with open(events_file, "r") as f:
        for line in f:
            if not line.strip(): continue
            try:
                event = json.loads(line)
                strat = event.get("strategy")
                if not strat: continue
                
                if strat not in strategies:
                    strategies[strat] = {
                        "usage_count": 0,
                        "successes": 0,
                        "mttr_sum": 0.0,
                        "evidence_sum": 0.0
                    }
                
                # In a robust system, we would skip already processed event_ids
                # For MVL, we aggregate them fully
                
                metrics = strategies[strat]
                metrics["usage_count"] += 1
                
                outcome = event.get("outcome", {})
                evidence = event.get("evidence", {})
                
                if outcome.get("resolved"):
                    metrics["successes"] += 1
                metrics["mttr_sum"] += outcome.get("mttr", 0)
                metrics["evidence_sum"] += evidence.get("quality_score", 0.0)
                
            except json.JSONDecodeError:
                pass

    # Compute averages
    for strat, m in strategies.items():
        count = m["usage_count"]
        if count > 0:
            m["success_rate"] = m["successes"] / count
            m["avg_evidence_quality"] = m["evidence_sum"] / count
            m["avg_mttr"] = m["mttr_sum"] / count
            
    # Save back
    os.makedirs(os.path.dirname(REGISTRY_FILE), exist_ok=True)
    with open(REGISTRY_FILE, "w") as f:
        json.dump(registry, f, indent=2)
        
    print(f"Strategy Loop updated registry with {len(strategies)} strategies.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--events-file", required=True)
    args = parser.parse_args()
    
    run_strategy_loop(args.events_file)
