import os
import json
import argparse

WORKSPACE = "/home/marcelo/Documentos/antigravity-os-lab"
REGISTRY_FILE = os.path.join(WORKSPACE, ".agent/registry/tool_performance.json")

def run_tool_loop(events_file):
    if not os.path.exists(events_file):
        return
        
    registry = {"tools": {}}
    if os.path.exists(REGISTRY_FILE):
        with open(REGISTRY_FILE, "r") as f:
            registry = json.load(f)
            
    tools_db = registry.setdefault("tools", {})
    
    with open(events_file, "r") as f:
        for line in f:
            if not line.strip(): continue
            try:
                event = json.loads(line)
                incident_type = event.get("incident_type", "unknown")
                tools_used = event.get("tools_used", [])
                
                for t in tools_used:
                    tool_name = t.get("tool")
                    if not tool_name: continue
                    
                    if tool_name not in tools_db:
                        tools_db[tool_name] = {"usage_count": 0, "contexts": {}}
                        
                    t_record = tools_db[tool_name]
                    t_record["usage_count"] += 1
                    
                    # Store conditional success (P(tool | context))
                    ctx = t_record["contexts"].setdefault(incident_type, {"usage_count": 0, "useful_count": 0})
                    ctx["usage_count"] += 1
                    if t.get("useful"):
                        ctx["useful_count"] += 1
                        
            except json.JSONDecodeError:
                pass
                
    # Calculate Probabilities
    for t_name, t_data in tools_db.items():
        for ctx_name, ctx_data in t_data["contexts"].items():
            if ctx_data["usage_count"] > 0:
                ctx_data["usefulness_rate"] = ctx_data["useful_count"] / ctx_data["usage_count"]

    os.makedirs(os.path.dirname(REGISTRY_FILE), exist_ok=True)
    with open(REGISTRY_FILE, "w") as f:
        json.dump(registry, f, indent=2)
        
    print(f"Tool Loop updated registry with {len(tools_db)} tools.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--events-file", required=True)
    args = parser.parse_args()
    
    run_tool_loop(args.events_file)
