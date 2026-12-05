#!/usr/bin/env python3
import os
import sys

def check_sre_compliance():
    errors = []
    
    # 1. Verificar Redactor
    redactor_path = ".agent/scripts/security_redactor.py"
    if not os.path.exists(redactor_path):
        errors.append(f"CRITICO: Script de redacao ausente em {redactor_path}")
    
    # 2. Verificar Pasta de Runs
    runs_path = "runs"
    if not os.path.exists(runs_path):
        # Apenas aviso, pois pode ser um projeto novo
        print("INFO: Diretorio 'runs/' nao encontrado. Sera criado na primeira evidencia.")
    
    # 3. Verificar se há arquivos .log ou .yaml sem versão .redacted (opcional/heurístico)
    # Por enquanto, focamos na existência das ferramentas
    
    if errors:
        for err in errors:
            print(f"FAILED: {err}")
        return False
    
    print("SUCCESS: Ferramental SRE (Redactor) detectado e pronto.")
    return True

if __name__ == "__main__":
    if check_sre_compliance():
        sys.exit(0)
    else:
        sys.exit(1)
