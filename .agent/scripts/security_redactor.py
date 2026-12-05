#!/usr/bin/env python3
import re
import os
import sys
import argparse

# Padroes SRE Lab para Redacao de Seguranca
PATTERNS = [
    # Senhas e Segredos Gerais
    (r'(?i)(password|passwd|pwd|secret|key|token|auth|authorization|credential)([:=])\s*["\']?([^"\'\s,{}]+)["\']?', r'\1\2 "[REDACTED]"'),
    
    # Client e Client Secret (GCP/Azure/Lab)
    (r'(?i)(client_id|client_secret|client-id|client-secret)([:=])\s*["\']?([^"\'\s,{}]+)["\']?', r'\1\2 "[REDACTED]"'),
    
    # JWT e Bearer Tokens
    (r'(?i)bearer\s+[A-Za-z0-9-_=]+\.[A-Za-z0-9-_=]+\.?[A-Za-z0-9-_.+/=]*', 'Bearer [REDACTED]'),
    
    # Private Keys (PEM)
    (r'-----BEGIN [A-Z ]+ PRIVATE KEY-----[\s\S]*?-----END [A-Z ]+ PRIVATE KEY-----', '[REDACTED PRIVATE KEY]'),
    
    # Conexoes SSH / URLs com Auth
    (r'(?<=:\/\/)[^:\s@]+:[^@\s]+@', '[USER:PASSWORD]@'),
    
    # Credenciais do Kubernetes (Secrets/ConfigMaps)
    (r'(?i)(\.dockerconfigjson|password|auth|key)([:=])\s*["\']?(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?["\']?', r'\1\2 "[REDACTED_BASE64]"'),
]

def redact_content(content):
    redacted = content
    for pattern, replacement in PATTERNS:
        redacted = re.sub(pattern, replacement, redacted)
    return redacted

def process_file(file_path, overwrite=False):
    if not os.path.exists(file_path):
        print(f"Erro: Arquivo {file_path} nao encontrado.")
        return

    print(f"Processando: {file_path}")
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    redacted_content = redact_content(content)

    if overwrite:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(redacted_content)
        print(f"Sucesso: {file_path} redigido (overwrite).")
    else:
        out_path = f"{file_path}.redacted"
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(redacted_content)
        print(f"Sucesso: Redacao salva em {out_path}")

def main():
    parser = argparse.ArgumentParser(description="Lab SRE Security Redactor")
    parser.add_argument("path", help="Arquivo ou diretorio para redigir")
    parser.add_argument("--overwrite", action="store_true", help="Sobrescrever arquivos originais")
    parser.add_argument("--recursive", action="store_true", help="Processar subdiretorios")

    args = parser.parse_args()

    if os.path.isfile(args.path):
        process_file(args.path, args.overwrite)
    elif os.path.isdir(args.path):
        for root, dirs, files in os.walk(args.path):
            for file in files:
                if file.endswith(('.log', '.yaml', '.yml', '.txt', '.json')):
                    process_file(os.path.join(root, file), args.overwrite)
            if not args.recursive:
                break
    else:
        print(f"Erro: Caminho {args.path} invalido.")

if __name__ == "__main__":
    main()
