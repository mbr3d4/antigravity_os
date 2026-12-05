"""
row_orchestration.py - ROW 4: Agent Orchestration & Tool Drill-Down
"""

from .base import DATASOURCE_PROMETHEUS, true, false, null

def get_row_orchestration():
    row = {
        "collapsed": false,
        "gridPos": {"h": 1, "w": 24, "x": 0, "y": 0},
        "id": None,
        "title": "🛠️ Agent Orchestration & Tool Drill-Down",
        "type": "row"
    }

    panels = [
        {
            "datasource": DATASOURCE_PROMETHEUS,
            "fieldConfig": {
                "defaults": {
                    "color": {"mode": "palette-classic"}
                }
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
                    "expr": "antigravity_agent_invocations_total",
                    "legendFormat": "{{agent}}",
                    "refId": "A"
                }
            ],
            "title": "📊 Specialist Mix (Invocação de Agentes)",
            "type": "bargauge"
        },
        {
            "datasource": DATASOURCE_PROMETHEUS,
            "fieldConfig": {
                "defaults": {
                    "color": {"mode": "palette-classic"}
                }
            },
            "gridPos": {"h": 7, "w": 12, "x": 12, "y": 0},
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
                    "expr": "antigravity_tool_calls_total",
                    "legendFormat": "{{tool}} ({{status}})",
                    "refId": "A"
                }
            ],
            "title": "🛠️ Tool Calls: Volume & Status por Ferramenta",
            "type": "bargauge"
        }
    ]

    return row, panels
