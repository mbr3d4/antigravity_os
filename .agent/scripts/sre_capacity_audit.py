#!/usr/bin/env python3
"""
sre_capacity_audit.py - Motor Oficial de Auditoria de Capacidade, FinOps e Rightsizing
Antigravity OS - SRE Observability & Capacity Engineering (Tier-0 Safe / Read-Only)

Conecta ao Thanos Query Frontend (via port-forward local), consulta picos históricos
de telemetria (7 a 30 dias), cruza com os requests formais contratados nos manifests
e gera laudos de rightsizing com margem de segurança configurável (+25%), identificando
anomalias em HPAs e calculando a economia financeira em máquinas da Google Cloud.
"""

import os
import sys
import re
import json
import time
import argparse
import urllib.request
import urllib.parse
from collections import defaultdict

WORKSPACE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SCRATCH_DIR = os.path.join(WORKSPACE, 'scratch_space')

DEFAULT_THANOS_URLS = [
    "http://localhost:40005",  # Thanos Query Frontend PRD (monitoring)
    "http://localhost:40007",  # Thanos Query Global View / STG
    "http://localhost:9090",   # Porta nativa local
]

def parse_cpu(val_str):
    if not val_str or val_str in ['<none>', 'none', '-', '']:
        return 0.0
    val_str = str(val_str).strip()
    if ',' in val_str:
        return sum(parse_cpu(x) for x in val_str.split(','))
    try:
        if val_str.endswith('m'):
            return float(val_str[:-1])
        elif val_str.endswith('u'):
            return float(val_str[:-1]) / 1000.0
        elif val_str.endswith('n'):
            return float(val_str[:-1]) / 1000000.0
        else:
            return float(val_str) * 1000.0
    except Exception:
        return 0.0

def parse_mem(val_str):
    if not val_str or val_str in ['<none>', 'none', '-', '']:
        return 0.0
    val_str = str(val_str).strip()
    if ',' in val_str:
        return sum(parse_mem(x) for x in val_str.split(','))
    try:
        if val_str.endswith('Ki'):
            return float(val_str[:-2]) / 1024.0
        elif val_str.endswith('Mi'):
            return float(val_str[:-2])
        elif val_str.endswith('Gi'):
            return float(val_str[:-2]) * 1024.0
        elif val_str.endswith('Ti'):
            return float(val_str[:-2]) * 1024.0 * 1024.0
        elif val_str.endswith('M') or val_str.endswith('m'):
            return float(val_str[:-1]) * 1000.0 * 1000.0 / (1024.0 * 1024.0)
        elif val_str.endswith('G') or val_str.endswith('g'):
            return float(val_str[:-1]) * 1000.0 * 1000.0 * 1000.0 / (1024.0 * 1024.0)
        elif val_str.isdigit():
            return float(val_str) / (1024.0 * 1024.0)
        else:
            return 0.0
    except Exception:
        return 0.0

def detect_live_thanos(candidate_urls):
    for u in candidate_urls:
        try:
            test_q = urllib.parse.quote("up")
            req = urllib.request.Request(f"{u.rstrip('/')}/api/v1/query?query={test_q}", headers={"User-Agent": "Antigravity-CapacityEngine/1.0"})
            with urllib.request.urlopen(req, timeout=2.0) as resp:
                if resp.status == 200:
                    return u
        except Exception:
            continue
    return None

def query_thanos(base_url, promql, timeout=90):
    url = f"{base_url.rstrip('/')}/api/v1/query?query=" + urllib.parse.quote(promql)
    req = urllib.request.Request(url, headers={'User-Agent': 'Antigravity-CapacityEngine/1.0', 'Accept': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            if data.get('status') == 'success':
                return data.get('data', {}).get('result', [])
    except Exception as e:
        print(f"⚠️ Erro ao consultar Thanos: {e}", file=sys.stderr)
    return []

def load_local_requests():
    pods_path = os.path.join(SCRATCH_DIR, "prd_pods_resources.txt")
    ns_reqs = defaultdict(lambda: {'cpu_req_cores': 0.0, 'mem_req_gib': 0.0, 'pods': 0})
    if os.path.exists(pods_path):
        with open(pods_path, 'r', encoding='utf-8') as f:
            for line in f.readlines()[1:]:
                parts = line.split()
                if len(parts) >= 7:
                    ns = parts[0]
                    c_m = parse_cpu(parts[5])
                    m_mib = parse_mem(parts[6])
                    ns_reqs[ns]['pods'] += 1
                    ns_reqs[ns]['cpu_req_cores'] += c_m / 1000.0
                    ns_reqs[ns]['mem_req_gib'] += m_mib / 1024.0
    return ns_reqs

def load_hpa_anomalies():
    hpas_path = os.path.join(SCRATCH_DIR, "prd_hpas.json")
    anomalies_by_ns = defaultdict(list)
    if not os.path.exists(hpas_path):
        return anomalies_by_ns
    try:
        with open(hpas_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        for item in data.get('items', []):
            ns = item['metadata']['namespace']
            name = item['metadata']['name']
            min_r = item['spec'].get('minReplicas', 1)
            max_r = item['spec'].get('maxReplicas', 1)
            cur_r = item.get('status', {}).get('currentReplicas', 0)
            if min_r == max_r and min_r > 1:
                anomalies_by_ns[ns].append(f"HPA Estático ({name}: min={min_r}, max={max_r})")
            elif min_r >= 10:
                anomalies_by_ns[ns].append(f"Piso Alto ({name}: min={min_r}, cur={cur_r})")
    except Exception:
        pass
    return anomalies_by_ns

def run_capacity_audit(thanos_url, window="7d", step="1h", headroom=0.25, ns_filter=None, product_filter=None):
    ns_reqs = load_local_requests()
    hpa_anomalies = load_hpa_anomalies()

    # Query 1: Max CPU over window
    filter_clause = f'namespace="{ns_filter}", ' if ns_filter else ''
    promql_max_cpu = f'max_over_time(sum by (namespace) (rate(container_cpu_usage_seconds_total{{{filter_clause}container!="", container!="POD"}}[5m]))[{window}:{step}])'
    results_max_cpu = query_thanos(thanos_url, promql_max_cpu)
    peak_cpu_map = {item['metric'].get('namespace'): float(item['value'][1]) for item in results_max_cpu if item['metric'].get('namespace')}

    # Query 2: P99 CPU over window
    promql_p99_cpu = f'quantile_over_time(0.99, sum by (namespace) (rate(container_cpu_usage_seconds_total{{{filter_clause}container!="", container!="POD"}}[5m]))[{window}:{step}])'
    results_p99_cpu = query_thanos(thanos_url, promql_p99_cpu)
    p99_cpu_map = {item['metric'].get('namespace'): float(item['value'][1]) for item in results_p99_cpu if item['metric'].get('namespace')}

    # Query 3: Max Memory over window (Working Set GB)
    promql_max_mem = f'max_over_time(sum by (namespace) (container_memory_working_set_bytes{{{filter_clause}container!="", container!="POD"}})[{window}:{step}]) / 1024 / 1024 / 1024'
    results_max_mem = query_thanos(thanos_url, promql_max_mem)
    peak_mem_map = {item['metric'].get('namespace'): float(item['value'][1]) for item in results_max_mem if item['metric'].get('namespace')}

    all_ns = set(list(ns_reqs.keys()) + list(peak_cpu_map.keys()))
    if ns_filter:
        all_ns = [ns for ns in all_ns if ns == ns_filter]
    elif product_filter:
        all_ns = [ns for ns in all_ns if ns.startswith(product_filter)]

    audit_records = []
    tot_req_c = 0.0
    tot_peak_c = 0.0
    tot_safe_c = 0.0
    tot_reclaim_c = 0.0

    for ns in all_ns:
        req_c = ns_reqs[ns]['cpu_req_cores']
        req_mem = ns_reqs[ns]['mem_req_gib']
        pods = ns_reqs[ns]['pods']
        peak_c = peak_cpu_map.get(ns, 0.0)
        p99_c = p99_cpu_map.get(ns, peak_c)
        peak_mem = peak_mem_map.get(ns, 0.0)

        # Cálculo com Headroom
        safe_req_c = peak_c * (1.0 + headroom)
        if safe_req_c > req_c and req_c > 0:
            safe_req_c = req_c

        reclaimable_c = max(0.0, req_c - safe_req_c)
        reclaim_pct = (reclaimable_c / req_c * 100.0) if req_c > 0 else 0.0

        if req_c > 0.5 or peak_c > 0.5:
            audit_records.append({
                'namespace': ns,
                'pods': pods,
                'req_cores': round(req_c, 2),
                'peak_cores': round(peak_c, 2),
                'p99_cores': round(p99_c, 2),
                'safe_req_cores': round(safe_req_c, 2),
                'reclaimable_cores': round(reclaimable_c, 2),
                'reclaim_pct': round(reclaim_pct, 1),
                'req_mem_gib': round(req_mem, 1),
                'peak_mem_gib': round(peak_mem, 1),
                'anomalies': hpa_anomalies.get(ns, [])
            })
            tot_req_c += req_c
            tot_peak_c += peak_c
            tot_safe_c += safe_req_c
            tot_reclaim_c += reclaimable_c

    audit_records.sort(key=lambda x: x['reclaimable_cores'], reverse=True)

    # Métricas Financeiras
    equivalent_nodes = round(tot_reclaim_c / 15.6, 1)  # Máquinas de 16 vCPUs (15.6c alocáveis)
    monthly_savings_usd = round(equivalent_nodes * 500.0, 2)
    monthly_savings_brl = round(monthly_savings_usd * 5.50, 2)

    return {
        'timestamp': time.strftime("%Y-%m-%d %H:%M:%S"),
        'thanos_endpoint': thanos_url,
        'window': window,
        'headroom_pct': int(headroom * 100),
        'total_namespaces_evaluated': len(audit_records),
        'total_requested_cores': round(tot_req_c, 2),
        'total_peak_cores': round(tot_peak_c, 2),
        'total_safe_cores': round(tot_safe_c, 2),
        'total_reclaimable_cores': round(tot_reclaim_c, 2),
        'equivalent_gcp_16vcpu_nodes': equivalent_nodes,
        'estimated_monthly_savings_brl': monthly_savings_brl,
        'records': audit_records
    }

def print_markdown_report(data):
    print(f"# 📊 LAUDO DE CAPACIDADE & RIGHTSIZING SRE (THANOS {data['window'].upper()})")
    print(f"> **Endpoint:** `{data['thanos_endpoint']}` • **Headroom de Segurança:** `+{data['headroom_pct']}%` • **Data:** `{data['timestamp']}`\n")

    print("| Namespace | Pods | Request Atual | Pico Real | P99 Real | Novo Request Seguro | Liberável | Redução % | Anomalias HPA |")
    print("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |")
    for r in data['records'][:25]:
        anom_str = ", ".join(r['anomalies']) if r['anomalies'] else "—"
        print(f"| **`{r['namespace']}`** | {r['pods']} | `{r['req_cores']}c` | `{r['peak_cores']}c` | `{r['p99_cores']}c` | `{r['safe_req_cores']}c` | **`{r['reclaimable_cores']}c`** | **`{r['reclaim_pct']}%`** | {anom_str} |")

    print("\n" + "=" * 90)
    print("💰 RESUMO MACRO DE FINOPS & DESOBSTRUÇÃO DO CLUSTER:")
    print(f" - CPU Contratada em Requests:          {data['total_requested_cores']} cores")
    print(f" - Pico Máximo Real Histórico:          {data['total_peak_cores']} cores")
    print(f" - Novo Request Seguro Proposto:        {data['total_safe_cores']} cores")
    print(f" - CAPACIDADE LIBERÁVEL COM SEGURANÇA:  {data['total_reclaimable_cores']} CORES")
    print(f" - MÁQUINAS GCP LIBERÁVEIS (16 vCPUs):  ~{data['equivalent_gcp_16vcpu_nodes']} NÓS")
    print(f" - ECONOMIA MENSAL ESTIMADA:            ~R$ {data['estimated_monthly_savings_brl']:,.2f} / mês")
    print("=" * 90 + "\n")

def main():
    parser = argparse.ArgumentParser(description="Motor Oficial de Auditoria de Capacidade & Rightsizing SRE")
    parser.add_argument("--url", default=None, help="URL do Thanos (se omitido, autodetecta)")
    parser.add_argument("--window", default="7d", help="Janela temporal de análise (ex: 7d, 14d, 30d)")
    parser.add_argument("--step", default="1h", help="Resolução das subqueries PromQL (ex: 1h, 2h, 6h)")
    parser.add_argument("--headroom", type=float, default=0.25, help="Margem de segurança sobre o pico (ex: 0.25 = 25%)")
    parser.add_argument("--namespace", default=None, help="Filtrar por um namespace específico")
    parser.add_argument("--product", default=None, help="Filtrar por prefixo de produto (ex: supply, rh, support)")
    parser.add_argument("--json", action="store_true", help="Emitir saída estruturada em JSON")
    parser.add_argument("--output", default=None, help="Caminho de arquivo para salvar o JSON resultante")
    args = parser.parse_args()

    endpoint = args.url or detect_live_thanos(DEFAULT_THANOS_URLS)
    if not endpoint:
        print("❌ Não foi possível conectar ao Thanos Query Frontend local.", file=sys.stderr)
        print("Abra o túnel executando em outro terminal:", file=sys.stderr)
        print("  kubectl port-forward -n monitoring svc/thanos-query-frontend 40005:9090", file=sys.stderr)
        sys.exit(1)

    data = run_capacity_audit(
        thanos_url=endpoint,
        window=args.window,
        step=args.step,
        headroom=args.headroom,
        ns_filter=args.namespace,
        product_filter=args.product
    )

    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"💾 Relatório salvo com sucesso em: {args.output}")

    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print_markdown_report(data)

if __name__ == '__main__':
    main()
