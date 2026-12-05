#!/usr/bin/env python3
import sys
import os
import yaml
import re

POLICIES_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'policies.yaml')

def load_policies():
    try:
        with open(POLICIES_FILE, 'r') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        print(f"Error: Policy file not found at {POLICIES_FILE}")
        sys.exit(1)
    except Exception as e:
        print(f"Error loading policies: {e}")
        sys.exit(1)

def check_file_against_policies(file_path, policies):
    if not os.path.isfile(file_path):
        print(f"Error: Target file {file_path} not found.")
        sys.exit(1)

    try:
        with open(file_path, 'r') as f:
            content = f.read()
    except Exception as e:
        print(f"Error reading file {file_path}: {e}")
        sys.exit(1)
        
    violations = []
    
    # Check Database Policies
    db_policies = policies.get('database', {})
    content_lower = content.lower()
    
    if db_policies.get('drop_table', {}).get('forbidden', False):
        if 'drop table' in content_lower or 'drop database' in content_lower:
            violations.append("[DATABASE POLICY] DROP TABLE/DATABASE is strictly forbidden.")
            
    if db_policies.get('truncate_table', {}).get('forbidden', False):
        if 'truncate table' in content_lower:
            violations.append("[DATABASE POLICY] TRUNCATE TABLE is strictly forbidden.")

    # Check Kubernetes Policies
    k8s_policies = policies.get('kubernetes', {}).get('production', {})
    if k8s_policies.get('allow_latest_tag', True) == False:
        # Regex to find image: .*latest
        if re.search(r'image:.*\blatest\b', content, re.IGNORECASE):
            violations.append("[K8S POLICY] Using 'latest' image tag is forbidden in production manifests.")
            
    if k8s_policies.get('require_resource_limits', False):
        if 'kind: Deployment' in content or 'kind: StatefulSet' in content or 'kind: Pod' in content:
            if 'resources:' not in content and 'limits:' not in content:
                violations.append("[K8S POLICY] Missing resource limits in Kubernetes manifest.")

    if violations:
        print(f"❌ POLICY VIOLATION DETECTED in {file_path}:")
        for v in violations:
            print(f"  - {v}")
        print("\nACTION BLOCKED: The Policy Engine has rejected this file.")
        sys.exit(1)
    else:
        print(f"✅ File {file_path} complies with all deterministic policies.")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python policy_engine.py <target_file>")
        sys.exit(1)
        
    target_file = sys.argv[1]
    policies = load_policies()
    
    print(f"Running Policy Engine on {target_file}...")
    check_file_against_policies(target_file, policies)
