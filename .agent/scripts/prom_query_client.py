#!/usr/bin/env python3
"""
prom_query_client.py - Cliente Seguro de Telemetria e Consultas PromQL
Antigravity OS - SRE Observability Tooling (Tier-0 Safe / Read-Only)

Permite ao Orquestrador Zeus e especialistas SRE consultar endpoints do Prometheus
(via túnel port-forward local) de forma direta, individual ou em lote, persistindo
evidências automaticamente na árvore de incidentes runs/ ou learning store.
"""
import os
import sys
import json
import urllib.request
import urllib.parse
import urllib.error
import argparse
import time
from datetime import datetime, timezone

WORKSPACE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

# Endpoints padrão mapeados na Lab Platform
DEFAULT_URLS = [
    "http://localhost:40005",  # Thanos Query Frontend PRD (monitoring) / TSDB Global
    "http://localhost:40007",  # Thanos Query Global View / STG
    "http://localhost:40006",  # Prometheus STG / Prometheus Agent
    "http://localhost:9090",   # Prometheus / Thanos porta nativa
]

# Catálogo Oficial de Pacotes Diagnósticos (Two-Phase Diagnostic)
DIAGNOSTIC_PACKS = {
    "agentpool": {
        "description": "CI/CD Pipeline Agent Pool - Diagnóstico de Filas, Status de Workers e Capacidade",
        "aliases": ["cicd", "AgentPool_LabPlatform-Builds_QueueLength", "AgentPool_LabPlatform-Deployments_QueueLength"],
        "queries": [
            'azure_devops_agentpool_queue_length{agentPoolID=~"149|150|48"}',
            'max_over_time(azure_devops_agentpool_queue_length{agentPoolID=~"149|150|48"}[24h])',
            'count by (agentPoolID, status) (azure_devops_agentpool_agent_info{agentPoolID=~"149|150|48"})',
            'count by (agentPoolID) (azure_devops_agentpool_agent_info{agentPoolID=~"149|150|48", hasAssignedRequest="true"})',
            'azure_devops_agentpool_size{agentPoolID=~"149|150|48"}',
            'azure_devops_agentpool_usage{agentPoolID=~"149|150|48"}'
        ]
    },
    "rabbitmq": {
        "description": "RabbitMQ Message Broker - Diagnóstico de Capacidade, Canais, Filas e Memória",
        "aliases": ["messagebroker", "MessageBroker_ClusterCapacityExceeded_Channels", "MessageBroker_ClusterCapacityExceeded_Queues"],
        "queries": [
            'sum by (cluster, namespace, job) (rabbitmq_channels)',
            'sum by (cluster, namespace, job) (rabbitmq_queues)',
            'topk(5, rabbitmq_queue_messages_unacknowledged > 100)',
            'max by (cluster, node) (rabbitmq_node_mem_used / rabbitmq_node_mem_limit)'
        ]
    },
    "ingress": {
        "description": "Ingress Controller - Diagnóstico de Erros 5xx, Taxa de Requisições e Latência",
        "aliases": ["nginx", "Ingress_HighHttp5xxRate", "Ingress_High5xxErrorRate"],
        "queries": [
            'topk(5, sum by (exported_namespace, ingress) (rate(nginx_ingress_controller_requests{status=~"5.*"}[5m])))',
            'sum by (status) (rate(nginx_ingress_controller_requests[5m]))',
            'topk(5, histogram_quantile(0.95, sum by (le, ingress) (rate(nginx_ingress_controller_request_duration_seconds_bucket[5m]))))'
        ]
    },
    "node_kernel": {
        "description": "Worker Nodes - Diagnóstico de Limites de Kernel (Conntrack, File Descriptors, Cgroups)",
        "aliases": ["conntrack", "KubernetesNode_ConntrackTableUsage", "KubernetesNode_HighConntrackTableUsage"],
        "queries": [
            'topk(5, (node_nf_conntrack_entries / node_nf_conntrack_entries_limit) * 100)',
            'topk(5, (node_filefd_allocated / node_filefd_maximum) * 100)',
            'topk(5, node_load1 / count by (instance) (node_cpu_seconds_total{mode="idle"}))'
        ]
    },
    "resourcequota": {
        "description": "Kubernetes Namespaces - Diagnóstico de Consumo e Saturação de Quotas",
        "aliases": ["quota", "ResourceQuota_CPU_Saturated", "ResourceQuota_ConfigMaps_Saturated"],
        "queries": [
            'topk(10, (kube_resourcequota{type="used"} / kube_resourcequota{type="hard"}) * 100 > 80)'
        ]
    }
}

PORTFORWARD_HELP = """
⚠️ NÃO FOI POSSÍVEL CONECTAR AO THANOS / PROMETHEUS LOCAL.
Para abrir o túnel seguro de leitura (Read-Only), execute em um terminal:

# Opção DEV (Thanos Query Frontend - DEV):
kubectl port-forward -n thanos svc/thanos-query-frontend 40005:9090

# Opção 1 (Produção - Thanos Query Frontend - Oficial & Mais Eficiente):
kubectl port-forward -n monitoring svc/thanos-query-frontend 40005:9090

# Opção 2 (Produção - Thanos Query Pod Direto no Lens):
kubectl port-forward -n monitoring pod/thanos-query-frontend-7898cb9d57-wtbls 40005:9090

# Opção 3 (Thanos Global View / Staging):
kubectl port-forward -n monitoring svc/thanos-k8s-query 40007:9090
"""

def detect_live_endpoint(candidate_urls):
    for u in candidate_urls:
        try:
            req = urllib.request.Request(f"{u.rstrip('/')}/api/v1/status/runtimeinfo", headers={"User-Agent": "Antigravity-PromClient/1.0"})
            with urllib.request.urlopen(req, timeout=1.5) as resp:
                if resp.status == 200:
                    return u
        except Exception:
            # Try basic query if runtimeinfo is restricted
            try:
                test_q = urllib.parse.quote("up")
                req2 = urllib.request.Request(f"{u.rstrip('/')}/api/v1/query?query={test_q}", headers={"User-Agent": "Antigravity-PromClient/1.0"})
                with urllib.request.urlopen(req2, timeout=1.5) as resp2:
                    if resp2.status == 200:
                        return u
            except Exception:
                continue
    return None

def execute_promql(base_url, query, range_params=None, timeout=15):
    encoded_q = urllib.parse.quote(query)
    if range_params:
        start = range_params.get('start')
        end = range_params.get('end')
        step = range_params.get('step', '1m')
        url = f"{base_url.rstrip('/')}/api/v1/query_range?query={encoded_q}&start={start}&end={end}&step={step}"
    else:
        url = f"{base_url.rstrip('/')}/api/v1/query?query={encoded_q}"

    req = urllib.request.Request(url, headers={"User-Agent": "Antigravity-PromClient/1.0", "Accept": "application/json"})
    start_time = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            elapsed = round((time.time() - start_time) * 1000, 2)
            data = json.loads(resp.read().decode('utf-8'))
            return {"status": "success", "elapsed_ms": elapsed, "url": url, "data": data}
    except urllib.error.HTTPError as e:
        err_body = e.read().decode('utf-8', errors='replace')
        return {"status": "error", "code": e.code, "message": f"HTTP {e.code}: {err_body}"}
    except urllib.error.URLError as e:
        return {"status": "connection_error", "message": str(e.reason)}
    except Exception as e:
        return {"status": "error", "message": str(e)}

def parse_result_series(res_data):
    if res_data.get("status") != "success":
        return []
    data_block = res_data.get("data", {}).get("data", {})
    result_type = data_block.get("resultType", "")
    results = data_block.get("result", [])
    
    parsed = []
    for item in results:
        metric = item.get("metric", {})
        # Value format for vector: [timestamp, "value"]
        # Value format for matrix: [[t1, "v1"], [t2, "v2"]]
        if result_type == "vector":
            val_tuple = item.get("value", [0, "0"])
            parsed.append({
                "metric": metric,
                "timestamp": val_tuple[0],
                "value": val_tuple[1]
            })
        elif result_type == "matrix":
            values = item.get("values", [])
            last_val = values[-1] if values else [0, "0"]
            parsed.append({
                "metric": metric,
                "sample_count": len(values),
                "first_sample": values[0] if values else None,
                "last_sample": last_val,
                "latest_value": last_val[1]
            })
        elif result_type in ("scalar", "string"):
            val_tuple = item if isinstance(item, list) else [0, str(item)]
            parsed.append({
                "metric": {},
                "timestamp": val_tuple[0],
                "value": val_tuple[1]
            })
    return parsed

def save_evidence(incident_id, query, raw_result, parsed_series):
    now_iso = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_q = "".join(c if c.isalnum() else "_" for c in query)[:40].strip("_")
    filename = f"prom_{safe_q}_{now_iso}.json"

    if incident_id:
        target_dir = os.path.join(WORKSPACE, "runs", incident_id, "evidence", "telemetry")
    else:
        target_dir = os.path.join(WORKSPACE, ".agent", "data", "learning", "telemetry")

    os.makedirs(target_dir, exist_ok=True)
    target_file = os.path.join(target_dir, filename)

    payload = {
        "timestamp": datetime.now().isoformat(),
        "incident_id": incident_id,
        "query": query,
        "elapsed_ms": raw_result.get("elapsed_ms"),
        "total_series": len(parsed_series),
        "raw_response": raw_result,
        "parsed_series": parsed_series
    }

    with open(target_file, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)

    return os.path.relpath(target_file, WORKSPACE)

def format_terminal_markdown(results_batch):
    md = []
    md.append("### 📈 PROMETHEUS TELEMETRY RESULT")
    
    for r in results_batch:
        q = r["query"]
        res = r["response"]
        saved = r.get("evidence_path")
        
        md.append(f"\n#### 🔍 Query: `{q}`")
        if res.get("status") != "success":
            md.append(f"> ❌ **Falha na execução ({res.get('status')}):** {res.get('message')}")
            continue
            
        elapsed = res.get("elapsed_ms", 0)
        parsed = r.get("parsed", [])
        md.append(f"> **Status:** `[ 🟢 200 OK ]` | **Tempo de Resposta:** `{elapsed}ms` | **Séries Retornadas:** `{len(parsed)}`")
        if saved:
            md.append(f"> **Evidência Gravada:** [`{saved}`]({saved})")
            
        if not parsed:
            md.append("> *Nenhuma série temporal retornada para os seletores informados.*")
            continue

        md.append("\n| # | Valor | Métricas / Labels Chave |")
        md.append("| :---: | :---: | :--- |")
        
        for idx, item in enumerate(parsed[:25], 1):  # Cap at 25 in markdown to preserve tokens
            val = item.get("value") or item.get("latest_value", "N/A")
            m = item.get("metric", {})
            # Highlight important labels
            key_labels = []
            for k in ("cluster", "namespace", "pod", "vhost", "queue", "instance", "job", "device"):
                if k in m:
                    key_labels.append(f"**{k}**=`{m[k]}`")
            # If no priority labels, show first 3
            if not key_labels:
                key_labels = [f"**{k}**=`{v}`" for k, v in list(m.items())[:4]]
                
            labels_str = " • ".join(key_labels) if key_labels else "*(sem labels adicionais)*"
            md.append(f"| {idx} | **`{val}`** | {labels_str} |")
            
        if len(parsed) > 25:
            md.append(f"> *... mais {len(parsed) - 25} séries omitidas na visualização (persistidas na evidência completa).*")
            
    return "\n".join(md)

def main():
    parser = argparse.ArgumentParser(description="Cliente PromQL Read-Only para Telemetria SRE")
    parser.add_argument("queries", nargs="*", help="Uma ou mais queries PromQL para executar")
    parser.add_argument("--url", default=None, help="URL base do Prometheus (ex: http://localhost:40005)")
    parser.add_argument("--batch", help="Arquivo JSON ou YAML contendo lista de queries")
    parser.add_argument("--pack", "--diagnostic-pack", dest="diagnostic_pack", help="Nome do pacote diagnóstico pré-configurado (ex: agentpool, rabbitmq, ingress, node_kernel, resourcequota)")
    parser.add_argument("--list-packs", action="store_true", help="Lista todos os pacotes diagnósticos disponíveis")
    parser.add_argument("--incident", help="ID do Incidente em runs/ para persistir evidência (ex: INC-20260916-RABBITMQ-DOUBLE-SCRAPING)")
    parser.add_argument("--save-evidence", action="store_true", help="Salva a evidência mesmo sem incident_id")
    parser.add_argument("--json", action="store_true", help="Retorna saída em JSON estruturado")
    parser.add_argument("--timeout", type=int, default=15, help="Timeout da requisição em segundos")
    
    args = parser.parse_args()

    # List packs if requested
    if args.list_packs:
        print("\n📦 PACOTES DIAGNÓSTICOS DISPONÍVEIS (Two-Phase Diagnostic):")
        print("=" * 80)
        for name, info in DIAGNOSTIC_PACKS.items():
            aliases_str = ", ".join(info.get('aliases', []))
            print(f"🔹 {name} [Aliases: {aliases_str}]")
            print(f"   Descrição: {info['description']}")
            print(f"   Queries ({len(info['queries'])}):")
            for q in info['queries']:
                print(f"     • {q}")
            print("-" * 80)
        sys.exit(0)

    # Determine Base URL
    prom_url = args.url or os.environ.get("PROMETHEUS_URL")
    if not prom_url:
        prom_url = detect_live_endpoint(DEFAULT_URLS)

    if not prom_url:
        print(PORTFORWARD_HELP, file=sys.stderr)
        if args.json:
            print(json.dumps({"error": "connection_refused", "message": "Nenhum endpoint Prometheus acessível", "help": PORTFORWARD_HELP}))
        sys.exit(2)

    # Gather queries
    queries_to_run = []
    if args.queries:
        queries_to_run.extend(args.queries)

    # Resolve diagnostic pack
    if args.diagnostic_pack:
        pack_key = args.diagnostic_pack.lower()
        matched_pack = None
        for k, v in DIAGNOSTIC_PACKS.items():
            if k.lower() == pack_key or pack_key in [a.lower() for a in v.get("aliases", [])]:
                matched_pack = v
                break
        if matched_pack:
            if not args.json:
                print(f"⚡ [TWO-PHASE DIAGNOSTIC] Ativando Pacote em Bloco '{args.diagnostic_pack}':")
                print(f"   {matched_pack['description']} ({len(matched_pack['queries'])} queries)\n")
            queries_to_run.extend(matched_pack["queries"])
        else:
            print(f"❌ Pacote diagnóstico '{args.diagnostic_pack}' não encontrado. Use --list-packs para ver as opções.", file=sys.stderr)
            sys.exit(1)

    if args.batch and os.path.exists(args.batch):
        with open(args.batch, 'r', encoding='utf-8') as f:
            if args.batch.endswith(('.yaml', '.yml')):
                import yaml
                data = yaml.safe_load(f)
            else:
                data = json.load(f)
            if isinstance(data, list):
                queries_to_run.extend(data)
            elif isinstance(data, dict) and "queries" in data:
                queries_to_run.extend(data["queries"])

    if not queries_to_run:
        # Default probe query if none specified
        queries_to_run = ["up"]

    batch_results = []
    for q in queries_to_run:
        res = execute_promql(prom_url, q, timeout=args.timeout)
        parsed = parse_result_series(res) if res.get("status") == "success" else []
        evidence_file = None
        if args.incident or args.save_evidence:
            evidence_file = save_evidence(args.incident, q, res, parsed)
            
        batch_results.append({
            "query": q,
            "response": res,
            "parsed": parsed,
            "evidence_path": evidence_file
        })

    if args.json:
        print(json.dumps(batch_results, indent=2, ensure_ascii=False))
    else:
        print(format_terminal_markdown(batch_results))

if __name__ == '__main__':
    main()
