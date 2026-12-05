"""
cockpit_service.py - Antigravity OS K8s & Telemetry Cockpit Service
Verifica status de túneis locais e telemetria de cluster.
"""

import os
import socket
import subprocess
from typing import Dict, Any, List

PORTS_MAP = {
    "thanos_query": {"port": 40005, "label": "Thanos Query Frontend (TSDB)", "required_for": "Métricas globais e FinOps"},
    "alertmanager": {"port": 40008, "label": "Alertmanager PRD/STG", "required_for": "Varredura de alertas ativos"},
    "agent_prometheus": {"port": 49090, "label": "Prometheus do Agent Runtime", "required_for": "Metrologia de tokens e sessões"},
    "agent_grafana": {"port": 43000, "label": "Grafana do Agent Runtime", "required_for": "Dashboards de agentes"},
    "portal_web": {"port": 8765, "label": "Olympus Web Cockpit", "required_for": "Interface gráfica do Antigravity OS"}
}

class CockpitService:
    @staticmethod
    def check_port(port: int, host: str = "127.0.0.1", timeout: float = 0.5) -> bool:
        """
        Testa conectividade TCP a uma porta local.
        """
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        try:
            result = sock.connect_ex((host, port))
            return result == 0
        except Exception:
            return False
        finally:
            sock.close()

    @staticmethod
    def get_tunnels_status() -> Dict[str, Any]:
        """
        Verifica o estado de todos os túneis e serviços locais.
        """
        statuses = {}
        for key, info in PORTS_MAP.items():
            is_open = CockpitService.check_port(info["port"])
            statuses[key] = {
                "port": info["port"],
                "label": info["label"],
                "online": is_open,
                "badge": "[ 🟢 ONLINE ]" if is_open else "[ ⚪ OFFLINE / AGUARDANDO TÚNEL ]",
                "badge_class": "badge-success" if is_open else "badge-neutral",
                "required_for": info["required_for"]
            }
        return statuses

    @staticmethod
    def get_telemetry_providers() -> List[Dict[str, Any]]:
        """
        Retorna a lista de provedores da camada desacoplada de observabilidade (MCP-Ready).
        """
        tunnels = CockpitService.get_tunnels_status()
        thanos_on = tunnels.get("thanos_query", {}).get("online", False)
        am_on = tunnels.get("alertmanager", {}).get("online", False)

        return [
            {
                "id": "thanos_tsdb",
                "name": "Thanos TSDB Provider",
                "type": "METRICS_TSDB",
                "status": "CONNECTED" if thanos_on else "STANDBY",
                "badge": "[ 🟢 CONECTADO ]" if thanos_on else "[ ⚪ STANDBY ]",
                "endpoint": "http://localhost:40005",
                "desc": "Armazenamento TSDB global de 30 dias com séries temporais de PRD e STG.",
                "capabilities": ["instant_query", "range_query", "series_metadata"]
            },
            {
                "id": "alertmanager_v8",
                "name": "Alertmanager Provider (V8)",
                "type": "ALERTS",
                "status": "CONNECTED" if am_on else "STANDBY",
                "badge": "[ 🟢 CONECTADO ]" if am_on else "[ ⚪ STANDBY ]",
                "endpoint": "http://localhost:40008",
                "desc": "Roteamento de alertas, silenciamentos e grupos de notificação Lab Platform.",
                "capabilities": ["active_alerts", "silences", "receivers"]
            },
            {
                "id": "mcp_grafana",
                "name": "MCP Grafana Provider",
                "type": "DASHBOARDS_MCP",
                "status": "NOT_CONFIGURED",
                "badge": "[ ⚪ SLOT MCP PRONTO ]",
                "endpoint": "mcp://grafana-server",
                "desc": "Integração futura via servidor Model Context Protocol oficial do Grafana.",
                "capabilities": ["dashboard_read", "panel_render", "annotations"]
            },
            {
                "id": "mcp_loki",
                "name": "MCP Loki Provider",
                "type": "LOGS_MCP",
                "status": "NOT_CONFIGURED",
                "badge": "[ ⚪ SLOT MCP PRONTO ]",
                "endpoint": "mcp://loki-server",
                "desc": "Troubleshooting de logs agregados via MCP Loki.",
                "capabilities": ["log_streams", "log_tail", "regex_filters"]
            },
            {
                "id": "mcp_tempo",
                "name": "MCP Tempo Provider",
                "type": "TRACES_MCP",
                "status": "NOT_CONFIGURED",
                "badge": "[ ⚪ SLOT MCP PRONTO ]",
                "endpoint": "mcp://tempo-server",
                "desc": "Rastreabilidade distribuída e APM via MCP Tempo.",
                "capabilities": ["trace_search", "span_analysis", "waterfall"]
            }
        ]
        
        # Dados padrão consolidados das janelas recentes
        return {
            "environment": env.upper(),
            "tunnels": tunnels,
            "pools_summary": {
                "n2d_nodes": 12,
                "c3d_nodes": 0,
                "c4_nodes": 0,
                "scheduling_disabled": 0
            },
            "recent_maintenance_note": "Staging mantido em N2D para estabilidade do LimitNOFILE (K8s v1.33-k8s.2). Thanos restabelecido via hyperdisk-balanced.",
            "recommended_probes": [
                {
                    "label": "Túnel Alertmanager PRD",
                    "command": "kubectl port-forward svc/alertmanager -n monitoring 40008:9093",
                    "status": tunnels["alertmanager"]["online"]
                },
                {
                    "label": "Túnel Thanos Query PRD",
                    "command": "kubectl port-forward -n monitoring svc/thanos-query-frontend 40005:9090",
                    "status": tunnels["thanos_query"]["online"]
                }
            ]
        }

