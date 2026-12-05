#!/usr/bin/env python3
import json
import sys
import os

def update_topology(source_dir, inventory_path):
    inventory = {"clusters": {}}
    
    if os.path.exists(inventory_path):
        try:
            with open(inventory_path, 'r') as f:
                inventory = json.load(f)
        except:
            pass
            
    if "clusters" not in inventory:
        inventory["clusters"] = {}

    for filename in os.listdir(source_dir):
        if not filename.startswith("topology_") or not filename.endswith(".json"):
            continue
            
        env = filename.replace("topology_", "").replace(".json", "")
        if env not in inventory["clusters"]:
            inventory["clusters"][env] = {"namespaces": {}}
            
        file_path = os.path.join(source_dir, filename)
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
                
            items = data.get("items", [])
            for item in items:
                ns = item.get("metadata", {}).get("namespace")
                kind = item.get("kind", "").lower()
                name = item.get("metadata", {}).get("name")
                
                if not ns: continue
                
                if ns not in inventory["clusters"][env]["namespaces"]:
                    inventory["clusters"][env]["namespaces"][ns] = {
                        "workloads": [],
                        "hpas": [],
                        "services": []
                    }
                
                target_ns = inventory["clusters"][env]["namespaces"][ns]
                
                if kind in ["deployment", "statefulset", "daemonset"]:
                    entry = f"{kind}/{name}"
                    if entry not in target_ns["workloads"]:
                        target_ns["workloads"].append(entry)
                elif kind == "horizontalpodautoscaler":
                    if name not in target_ns["hpas"]:
                        target_ns["hpas"].append(name)
                elif kind == "service":
                    if name not in target_ns["services"]:
                        target_ns["services"].append(name)
                        
        except Exception as e:
            print(f"Erro ao processar {filename}: {e}")

    with open(inventory_path, 'w') as f:
        json.dump(inventory, f, indent=2)
    print(f"Inventario atualizado com sucesso em {inventory_path}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: update_topology.py <source_dir> <inventory_path>")
        sys.exit(1)
    update_topology(sys.argv[1], sys.argv[2])
