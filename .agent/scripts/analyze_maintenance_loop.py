#!/usr/bin/env python3
"""
analyze_maintenance_loop.py — Autonomous SRE Log & Metric Analyzer Engine
Part of Antigravity OS / SRE Window Toolkit (WO18373)

Lê o log unificado (scratch_space/maintenance_unified_prd_20261123.log),
calcula o progresso de migração por K8s Version (worker-app-cpu-blue)
e C3D (worker-ingress-high-capacity), audita erros 5xx de Ingress,
Ulimit, cotas e emite boletins executivos estruturados a cada ciclo.
"""

import os
import sys
import time
import argparse
import json
from datetime import datetime
from collections import Counter

LOG_PATH = "scratch_space/maintenance_unified_prd_20261123.log"
RUN_LOG_PATH = "runs/TASK-20261123-WO18373-K8s-C3D-UPGRADE/maintenance_unified_prd_20261123.log"

def parse_full_report(filepath):
    if not os.path.exists(filepath):
        if os.path.exists(RUN_LOG_PATH):
            filepath = RUN_LOG_PATH
        else:
            print(f"❌ Log unificado não encontrado em {filepath} nem em {RUN_LOG_PATH}")
            return

    with open(filepath, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()

    c3d_nodes = set()
    cordoned_nodes = set()
    ingress_5xx_events = []
    socket_warnings = []
    autoscaler_alerts = []
    pending_pods = set()
    crash_pods = set()
    
    last_drain_pods = "N/A"
    last_blue_census = "N/A"
    last_ing_census = "N/A"
    last_ulimit = "N/A"
    last_5xx_rate = "N/A"
    last_cycle_tag = "N/A"
    first_ts = None
    last_ts = None

    for line in lines:
        line = line.strip()
        if not line.startswith("["):
            continue
        try:
            parts = line.split("] [")
            ts = parts[0][1:]
            sev = parts[1].split("]")[0]
            cat = parts[2].split("]")[0]
            msg = line.split(f"[{cat}] ")[1]

            if not first_ts:
                first_ts = ts
            last_ts = ts

            if cat == "C3D_NODE_ONLINE":
                node_name = msg.split(":")[1].split("|")[0].strip() if ":" in msg else msg
                c3d_nodes.add(node_name)
            elif cat == "NODE_CORDONED":
                node_name = msg.split(":")[1].strip() if ":" in msg else msg
                cordoned_nodes.add(node_name)
            elif "5XX" in cat and "RATE" not in cat:
                ingress_5xx_events.append((ts, cat, msg))
            elif "SOCKET" in cat:
                socket_warnings.append((ts, cat, msg))
            elif "AUTOSCALER" in cat and sev == "CRITICAL":
                autoscaler_alerts.append((ts, msg))
            elif cat == "DRAIN_PROGRESS":
                last_drain_pods = msg.split(":")[-1].strip()
            elif cat == "TKS_CENSUS_BLUE":
                last_blue_census = msg
            elif cat == "TKS_CENSUS_INGRESS_HC":
                last_ing_census = msg
            elif cat == "INGRESS_ULIMIT":
                last_ulimit = msg
            elif cat == "INGRESS_5XX_RATE":
                last_5xx_rate = msg
            elif cat == "CYCLE_SUMMARY":
                last_cycle_tag = msg
            elif "PENDING" in cat:
                pending_pods.add(msg.split(":")[-1].strip())
            elif "CRASH" in cat or "HEALTH" in cat:
                if "CrashLoop" in msg or "Error" in msg or "OOMKilled" in msg:
                    crash_pods.add(msg.split(":")[-1].strip())
        except Exception:
            continue

    # Fallback para snapshot de métricas JSON caso ainda não haja eventos suficientes no log de stream
    latest_json_path = "runs/TASK-20261123-WO18373-K8s-C3D-UPGRADE/evidence/metrics/latest_metrics.json"
    if os.path.exists(latest_json_path):
        try:
            with open(latest_json_path, "r") as jf:
                jdata = json.load(jf)
                if last_blue_census == "N/A" and "worker_app_cpu_blue" in jdata:
                    wb = jdata["worker_app_cpu_blue"]
                    last_blue_census = f"[CICLO_{jdata.get('cycle', 0)}] Total: {wb.get('total_nodes')} nós | {wb.get('v1_33_tks_2_nodes')} em v1-33-k8s-2 | {wb.get('legacy_nodes')} legados ({wb.get('status')})"
                if last_ing_census == "N/A" and "worker_ingress_high_capacity" in jdata:
                    wi = jdata["worker_ingress_high_capacity"]
                    last_ing_census = f"[CICLO_{jdata.get('cycle', 0)}] Total: {wi.get('total_nodes')} nós | {wi.get('c3d_v2_nodes')} C3D v2 | {wi.get('legacy_n2_nodes')} legados ({wi.get('status')})"
                if last_ulimit == "N/A" and "ingress_telemetry" in jdata:
                    last_ulimit = f"ulimit -n = {jdata['ingress_telemetry'].get('ulimit_n', 65535)}"
                if last_5xx_rate == "N/A" and "ingress_telemetry" in jdata:
                    last_5xx_rate = f"Taxa 5xx: {jdata['ingress_telemetry'].get('traffic_5xx_rate', 0.0):.2f} req/s | Paridade Delta: {jdata['ingress_telemetry'].get('active_anomalies_delta', 0)}"
        except Exception:
            pass

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print("\n# 🌩️ BOLETIM EXECUTIVO SRE — ANÁLISE DO LOG UNIFICADO (WO18373)")
    print(f"> **Janela:** WO18373 (Sol. 39300) | **Cluster:** TAB (Produção) | **Timestamp:** `{now_str}`")
    print(f"> **Origem:** `{filepath}` ({len(lines)} eventos) | **Período:** `{first_ts or 'Início'}` até `{last_ts or 'Agora'}`\n")

    print("### ⚙️ STATUS DO UPGRADE POR POOL ALVO (ESCOPO RIGOROSO)")
    print("| Componente | Escopo Oficial | Progresso / Status do Censo |")
    print("| :--- | :--- | :--- |")
    print(f"| **`worker-app-cpu-blue` (22h)** | Apenas Upgrade K8s v2 (n2-custom-6-19968) | `{last_blue_census}` |")
    print(f"| **`worker-ingress-hc` (23h)** | Upgrade K8s v2 + C3D Genoa (c3d-highcpu-4) | `{last_ing_census}` |")
    print(f"| **Drenagem de Pods** | Workloads legados restantes | `[ 📦 {last_drain_pods} pods em nós cordonados ]` |")
    print(f"| **Ulimit Ingress NGINX** | Patch containerd 2.x | `{last_ulimit}` |")
    print(f"| **Telemetria de Tráfego 5xx** | Throughput & RPS | `{last_5xx_rate}` |")
    
    status_5xx = f"`[ 🟢 0 erros ]`" if len(ingress_5xx_events) == 0 else f"`[ 🔴 {len(ingress_5xx_events)} ERROS REGISTRADOS ]`"
    print(f"| **Erros 5xx Acumulados** | Ingress Std + High-Capacity | {status_5xx} |")
    
    status_socket = f"`[ 🟢 0 falhas ]`" if len(socket_warnings) == 0 else f"`[ ⚠️ {len(socket_warnings)} SOCKET WARNINGS ]`"
    print(f"| **Descritores de Arquivos (EMFILE)** | Socket exhaustion | {status_socket} |")
    
    status_auto = f"`[ 🟢 0 alertas ]`" if len(autoscaler_alerts) == 0 else f"`[ 🔴 {len(autoscaler_alerts)} ALERTAS DE COTA ]`"
    print(f"| **Cluster Autoscaler** | Cotas GCP us-central1 | {status_auto} |")
    
    status_pending = f"`[ 🟢 0 pods ]`" if len(pending_pods) == 0 else f"`[ ⚠️ {len(pending_pods)} pods ]`"
    print(f"| **Pods em Pending** | Agendamento sem nó | {status_pending} |")
    print("")

    if ingress_5xx_events:
        print("### 🚨 DETALHE DOS ÚLTIMOS ERROS 5XX NO INGRESS:")
        for ts, cat, msg in ingress_5xx_events[-5:]:
            print(f"- `[{ts}]` **[{cat}]**: `{msg[:140]}`")
        print("")

    if autoscaler_alerts:
        print("### ⚠️ ALERTAS DO CLUSTER AUTOSCALER:")
        for ts, msg in autoscaler_alerts[-5:]:
            print(f"- `[{ts}]` `{msg[:140]}`")
        print("")

    if pending_pods:
        print("### ⚠️ PODS EM PENDING IDENTIFICADOS:")
        for pod in list(pending_pods)[:8]:
            print(f"- `{pod}`")
        print("")

    print("---")
    print(f"> [!TIP]\n> **Diagnóstico SRE:** {last_cycle_tag}\n> Operação sendo rastreada e auditada a cada 5 minutos sem intervenção manual.")

def main():
    parser = argparse.ArgumentParser(description="Analisador Contínuo de Log Unificado SRE")
    parser.add_argument("--watch", action="store_true", help="Executar em loop contínuo de análise (a cada 15s)")
    parser.add_argument("--interval", type=int, default=15, help="Intervalo do loop em segundos")
    args = parser.parse_args()

    if not args.watch:
        parse_full_report(LOG_PATH)
    else:
        print(f"🌩️ Iniciando loop autônomo de análise a cada {args.interval}s sobre {LOG_PATH}...")
        try:
            while True:
                parse_full_report(LOG_PATH)
                time.sleep(args.interval)
        except KeyboardInterrupt:
            print("\nLoop encerrado pelo operador.")

if __name__ == "__main__":
    main()
