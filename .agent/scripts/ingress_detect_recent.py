#!/usr/bin/env python3
import sys
import argparse
import yaml
import json
from datetime import datetime, timezone
import dateutil.parser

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

def get_last_modified_time(ingress):
    meta = ingress.get('metadata', {})
    timestamps = []
    
    # 1. Tentar pegar do creationTimestamp
    created = meta.get('creationTimestamp')
    if created:
        timestamps.append(dateutil.parser.parse(created))
        
    # 2. Tentar pegar do managedFields (que contém a data exata da última modificação de campo)
    managed_fields = meta.get('managedFields', [])
    for field in managed_fields:
        t = field.get('time')
        if t:
            timestamps.append(dateutil.parser.parse(t))
            
    if not timestamps:
        return datetime.min.replace(tzinfo=timezone.utc)
        
    return max(timestamps)

def extract_snippets(annotations):
    snippets = {}
    keys_to_check = [
        'nginx.ingress.kubernetes.io/configuration-snippet',
        'nginx.ingress.kubernetes.io/server-snippet',
        'nginx.ingress.kubernetes.io/auth-snippet',
        'nginx.ingress.kubernetes.io/rewrite-target'
    ]
    for k in keys_to_check:
        if k in annotations:
            snippets[k] = annotations[k]
    return snippets

def main():
    parser = argparse.ArgumentParser(description="Encontra os Ingresses modificados mais recentemente.")
    parser.add_argument('--input', default='-', help="Arquivo atual ou '-' para stdin (ex: kubectl get ingress -A -o json)")
    parser.add_argument('--top', type=int, default=5, help="Número de Ingresses recentes a mostrar (default: 5)")
    args = parser.parse_args()

    if args.input == '-':
        print(f"{Colors.OKBLUE}Aguardando dados pelo stdin... (ex: kubectl get ingress -A -o json | python script.py){Colors.ENDC}")
        
    data = load_data(args.input)
    
    items = []
    if 'items' in data:
        items = data['items']
    elif data.get('kind') == 'Ingress':
        items = [data]
        
    ingresses_with_time = []
    
    for item in items:
        if item.get('kind') != 'Ingress':
            continue
            
        ns = item.get('metadata', {}).get('namespace', 'default')
        name = item.get('metadata', {}).get('name', 'unknown')
        annotations = item.get('metadata', {}).get('annotations', {})
        
        last_modified = get_last_modified_time(item)
        snippets = extract_snippets(annotations)
        
        ingresses_with_time.append({
            'key': f"{ns}/{name}",
            'time': last_modified,
            'snippets': snippets,
            'all_annotations': annotations
        })
        
    # Ordenar pelos modificados mais recentemente
    ingresses_with_time.sort(key=lambda x: x['time'], reverse=True)
    
    top_ingresses = ingresses_with_time[:args.top]
    
    print(f"\n{Colors.BOLD}=== TOP {args.top} INGRESSES MODIFICADOS RECENTEMENTE ==={Colors.ENDC}\n")
    
    for ing in top_ingresses:
        time_str = ing['time'].strftime('%Y-%m-%d %H:%M:%S UTC')
        ns, name = ing['key'].split('/', 1)
        print(f"{Colors.OKCYAN}Namespace:{Colors.ENDC} {Colors.BOLD}{ns}{Colors.ENDC}")
        print(f"{Colors.OKCYAN}Ingress:{Colors.ENDC}   {Colors.BOLD}{name}{Colors.ENDC}")
        print(f"{Colors.OKCYAN}Última Modificação:{Colors.ENDC} {time_str}")
        
        pipeline_url = ing['all_annotations'].get('azure-pipelines/runuri')
        if pipeline_url:
            print(f"{Colors.OKCYAN}Pipeline Modificador:{Colors.ENDC} {pipeline_url}")
            
        if not ing['snippets']:
            print(f"{Colors.OKGREEN}Nenhum Snippet NGINX configurado neste Ingress (Baixo risco de erro de sintaxe).{Colors.ENDC}")
        else:
            print(f"{Colors.WARNING}Snippets Ativos (Possível causa de NGINXConfigReloadFailed):{Colors.ENDC}")
            for snip_key, snip_val in ing['snippets'].items():
                print(f"  {Colors.BOLD}{snip_key}:{Colors.ENDC}")
                lines = str(snip_val).splitlines()
                for line in lines:
                    print(f"    {Colors.WARNING}{line}{Colors.ENDC}")
        
        print("-" * 60)

if __name__ == '__main__':
    main()
