#!/usr/bin/env python3
"""
audit_recording_rule_lag.py - SRE Preemptive Recording Rule Lag & Ingestion Auditor
-----------------------------------------------------------------------------------
Antigravity OS Tooling: Enforces the Anti-Temporal-Starvation Law for Recording Rules.

Verifies:
1. Metric Ingestion Delay (now - latest_timestamp) in TSDB.
2. Evaluates if the proposed lookback window (e.g. [5m]) suffers from temporal starvation at evaluation time (now).
3. Evaluates historical range query (1h) to distinguish between missing metrics and lag gaps.
4. Auto-detects and validates the optimal lookback window ([10m], [15m], [20m]) that restores continuous recording.
5. Operates 100% air-gapped via HTTP REST API (Thanos / Prometheus), requiring ZERO kubectl commands.

Usage:
  python3 .agent/scripts/audit_recording_rule_lag.py --file <path_to_rule_yaml> [--url http://localhost:40005]
  python3 .agent/scripts/audit_recording_rule_lag.py --metric <metric_name> [--url http://localhost:40005]
  python3 .agent/scripts/audit_recording_rule_lag.py --expr "rate(my_metric[5m])" [--url http://localhost:40005]
"""

import argparse
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import yaml

DEFAULT_URL = "http://127.0.0.1:40005"

def query_instant(base_url, promql, query_time=None, timeout=15):
    params = {'query': promql}
    if query_time:
        params['time'] = str(query_time)
    url = f"{base_url}/api/v1/query?{urllib.parse.urlencode(params)}"
    for attempt in range(2):
        try:
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                results = data.get('data', {}).get('result', [])
                return {'success': True, 'count': len(results), 'results': results, 'error': None}
        except Exception as e:
            if attempt == 0:
                time.sleep(0.5)
                continue
            return {'success': False, 'count': 0, 'results': [], 'error': str(e)}

def query_range(base_url, promql, start, end, step='60s', timeout=20):
    params = {
        'query': promql,
        'start': str(start),
        'end': str(end),
        'step': step
    }
    url = f"{base_url}/api/v1/query_range?{urllib.parse.urlencode(params)}"
    for attempt in range(2):
        try:
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                results = data.get('data', {}).get('result', [])
                total_points = sum(len(r.get('values', [])) for r in results)
                return {'success': True, 'count': len(results), 'total_points': total_points, 'results': results, 'error': None}
        except Exception as e:
            if attempt == 0:
                time.sleep(0.5)
                continue
            return {'success': False, 'count': 0, 'total_points': 0, 'results': [], 'error': str(e)}

def extract_raw_metrics(expr):
    matches = list(set(re.findall(r'([a-zA-Z_:][a-zA-Z0-9_:]*)\s*(?:\[|\{)', expr)))
    if not matches:
        words = re.findall(r'([a-zA-Z_][a-zA-Z0-9_]*)', expr)
        matches = list(set([w for w in words if w not in ('sum', 'by', 'rate', 'increase', 'avg_over_time', 'max', 'min', 'count')]))
    return matches

def audit_single_rule(base_url, record_name, expr, now, one_hour_ago):
    raw_metrics = extract_raw_metrics(expr)
    raw_info = []

    for rm in raw_metrics:
        # Check instant count
        inst = query_instant(base_url, f"count({rm})")
        inst_count = 0
        if inst['success'] and inst['results']:
            try:
                inst_count = int(float(inst['results'][0]['value'][1]))
            except:
                inst_count = len(inst['results'])

        # Check range for latest point
        rng = query_range(base_url, f"head(5, {rm})", one_hour_ago, now, step='120s')
        last_ts = None
        lag_sec = None
        if rng['success'] and rng['results']:
            for r_item in rng['results']:
                vals = r_item.get('values', [])
                if vals:
                    t = vals[-1][0]
                    if last_ts is None or t > last_ts:
                        last_ts = t
            if last_ts:
                lag_sec = round(now - last_ts, 1)

        raw_info.append({
            'metric': rm,
            'instant_series': inst_count,
            'range_points': rng['total_points'],
            'last_timestamp': last_ts,
            'lag_sec': lag_sec,
            'lag_min': round(lag_sec / 60, 1) if lag_sec is not None else None
        })

    # Evaluate current expr at now
    expr_inst = query_instant(base_url, expr)
    expr_range = query_range(base_url, expr, one_hour_ago, now, step='60s')

    # Detect candidate lookback window
    current_window_match = re.search(r'\[([0-9]+[smhd])\]', expr)
    current_window = current_window_match.group(1) if current_window_match else "N/A"

    optimal_window = None
    alt_counts = {}

    # If current expr returns 0 at now but range has data, test wider windows
    if expr_inst['count'] == 0 and expr_range['count'] > 0:
        for cand in ['10m', '15m', '20m', '30m']:
            cand_expr = re.sub(r'\[[0-9]+[smhd]\]', f'[{cand}]', expr)
            res = query_instant(base_url, cand_expr)
            alt_counts[cand] = res['count']
            if res['count'] > 0 and optimal_window is None:
                optimal_window = cand

    # Check if record is currently in TSDB
    rr_inst = query_instant(base_url, record_name) if record_name else {'count': 0}
    rr_range = query_range(base_url, record_name, one_hour_ago, now, step='60s') if record_name else {'count': 0, 'total_points': 0}

    # Classification
    max_lag = max([r['lag_sec'] for r in raw_info if r['lag_sec'] is not None], default=0)

    if expr_inst['count'] > 0:
        status = "OPERATIONAL"
        status_badge = "🟢 APROVADA"
        action = f"Operacional. Lookback [{current_window}] compatível com lag ({round(max_lag/60, 1)}m)."
    elif expr_range['count'] > 0 and expr_inst['count'] == 0:
        status = "TEMPORAL_STARVATION"
        status_badge = "🔴 TEMPORAL STARVATION"
        action = f"Atraso de ingestão (~{round(max_lag/60, 1)}m) > [{current_window}]. Calibrar para [{optimal_window or '15m'}]."
    elif all(r['instant_series'] == 0 and r['range_points'] == 0 for r in raw_info):
        status = "INACTIVE_METRIC"
        status_badge = "🟡 MÉTRICA INATIVA"
        action = "Métrica base não existe ou está zerada em STG/PRD nos últimos 60m."
    else:
        status = "REVIEW_REQUIRED"
        status_badge = "⚪ REVISÃO NECESSÁRIA"
        action = "Verificar filtros e agregação PromQL."

    return {
        'record': record_name,
        'expr': expr,
        'current_window': current_window,
        'raw_metrics': raw_info,
        'expr_now_count': expr_inst['count'],
        'expr_range_count': expr_range['count'],
        'expr_range_points': expr_range['total_points'],
        'rr_now_count': rr_inst['count'],
        'rr_range_points': rr_range.get('total_points', 0),
        'optimal_window': optimal_window,
        'alt_counts': alt_counts,
        'status': status,
        'status_badge': status_badge,
        'action': action
    }

def main():
    parser = argparse.ArgumentParser(description="SRE Preemptive Recording Rule Lag & Ingestion Auditor")
    parser.add_argument('--file', help="Path to PrometheusRule YAML file")
    parser.add_argument('--expr', help="Single PromQL expression to audit")
    parser.add_argument('--metric', help="Single raw metric name to audit lag")
    parser.add_argument('--url', default=DEFAULT_URL, help=f"Thanos / Prometheus URL (default: {DEFAULT_URL})")
    parser.add_argument('--json', action='store_true', help="Output raw JSON")
    args = parser.parse_args()

    now = time.time()
    one_hour_ago = now - 3600

    results = []

    if args.file:
        with open(args.file, 'r') as f:
            doc = yaml.safe_load(f)
        groups = doc.get('spec', {}).get('groups', [])
        for g in groups:
            g_name = g.get('name')
            for rule in g.get('rules', []):
                rec = rule.get('record')
                expr = rule.get('expr', '').strip()
                if rec and expr:
                    res = audit_single_rule(args.url, rec, expr, now, one_hour_ago)
                    res['group'] = g_name
                    results.append(res)
    elif args.expr:
        res = audit_single_rule(args.url, "custom_expr", args.expr, now, one_hour_ago)
        results.append(res)
    elif args.metric:
        res = audit_single_rule(args.url, "custom_metric", f"rate({args.metric}[5m])", now, one_hour_ago)
        results.append(res)
    else:
        parser.print_help()
        sys.exit(1)

    if args.json:
        print(json.dumps(results, indent=2))
        return

    # Print Markdown Table
    print(f"\n# 📊 AUDITORIA PREEMPTIVA DE RECORDING RULES & LAG DE INGESTÃO")
    print(f"> **Alvo:** `{args.url}` | **Data/Hora:** {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(now))}\n")
    print("| # | Recording Rule | Janela | Séries em `now` | Séries Históricas (1h) | Status / Veredito | Recomendação SRE |")
    print("| :-: | :--- | :---: | :---: | :---: | :---: | :--- |")

    for idx, r in enumerate(results, 1):
        rec_label = r['record'] or "Expressão PromQL"
        print(f"| **{idx}** | `{rec_label}` | `{r['current_window']}` | **{r['expr_now_count']}** | **{r['expr_range_count']}** ({r['expr_range_points']} pts) | `{r['status_badge']}` | {r['action']} |")

    # Summary
    starved = [r for r in results if r['status'] == 'TEMPORAL_STARVATION']
    operational = [r for r in results if r['status'] == 'OPERATIONAL']
    inactive = [r for r in results if r['status'] == 'INACTIVE_METRIC']

    print(f"\n### 🎯 SÍNTESE DA AVALIAÇÃO PREEMPTIVA:")
    print(f"- 🟢 **Operacionais (Sem Starvation):** {len(operational)}")
    print(f"- 🔴 **Temporal Starvation (Lag > Janela):** {len(starved)}")
    print(f"- 🟡 **Métricas Inativas / Zeradas:** {len(inactive)}")

    if starved:
        print(f"\n> [!CAUTION]")
        print(f"> **BLOQUEIO DE DEPLOY MANDATÓRIO:** {len(starved)} regras sofrem de Temporal Starvation! Se aplicadas com a janela atual, gravarão ZERO pontos no TSDB ('No data').")
        for s in starved:
            print(f"> - `{s['record']}`: alterar de `[{s['current_window']}]` para `[{s['optimal_window']}]`.")

if __name__ == '__main__':
    main()
