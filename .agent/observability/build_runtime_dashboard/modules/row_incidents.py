"""
row_incidents.py - ROW 5: Incident Drill-Down & Operational Lifecycle (runs/)
"""

from .base import DATASOURCE_PROMETHEUS, true, false, null

def get_row_incidents():
    row = {
        "collapsed": false,
        "gridPos": {"h": 1, "w": 24, "x": 0, "y": 0},
        "id": None,
        "title": "🚨 Incident Drill-Down & Operational Lifecycle (runs/)",
        "type": "row"
    }

    panels = [
        {
            "datasource": DATASOURCE_PROMETHEUS,
            "fieldConfig": {
                "defaults": {
                    "color": {"mode": "palette-classic"},
                    "custom": {
                        "fillOpacity": 80,
                        "gradientMode": "none",
                        "lineWidth": 1
                    }
                },
                "overrides": [
                    {
                        "matcher": {"id": "byName", "options": "active"},
                        "properties": [{"id": "color", "value": {"fixedColor": "red", "mode": "fixed"}}]
                    },
                    {
                        "matcher": {"id": "byName", "options": "mitigated"},
                        "properties": [{"id": "color", "value": {"fixedColor": "orange", "mode": "fixed"}}]
                    },
                    {
                        "matcher": {"id": "byName", "options": "resolved"},
                        "properties": [{"id": "color", "value": {"fixedColor": "green", "mode": "fixed"}}]
                    }
                ]
            },
            "gridPos": {"h": 7, "w": 12, "x": 0, "y": 0},
            "id": None,
            "options": {
                "displayMode": "gradient",
                "orientation": "horizontal",
                "reduceOptions": {"calcs": ["lastNotNull"], "values": false},
                "showUnfilled": true
            },
            "pluginVersion": "10.2.2",
            "targets": [
                {
                    "datasource": DATASOURCE_PROMETHEUS,
                    "expr": "antigravity_incidents_count",
                    "legendFormat": "{{state}}",
                    "refId": "A"
                }
            ],
            "title": "🚨 Distribuição de Incidentes em runs/ (Active vs Mitigated vs Resolved)",
            "type": "bargauge"
        },
        {
            "datasource": DATASOURCE_PROMETHEUS,
            "fieldConfig": {
                "defaults": {
                    "custom": {
                        "drawStyle": "line",
                        "fillOpacity": 15,
                        "gradientMode": "opacity",
                        "lineInterpolation": "smooth",
                        "lineWidth": 2
                    },
                    "unit": "ms"
                }
            },
            "gridPos": {"h": 7, "w": 12, "x": 12, "y": 0},
            "id": None,
            "options": {
                "legend": {"displayMode": "table", "placement": "bottom", "calcs": ["mean", "lastNotNull", "max"]},
                "tooltip": {"mode": "single"}
            },
            "pluginVersion": "10.2.2",
            "targets": [
                {
                    "datasource": DATASOURCE_PROMETHEUS,
                    "expr": "antigravity_task_latency_ms",
                    "legendFormat": "Task Latency (ms)",
                    "refId": "A"
                }
            ],
            "title": "⏱️ Latência de Tarefas no Tempo (ms)",
            "type": "timeseries"
        }
    ]

    return row, panels
