#!/usr/bin/env python3
"""
maintenance_collector.py — Adaptive Read-Only Background Collector & Unified Logger v3
Part of Antigravity OS SRE Toolkit (Tier-0 Law 0.5 Air-Gapped & Rule 17)

Características da v3:
1. Arquitetura Orientada a Componentes (Pool Alvo & Workload Alvo configuráveis via Perfil).
2. Detecção e Auditoria Ativa de Versão de Imagem K8s (Homologado v2 vs Alerta v1).
3. Rastreamento de Alocação de Pods por Tipo de Máquina (C3D vs Legado N2).
4. Telemetria Dinâmica TSDB/Thanos baseada nas métricas do perfil YAML.
5. Gravação de eventos operacionais, alertas de drift e transições no Unified Log.
"""

import os
import sys
import time
import json
import subprocess
import urllib.request
import urllib.parse
from datetime import datetime

class MaintenanceCollector:
    def __init__(self, kubeconfig, unified_log_path, thanos_url="http://localhost:40005", interval=3, profile=None):
        self.kubeconfig = kubeconfig
        self.unified_log_path = unified_log_path
        self.thanos_url = thanos_url
        self.interval = interval
        self.profile = profile or {}
        self.running = False
        
        os.makedirs(os.path.dirname(self.unified_log_path), exist_ok=True)
        
        # Configurações do Componente Alvo
        target_pool_cfg = self.profile.get("target_pool", {})
        self.target_pool_name = target_pool_cfg.get("name", "worker-ingress")
        self.target_instance_type = target_pool_cfg.get("target_instance_type", "c3d-highcpu-4")
        self.target_pool_base = target_pool_cfg.get("target_node_count_base", 24)
        self.homologated_k8s = target_pool_cfg.get("homologated_tks_version", "v1-33-k8s-2")
        self.alert_tks_versions = set(target_pool_cfg.get("alert_tks_versions", ["v1-33-k8s-1"]))
        
        # Configurações do Workload Alvo
        target_wl_cfg = self.profile.get("target_workload", {})
        self.workload_name = target_wl_cfg.get("name", "Ingress Controller")
        self.workload_ns = target_wl_cfg.get("namespace", "ingress-nginx")
        self.workload_selector = target_wl_cfg.get("label_selector", "app.kubernetes.io/name=ingress-nginx")
        self.expected_replicas = target_wl_cfg.get("expected_replicas", 24)
        
        # Métricas de Telemetria Dinâmicas
        self.telemetry_metrics_cfg = self.profile.get("telemetry", {}).get("metrics", [])
        
        # Último snapshot em memória
        self.snapshot = {
            "timestamp": datetime.now().isoformat(),
            "nodes_total": 0,
            "nodes_c3d": 0,
            "nodes_n2d": 0,
            "nodes_cordon": 0,
            "nodes_by_type": {},
            "nodes_cordon_list": [],
            "k8s_versions": {},
            "target_pool": {
                "name": self.target_pool_name,
                "total": 0,
                "c3d_count": 0,
                "legacy_count": 0,
                "cordon_count": 0,
                "cordon_list": [],
                "k8s_homologated_count": 0,
                "k8s_alert_count": 0,
                "k8s_other_count": 0,
                "nodes_pending_v2": [],
                "nodes": []
            },
            "target_workload": {
                "name": self.workload_name,
                "total_pods": 0,
                "running_pods": 0,
                "pending_pods": 0,
                "pods_on_c3d": 0,
                "pods_on_legacy": 0,
                "pods": []
            },
            "unhealthy_pods_count": 0,
            "unhealthy_pods": [],
            "degraded_deployments_count": 0,
            "degraded_deployments": [],
            "hpa_status": {},
            "warnings": [],
            "telemetry": {},
            "recent_events": [],
            "sla_elapsed_seconds": 0
        }
        
        self.heartbeat_counter = 0
        self.last_hpa_replicas = {}
        self.logged_warnings = set()
        self.logged_c3d_nodes = set()
        self.logged_tks_alerts = set()
        self.last_state_hash = ""

    def log_event(self, category, message):
        now_dt = datetime.now()
        now_str = now_dt.strftime("%Y-%m-%d %H:%M:%S")
        time_short = now_dt.strftime("%H:%M:%S")
        log_line = f"[{now_str}] [{category}] {message}\n"
        
        # Buffer circular em memória para exibição em tempo real na TUI
        if "recent_events" in self.snapshot:
            self.snapshot["recent_events"].append({
                "time": time_short,
                "category": category,
                "message": message
            })
            if len(self.snapshot["recent_events"]) > 30:
                self.snapshot["recent_events"] = self.snapshot["recent_events"][-30:]

        try:
            with open(self.unified_log_path, "a", encoding="utf-8") as f:
                f.write(log_line)
        except Exception:
            pass

    def collect_nodes(self):
        cmd = [
            "kubectl", f"--kubeconfig={self.kubeconfig}", "get", "nodes",
            "-o", "json"
        ]
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=12, check=False)
            if res.returncode != 0:
                return
            data = json.loads(res.stdout)
            items = data.get("items", [])
            self.snapshot["nodes_total"] = len(items)
            
            c3d_total = 0
            n2d_total = 0
            cordon_total = 0
            cordon_list_total = []
            type_counts = {}
            version_counts = {}

            # Target pool counters
            tp_nodes = []
            tp_c3d = 0
            tp_legacy = 0
            tp_cordon = 0
            tp_cordon_list = []
            tp_tks_homo = 0
            tp_tks_alert = 0
            tp_tks_other = 0
            tp_pending_v2 = []

            for item in items:
                name = item["metadata"]["name"]
                labels = item["metadata"].get("labels", {})
                spec = item.get("spec", {})
                status = item.get("status", {})
                
                itype = labels.get("node.kubernetes.io/instance-type", "unknown")
                zone = labels.get("topology.kubernetes.io/zone", "unknown")
                k8s_ver = labels.get("k8s-version", "none")
                node_pool = labels.get("node-pool", labels.get("node-pool-type", ""))
                k8s_ver = status.get("nodeInfo", {}).get("kubeletVersion", "unknown")
                unsched = spec.get("unschedulable", False)
                
                conditions = {c.get("type"): c.get("status") for c in status.get("conditions", [])}
                is_ready = conditions.get("Ready") == "True"

                # Global counts
                if "c3d" in itype.lower() or "c4" in itype.lower():
                    c3d_total += 1
                    if name not in self.logged_c3d_nodes:
                        self.logged_c3d_nodes.add(name)
                        self.log_event("C3D_NODE_ONLINE", f"Novo nó C3D online: {name} ({itype}) | Zona: {zone} | K8s: {k8s_ver}")
                elif "n2" in itype.lower():
                    n2d_total += 1

                if unsched:
                    cordon_total += 1
                    cordon_list_total.append(f"{name} ({itype})")

                type_counts[itype] = type_counts.get(itype, 0) + 1
                version_counts[k8s_ver] = version_counts.get(k8s_ver, 0) + 1

                # Target pool detection
                is_target_pool = (self.target_pool_name.lower() in node_pool.lower()) or (self.target_pool_name.lower() in name.lower())
                if is_target_pool:
                    node_info = {
                        "name": name,
                        "instance_type": itype,
                        "zone": zone,
                        "k8s_version": k8s_ver,
                        "k8s_version": k8s_ver,
                        "is_ready": is_ready,
                        "is_cordoned": unsched
                    }
                    tp_nodes.append(node_info)

                    if "c3d" in itype.lower():
                        tp_c3d += 1
                    else:
                        tp_legacy += 1

                    if unsched:
                        tp_cordon += 1
                        tp_cordon_list.append(name)

                    # K8s Version classification
                    if k8s_ver == self.homologated_k8s:
                        tp_tks_homo += 1
                    elif k8s_ver in self.alert_tks_versions:
                        tp_tks_alert += 1
                        tp_pending_v2.append((name, k8s_ver, itype))
                        if name not in self.logged_tks_alerts:
                            self.logged_tks_alerts.add(name)
                            self.log_event("TKS_VERSION_DEFICIT", f"ALERTA: Nó {name} em {self.target_pool_name} detectado com imagem desatualizada: {k8s_ver} (Esperado: {self.homologated_k8s})")
                    else:
                        tp_tks_other += 1
                        tp_pending_v2.append((name, k8s_ver, itype))

            # Store global
            self.snapshot["nodes_c3d"] = c3d_total
            self.snapshot["nodes_n2d"] = n2d_total
            self.snapshot["nodes_cordon"] = cordon_total
            self.snapshot["nodes_by_type"] = type_counts
            self.snapshot["nodes_cordon_list"] = cordon_list_total
            self.snapshot["k8s_versions"] = version_counts

            # Store target pool
            self.snapshot["target_pool"] = {
                "name": self.target_pool_name,
                "total": len(tp_nodes),
                "c3d_count": tp_c3d,
                "legacy_count": tp_legacy,
                "cordon_count": tp_cordon,
                "cordon_list": tp_cordon_list,
                "k8s_homologated_count": tp_tks_homo,
                "k8s_alert_count": tp_tks_alert,
                "k8s_other_count": tp_tks_other,
                "nodes_pending_v2": tp_pending_v2,
                "nodes": tp_nodes
            }

        except Exception as e:
            self.log_event("COLLECT_ERROR", f"Falha na coleta de nós: {e}")

    def collect_target_workload(self):
        cmd = [
            "kubectl", f"--kubeconfig={self.kubeconfig}", "get", "pods",
            "-n", self.workload_ns,
            "-l", self.workload_selector,
            "-o", "json"
        ]
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=10, check=False)
            if res.returncode != 0:
                return
            data = json.loads(res.stdout)
            items = data.get("items", [])
            
            total_pods = len(items)
            running_pods = 0
            pending_pods = 0
            pods_on_c3d = 0
            pods_on_legacy = 0
            pod_list = []

            # Mapeamento rápido de nós conhecidos
            tp_nodes_dict = {n["name"]: n for n in self.snapshot["target_pool"]["nodes"]}

            for item in items:
                pname = item["metadata"]["name"]
                phase = item.get("status", {}).get("phase", "Unknown")
                node_name = item.get("spec", {}).get("nodeName", "")
                
                conditions = {c.get("type"): c.get("status") for c in item.get("status", {}).get("conditions", [])}
                is_ready = conditions.get("Ready") == "True"

                if phase == "Running":
                    running_pods += 1
                else:
                    pending_pods += 1

                node_info = tp_nodes_dict.get(node_name, {})
                itype = node_info.get("instance_type", "")
                k8s_ver = node_info.get("k8s_version", "unknown")
                
                is_c3d = "c3d" in itype.lower() if itype else ("c3d" in node_name.lower())
                if is_c3d:
                    pods_on_c3d += 1
                else:
                    pods_on_legacy += 1

                pod_list.append({
                    "name": pname,
                    "phase": phase,
                    "ready": is_ready,
                    "node": node_name,
                    "is_c3d": is_c3d,
                    "k8s_version": k8s_ver
                })

            self.snapshot["target_workload"] = {
                "name": self.workload_name,
                "total_pods": total_pods,
                "running_pods": running_pods,
                "pending_pods": pending_pods,
                "pods_on_c3d": pods_on_c3d,
                "pods_on_legacy": pods_on_legacy,
                "pods": pod_list
            }

        except Exception as e:
            self.log_event("COLLECT_ERROR", f"Falha na coleta de pods do workload alvo: {e}")

    def collect_workloads(self):
        # 1. Pods não Running / Completed
        cmd_pods = [
            "kubectl", f"--kubeconfig={self.kubeconfig}", "get", "pods", "-A",
            "--field-selector=status.phase!=Running,status.phase!=Succeeded",
            "-o", "custom-columns=NS:.metadata.namespace,NAME:.metadata.name,PHASE:.status.phase,REASON:.status.containerStatuses[0].state.waiting.reason,NODE:.spec.nodeName",
            "--no-headers"
        ]
        try:
            res = subprocess.run(cmd_pods, capture_output=True, text=True, timeout=10, check=False)
            lines = [l.strip() for l in res.stdout.strip().split("\n") if l.strip() and "No resources found" not in l]
            self.snapshot["unhealthy_pods_count"] = len(lines)
            self.snapshot["unhealthy_pods"] = lines[:20]
        except Exception:
            pass

        # 2. Deployments degradados
        cmd_deps = [
            "kubectl", f"--kubeconfig={self.kubeconfig}", "get", "deployments", "-A",
            "-o", "json"
        ]
        try:
            res = subprocess.run(cmd_deps, capture_output=True, text=True, timeout=10, check=False)
            if res.returncode == 0:
                data = json.loads(res.stdout)
                degraded = []
                for item in data.get("items", []):
                    ns = item["metadata"]["namespace"]
                    name = item["metadata"]["name"]
                    desired = item["spec"].get("replicas", 1)
                    ready = item.get("status", {}).get("readyReplicas", 0)
                    if desired != ready and desired > 0:
                        degraded.append(f"{ns}/{name} ({ready}/{desired})")
                self.snapshot["degraded_deployments_count"] = len(degraded)
                self.snapshot["degraded_deployments"] = degraded
        except Exception:
            pass

        # 3. Warnings recentes
        cmd_warn = [
            "kubectl", f"--kubeconfig={self.kubeconfig}", "get", "events", "-A",
            "--field-selector", "type=Warning",
            "--sort-by=.metadata.creationTimestamp",
            "--no-headers"
        ]
        try:
            res = subprocess.run(cmd_warn, capture_output=True, text=True, timeout=8, check=False)
            lines = [l.strip() for l in res.stdout.strip().split("\n") if l.strip()]
            self.snapshot["warnings"] = lines[-12:]
        except Exception:
            pass

    def collect_hpa(self):
        cmd_hpa = [
            "kubectl", f"--kubeconfig={self.kubeconfig}", "get", "hpa", "-A",
            "-o", "custom-columns=NS:.metadata.namespace,NAME:.metadata.name,REFERENCE:.spec.scaleTargetRef.name,TARGETS:.status.currentMetrics[0].resource.current.averageUtilization,MINPODS:.spec.minReplicas,MAXPODS:.spec.maxReplicas,REPLICAS:.status.currentReplicas",
            "--no-headers"
        ]
        try:
            res = subprocess.run(cmd_hpa, capture_output=True, text=True, timeout=8, check=False)
            lines = [l.strip() for l in res.stdout.strip().split("\n") if l.strip() and "No resources found" not in l]
            hpa_map = {}
            for l in lines:
                parts = l.split()
                if len(parts) >= 6:
                    key = f"{parts[0]}/{parts[1]}"
                    hpa_map[key] = {
                        "min": parts[4],
                        "max": parts[5],
                        "current": parts[6] if len(parts) >= 7 else parts[-1]
                    }
            self.snapshot["hpa_status"] = hpa_map
        except Exception:
            pass

    def collect_telemetry(self):
        # Utiliza queries do YAML se disponíveis, senão fallback seguro
        queries_to_run = self.telemetry_metrics_cfg or [
            {"id": "ingress_5xx", "label": "Ingress Erros 5xx", "expr": 'sum(rate(nginx_ingress_controller_requests{namespace="monitoring",status=~"5.."}[2m])) or vector(0)', "unit": "req/s", "threshold_warn": 0.01, "threshold_crit": 0.05},
            {"id": "ingress_4xx", "label": "Ingress Erros 4xx", "expr": 'sum(rate(nginx_ingress_controller_requests{namespace="monitoring",status=~"4.."}[2m])) or vector(0)', "unit": "req/s", "threshold_warn": 5.0, "threshold_crit": 20.0},
            {"id": "ingress_p95", "label": "Latência Ingress P95", "expr": 'histogram_quantile(0.95, sum(rate(nginx_ingress_controller_request_duration_seconds_bucket{namespace="monitoring"}[2m])) by (le)) or vector(0)', "unit": "s", "threshold_warn": 0.2, "threshold_crit": 0.5},
            {"id": "ingress_rps", "label": "Throughput Global (RPS)", "expr": 'sum(rate(nginx_ingress_controller_requests{namespace="monitoring"}[2m])) or vector(0)', "unit": "req/s"},
            {"id": "pod_restarts", "label": "Restarts de Pods (5m)", "expr": 'sum(increase(kube_pod_container_status_restarts_total[5m])) or vector(0)', "unit": "restarts", "threshold_warn": 1, "threshold_crit": 5},
            {"id": "node_fd_percent", "label": "Uso de File Descriptors", "expr": '(sum(node_filefd_allocated) / sum(node_filefd_maximum)) * 100 or vector(0)', "unit": "%", "threshold_warn": 50.0, "threshold_crit": 70.0}
        ]

        results = {}
        for item in queries_to_run:
            m_id = item["id"]
            label = item.get("label", m_id)
            expr = item["expr"]
            unit = item.get("unit", "")
            th_warn = item.get("threshold_warn")
            th_crit = item.get("threshold_crit")

            val = None
            try:
                url = f"{self.thanos_url}/api/v1/query?query={urllib.parse.quote(expr)}"
                req = urllib.request.Request(url, headers={"User-Agent": "Antigravity-Cockpit"})
                with urllib.request.urlopen(req, timeout=5) as resp:
                    if resp.status == 200:
                        raw = json.loads(resp.read().decode("utf-8"))
                        res_list = raw.get("data", {}).get("result", [])
                        val_str = res_list[0].get("value", [None, "0"])[1] if res_list else "0"
                        val = float(val_str)
            except Exception:
                val = None

            # Avaliação de status
            status_eval = "NORMAL"
            if val is not None:
                if th_crit is not None and val >= th_crit:
                    status_eval = "CRITICAL"
                elif th_warn is not None and val >= th_warn:
                    status_eval = "WARNING"

            results[m_id] = {
                "value": val,
                "label": label,
                "unit": unit,
                "status": status_eval,
                "expr": expr
            }

        self.snapshot["telemetry"] = results

    def poll_once(self):
        self.collect_nodes()
        self.collect_target_workload()
        self.collect_workloads()
        self.collect_hpa()
        self.collect_telemetry()
        
        self.snapshot["timestamp"] = datetime.now().isoformat()
        
        # 1. Detect state delta for unified log
        tp = self.snapshot["target_pool"]
        tw = self.snapshot["target_workload"]
        current_hash = (
            f"TP_C3D:{tp['c3d_count']}|"
            f"TP_LEGACY:{tp['legacy_count']}|"
            f"TP_TKS_HOMO:{tp['k8s_homologated_count']}|"
            f"TP_TKS_ALERT:{tp['k8s_alert_count']}|"
            f"WL_C3D:{tw['pods_on_c3d']}|"
            f"WL_LEGACY:{tw['pods_on_legacy']}|"
            f"UNHEALTHY:{self.snapshot['unhealthy_pods_count']}"
        )
        if current_hash != self.last_state_hash:
            self.last_state_hash = current_hash
            self.log_event("STATE_DELTA", 
                f"TARGET_POOL[{self.target_pool_name}]: C3D={tp['c3d_count']}, Legacy={tp['legacy_count']}, Cordon={tp['cordon_count']}, TKS_v2={tp['k8s_homologated_count']}, TKS_v1={tp['k8s_alert_count']} | "
                f"WORKLOAD[{self.workload_name}]: Running={tw['running_pods']}, on_C3D={tw['pods_on_c3d']}, on_Legacy={tw['pods_on_legacy']} | "
                f"CLUSTER_UNHEALTHY={self.snapshot['unhealthy_pods_count']}"
            )
            if tp["nodes_pending_v2"]:
                pending_names = [n[0] for n in tp["nodes_pending_v2"][:5]]
                self.log_event("TKS_V2_DEFICIT", f"Nós pendentes de atualização para {self.homologated_k8s}: {', '.join(pending_names)}")

        # 2. Monitoramento de Transição do HPA
        for hpa_name, hpa_data in self.snapshot.get("hpa_status", {}).items():
            if "ingress" in hpa_name.lower():
                cur = hpa_data.get("current")
                old = self.last_hpa_replicas.get(hpa_name)
                if old != cur:
                    self.last_hpa_replicas[hpa_name] = cur
                    self.log_event("HPA_TRANSITION", f"HPA {hpa_name}: {old or '0'} ➔ {cur} réplicas (Target Min: {hpa_data.get('min')}, Max: {hpa_data.get('max')})")

        # 3. Sentinela de Warnings Novos
        for w in self.snapshot.get("warnings", []):
            if w not in self.logged_warnings:
                self.logged_warnings.add(w)
                self.log_event("CLUSTER_WARN", f"Warning em tempo real: {w}")

        # 4. Heartbeat Periódico de Telemetria (A cada ~30s)
        self.heartbeat_counter += 1
        if self.heartbeat_counter >= 10:
            self.heartbeat_counter = 0
            tel = self.snapshot.get("telemetry", {})
            metrics_summary = []
            for m_id, m_data in tel.items():
                v = m_data.get("value")
                u = m_data.get("unit", "")
                if v is not None:
                    metrics_summary.append(f"{m_id}={v:.2f}{u}")
            self.log_event("TELEMETRY_HEARTBEAT", " | ".join(metrics_summary) if metrics_summary else "Nenhum dado retornado do Thanos")

    def run_loop(self):
        self.running = True
        self.log_event("SESSION_START", f"Iniciando coletor em background para {self.kubeconfig} | Target: {self.target_pool_name}")
        while self.running:
            try:
                self.poll_once()
            except Exception as e:
                self.log_event("COLLECTOR_EXCEPTION", str(e))
            time.sleep(self.interval)

    def stop(self):
        self.running = False
        self.log_event("SESSION_STOP", "Coletor em background encerrado com segurança.")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Maintenance Read-Only Collector v3")
    parser.add_argument("--kubeconfig", required=True, help="Path to kubeconfig")
    parser.add_argument("--log-file", required=True, help="Unified log file path")
    parser.add_argument("--thanos-url", default="http://localhost:40005", help="Thanos URL")
    parser.add_argument("--interval", type=int, default=3, help="Interval in seconds")
    args = parser.parse_args()

    collector = MaintenanceCollector(args.kubeconfig, args.log_file, args.thanos_url, args.interval)
    try:
        collector.run_loop()
    except KeyboardInterrupt:
        collector.stop()
