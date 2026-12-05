import os
import json
import argparse

WORKSPACE = "/home/marcelo/Documentos/antigravity-os-lab"
REGISTRY_FILE = os.path.join(WORKSPACE, ".agent/registry/knowledge_registry.json")

def run_knowledge_loop(events_file):
    if not os.path.exists(events_file):
        return
        
    registry = {"knowledge_items": {}}
    if os.path.exists(REGISTRY_FILE):
        with open(REGISTRY_FILE, "r") as f:
            registry = json.load(f)
            
    kn_db = registry.setdefault("knowledge_items", {})
    
    with open(events_file, "r") as f:
        for line in f:
            if not line.strip(): continue
            try:
                event = json.loads(line)
                knowledge_used = event.get("knowledge_used", [])
                
                for k in knowledge_used:
                    k_id = k.get("knowledge_id")
                    if not k_id: continue
                    
                    if k_id not in kn_db:
                        kn_db[k_id] = {
                            "quality_score": k.get("quality", 1.0), # inherent static quality
                            "usage_count": 0,
                            "useful_count": 0,
                            "utility_score": 0.0
                        }
                        
                    k_record = kn_db[k_id]
                    k_record["usage_count"] += 1
                    if k.get("useful"):
                        k_record["useful_count"] += 1
                        
                    # Calculate Utility (How often it actually helped when retrieved)
                    if k_record["usage_count"] > 0:
                        k_record["utility_score"] = k_record["useful_count"] / k_record["usage_count"]
                        
            except json.JSONDecodeError:
                pass

    os.makedirs(os.path.dirname(REGISTRY_FILE), exist_ok=True)
    with open(REGISTRY_FILE, "w") as f:
        json.dump(registry, f, indent=2)
        
    print(f"Knowledge Loop updated registry with {len(kn_db)} items.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--events-file", required=True)
    args = parser.parse_args()
    
    run_knowledge_loop(args.events_file)
