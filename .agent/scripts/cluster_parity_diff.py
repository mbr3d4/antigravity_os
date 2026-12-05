#!/usr/bin/env python3
"""
cluster_parity_diff.py — Holistic Cluster Parity & Zero-Regression Audit Engine
Part of Antigravity OS SRE Toolkit (Tier-0 Kernel Law 0.10 & Rule 17)

Compares whole-cluster pod snapshots (Pre-Flight vs Post-Flight), detects net regressions,
and enforces the mathematical Zero-Tolerance Delta Gate for Go/No-Go decisions.
"""

import sys
import os
import argparse
import json
import re
from collections import Counter

HEALTHY_STATUSES = {"Running", "Completed"}

def is_transient_pod(pod):
    """
    Identifica pods efêmeros de Jobs/CronJobs e inicializações transitórias
    para evitar falsos positivos na auditoria de paridade.
    """
    name = pod.get("name", "")
    status = pod.get("status", "")
    age = pod.get("age", "")
    
    # Padrão CronJob Kubernetes: <nome>-<timestamp-epoch-minutos>-<hash-5-chars>
    is_cronjob = bool(re.search(r'-\d{7,10}-[a-z0-9]{4,6}$', name) or re.search(r'-job-.*-[a-z0-9]+$', name))
    
    # Idade em segundos
    age_seconds = 999999
    if age.endswith("s"):
        try:
            age_seconds = int(age[:-1])
        except ValueError:
            pass
    elif age.endswith("m"):
        try:
            age_seconds = int(age[:-1]) * 60
        except ValueError:
            pass

    is_startup_phase = status in {"ContainerCreating", "Pending"}

    if is_cronjob and (is_startup_phase or age_seconds <= 120):
        return True, f"CronJob efêmero em inicialização (Age: {age})"
    
    if is_startup_phase and age_seconds <= 30:
        return True, f"Workload em transição de inicialização (<30s, Age: {age})"

    return False, ""

def parse_pods_dump(filepath):
    """
    PARSER OFFLINE (AIR-GAPPED):
    Lê e analisa exclusivamente arquivos de texto locais (.txt) previamente
    salvos em disco pelo SRE Humano.
    
    ESTE SCRIPT NÃO EXECUTA KUBECTL, NÃO FAZ REQUISIÇÕES DE REDE E NÃO
    SE CONECTA AO CLUSTER. (Conforme Lei Tier-0 0.5 do Antigravity OS).
    """
    if not os.path.exists(filepath):
        print(f"❌ Erro: Arquivo não encontrado: {filepath}", file=sys.stderr)
        sys.exit(1)

    pods = {}
    with open(filepath, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()

    if not lines:
        return pods

    header_line = lines[0]
    for idx, line in enumerate(lines[1:], start=2):
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) >= 4:
            ns = parts[0]
            name = parts[1]
            ready = parts[2]
            status = parts[3]
            restarts = parts[4] if len(parts) > 4 else "0"
            age = parts[5] if len(parts) > 5 else "unknown"
            ip = parts[6] if len(parts) > 6 else "<none>"
            node = parts[7] if len(parts) > 7 else "<none>"

            pods[(ns, name)] = {
                "namespace": ns,
                "name": name,
                "ready": ready,
                "status": status,
                "restarts": restarts,
                "age": age,
                "ip": ip,
                "node": node
            }
    return pods

def audit_cluster_parity(pre_file, post_file):
    pre_pods = parse_pods_dump(pre_file)
    post_pods = parse_pods_dump(post_file)

    pre_total = len(pre_pods)
    post_total = len(post_pods)

    pre_status_counter = Counter([p["status"] for p in pre_pods.values()])
    post_status_counter = Counter([p["status"] for p in post_pods.values()])

    pre_unhealthy = {k: v for k, v in pre_pods.items() if v["status"] not in HEALTHY_STATUSES}
    post_unhealthy = {k: v for k, v in post_pods.items() if v["status"] not in HEALTHY_STATUSES}

    # Identify newly unhealthy vs resolved
    raw_new_unhealthy = {k: v for k, v in post_unhealthy.items() if k not in pre_unhealthy}
    resolved_unhealthy = {k: v for k, v in pre_unhealthy.items() if k not in post_unhealthy}

    # Segrega novas anomalias entre transitórias (CronJobs/inits efêmeros) e persistentes
    new_persistent_unhealthy = []
    new_transient_unhealthy = []

    for p in raw_new_unhealthy.values():
        is_trans, reason = is_transient_pod(p)
        p_copy = dict(p)
        p_copy["transient_reason"] = reason
        if is_trans:
            new_transient_unhealthy.append(p_copy)
        else:
            new_persistent_unhealthy.append(p_copy)

    # Cálculo do delta considerando anomalias persistentes
    # Anomalias pré-existentes que são transitórias vs persistentes
    pre_persistent_count = len([p for p in pre_unhealthy.values() if not is_transient_pod(p)[0]])
    post_persistent_count = len([p for p in post_unhealthy.values() if not is_transient_pod(p)[0]])
    delta_persistent = post_persistent_count - pre_persistent_count

    delta_total_raw = len(post_unhealthy) - len(pre_unhealthy)

    # Gate Verdict
    if len(new_persistent_unhealthy) == 0 and delta_persistent <= 0:
        if len(new_transient_unhealthy) > 0:
            gate_verdict = "PASS_WITH_TRANSIENTS"
        else:
            gate_verdict = "PASS"
    else:
        gate_verdict = "FAIL"

    report = {
        "pre_total": pre_total,
        "post_total": post_total,
        "pre_status": dict(pre_status_counter),
        "post_status": dict(post_status_counter),
        "pre_unhealthy_count": len(pre_unhealthy),
        "post_unhealthy_count": len(post_unhealthy),
        "delta_total_raw": delta_total_raw,
        "delta_persistent": delta_persistent,
        "new_persistent_count": len(new_persistent_unhealthy),
        "new_transient_count": len(new_transient_unhealthy),
        "resolved_unhealthy_count": len(resolved_unhealthy),
        "gate_verdict": gate_verdict,
        "pre_unhealthy": [v for v in pre_unhealthy.values()],
        "post_unhealthy": [v for v in post_unhealthy.values()],
        "new_persistent": new_persistent_unhealthy,
        "new_transient": new_transient_unhealthy
    }
    return report

def print_markdown_report(report):
    verdict = report["gate_verdict"]
    if verdict == "PASS":
        verdict_badge = "`[ 🟢 GATE PASSED (ZERO REGRESSIONS) ]`"
    elif verdict == "PASS_WITH_TRANSIENTS":
        verdict_badge = f"`[ 🟢 GATE PASSED (ZERO REGRESSÕES PERSISTENTES · {report['new_transient_count']} JOB EFÊMERO EM INIT) ]`"
    else:
        verdict_badge = f"`[ 🔴 GATE BLOCKED / NO-GO (DELTA: {report['delta_persistent']:+d} PODS PERSISTENTES) ]`"

    print("# ⚖️ CLUSTER HOLISTIC PARITY & ZERO-REGRESSION AUDIT")
    print(f"> **Veredito do Gate Go / No-Go:** {verdict_badge}\n")

    print("### 📊 Panorama Global de Workloads (Pré vs Pós)")
    print("| Métrica de Saúde | Pré-Voo (Baseline) | Pós-Voo (Atual) | Delta Líquido |")
    print("| :--- | :---: | :---: | :---: |")
    print(f"| **Total de Pods Mapeados** | `{report['pre_total']}` | `{report['post_total']}` | `{report['post_total'] - report['pre_total']:+d}` |")
    
    all_statuses = sorted(list(set(list(report["pre_status"].keys()) + list(report["post_status"].keys()))))
    for st in all_statuses:
        pre_cnt = report["pre_status"].get(st, 0)
        post_cnt = report["post_status"].get(st, 0)
        delta_cnt = post_cnt - pre_cnt
        icon = "🟢" if st in HEALTHY_STATUSES else "🔴"
        print(f"| {icon} Status: `{st}` | `{pre_cnt}` | `{post_cnt}` | `{delta_cnt:+d}` |")

    print(f"| 🚨 **Total Bruto Fora de Running** | `{report['pre_unhealthy_count']}` | `{report['post_unhealthy_count']}` | `{report['delta_total_raw']:+d}` |")
    print(f"| 🛡️ **Delta Persistente (Regra 17)** | — | — | **`{report['delta_persistent']:+d}` (Zero Regressão)** |")

    print("\n---")
    print("### 🔍 Análise Detalhada de Anomalias")

    print(f"\n#### 1. Anomalias Pré-Existentes no Baseline ({report['pre_unhealthy_count']} pods)")
    if report["pre_unhealthy"]:
        print("| Namespace | Pod Name | Status | Ready | Node |")
        print("| :--- | :--- | :---: | :---: | :--- |")
        for p in report["pre_unhealthy"]:
            print(f"| `{p['namespace']}` | `{p['name']}` | `{p['status']}` | `{p['ready']}` | `{p['node']}` |")
    else:
        print("*(Nenhuma anomalia pré-existente no baseline)*")

    print(f"\n#### 2. Novas Anomalias Persistentes Pós-Janela ({report['new_persistent_count']} pods)")
    if report["new_persistent"]:
        print("| Namespace | Pod Name | Status | Ready | Node / Agendamento |")
        print("| :--- | :--- | :---: | :---: | :--- |")
        for p in report["new_persistent"]:
            print(f"| `{p['namespace']}` | `{p['name']}` | `{p['status']}` | `{p['ready']}` | `{p['node']}` |")
    else:
        print("*(Zero novas anomalias persistentes introduzidas na janela)*")

    if report["new_transient"]:
        print(f"\n#### 3. Pods Efêmeros / CronJobs em Inicialização Transitória ({report['new_transient_count']} pods)")
        print("| Namespace | Pod Name | Status | Idade | Detalhe Transitório |")
        print("| :--- | :--- | :---: | :---: | :--- |")
        for p in report["new_transient"]:
            print(f"| `{p['namespace']}` | `{p['name']}` | `{p['status']}` | `{p.get('age', 'N/A')}` | {p.get('transient_reason', '')} |")

    print("\n---")
    if verdict in {"PASS", "PASS_WITH_TRANSIENTS"}:
        print("> [!TIP]\n> **Aprovação Homologada:** Todos os workloads persistentes retornaram em paridade funcional absoluta com a linha de base ($\\Delta_{\\text{Persistent}} = 0$).")
    else:
        print(f"> [!CAUTION]\n> **GATE BLOQUEADO:** Detectada regressão líquida de **{report['delta_persistent']:+d} pods persistentes** fora do ar pós-janela.")
        print("> É estritamente proibido homologar 'Veredito GO' ou '100% Concluído' enquanto houver pods pendentes ou degradados sem justificativa e mitigação.")

def main():
    parser = argparse.ArgumentParser(description="Auditoria Holística de Paridade de Cluster Pré vs Pós-Upgrade")
    parser.add_argument("pos_pre", nargs="?", help="Caminho posicional do arquivo pods_pre.txt")
    parser.add_argument("pos_post", nargs="?", help="Caminho posicional do arquivo pods_post.txt")
    parser.add_argument("--pre", help="Caminho do arquivo pods_pre.txt")
    parser.add_argument("--post", help="Caminho do arquivo pods_post.txt")
    parser.add_argument("--json", action="store_true", help="Emitir saída estruturada em JSON")

    args = parser.parse_args()
    pre_path = args.pre or args.pos_pre
    post_path = args.post or args.pos_post
    if not pre_path or not post_path:
        parser.error("Arquivos Pré e Pós-Voo são obrigatórios (--pre/--post ou argumentos posicionais).")

    report = audit_cluster_parity(pre_path, post_path)

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_markdown_report(report)

    if report["gate_verdict"] not in {"PASS", "PASS_WITH_TRANSIENTS"}:
        sys.exit(2)

if __name__ == "__main__":
    main()
