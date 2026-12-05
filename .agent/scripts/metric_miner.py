import os
import re
import json
import logging
from collections import defaultdict
from typing import Dict, Set

# Configuração
ROOT_DIR = "/home/marcelo/Documentos/antigravity-os-lab"
EXCLUDE_DIRS = {".venv", ".git", "node_modules", ".agent"}
ALLOWED_EXTENSIONS = {".yaml", ".yml", ".json", ".txt"}

# Regex Patterns
# Match: metric_name{label="value", label2=~"value"}
METRIC_REGEX = re.compile(r'([a-zA-Z_:][a-zA-Z0-9_:]*)\s*\{([^}]*)\}')
# Match label keys: label=, label!=, label=~, label!~
LABEL_REGEX = re.compile(r'([a-zA-Z_][a-zA-Z0-9_]*)\s*(?:=|!=|=~|!~)')

# False positives (PromQL functions/keywords)
PROMQL_KEYWORDS = {
    "sum", "avg", "min", "max", "count", "group", "stddev", "stdvar", "topk", "bottomk", "count_values", "quantiles",
    "rate", "irate", "increase", "delta", "idelta", "deriv", "predict_linear",
    "abs", "absent", "ceil", "exp", "floor", "ln", "log2", "log10", "round", "sqrt", "time", "timestamp",
    "day_of_month", "day_of_week", "days_in_month", "hour", "minute", "month", "year",
    "by", "without", "on", "ignoring", "group_left", "group_right",
    "histogram_quantile", "label_join", "label_replace",
    "sort", "sort_desc"
}

def scan_files():
    catalog: Dict[str, Set[str]] = defaultdict(set)
    metric_counts: Dict[str, int] = defaultdict(int)
    
    print("🔎 Iniciando varredura profunda no Data Lake...")
    
    for root, dirs, files in os.walk(ROOT_DIR):
        # Ignorar diretórios
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        
        for file in files:
            ext = os.path.splitext(file)[1].lower()
            if ext not in ALLOWED_EXTENSIONS:
                continue
                
            filepath = os.path.join(root, file)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                    # Extrair métricas com labels explícitos: metric{...}
                    matches = METRIC_REGEX.findall(content)
                    for metric_name, labels_str in matches:
                        # Limpar nome da métrica
                        metric_name = metric_name.strip()
                        
                        # Ignorar palavras-chave do PromQL e lixo
                        if metric_name.lower() in PROMQL_KEYWORDS or len(metric_name) < 3:
                            continue
                        
                        # Extrair labels
                        labels = LABEL_REGEX.findall(labels_str)
                        for label in labels:
                            if label not in PROMQL_KEYWORDS:
                                catalog[metric_name].add(label)
                        
                        metric_counts[metric_name] += 1
                        
            except Exception as e:
                # Ignorar arquivos binários ou inacessíveis disfarçados de txt
                pass
                
    return catalog, metric_counts

def generate_json(catalog, metric_counts):
    output = {}
    for metric, labels in catalog.items():
        output[metric] = {
            "labels": sorted(list(labels)),
            "occurrences": metric_counts[metric]
        }
    
    # Sort by occurrences desc
    output = dict(sorted(output.items(), key=lambda item: item[1]["occurrences"], reverse=True))
    
    json_path = os.path.join(ROOT_DIR, ".agent", "knowledge", "metrics", "catalog.json")
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2)
    print(f"✅ Base de Dados gerada: {json_path}")
    return output

def generate_markdown(json_catalog):
    md_path = os.path.join(ROOT_DIR, ".agent", "knowledge", "metrics", "prometheus_catalog.md")
    
    # Agrupar por domínio (prefixo)
    domains = defaultdict(list)
    for metric, data in json_catalog.items():
        prefix = metric.split('_')[0]
        domains[prefix].append((metric, data))
    
    with open(md_path, 'w', encoding='utf-8') as f:
        f.write("# Prometheus Metrics Catalog (Executive Index)\n\n")
        f.write("> **Guardiã Héstia & Aletheia Auditora**\n")
        f.write("> Este é o índice resumido gerado automaticamente pelo Data Lake Miner. Contém as métricas mais relevantes da plataforma (Tier-0).\n")
        f.write("> Para a lista completa e estruturada, Argos deve ler o `catalog.json`.\n\n")
        
        # Filtro: pegar apenas prefixos que tenham mais de 5 métricas ocorrendo para não lotar o .md com sujeira
        for prefix, items in sorted(domains.items()):
            if len(items) >= 2 or items[0][1]['occurrences'] > 5:
                f.write(f"## Domain: {prefix.upper()}\n")
                
                # Top 15 métricas por domínio para manter o md enxuto
                top_items = sorted(items, key=lambda x: x[1]['occurrences'], reverse=True)[:15]
                for metric, data in top_items:
                    labels = ", ".join(data['labels']) if data['labels'] else "Nenhum mapeado"
                    f.write(f"* **`{metric}`** (Labels: `{labels}`) [Freq: {data['occurrences']}]\n")
                
                if len(items) > 15:
                    f.write(f"* ...e mais {len(items) - 15} métricas catalogadas em `catalog.json`.\n")
                f.write("\n")
                
    print(f"✅ Índice Executivo Markdown gerado: {md_path}")

if __name__ == "__main__":
    catalog, counts = scan_files()
    print(f"Encontradas {len(catalog)} métricas únicas espalhadas pelo Data Lake.")
    json_data = generate_json(catalog, counts)
    generate_markdown(json_data)
    print("🚀 Operação de Mineração Concluída!")
