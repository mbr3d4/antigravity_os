import os
import re
import json

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKSPACE_DIR = os.path.dirname(BASE_DIR)
INCIDENTS_FILE = os.path.join(BASE_DIR, "memory", "incident-index.json")
OUTPUT_FILE = os.path.join(BASE_DIR, "memory", "incident_alert_mapping.md")

def load_incidents(filepath):
    incidents = []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            for inc in data.get('incidents', []):
                incidents.append(inc['title'])
    except Exception as e:
        print(f"Error loading {filepath}: {e}")
    return incidents

def load_alerts(root_dir):
    alerts = []
    for root, _, files in os.walk(root_dir):
        for file in files:
            if file.endswith(('.yaml', '.yml')):
                path = os.path.join(root, file)
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        # Simple regex to find alert names
                        matches = re.findall(r'alert:\s*([^\s]+)', content)
                        for match in matches:
                            alerts.append({
                                'name': match,
                                'file': path,
                                'content': content # Store content for context if needed
                            })
                except Exception as e:
                    print(f"Error reading {path}: {e}")
    return alerts

def find_best_match(incident, alerts):
    best_match = None
    best_score = 0
    
    # Normalize incident for matching
    incident_tokens = set(re.findall(r'\w+', incident.lower()))
    
    for alert in alerts:
        alert_name = alert['name']
        # Normalize alert name
        alert_tokens = set(re.findall(r'\w+', alert_name.lower()))
        
        # Calculate Jaccard similarity of tokens
        intersection = len(incident_tokens.intersection(alert_tokens))
        union = len(incident_tokens.union(alert_tokens))
        
        if union == 0: continue
        
        score = intersection / union
        
        # Boost score if alert name is contained in incident or vice versa
        if alert_name.lower() in incident.lower():
            score += 0.5
            
        if score > best_score:
            best_score = score
            best_match = alert
            
    return best_match, best_score

def main():
    incidents = load_incidents(INCIDENTS_FILE)
    alerts = load_alerts(WORKSPACE_DIR)
    
    print(f"Loaded {len(incidents)} incidents and {len(alerts)} alerts.")
    
    matches = []
    unmatched_incidents = []
    
    # Threshold for a "good" match
    THRESHOLD = 0.3 
    
    for incident in incidents:
        match, score = find_best_match(incident, alerts)
        if match and score > THRESHOLD:
            matches.append({
                'incident': incident,
                'alert': match['name'],
                'file': match['file'],
                'score': score
            })
        else:
            unmatched_incidents.append(incident)
            
    # Generate Report
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write("# Incident vs Alert Cross-Reference\n\n")
        
        f.write("## Summary\n")
        f.write(f"- Total Incidents: {len(incidents)}\n")
        f.write(f"- Matched: {len(matches)}\n")
        f.write(f"- Unmatched: {len(unmatched_incidents)}\n\n")
        
        f.write("## 1. Incidents with Potential Alert Matches\n")
        f.write("| Incident | Potential Alert Match | File | Confidence |\n")
        f.write("| :--- | :--- | :--- | :--- |\n")
        for m in matches:
            rel_path = os.path.relpath(m['file'], WORKSPACE_DIR)
            f.write(f"| {m['incident']} | `{m['alert']}` | `{rel_path}` | {m['score']:.2f} |\n")
            
        f.write("\n## 2. Incidents WITHOUT Clear Alert Matches (Gaps)\n")
        for i in unmatched_incidents:
            f.write(f"- {i}\n")

    print(f"Report generated at {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
