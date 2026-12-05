#!/usr/bin/env python3
"""
Antigravity OS - Runtime Orchestrator
Responsável por orquestrar o ciclo de vida dos contratos entre os agentes especialistas
e executar os validadores de estado (Hard Gates).
"""

import sys
import subprocess

def run_validation(dashboard_path):
    print("\n[ORCHESTRATOR] 🛡️ Triggering Hard Gates Validation...")
    result = subprocess.run(["python3", ".agent/validators/dashboard_validator.py", dashboard_path])
    if result.returncode != 0:
        print("[ORCHESTRATOR] ❌ Fluxo Interrompido. Contrato rejeitado pelo Validador.")
        sys.exit(1)
    else:
        print("[ORCHESTRATOR] ✅ Contrato de Dashboard aprovado nos Hard Gates.")

def trigger_versioning(author, message):
    print("\n[ORCHESTRATOR] 💾 Triggering System Versioning Pipeline...")
    subprocess.run(["python3", ".agent/scripts/versioning_pipeline.py", author, message])

def handoff_flow(dashboard_path):
    print("=== Antigravity OS Runtime Execution ===")
    
    # Em um cenário real, aqui seria a chamada à LLM (Cassandra) retornando o query-contract
    # Depois a chamada à LLM (Argos) passando o query-contract e retornando o ConfigMap
    
    # 1. Validação de Estado
    run_validation(dashboard_path)
    
    # 2. Pipeline de Versionamento Automático (Independente dos Agentes)
    trigger_versioning("Runtime", "Auto-versioning após aprovação de contrato via Orquestrador")
    
    print("\n[ORCHESTRATOR] 🎉 Fluxo de orquestração finalizado com sucesso.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python orchestrator.py <caminho_para_configmap_gerado>")
        sys.exit(1)
    handoff_flow(sys.argv[1])
