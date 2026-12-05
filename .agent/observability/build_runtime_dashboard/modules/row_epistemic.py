"""
row_epistemic.py - ROW 2: Cognitive & Epistemic Golden Signals
"""

from .base import DATASOURCE_PROMETHEUS, true, false, null

def get_row_epistemic():
    row = {
        "collapsed": false,
        "gridPos": {"h": 1, "w": 24, "x": 0, "y": 0},
        "id": None,
        "title": "🧠 Cognitive & Epistemic Golden Signals",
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
                            {"color": "orange", "value": 70},
                            {"color": "green", "value": 90}
                        ]
                    },
                    "unit": "percent"
                }
            },
            "gridPos": {"h": 4, "w": 4, "x": 0, "y": 0},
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
                    "expr": "antigravity_context_reduction_pct",
                    "refId": "A"
                }
            ],
            "title": "Context Reduction",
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
                            {"color": "yellow", "value": 80},
                            {"color": "green", "value": 95}
                        ]
                    },
                    "unit": "percent"
                }
            },
            "gridPos": {"h": 4, "w": 4, "x": 4, "y": 0},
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
                    "expr": "antigravity_evidence_coverage_pct",
                    "refId": "A"
                }
            ],
            "title": "Evidence Coverage",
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
                            {"color": "green", "value": 1.0}
                        ]
                    },
                    "unit": "percentunit"
                }
            },
            "gridPos": {"h": 4, "w": 4, "x": 8, "y": 0},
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
                    "expr": "antigravity_ivp_verification_rate",
                    "refId": "A"
                }
            ],
            "title": "IVP Verification (Aletheia)",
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
            "gridPos": {"h": 4, "w": 4, "x": 12, "y": 0},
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
                    "expr": "antigravity_contradictions_total",
                    "refId": "A"
                }
            ],
            "title": "Contradições (DPO)",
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
                            {"color": "blue", "value": null},
                            {"color": "orange", "value": 5},
                            {"color": "red", "value": 10}
                        ]
                    }
                }
            },
            "gridPos": {"h": 4, "w": 4, "x": 16, "y": 0},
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
                    "expr": "antigravity_human_escalations_total",
                    "refId": "A"
                }
            ],
            "title": "Human Escalations (Tier-0)",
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
            "gridPos": {"h": 4, "w": 4, "x": 20, "y": 0},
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
                    "expr": "antigravity_epistemic_gaps_active",
                    "refId": "A"
                }
            ],
            "title": "Dark Matter Active Gaps",
            "type": "stat"
        }
    ]

    return row, panels
