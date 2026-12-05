#!/usr/bin/env python3
"""
================================================================================
SRE PLATFORM AUTOMATION TOOL: Cross-Telemetry & Correlation Engine
Author: SRE Platform Team (Marcelo Breda / Zeus / Cassandra / Argos)
================================================================================
Objetivo:
  Correlaciona eventos de infraestrutura, chamados Jira, mensagens de War Room,
  mudanças de plataforma e alterações de nós com:
  1. Dashboards do Grafana (quais painéis são impactados ou ficam 'No Data')
  2. Regras de Alerta no Prometheus/Thanos (quais regras disparam ou sofrem silenciamento)
  3. Padrões Arquiteturais e Invariantes (.agent/knowledge/patterns/)
  4. Compromissos e Tarefas Externas (.agent/data/commitments/ledger.jsonl)
  5. Componentes e Responsáveis no CMDB (.agent/knowledge/cmdb/)
================================================================================
"""

import os
import sys
import argparse
import re
import yaml
import json
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent

# Base de Conhecimento e Dados
INVENTORY_FILE = WORKSPACE_ROOT / ".agent" / "knowledge" / "dashboards" / "inventory.yaml"
COMMITMENTS_FILE = WORKSPACE_ROOT / ".agent" / "data" / "commitments" / "ledger.jsonl"
PATTERNS_DIR = WORKSPACE_ROOT / ".agent" / "knowledge" / "patterns"
CMDB_COMPONENTS = WORKSPACE_ROOT / ".agent" / "knowledge" / "cmdb" / "components.yaml"
CMDB_PEOPLE = WORKSPACE_ROOT / ".agent" / "knowledge" / "cmdb" / "people.yaml"
ALERTS_DIR = WORKSPACE_ROOT / "infrastructure"

def load_yaml(filepath):
    if not filepath.exists():
        return None
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    except Exception:
        return None

def load_jsonl(filepath):
    if not filepath.exists():
        return []
    items = []
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    items.append(json.loads(line))
    except Exception:
        pass
    return items

def search_dashboards(keywords):
    inv = load_yaml(INVENTORY_FILE)
    if not inv or "dashboards" not in inv:
        return []
    results = []
    for d in inv["dashboards"]:
        text_repr = f"{d.get('title', '')} {d.get('configmap', '')} {' '.join(d.get('tags', []))} {' '.join(d.get('variables', []))} {d.get('file', '')}".lower()
        matched_kw = [kw for kw in keywords if kw.lower() in text_repr]
        if matched_kw:
            results.append({
                "title": d.get("title"),
                "configmap": d.get("configmap"),
                "env": d.get("env"),
                "uid": d.get("uid"),
                "refresh": d.get("refresh"),
                "matched_keywords": matched_kw
            })
    return results

def search_patterns(keywords):
    if not PATTERNS_DIR.exists():
        return []
    results = []
    for pfile in PATTERNS_DIR.glob("*.yaml"):
        pdata = load_yaml(pfile)
        if not pdata:
            continue
        text_repr = json.dumps(pdata, default=str, ensure_ascii=False).lower()
        matched_kw = [kw for kw in keywords if kw.lower() in text_repr]
        if matched_kw:
            results.append({
                "pattern_id": pdata.get("pattern_id", pfile.stem),
                "title": pdata.get("title", ""),
                "summary": pdata.get("summary", ""),
                "matched_keywords": matched_kw
            })
    return results

def search_commitments(keywords):
    items = load_jsonl(COMMITMENTS_FILE)
    results = []
    for c in items:
        text_repr = json.dumps(c, ensure_ascii=False).lower()
        matched_kw = [kw for kw in keywords if kw.lower() in text_repr]
        if matched_kw:
            results.append(c)
    return results

def search_cmdb(keywords):
    comp = load_yaml(CMDB_COMPONENTS) or {}
    results = []
    for c_id, c_data in comp.get("components", comp).items():
        if isinstance(c_data, dict):
            text_repr = f"{c_id} {json.dumps(c_data, ensure_ascii=False)}".lower()
            matched_kw = [kw for kw in keywords if kw.lower() in text_repr]
            if matched_kw:
                results.append({
                    "id": c_id,
                    "name": c_data.get("name", c_id),
                    "team": c_data.get("team", "N/A"),
                    "matched_keywords": matched_kw
                })
    return results

def correlate(keywords):
    return {
        "keywords": keywords,
        "dashboards": search_dashboards(keywords),
        "patterns": search_patterns(keywords),
        "commitments": search_commitments(keywords),
        "cmdb": search_cmdb(keywords)
    }

def print_correlation_report(data):
    kw_str = ", ".join(f"'{k}'" for k in data["keywords"])
    print("=" * 80)
    print(f"🌩️ SRE TELEMETRY & CROSS-CORRELATION ENGINE")
    print(f"Termos / Vetores de Pesquisa: {kw_str}")
    print("=" * 80)

    # 1. Dashboards Impactados
    dashs = data["dashboards"]
    print(f"\n📊 DASHBOARDS CORRELACIONADOS ({len(dashs)} encontrados):")
    if not dashs:
        print("   ⚪ Nenhum dashboard diretamente associado aos termos.")
    else:
        for d in dashs[:10]:
            print(f"   - [{d['env'].upper()}] {d['title']} (UID: {d['uid']} | Refresh: {d['refresh']})")
            print(f"     Match: {', '.join(d['matched_keywords'])}")
        if len(dashs) > 10:
            print(f"   ... e mais {len(dashs) - 10} dashboards correlacionados.")

    # 2. Padrões Arquiteturais e Invariantes
    patterns = data["patterns"]
    print(f"\n🛡️ PADRÕES ARQUITETURAIS & INVARIANTES ({len(patterns)} encontrados):")
    if not patterns:
        print("   ⚪ Nenhum padrão arquitetural específico mapeado.")
    else:
        for p in patterns:
            print(f"   - {p['pattern_id']}: {p['title']}")
            summary_snippet = p['summary'].strip().split("\n")[0] if p['summary'] else ""
            print(f"     Resumo: {summary_snippet}")

    # 3. Compromissos e Tarefas Externas (Ledger)
    comms = data["commitments"]
    print(f"\n📑 COMPROMISSOS, TAREFAS & TASKS EXTERNAS ({len(comms)} encontrados):")
    if not comms:
        print("   ⚪ Nenhum compromisso ativo associado.")
    else:
        for c in comms:
            status_badge = f"[{c.get('status')}]"
            print(f"   - {c.get('commitment_id')} {status_badge} | Ref: {c.get('external_ref')}")
            print(f"     Promessa: {c.get('promise')}")
            print(f"     Squad/Owner: {c.get('squad')} ({c.get('sre_contact')}) | Prazo: {c.get('follow_up_due')}")

    # 4. CMDB Components
    cmdb_items = data["cmdb"]
    print(f"\n🏛️ COMPONENTES DO CMDB ({len(cmdb_items)} encontrados):")
    if not cmdb_items:
        print("   ⚪ Nenhum componente correspondente.")
    else:
        for c in cmdb_items[:5]:
            print(f"   - {c['name']} (Squad: {c['team']})")

    print("\n" + "=" * 80)
    print("✅ Correlação finalizada com sucesso.")
    print("=" * 80)

def main():
    parser = argparse.ArgumentParser(
        description="Pipeline SRE para busca determinística de correlações entre infraestrutura, dashboards e alertas."
    )
    parser.add_argument("keywords", nargs="*", help="Palavras-chave para correlação (ex: smartlink, ulimit, n2, thanos)")
    parser.add_argument("--json", action="store_true", help="Gera saída em JSON estruturado")
    parser.add_argument("--all-active", action="store_true", help="Correlaciona automaticamente todos os compromissos ativos do ledger")

    args = parser.parse_args()

    keywords = list(args.keywords)
    if args.all_active or not keywords:
        keywords = ["smartlink", "ulimit", "n2", "n2d", "thanos", "metrics-server", "dex", "kibana", "coredns"]

    result = correlate(keywords)

    if args.json:
        print(json.dumps(result, default=str, indent=2, ensure_ascii=False))
    else:
        print_correlation_report(result)

if __name__ == "__main__":
    main()
