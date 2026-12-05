import os
import json

WORKSPACE = "/home/marcelo/Documentos/antigravity-os-lab"
EXPERIENCES_FILE = os.path.join(WORKSPACE, "data/learning/experiences.jsonl")
PERFORMANCE_FILE = os.path.join(WORKSPACE, "data/learning/strategy_performance.json")

def evaluate_outcomes():
    if not os.path.exists(PERFORMANCE_FILE):
        return
        
    with open(PERFORMANCE_FILE, "r") as f:
        data = json.load(f)
        
    strategies = data.get("strategies", {})
    
    # Initialize trackers
    accumulators = {}
    for strat in strategies:
        accumulators[strat] = {
            "count": 0,
            "successes": 0,
            "mttr_sum": 0.0,
            "evidence_sum": 0.0,
            "human_sum": 0.0
        }
        
    if not os.path.exists(EXPERIENCES_FILE):
        print("No experiences to evaluate.")
        return
        
    # Read experiences
    with open(EXPERIENCES_FILE, "r") as f:
        for line in f:
            if not line.strip(): continue
            try:
                exp = json.loads(line)
                strat = exp.get("strategy")
                if strat not in accumulators:
                    accumulators[strat] = {"count": 0, "successes": 0, "mttr_sum": 0.0, "evidence_sum": 0.0, "human_sum": 0.0}
                    
                acc = accumulators[strat]
                acc["count"] += 1
                
                outcome = exp.get("outcome", {})
                eval_data = exp.get("evaluation", {})
                
                if outcome.get("resolved"):
                    acc["successes"] += 1
                acc["mttr_sum"] += outcome.get("mttr_score", 0.0)
                acc["human_sum"] += outcome.get("human_intervention_low", 0.0)
                acc["evidence_sum"] += eval_data.get("evidence_quality", 0.0)
            except:
                pass
                
    # Update performance file
    for strat, acc in accumulators.items():
        if acc["count"] > 0:
            count = acc["count"]
            strategies[strat] = {
                "usage_count": count,
                "success_rate": acc["successes"] / count,
                "mttr_score": acc["mttr_sum"] / count,
                "evidence_quality": acc["evidence_sum"] / count,
                "low_human_intervention": acc["human_sum"] / count
            }
            
    data["strategies"] = strategies
    with open(PERFORMANCE_FILE, "w") as f:
        json.dump(data, f, indent=2)
        
    print(f"Outcome evaluation complete. Updated {len(strategies)} strategies.")

if __name__ == "__main__":
    evaluate_outcomes()
