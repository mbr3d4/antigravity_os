import yaml
import sys
import re

def validate_alert_file(filepath):
    print(f"Validating {filepath}...")
    try:
        with open(filepath, 'r') as f:
            docs = list(yaml.safe_load_all(f))
    except Exception as e:
        print(f"❌ Error loading YAML: {e}")
        return False

    all_passed = True
    
    for doc_idx, content in enumerate(docs):
        if not content: continue
        if 'groups' not in content:
            # Skip documents that aren't Prometheus rules (e.g. ConfigMaps)
            continue

        print(f"--- Document {doc_idx+1} ---")

        has_errors = False
    
        for group in content['groups']:
            for rule in group.get('rules', []):
                if 'alert' not in rule:
                    continue
                    
                alert_name = rule['alert']
                print(f"Checking alert: {alert_name}")
                
                # Check Annotations
                annotations = rule.get('annotations', {})
                
                # Summary
                if 'summary' not in annotations:
                    print(f"  ❌ Missing 'summary' annotation")
                    has_errors = True
                elif not re.search(r'\*.*\.|_.*_', annotations['summary']):
                     print(f"  ⚠️ 'summary' might be missing Slack formatting (*bold* or _italic_)")

                # Description
                if 'description' not in annotations:
                    print(f"  ❌ Missing 'description' annotation")
                    has_errors = True
                else:
                    desc = annotations['description']
                    if '{{ $value }}' not in desc:
                        print(f"  ⚠️ 'description' missing value placeholder {{{{ $value }}}}")
                    if 'kubectl' not in desc:
                        print(f"  ⚠️ 'description' missing kubectl commands")
                
                # Labels
                labels = rule.get('labels', {})
                required_labels = ['lab-app_severity', 'lab-app_route', 'alert_channel', 'doc_url']
                
                for label in required_labels:
                    if label not in labels:
                        print(f"  ❌ Missing label: {label}")
                        has_errors = True
                
                if 'grafana_url' not in labels and 'grafana_url' not in annotations.get('description', ''):
                     print(f"  ⚠️ Missing 'grafana_url' (check if it's in description or labels)")

        if has_errors:
            all_passed = False

    if not all_passed:
        print("\n❌ Validation FAILED")
        return False
    else:
        print("\n✅ Validation PASSED")
        return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python validate_alert.py <path_to_yaml>")
        sys.exit(1)
    
    success = validate_alert_file(sys.argv[1])
    if not success:
        sys.exit(1)
