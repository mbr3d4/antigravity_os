#!/usr/bin/env python3
import sys
import argparse
import yaml
import json
import difflib

class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def load_data(source):
    if source == '-':
        content = sys.stdin.read()
    else:
        with open(source, 'r') as f:
            content = f.read()
    
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        try:
            return yaml.safe_load(content)
        except yaml.YAMLError as e:
            print(f"{Colors.FAIL}Erro ao fazer o parse do YAML/JSON: {e}{Colors.ENDC}")
            sys.exit(1)

def extract_ingresses(data):
    if not data:
        return {}
    
    ingresses = {}
    items = []
    
    if 'items' in data:
        items = data['items']
    elif data.get('kind') == 'Ingress':
        items = [data]
        
    for item in items:
        if item.get('kind') != 'Ingress':
            continue
        ns = item.get('metadata', {}).get('namespace', 'default')
        name = item.get('metadata', {}).get('name', 'unknown')
        ingresses[f"{ns}/{name}"] = item
        
    return ingresses

def diff_snippets(old_val, new_val, title):
    if old_val == new_val:
        return False
        
    print(f"{Colors.WARNING}--- Alteração Detectada: {title} ---{Colors.ENDC}")
    old_lines = str(old_val).splitlines(keepends=True) if old_val is not None else []
    new_lines = str(new_val).splitlines(keepends=True) if new_val is not None else []
    
    diff = difflib.unified_diff(
        old_lines, new_lines,
        fromfile='Versão Backup (Funcionando)',
        tofile='Versão Atual (Cluster)',
        n=2
    )
    
    for line in diff:
        if line.startswith('+'):
            print(f"{Colors.OKGREEN}{line.strip()}{Colors.ENDC}")
        elif line.startswith('-'):
            print(f"{Colors.FAIL}{line.strip()}{Colors.ENDC}")
        elif line.startswith('^'):
            print(f"{Colors.OKCYAN}{line.strip()}{Colors.ENDC}")
        else:
            print(line.strip())
            
    print()
    return True

def analyze_ingress(old_ing, new_ing):
    changed = False
    old_annotations = old_ing.get('metadata', {}).get('annotations', {})
    new_annotations = new_ing.get('metadata', {}).get('annotations', {})
    
    # Verifica snippets e configurações sensíveis
    keys_to_check = [
        'nginx.ingress.kubernetes.io/configuration-snippet',
        'nginx.ingress.kubernetes.io/server-snippet',
        'nginx.ingress.kubernetes.io/auth-snippet',
        'nginx.ingress.kubernetes.io/rewrite-target'
    ]
    
    for key in keys_to_check:
        old_val = old_annotations.get(key)
        new_val = new_annotations.get(key)
        if old_val != new_val:
            if diff_snippets(old_val, new_val, key):
                changed = True
                
    # Se quiser mostrar ingress novo que possui snippets
    if not old_ing and new_ing:
        for key in keys_to_check:
            if key in new_annotations:
                print(f"{Colors.WARNING}+++ Novo Ingress contém {key}: +++{Colors.ENDC}")
                print(f"{Colors.OKGREEN}{new_annotations[key]}{Colors.ENDC}")
                changed = True
                
    return changed

def main():
    parser = argparse.ArgumentParser(description="Ferramenta para comparar Ingresses atuais com um backup.")
    parser.add_argument('--backup', required=True, help="Caminho para o arquivo YAML/JSON de backup (ex: ingress_dev_work.yaml)")
    parser.add_argument('--current', default='-', help="Arquivo atual ou '-' para stdin (ex: saída do kubectl get ingress -A -o yaml)")
    args = parser.parse_args()

    print(f"{Colors.OKBLUE}Carregando dados de backup de: {args.backup}...{Colors.ENDC}")
    backup_data = load_data(args.backup)
    
    if args.current == '-':
        print(f"{Colors.OKBLUE}Aguardando dados atuais pelo stdin (pipe)...{Colors.ENDC}")
        
    current_data = load_data(args.current)
    
    backup_ingresses = extract_ingresses(backup_data)
    current_ingresses = extract_ingresses(current_data)
    
    print(f"{Colors.OKBLUE}Encontrados {len(backup_ingresses)} Ingresses no backup e {len(current_ingresses)} Ingresses atualmente.{Colors.ENDC}")
    print(f"{Colors.BOLD}Iniciando análise profunda de Snippets (NGINXConfigReloadFailed)...{Colors.ENDC}\n")
    
    found_issues = 0
    
    # Verificar modificações e exclusões
    for key, new_ing in current_ingresses.items():
        if key in backup_ingresses:
            old_ing = backup_ingresses[key]
            if analyze_ingress(old_ing, new_ing):
                print(f"{Colors.BOLD}[*] Ingress modificado: {key}{Colors.ENDC}\n" + "="*50 + "\n")
                found_issues += 1
        else:
            if analyze_ingress({}, new_ing):
                print(f"{Colors.BOLD}[+] Ingress NOVO com snippet suspeito: {key}{Colors.ENDC}\n" + "="*50 + "\n")
                found_issues += 1
                
    if found_issues == 0:
        print(f"{Colors.OKGREEN}Nenhuma alteração perigosa de snippet detectada. O erro pode estar em um Ingress mal formatado na sua totalidade ou problemas com Secrets de TLS.{Colors.ENDC}")
    else:
        print(f"{Colors.FAIL}Foram detectados {found_issues} Ingresses com alterações em Snippets. Revise as alterações acima!{Colors.ENDC}")

if __name__ == '__main__':
    main()
