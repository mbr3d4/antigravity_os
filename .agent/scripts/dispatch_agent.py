import sys
import json
import argparse
import os

WORKSPACE = "/home/marcelo/Documentos/antigravity-os-lab"
PERFORMANCE_FILE = os.path.join(WORKSPACE, "data/learning/strategy_performance.json")

def get_best_strategy():
    if not os.path.exists(PERFORMANCE_FILE):
        return "zeus_only" # Default fallback
        
    with open(PERFORMANCE_FILE, "r") as f:
        data = json.load(f)
        
    strategies = data.get("strategies", {})
    if not strategies:
        return "zeus_only"
        
    best_strat = None
    best_score = -1.0
    
    for strat, metrics in strategies.items():
        # Formula: score = (success_rate * 0.4) + (evidence_quality * 0.3) + (mttr_score * 0.2) + (low_human_intervention * 0.1)
        score = (
            metrics.get("success_rate", 0) * 0.4 +
            metrics.get("evidence_quality", 0) * 0.3 +
            metrics.get("mttr_score", 0) * 0.2 +
            metrics.get("low_human_intervention", 0) * 0.1
        )
        
        if score > best_score:
            best_score = score
            best_strat = strat
            
    return best_strat

def dispatch(target_agent, payload_path, auto_route=False):
    selected_agent = target_agent
    strategy_used = "manual"
    
    if auto_route:
        best_strat = get_best_strategy()
        if best_strat == "hestia_aletheia_debugger":
            selected_agent = "debugger"
        elif best_strat == "hestia_aletheia_zeus":
            selected_agent = "zeus"
        else:
            selected_agent = "zeus"
        strategy_used = best_strat
            
    output = {
        "from": "orchestrator",
        "to": selected_agent,
        "handoff_id": "hd-8f7a9",
        "status": "created",
        "routing_strategy": strategy_used
    }
    print(json.dumps(output, indent=2))

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--workflow")
    parser.add_argument("--agent")
    parser.add_argument("--incident")
    parser.add_argument("--auto-route", action="store_true", help="Use ML strategy performance to route")
    args = parser.parse_args()
    
    dispatch(args.agent, args.incident, auto_route=args.auto_route)
