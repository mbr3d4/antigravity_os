import os
import json
import subprocess

WORKSPACE = "/home/marcelo/Documentos/antigravity-os-lab"
EVENTS_FILE = os.path.join(WORKSPACE, "data/learning/events.jsonl")
LOOPS_DIR = os.path.join(WORKSPACE, ".agent/scripts/loops")

def dispatch_events():
    if not os.path.exists(EVENTS_FILE):
        print("No events to dispatch.")
        return
        
    # In a real system, we would track the last processed line/offset.
    # For this MVP, we process the whole file and assume idempotency,
    # or just read unread events. To keep it simple but functional, 
    # we will pass the entire events file to each loop.
    
    loops = [
        "strategy_loop.py",
        "tool_loop.py",
        "knowledge_loop.py"
    ]
    
    print("Dispatching events to micro-loops...")
    for loop in loops:
        loop_path = os.path.join(LOOPS_DIR, loop)
        if os.path.exists(loop_path):
            try:
                # Dispatching independently. If one fails, others continue.
                print(f" -> Invoking {loop}...")
                subprocess.run(["python3", loop_path, "--events-file", EVENTS_FILE], check=True)
                print(f"    [OK] {loop} completed.")
            except Exception as e:
                print(f"    [FAIL] {loop} failed: {e}")
        else:
            print(f" -> Loop {loop} not found. Skipping.")

if __name__ == "__main__":
    dispatch_events()
