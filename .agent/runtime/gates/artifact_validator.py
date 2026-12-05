#!/usr/bin/env python3
import sys
import os
import yaml
import json
from pathlib import Path

def validate_json(file_path):
    try:
        with open(file_path, 'r') as f:
            return json.load(f), True
    except json.JSONDecodeError:
        return None, False
    except Exception:
        return None, False

def main():
    if len(sys.argv) < 2:
        print("Uso: python3 artifact_validator.py <caminho_para_task_contract.yaml>")
        sys.exit(1)

    contract_path = sys.argv[1]
    
    if not os.path.exists(contract_path):
        print(f"❌ HARD FAIL: Contrato {contract_path} não encontrado.")
        sys.exit(1)

    with open(contract_path, 'r') as f:
        contract_data = yaml.safe_load(f)
    
    task = contract_data.get('task', {})
    outputs = task.get('outputs', {})
    required_files = outputs.get('required', [])
    
    workspace_root = os.getcwd()
    
    all_passed = True
    
    print(f"🔍 Validando Artifact Gate para Task: {task.get('id', 'UNKNOWN')}")
    
    for req_file in required_files:
        full_path = os.path.join(workspace_root, req_file)
        if not os.path.exists(full_path):
            print(f"❌ ARTIFACT_NOT_CREATED: Arquivo obrigatório ausente -> {req_file}")
            all_passed = False
            continue
            
        print(f"✅ Arquivo existe: {req_file}")
        
        # Extensão check validation (JSON)
        if req_file.endswith('.json'):
            data, valid = validate_json(full_path)
            if not valid:
                print(f"❌ ARTIFACT_CONTENT_MISMATCH: JSON inválido -> {req_file}")
                all_passed = False
                continue
                
            print(f"✅ JSON válido: {req_file}")
            
            # Checagem rudimentar de chaves se requirements existirem
            reqs = task.get('requirements', {})
            if reqs.get('panels_min') and isinstance(data.get('panels', []), list):
                if len(data['panels']) < int(reqs['panels_min']):
                     print(f"❌ ARTIFACT_CONTENT_MISMATCH: Painéis insuficientes ({len(data['panels'])} < {reqs['panels_min']}) no dashboard -> {req_file}")
                     all_passed = False
                else:
                     print(f"✅ Requisito 'panels_min' atendido.")

    if all_passed:
        print("✅ ARTIFACT GATE: PASS")
        sys.exit(0)
    else:
        print("❌ ARTIFACT GATE: FAILED")
        sys.exit(1)

if __name__ == "__main__":
    main()
