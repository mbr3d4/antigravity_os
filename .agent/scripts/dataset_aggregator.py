import os
import json
import glob
from pathlib import Path

# Paths
BASE_DIR = Path(".")
RUNS_DIR = BASE_DIR / "runs"
DATASETS_DIR = BASE_DIR / ".agent" / "data" / "datasets"
DATASET_FILE = DATASETS_DIR / "sre_incidents.jsonl"

def aggregate_datasets():
    print("[Dataset Engine] Iniciando agregação de features (MLOps)...")
    
    # Ensure datasets directory exists
    DATASETS_DIR.mkdir(parents=True, exist_ok=True)
    
    # Track existing INC IDs to avoid duplicates if possible
    existing_incs = set()
    if DATASET_FILE.exists():
        with open(DATASET_FILE, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    data = json.loads(line)
                    if "incident_id" in data:
                        existing_incs.add(data["incident_id"])
                except json.JSONDecodeError:
                    pass

    features_files = glob.glob(str(RUNS_DIR / "INC-*" / "features.json"))
    
    added_count = 0
    for file_path in features_files:
        try:
            # Extract INC ID from path (e.g., runs/INC-1234/features.json)
            path_parts = Path(file_path).parts
            inc_id = None
            for part in path_parts:
                if part.startswith("INC-"):
                    inc_id = part
                    break
            
            if not inc_id:
                continue

            # Load feature data
            with open(file_path, "r", encoding="utf-8") as f:
                feature_data = json.load(f)
            
            # Ensure it has the ID
            feature_data["incident_id"] = inc_id

            # Simple Upsert/Append Logic (For now, we just append if not exists. 
            # In a real DB, we'd upsert based on incident_id)
            if inc_id not in existing_incs:
                with open(DATASET_FILE, "a", encoding="utf-8") as out_f:
                    out_f.write(json.dumps(feature_data, ensure_ascii=False) + "\n")
                added_count += 1
                existing_incs.add(inc_id)
                print(f"  [+] Adicionado: {inc_id} ao dataset SRE.")

        except Exception as e:
            print(f"  [!] Erro processando {file_path}: {e}")

    print(f"[Dataset Engine] Agregação concluída. {added_count} novos registros adicionados.")
    print(f"[Dataset Engine] Total de registros no Dataset: {len(existing_incs)}")

if __name__ == "__main__":
    aggregate_datasets()
