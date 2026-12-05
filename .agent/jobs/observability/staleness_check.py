#!/usr/bin/env python3
"""Alerta se topology/inventory.json tiver mais de 7 dias."""
import os
from datetime import datetime, timezone

TOPOLOGY = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "topology", "inventory.json"
)

if not os.path.exists(TOPOLOGY):
    print("⚠️ STALENESS: topology/inventory.json não encontrado.")
    exit(1)

age_days = (datetime.now(timezone.utc).timestamp() - os.path.getmtime(TOPOLOGY)) / 86400
threshold = 7

if age_days > threshold:
    print(f"🔴 STALENESS ALERT: inventory.json tem {age_days:.0f} dias (limite: {threshold}d).")
    print("   Solicite dump ao operador: kubectl get hpa,deployment,svc,ingress -A -o json > .agent/topology/inventory.json")
else:
    print(f"✅ Topologia fresca: {age_days:.1f} dias.")
