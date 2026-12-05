import os
import sys
import json
from datetime import datetime, timezone

def log_event(run_dir, actor, event_type, detail):
    os.makedirs(run_dir, exist_ok=True)
    events_file = os.path.join(run_dir, 'events.jsonl')
    
    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "actor": actor,
        "event": event_type,
        "detail": detail
    }
    
    try:
        with open(events_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(event, ensure_ascii=False) + '\\n')
        print(f"✅ Feed atualizado: [{event_type}] {detail}")
    except Exception as e:
        print(f"❌ Erro ao gravar evento em {events_file}: {e}")
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 5:
        print("Uso: python activity_feed.py <run_dir> <actor> <event_type> <detail>")
        sys.exit(1)
        
    log_event(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
