#!/usr/bin/env python3
"""
Inicializador de sessão SRE.
Executa todos os hard gates antes de qualquer trabalho.
"""
import subprocess, sys, os, json
from datetime import datetime, timezone

WORKSPACE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

def run_gate(label, cmd, blocking=True):
    print(f"\n{'─'*50}\n▶ {label}")
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=WORKSPACE)
    output = result.stdout or result.stderr
    if output:
        print(output.strip())
    passed = result.returncode == 0
    if not passed and blocking:
        print(f"🚨 GATE BLOQUEANTE FALHOU: {label}")
    return passed

def main():
    print(f"\n{'='*50}")
    print(f"⚡ ANTIGRAVITY SESSION INIT — {datetime.now(timezone.utc).isoformat()}")
    print('='*50)

    gates = [
        ("🧠 KI Freshness Check",      ["python3", f"{SCRIPT_DIR}/ki_freshness_check.py"],  False),
        ("🏛️  Workspace Hygiene",       ["python3", f"{SCRIPT_DIR}/sre_housekeeping.py"],    False),
        ("⚡ Watchdog (Zeus)",           ["python3", f"{SCRIPT_DIR}/watchdog.py", WORKSPACE], False),
        ("🌍 Ecosystem State",          ["python3", f"{SCRIPT_DIR}/ecosystem_manager.py",
                                         "get", "environments"],                              True),
        ("🔐 Schema Migration Check",   ["python3", f"{SCRIPT_DIR}/migrate_schema.py"],      False),
        ("🗺️  Dark Matter Graph",        ["python3", f"{SCRIPT_DIR}/dark_matter_graph.py",
                                          "--validate"],                                       False),
    ]

    results = {}
    for label, cmd, blocking in gates:
        results[label] = run_gate(label, cmd, blocking)

    failed = [k for k, v in results.items() if not v]

    print(f"\n{'='*50}")
    if failed:
        print(f"⚠️  SESSION INIT: {len(failed)} gate(s) com atenção:")
        for f in failed: print(f"   • {f}")
    else:
        print("✅ SESSION INIT: Todos os gates passaram. Pronto para operar.")
    print('='*50)

if __name__ == "__main__":
    main()
