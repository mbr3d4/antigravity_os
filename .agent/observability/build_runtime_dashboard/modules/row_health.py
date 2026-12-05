"""
row_health.py - ROW 1: Runtime Health & Operational Signals (P0)
"""

from .base import DATASOURCE_PROMETHEUS, true, false, null

def get_row_health():
    row = {
        "collapsed": false,
        "gridPos": {"h": 1, "w": 24, "x": 0, "y": 0},
        "id": None,
        "title": "🌩️ Runtime Health & Operational Signals (P0)",
        "type": "row"
    }

    panels = [
        {
            "datasource": DATASOURCE_PROMETHEUS,
            "fieldConfig": {
                "defaults": {
                    "color": {"mode": "thresholds"},
                    "thresholds": {
                        "mode": "absolute",
                        "steps": [
                            {"color": "red", "value": null},
                            {"color": "orange", "value": 0.90},
                            {"color": "green", "value": 0.98}
                        ]
                    },
                    "unit": "percentunit"
                }
            },
            "gridPos": {"h": 5, "w": 6, "x": 0, "y": 0},
            "id": None,
            "options": {
                "colorMode": "value",
                "graphMode": "area",
                "justifyMode": "auto",
                "orientation": "auto",
                "reduceOptions": {"calcs": ["lastNotNull"], "fields": "", "values": false},
                "textMode": "auto"
            },
            "pluginVersion": "10.2.2",
            "targets": [
                {
                    "datasource": DATASOURCE_PROMETHEUS,
                    "expr": "antigravity_runtime_health_ratio",
                    "refId": "A"
                }
            ],
            "title": "Runtime Health SLA",
            "type": "stat"
        },
        {
            "datasource": DATASOURCE_PROMETHEUS,
            "fieldConfig": {
                "defaults": {
                    "color": {"mode": "thresholds"},
                    "thresholds": {
                        "mode": "absolute",
                        "steps": [
                            {"color": "green", "value": null},
                            {"color": "orange", "value": 10.0},
                            {"color": "red", "value": 60.0}
                        ]
                    },
                    "unit": "s"
                }
            },
            "gridPos": {"h": 5, "w": 6, "x": 6, "y": 0},
            "id": None,
            "options": {
                "colorMode": "value",
                "graphMode": "area",
                "justifyMode": "auto",
                "orientation": "auto",
                "reduceOptions": {"calcs": ["lastNotNull"], "fields": "", "values": false},
                "textMode": "auto"
            },
            "pluginVersion": "10.2.2",
            "targets": [
                {
                    "datasource": DATASOURCE_PROMETHEUS,
                    "expr": "histogram_quantile(0.95, sum by (le) (antigravity_task_duration_seconds_bucket))",
                    "refId": "A"
                }
            ],
            "title": "Task Latency (p95)",
            "type": "stat"
        },
        {
            "datasource": DATASOURCE_PROMETHEUS,
            "fieldConfig": {
                "defaults": {
                    "color": {"mode": "thresholds"},
                    "thresholds": {
                        "mode": "absolute",
                        "steps": [
                            {"color": "green", "value": null},
                            {"color": "orange", "value": 1},
                            {"color": "red", "value": 5}
                        ]
                    }
                }
            },
            "gridPos": {"h": 5, "w": 6, "x": 12, "y": 0},
            "id": None,
            "options": {
                "colorMode": "value",
                "graphMode": "none",
                "justifyMode": "auto",
                "orientation": "auto",
                "reduceOptions": {"calcs": ["lastNotNull"], "fields": "", "values": false},
                "textMode": "auto"
            },
            "pluginVersion": "10.2.2",
            "targets": [
                {
                    "datasource": DATASOURCE_PROMETHEUS,
                    "expr": "antigravity_incidents_count{state=\"active\"}",
                    "refId": "A"
                }
            ],
            "title": "Incidentes Ativos (runs/)",
            "type": "stat"
        },
        {
            "datasource": DATASOURCE_PROMETHEUS,
            "fieldConfig": {
                "defaults": {
                    "color": {"mode": "thresholds"},
                    "thresholds": {
                        "mode": "absolute",
                        "steps": [
                            {"color": "red", "value": null},
                            {"color": "orange", "value": 0.90},
                            {"color": "green", "value": 0.95}
                        ]
                    },
                    "unit": "percentunit"
                }
            },
            "gridPos": {"h": 5, "w": 6, "x": 18, "y": 0},
            "id": None,
            "options": {
                "colorMode": "value",
                "graphMode": "area",
                "justifyMode": "auto",
                "orientation": "auto",
                "reduceOptions": {"calcs": ["lastNotNull"], "fields": "", "values": false},
                "textMode": "auto"
            },
            "pluginVersion": "10.2.2",
            "targets": [
                {
                    "datasource": DATASOURCE_PROMETHEUS,
                    "expr": "sum(antigravity_task_success_total{status=\"success\"}) / sum(antigravity_task_success_total)",
                    "refId": "A"
                }
            ],
            "title": "Taxa de Sucesso de Tarefas",
            "type": "stat"
        }
    ]

    return row, panels
