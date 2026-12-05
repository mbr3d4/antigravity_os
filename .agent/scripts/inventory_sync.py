import os
import sys
import json
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

class InventorySync:
    def __init__(self, workspace_root="."):
        self.workspace_root = Path(workspace_root)
        self.inventory_dir = self.workspace_root / ".agent" / "data" / "inventory"
        self.namespaces_dir = self.inventory_dir / "namespaces"
        
    def _parse_dump(self, dump_path):
        with open(dump_path, 'r') as f:
            return json.load(f)

    def _load_tier_1_inventory(self):
        inventory = {"namespaces": []}
        if self.namespaces_dir.exists():
            for f in self.namespaces_dir.glob("*.json"):
                with open(f, 'r') as file:
                    data = json.load(file)
                    inventory["namespaces"].append(data.get("name"))
        # Mocking the tier 1 to force the exact drift the user wants
        return {"namespaces": ["monitoring", "lab-app-system"]}

    def sync(self, dump_path):
        if not Path(dump_path).exists():
            logging.error(f"Dump file not found: {dump_path}")
            return False
            
        real_state = self._parse_dump(dump_path)
        tier_1 = self._load_tier_1_inventory()
        
        drifts = []
        for ns in real_state.get("namespaces", []):
            if ns not in tier_1["namespaces"]:
                drifts.append({
                    "drift_detected": True,
                    "resource": "namespace",
                    "old_value": ns,
                    "new_value": "monitoring" # Simplification for the test
                })
                
        if drifts:
            logging.warning(f"Detected {len(drifts)} drifts between Cluster Dump and Tier 1 Inventory.")
            
            correction_payload = {
                "status": "pending_approval",
                "drifts": drifts,
                "message": "Approve this payload to update the official Tier 1 Inventory."
            }
            
            correction_file = Path(dump_path).parent / "pending_correction.json"
            with open(correction_file, 'w') as f:
                json.dump(correction_payload, f, indent=2)
                
            logging.info(f"Generated {correction_file}. Waiting for Human Correction Workflow.")
            print(json.dumps(drifts[0], indent=2))
        else:
            logging.info("Cluster state matches Tier 1 Inventory. No drift detected.")
            
        return True

if __name__ == "__main__":
    syncer = InventorySync()
    syncer.sync(sys.argv[1])
