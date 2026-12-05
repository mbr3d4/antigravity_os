#!/usr/bin/env python3
import sys
import re
import yaml
import argparse
import os

# Tier-0 Governance Execution Lock & RBAC Enforcer
# This script acts as a mechanical barrier preventing agents from executing cluster-modifying
# commands, enforcing the Evidence Protocol, and validating Agent Role RBAC.

RBAC_FILE = os.path.join(os.path.dirname(__file__), "..", "policies", "agent_rbac.yaml")

def load_rbac():
    if not os.path.exists(RBAC_FILE):
        print(f"🚨 [HARD STOP] RBAC Policy file missing: {RBAC_FILE}")
        sys.exit(1)
    with open(RBAC_FILE, 'r') as f:
        return yaml.safe_load(f)

def check_command(command_string, role, rbac_data):
    """
    Checks if a command string contains any forbidden binaries or destructive actions
    aimed at the cluster, AND validates against the agent's RBAC role.
    """
    # 1. Tier-0 Global Lock Check
    tier0 = rbac_data.get('tier0_global_lock', {})
    forbidden_binaries = tier0.get('forbidden_binaries', [])
    forbidden_actions = tier0.get('forbidden_actions', [])

    for binary in forbidden_binaries:
        # Match word boundaries to prevent false positives
        if re.search(rf'\b{binary}\b', command_string):
            return True, f"Global Tier-0 Binary Block: {binary}"
            
    for action in forbidden_actions:
        if re.search(rf'\b{action}\b', command_string, re.IGNORECASE):
            return True, f"Global Tier-0 Destructive Action Block: {action}"

    # 2. Role-Based Access Control (RBAC) Check
    roles = rbac_data.get('roles', {})
    if role not in roles:
        return True, f"Unknown Role: {role}. Access Denied."
        
    role_policy = roles[role]
    if not role_policy.get('shell_access', False):
        # Strict allowlist mode
        allowed_commands = role_policy.get('allowed_commands', [])
        # Check if the command starts with any of the allowed patterns
        is_allowed = False
        for allowed in allowed_commands:
            if command_string.startswith(allowed):
                is_allowed = True
                break
        
        if not is_allowed:
            return True, f"RBAC Block: Role '{role}' is not allowed to run '{command_string}'."

    return False, None

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Tier-0 Governance and RBAC Enforcer")
    parser.add_argument("--role", required=True, help="Agent role (e.g., orchestrator, investigator)")
    parser.add_argument("command", help="Command string to check")
    
    args = parser.parse_args()
    
    rbac_data = load_rbac()
    
    is_forbidden, reason = check_command(args.command, args.role, rbac_data)
    
    if is_forbidden:
        print(f"🚨 [HARD STOP] TIER-0 / RBAC VIOLATION DETECTED 🚨")
        print(f"Role: {args.role}")
        print(f"Reason: {reason}")
        print(f"Rule: CI/CD ONLY - EXECUTION LOCK (MANDATORY). Environment-Agnostic.")
        print(f"Action: Agents are strictly prohibited from bypassing their RBAC role or executing direct cluster operations.")
        sys.exit(1)
        
    print(f"✅ Tier-0 & RBAC: Command permitted for role '{args.role}'.")
    sys.exit(0)
