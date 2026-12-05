#!/usr/bin/env python3
import os
import sys
import json
from datetime import datetime, timezone

FILE_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "state", "ecosystem_particularities.json")

def load_data():
    if not os.path.exists(FILE_PATH):
        return {"version": 1, "last_updated": datetime.now(timezone.utc).isoformat(), "environments": {}, "middleware": {}, "namespaces": {}, "known_constraints": {}}
    with open(FILE_PATH, 'r') as f:
        return json.load(f)

def save_data(data):
    data["version"] = data.get("version", 0) + 1
    data["last_updated"] = datetime.now(timezone.utc).isoformat()
    with open(FILE_PATH, 'w') as f:
        json.dump(data, f, indent=2)

def get_value(data, key_path):
    keys = key_path.split('.')
    val = data
    for k in keys:
        if isinstance(val, dict) and k in val:
            val = val[k]
        else:
            return None
    return val

def set_value(data, key_path, value):
    keys = key_path.split('.')
    val = data
    for k in keys[:-1]:
        if k not in val or not isinstance(val[k], dict):
            val[k] = {}
        val = val[k]
    val[keys[-1]] = value

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python ecosystem_manager.py get <key.path>")
        print("       python ecosystem_manager.py set <key.path> '<json_value_or_string>' [--reason 'reason']")
        sys.exit(1)

    cmd = sys.argv[1]
    key_path = sys.argv[2]
    data = load_data()

    if cmd == "get":
        val = get_value(data, key_path)
        if val is None:
            print(f"Key {key_path} not found.")
            sys.exit(1)
        if isinstance(val, (dict, list)):
            print(json.dumps(val, indent=2))
        else:
            print(val)
    elif cmd == "set":
        if len(sys.argv) < 4:
            print("Error: Missing value for set command.")
            sys.exit(1)
        raw_val = sys.argv[3]
        try:
            value = json.loads(raw_val)
        except json.JSONDecodeError:
            value = raw_val

        set_value(data, key_path, value)
        save_data(data)
        reason = ""
        if "--reason" in sys.argv:
            idx = sys.argv.index("--reason")
            if idx + 1 < len(sys.argv):
                reason = sys.argv[idx + 1]
        
        print(f"Successfully set {key_path}. Version bumped to {data['version']}.")
        if reason:
            print(f"Reason: {reason}")
    else:
        print("Unknown command. Use 'get' or 'set'.")
        sys.exit(1)
