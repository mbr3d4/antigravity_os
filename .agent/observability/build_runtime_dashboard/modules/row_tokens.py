"""
row_tokens.py - ROW 3: Token Metrology & Burn Rate
"""

from .base import DATASOURCE_PROMETHEUS, true, false, null

def get_row_tokens():
    row = {
        "collapsed": false,
        "gridPos": {"h": 1, "w": 24, "x": 0, "y": 0},
        "id": None,
        "title": "📊 Token Metrology & Burn Rate",
        "type": "row"
    }

    panels = [
        {
            "datasource": DATASOURCE_PROMETHEUS,
            "fieldConfig": {
                "defaults": {
                    "custom": {
                        "drawStyle": "line",
                        "fillOpacity": 20,
                        "gradientMode": "opacity",
                        "lineInterpolation": "smooth",
                        "lineWidth": 2
                    },
                    "unit": "short"
                }
            },
            "gridPos": {"h": 7, "w": 12, "x": 0, "y": 0},
            "id": None,
            "options": {
                "legend": {"displayMode": "table", "placement": "bottom", "calcs": ["mean", "lastNotNull", "max"]},
                "tooltip": {"mode": "multi", "sort": "desc"}
            },
            "pluginVersion": "10.2.2",
            "targets": [
                {
                    "datasource": DATASOURCE_PROMETHEUS,
                    "expr": "rate(antigravity_tokens_total{direction=\"input\"}[$__rate_interval]) or rate(antigravity_tokens_input_total[$__rate_interval])",
                    "legendFormat": "Input Rate (tokens/s)",
                    "refId": "A"
                },
                {
                    "datasource": DATASOURCE_PROMETHEUS,
                    "expr": "rate(antigravity_tokens_total{direction=\"output\"}[$__rate_interval]) or rate(antigravity_tokens_output_total[$__rate_interval])",
                    "legendFormat": "Output Rate (tokens/s)",
                    "refId": "B"
                }
            ],
            "title": "📈 Token Burn Rate (tokens/s no tempo)",
            "type": "timeseries"
        },
        {
            "datasource": DATASOURCE_PROMETHEUS,
            "fieldConfig": {
                "defaults": {
                    "custom": {
                        "drawStyle": "bars",
                        "fillOpacity": 80,
                        "gradientMode": "none",
                        "lineWidth": 1
                    },
                    "unit": "short"
                }
            },
            "gridPos": {"h": 7, "w": 12, "x": 12, "y": 0},
            "id": None,
            "options": {
                "legend": {"displayMode": "table", "placement": "bottom", "calcs": ["lastNotNull", "max"]},
                "tooltip": {"mode": "multi", "sort": "desc"}
            },
            "pluginVersion": "10.2.2",
            "targets": [
                {
                    "datasource": DATASOURCE_PROMETHEUS,
                    "expr": "increase(antigravity_tokens_total{direction=\"input\"}[$__range]) or increase(antigravity_tokens_input_total[$__range])",
                    "legendFormat": "Input Tokens (Janela)",
                    "refId": "A"
                },
                {
                    "datasource": DATASOURCE_PROMETHEUS,
                    "expr": "increase(antigravity_tokens_total{direction=\"output\"}[$__range]) or increase(antigravity_tokens_output_total[$__range])",
                    "legendFormat": "Output Tokens (Janela)",
                    "refId": "B"
                }
            ],
            "title": "📊 Tokens Consumidos na Janela (Input vs Output)",
            "type": "timeseries"
        }
    ]

    return row, panels
