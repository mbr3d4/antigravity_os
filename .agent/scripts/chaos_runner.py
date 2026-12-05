import argparse
import os
import random
import uuid
import yaml
from pathlib import Path

# --- Configuration ---
SANDBOX_DIR = "/tmp/chaos_lab"
POSTMORTEM_DIR = "docs/postmortems/Simulated"

# --- Mock Data (To simulate Agent behavior in this MVP) ---
SAMPLE_ALERTS = [
    """
    apiVersion: monitoring.coreos.com/v1
    kind: PrometheusRule
    metadata:
      name: critical-service-down
      namespace: production
    spec:
      groups:
      - name: availability
        rules:
        - alert: ServiceDown
          expr: up == 0
          for: 5m
          labels:
            severity: critical
    """
]

def setup_environment():
    """Prepares the playground."""
    Path(SANDBOX_DIR).mkdir(parents=True, exist_ok=True)
    Path(POSTMORTEM_DIR).mkdir(parents=True, exist_ok=True)
    print(f"✅ Sandbox initialized at {SANDBOX_DIR}")

def breaker_agent(alert_yaml):
    """Simulates the Red Team: Breaking the alert."""
    print("🔴 [Breaker Agent] Mutating alert logic...")
    
    # Simple mutation logic: Invert the condition
    if "up == 0" in alert_yaml:
        broken = alert_yaml.replace("up == 0", "up == 1") # Alert when UP (False Positive)
        mutation = "Inverted 'up' condition (Alerts when healthy)"
    elif "severity: critical" in alert_yaml:
        broken = alert_yaml.replace("severity: critical", "severity: info") # Silent failure
        mutation = "Downgraded severity to info (Won't page)"
    else:
        broken = alert_yaml # No-op
        mutation = "No mutation applied"
        
    return broken, mutation

def fixer_agent(broken_yaml):
    """Simulates the Blue Team: Analyzing and fixing."""
    print("🔵 [Fixer Agent] Analyzing anomaly...")
    
    # Simple heuristic fix logic
    fixed = broken_yaml
    fix_action = "No fix needed"
    
    if "up == 1" in broken_yaml:
        fixed = broken_yaml.replace("up == 1", "up == 0")
        fix_action = "Restored 'up == 0' condition for downtime detection"
    
    if "severity: info" in broken_yaml and "ServiceDown" in broken_yaml:
        fixed = broken_yaml.replace("severity: info", "severity: critical")
        fix_action = "Escalated severity to 'critical' for ServiceDown alert"

    return fixed, fix_action

def arbiter_verify(original, fixed):
    """The Referee: Did the fix restore the intent?"""
    # Naive string comparison for this MVP
    success = (original.strip() == fixed.strip())
    return success

def generate_postmortem(mutation, fix_action, success):
    """Writes the training record."""
    uid = str(uuid.uuid4())[:8]
    filename = f"{POSTMORTEM_DIR}/SIM-{uid}.md"
    
    status = "RESOLVED" if success else "FAILED"
    
    content = f"""# Chaos Simulation Report: SIM-{uid}

**Status:** {status}
**Date:** {os.popen('date').read().strip()}

## 1. The Scenario (Red Team)
**Mutation Applied:** {mutation}

## 2. The Defense (Blue Team)
**Fix Proposed:** {fix_action}

## 3. Arbiter Verification
**Outcome:** {"✅ Behavior Restored" if success else "❌ Regression Detected"}

---
*Generated automatically by Chaos Runner chain.*
"""
    with open(filename, "w") as f:
        f.write(content)
    
    print(f"⚖️ [Arbiter] generated report: {filename}")

def main():
    parser = argparse.ArgumentParser(description="Chaos Engineering Runner")
    parser.add_argument("--target", help="Target component (e.g., prometheus)", required=True)
    args = parser.parse_args()

    setup_environment()

    # 1. Select Target
    print(f"🎯 Targeting component: {args.target}")
    original_alert = random.choice(SAMPLE_ALERTS)

    # 2. Red Team Attack
    broken_alert, mutation = breaker_agent(original_alert)
    
    # 3. Blue Team Defense
    fixed_alert, fix_action = fixer_agent(broken_alert)
    
    # 4. Verification
    success = arbiter_verify(original_alert, fixed_alert)
    
    # 5. Reporting
    generate_postmortem(mutation, fix_action, success)

if __name__ == "__main__":
    main()
