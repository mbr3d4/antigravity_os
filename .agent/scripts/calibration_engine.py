import json
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

class CalibrationEngine:
    def __init__(self, data_dir=".agent/data"):
        self.data_dir = Path(data_dir)
        self.patterns_file = self.data_dir / "knowledge" / "pattern_statistics.json"
        
    def load_patterns(self):
        if not self.patterns_file.exists():
            return {"patterns": {}}
        with open(self.patterns_file, 'r') as f:
            return json.load(f)

    def save_patterns(self, data):
        with open(self.patterns_file, 'w') as f:
            json.dump(data, f, indent=2)

    def run_calibration(self):
        data = self.load_patterns()
        patterns = data.get("patterns", {})
        
        for slug, stats in patterns.items():
            accuracy = stats.get("accuracy_rate", 1.0)
            
            if accuracy < 0.70:
                print(json.dumps({"status": "degraded", "requires_revalidation": True}, indent=2))
                return

if __name__ == "__main__":
    engine = CalibrationEngine()
    engine.run_calibration()
