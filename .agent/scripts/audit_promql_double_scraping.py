#!/usr/bin/env python3
"""
audit_promql_double_scraping.py - Auditor Estático de PromQL contra Double-Scraping
Antigravity OS - SRE Tooling

Analisa manifestos YAML de PrometheusRule em busca de agregações sum()/count()
cegas que não especificam `namespace="message-broker"` ou `job="..."`,
tornando alertas vulneráveis a falsos positivos caso exporters paralelos sejam deployados.
"""
import os
import sys
import re
import yaml
import glob
from pathlib import Path

WORKSPACE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

VULNERABLE_METRICS = [
    'rabbitmq_channels',
    'rabbitmq_queues',
    'rabbitmq_connections',
    'rabbitmq_consumers',
    'rabbitmq_exchanges',
    'rabbitmq_queue_messages',
    'rabbitmq_global_messages',
    'rabbitmq_up',
    'mongodb_connections',
    'redis_connected_clients'
]

def check_expr(expr, metric):
    # Pattern: sum(...) or count(...) containing metric without namespace= or job=
    # Check if expr uses sum(metric...) or count(metric...)
    pattern = rf'(?:sum|count)\s*\(\s*{metric}\s*\{{([^}}]*)\}}\s*\)'
    matches = re.finditer(pattern, expr)
    findings = []
    for m in matches:
        labels_str = m.group(1)
        # Check if namespace= or job= or instance= is present in labels
        has_ns = bool(re.search(r'\bnamespace\s*=', labels_str))
        has_job = bool(re.search(r'\bjob\s*=', labels_str))
        has_instance = bool(re.search(r'\binstance\s*=', labels_str))
        
        if not (has_ns or has_job or has_instance):
            findings.append({
                'metric': metric,
                'raw_match': m.group(0),
                'labels': labels_str,
                'suggestion': f'Adicionar namespace="message-broker" ou job no filtro de {metric}'
            })
    return findings

def scan_file(filepath):
    results = []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except Exception as e:
        return results

    in_alert = None
    for line_idx, line in enumerate(lines, 1):
        m_alert = re.search(r'-\s*alert:\s*([A-Za-z0-9_\-]+)', line)
        if m_alert:
            in_alert = m_alert.group(1)
            
        m_expr = re.search(r'expr:\s*(.*)', line)
        if m_expr:
            expr_text = m_expr.group(1).strip()
            # If expr continues on next lines (multi-line string)
            # gather continuation lines
            full_expr = expr_text
            k = line_idx
            while k < len(lines) and lines[k].startswith('        ') and not re.search(r'^\s*(?:for|labels|annotations):', lines[k]):
                full_expr += ' ' + lines[k].strip()
                k += 1
                
            for met in VULNERABLE_METRICS:
                if met in full_expr:
                    vulns = check_expr(full_expr, met)
                    for v in vulns:
                        results.append({
                            'file': os.path.relpath(filepath, WORKSPACE),
                            'line': line_idx,
                            'alert': in_alert or 'RecordingRule / Anonymous',
                            'metric': v['metric'],
                            'match': v['raw_match'],
                            'expr_preview': full_expr[:140] + ('...' if len(full_expr) > 140 else ''),
                            'suggestion': v['suggestion']
                        })
    return results

def run_audit(target_dir=None):
    if not target_dir:
        target_dir = WORKSPACE
    
    yaml_files = []
    for ext in ('*.yaml', '*.yml'):
        yaml_files.extend(glob.glob(os.path.join(target_dir, '**', ext), recursive=True))
        
    all_findings = []
    for yf in yaml_files:
        # Ignore irrelevant directories
        if any(skip in yf for skip in ['.git', '.venv', 'node_modules', '.agent/knowledge']):
            continue
        findings = scan_file(yf)
        all_findings.extend(findings)
        
    return all_findings

def format_markdown(findings):
    if not findings:
        return "✅ **Auditoria PromQL concluída:** Nenhuma agregação cega vulnerável a double-scraping foi encontrada!"
        
    md = []
    md.append("### 🛡️ AUDITORIA PROMPT / PROMQL — RISCO DE DOUBLE-SCRAPING")
    md.append(f"> **Detectadas {len(findings)} regras vulneráveis a double-scraping por ausência de escopo (`namespace` / `job`).**\n")
    md.append("| Arquivo / Linha | Alerta | Métrica | Expressão Vulnerável |")
    md.append("| :--- | :--- | :---: | :--- |")
    
    for f in findings:
        file_ref = f"[`{os.path.basename(f['file'])}:{f['line']}`]({f['file']}#L{f['line']})"
        md.append(f"| {file_ref} | **`{f['alert']}`** | `{f['metric']}` | `{f['match']}` |")
        
    md.append("\n#### 💡 Correção Padrão Recomendada (SRE Golden Rule)")
    md.append("Para toda métrica coletada por exporter sujeito a replicação em vhosts/namespaces, sempre escopar o namespace do exporter oficial:")
    md.append("```promql")
    md.append('# De (Vulnerável a double scraping):\nsum(rabbitmq_channels{cluster=~"..."}) > 35000\n')
    md.append('# Para (Hardened / Seguro):\nsum(rabbitmq_channels{namespace="message-broker", cluster=~"..."}) > 35000')
    md.append("```")
    return "\n".join(md)

if __name__ == '__main__':
    target = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else WORKSPACE
    findings = run_audit(target)
    if '--json' in sys.argv:
        import json
        print(json.dumps(findings, indent=2, ensure_ascii=False))
    else:
        print(format_markdown(findings))
