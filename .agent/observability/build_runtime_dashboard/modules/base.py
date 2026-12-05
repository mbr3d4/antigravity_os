"""
base.py - Metadados e Configuracoes Globais do Dashboard V2
Antigravity OS — Agent Runtime & SRE Operations V2
"""

true = True
false = False
null = None

DATASOURCE_PROMETHEUS = {"type": "prometheus", "uid": "Prometheus-Lab"}

def get_base_dashboard():
    return {
        "annotations": {
            "list": []
        },
        "description": "Dashboard de Observabilidade Cognitiva e Metrologia do Antigravity OS V2",
        "editable": true,
        "fiscalYearStartMonth": 0,
        "graphTooltip": 1,
        "id": null,
        "links": [],
        "liveNow": false,
        "refresh": "5s",
        "schemaVersion": 38,
        "style": "dark",
        "tags": [
            "antigravity",
            "agentops",
            "sre",
            "cognitive",
            "llmops",
            "lab-platform"
        ],
        "time": {
            "from": "now-1h",
            "to": "now"
        },
        "timepicker": {
            "refresh_intervals": [
                "5s",
                "10s",
                "30s",
                "1m",
                "5m"
            ]
        },
        "timezone": "browser",
        "title": "Antigravity OS — Agent Runtime & SRE Operations",
        "uid": "antigravity-agent-runtime-v1",
        "version": 2
    }
