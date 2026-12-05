import os
import sys
import json
import logging
from datetime import datetime
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

class LearningFeedback:
    def __init__(self, data_dir=".agent/data"):
        self.data_dir = Path(data_dir)
        self.patterns_file = self.data_dir / "knowledge" / "pattern_statistics.json"
        self._ensure_files()

    def _ensure_files(self):
        self.patterns_file.parent.mkdir(parents=True, exist_ok=True)
        if not self.patterns_file.exists():
            with open(self.patterns_file, 'w') as f:
                json.dump({"patterns": {}}, f, indent=2)

    def load_patterns(self):
        with open(self.patterns_file, 'r') as f:
            return json.load(f)

    def save_patterns(self, data):
        with open(self.patterns_file, 'w') as f:
            json.dump(data, f, indent=2)

    def process_incident(self, investigation_state_path):
        if not os.path.exists(investigation_state_path):
            logging.error(f"File not found: {investigation_state_path}")
            return False

        with open(investigation_state_path, 'r') as f:
            state = json.load(f)

        rca_level = state.get("rca_resolution_level", "RCA-L0")
        is_resolved = rca_level in ["RCA-L4", "RCA-L5"]
        if not is_resolved:
            logging.warning(f"Incident {state.get('incident_id')} did not reach RCA-L4+. Skipping learning.")
            return False

        hypotheses = state.get("hypothesis_history", [])
        confirmed_hypo = next((h for h in hypotheses if h.get("status") == "confirmed"), None)
        
        if not confirmed_hypo:
            logging.warning("No confirmed hypothesis found. Cannot extract pattern.")
            return False

        pattern_key = confirmed_hypo.get("description", "unknown_pattern")
        pattern_slug = pattern_key.lower().replace(" ", "_")[:30]

        patterns_data = self.load_patterns()
        
        if pattern_slug not in patterns_data["patterns"]:
            patterns_data["patterns"][pattern_slug] = {
                "success_count": 0,
                "failure_count": 0,
                "accuracy_rate": 0.0,
                "last_seen": ""
            }

        stats = patterns_data["patterns"][pattern_slug]
        
        if rca_level == "RCA-L5":
            stats["success_count"] += 1
        else:
            stats["failure_count"] += 1

        total = stats["success_count"] + stats["failure_count"]
        stats["accuracy_rate"] = round(stats["success_count"] / total, 2)
        stats["last_seen"] = datetime.utcnow().isoformat()

        self.save_patterns(patterns_data)
        logging.info(f"Pattern '{pattern_slug}' updated. New Accuracy: {stats['accuracy_rate']}")
        return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python learning_feedback.py <path_to_investigation_state.json>")
        sys.exit(1)
    
    engine = LearningFeedback()
    engine.process_incident(sys.argv[1])
