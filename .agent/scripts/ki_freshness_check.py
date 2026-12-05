#!/usr/bin/env python3
import os
import json
import datetime
import sys

KNOWLEDGE_DIR = os.path.expanduser('~/.gemini/antigravity/knowledge')
TTL_DAYS = 90

def check_ki_freshness():
    if not os.path.isdir(KNOWLEDGE_DIR):
        print(f"Info: Knowledge directory not found at {KNOWLEDGE_DIR}.")
        sys.exit(0)
        
    stale_kis = []
    total_kis = 0

    for root, dirs, files in os.walk(KNOWLEDGE_DIR):
        for file in files:
            if file == 'metadata.json':
                total_kis += 1
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r') as f:
                        metadata = json.load(f)
                        
                    # Check for last_review, fallback to created_at
                    date_str = metadata.get('last_review', metadata.get('created_at', None))
                    
                    if not date_str:
                        stale_kis.append({
                            'path': filepath,
                            'title': metadata.get('title', 'Unknown'),
                            'reason': 'No last_review or created_at date found.'
                        })
                        continue
                        
                    # Parse date (format usually YYYY-MM-DD or ISO8601)
                    # We will just parse the first 10 chars as YYYY-MM-DD
                    date_str = date_str[:10]
                    item_date = datetime.datetime.strptime(date_str, '%Y-%m-%d').date()
                    days_old = (datetime.date.today() - item_date).days
                    
                    if days_old > TTL_DAYS:
                        stale_kis.append({
                            'path': filepath,
                            'title': metadata.get('title', 'Unknown'),
                            'reason': f'Expired. {days_old} days old (TTL is {TTL_DAYS} days).'
                        })
                        
                except Exception as e:
                    print(f"Warning: Failed to parse {filepath}: {e}")
                    
    print(f"--- Knowledge Freshness Check ---")
    print(f"Scanned {total_kis} Knowledge Items.")
    
    if stale_kis:
        print(f"❌ Found {len(stale_kis)} stale Knowledge Items that require human review:")
        for ki in stale_kis:
            print(f"  - [{ki['title']}] {ki['reason']}")
            print(f"    Path: {ki['path']}")
        print("\nACTION REQUIRED: Agents must warn the user before trusting data from these KIs.")
        sys.exit(1)
    else:
        print("✅ All Knowledge Items are fresh and within TTL.")
        sys.exit(0)

if __name__ == '__main__':
    check_ki_freshness()
