---
description: "Simulate alert failures and train the system in a sandbox environment."
default_llm_tier: TIER_1
---

# 🧪 Chaos Engineering Workflow

> **Warning:** This workflow simulates failures. It operates in a SANDBOX (`/tmp/chaos_lab`).
> **Goal:** Train the system to detect and fix bad alert configurations.

## 1. Setup Phase
1.  Initialize Sandbox Environment
    ```bash
    mkdir -p /tmp/chaos_lab
    cp docs/novo_modelo_alerta.txt /tmp/chaos_lab/
    ```

## 2. Chaos Loop
// turbo
2.  Run the Chaos Engine
    ```bash
    python .agent/scripts/chaos_runner.py --target prometheus
    ```

## 3. Review Phase
3.  Analyze the generated Postmortem
    ```bash
    ls -lt docs/postmortems/Simulated/ | head -n 1
    ```
