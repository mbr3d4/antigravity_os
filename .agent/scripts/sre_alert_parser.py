#!/usr/bin/env python3
"""
sre_alert_parser.py - Parser e Digest de Alertas Slack da Lab Platform
Antigravity OS - SRE Observability Tooling (Economia de Tokens >98%)

Processa despejos brutos de texto de canais do Slack (Alertmanager, Datadog ou Geral),
identifica o canal de origem entre os 18 canais prioritários da Lab Platform,
separa por ambiente (PRD, STG, DEV, SVC, GERAL) e gera matrizes compactas
para ingestão cognitiva sem inchar o contexto do LLM.
"""
import sys
import os
import re
import json
from collections import defaultdict, Counter
from datetime import datetime

WORKSPACE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

# 18 Canais Prioritários Oficiais da Lab Platform
KNOWN_CHANNELS = {
    # PRD
    "lab-app-system-alerts-prd": {"env": "PRD", "type": "system_alerts"},
    "message-broker-alerts-prd": {"env": "PRD", "type": "rabbitmq_alerts"},
    "lab-platform-observability-prd": {"env": "PRD", "type": "observability_alerts"},
    "alerts-critical-prd": {"env": "PRD", "type": "critical_alerts"},
    "webhook-service-alerts-prd": {"env": "PRD", "type": "webhook_alerts"},
    
    # STG
    "lab-app-system-alerts-stg": {"env": "STG", "type": "system_alerts"},
    "message-broker-alerts-stg": {"env": "STG", "type": "rabbitmq_alerts"},
    "lab-platform-observability-stg": {"env": "STG", "type": "observability_alerts"},
    "webhook-service-alerts-stg": {"env": "STG", "type": "webhook_alerts"},
    "platform-service-swiftmessenger-alerts-stg": {"env": "STG", "type": "swiftmessenger_alerts"},

    # DEV
    "lab-app-system-alerts-dev": {"env": "DEV", "type": "system_alerts"},
    "message-broker-alerts-dev": {"env": "DEV", "type": "rabbitmq_alerts"},
    "alerts-critical-dev": {"env": "DEV", "type": "critical_alerts"},

    # SVC
    "lab-app-system-alerts-svc": {"env": "SVC", "type": "system_alerts"},

    # GERAL / GOVERNANÇA / COMUNICAÇÃO Lab
    "general": {"env": "GERAL", "type": "broadcast_communication"},
    "platform-message-broker": {"env": "GERAL", "type": "governance"},
    "lab-platform-sre-ops": {"env": "GERAL", "type": "sre_operations"},
    "upgrades": {"env": "GERAL", "type": "platform_upgrades"}
}

def detect_channel(text, explicit_channel=None):
    if explicit_channel:
        clean = explicit_channel.lstrip('#').strip()
        if clean in KNOWN_CHANNELS:
            return clean, KNOWN_CHANNELS[clean]["env"]
        # Match suffix
        for env in ("PRD", "STG", "DEV", "SVC"):
            if clean.endswith(f"-{env.lower()}"):
                return clean, env
        return clean, "OUTROS"

    # Search in text for channel names
    for ch_name, meta in KNOWN_CHANNELS.items():
        if re.search(rf'\b{re.escape(ch_name)}\b', text, re.IGNORECASE):
            return ch_name, meta["env"]

    # Deduce from text patterns
    if "message-broker" in text or "rabbit@" in text or "vhost" in text:
        if "stg" in text.lower():
            return "message-broker-alerts-stg", "STG"
        elif "dev" in text.lower():
            return "message-broker-alerts-dev", "DEV"
        return "message-broker-alerts-prd", "PRD"

    if "instatus" in text.lower() or "manutenção" in text.lower() or "janela" in text.lower() or "comunicado" in text.lower():
        return "general", "GERAL"

    return "lab-app-system-alerts-prd", "PRD"

def parse_general_channel(text):
    """Extrai comunicados, avisos de instatus, incidentes corporativos e manutenções do canal #general."""
    lines = text.splitlines()
    notices = []
    
    current_notice = []
    author = None
    time_str = None
    
    author_re = re.compile(r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+),\s*(\d{1,2}\s+de\s+[a-z]+|\d{1,2}:\d{2}|\[\d{1,2}h\d{2}\])')
    
    for line in lines:
        m = author_re.match(line)
        if m:
            if current_notice:
                notices.append({"author": author or "Lab", "time": time_str or "N/D", "content": "\n".join(current_notice).strip()})
                current_notice = []
            author = m.group(1)
            time_str = m.group(2)
            continue
        current_notice.append(line)
        
    if current_notice:
        notices.append({"author": author or "Lab", "time": time_str or "N/D", "content": "\n".join(current_notice).strip()})

    # Classify notices
    classified = []
    for n in notices:
        c = n["content"]
        cat = "ℹ️ COMUNICADO GERAL"
        if re.search(r'instatus|statuspage|fora do ar|indisponibilidade|degradação', c, re.IGNORECASE):
            cat = "🚨 INSTATUS / INDISPONIBILIDADE"
        elif re.search(r'manutenção|janela|upgrade|atualização|parada programada', c, re.IGNORECASE):
            cat = "🛠️ MANUTENÇÃO PROGRAMADA"
        elif re.search(r'incidente|chamado|p1|p0|urgente', c, re.IGNORECASE):
            cat = "🔥 INCIDENTE CORPORATIVO"
        elif re.search(r'gcp|google cloud|aws|cloudamqp|provedor', c, re.IGNORECASE):
            cat = "☁️ PROVEDOR CLOUD"
            
        first_line = c.splitlines()[0] if c.splitlines() else "Sem conteúdo"
        classified.append({
            "category": cat,
            "author": n["author"],
            "time": n["time"],
            "summary": first_line[:120],
            "full_content": c
        })
    return classified

def parse_alert_dump(text, explicit_channel=None):
    channel, env = detect_channel(text, explicit_channel)
    
    if channel == "general":
        notices = parse_general_channel(text)
        return {
            "mode": "general_broadcast",
            "channel": "general",
            "environment": "GERAL",
            "total_notices": len(notices),
            "notices": notices
        }

    events = []
    lines = text.splitlines()
    
    current_time = None
    firing_re = re.compile(r'\[?\\?\[FIRING(?::\d+)?\\?\]\s*([A-Za-z0-9_\-]+)', re.IGNORECASE)
    resolved_re = re.compile(r'\[?\\?\[RESOLVED\\?\]\s*([A-Za-z0-9_\-]+)', re.IGNORECASE)
    time_re = re.compile(r'(?:Alertmanager\s+)?\[?(\d{1,2}h\d{0,2})\]?')
    vhost_re = re.compile(r'vhost\s+[\'"]?([A-Za-z0-9_\-]+)[\'"]?', re.IGNORECASE)
    queue_re = re.compile(r'fila\s+[\'"]?([A-Za-z0-9_\-\.]+)[\'"]?', re.IGNORECASE)

    for line in lines:
        m_time = time_re.search(line)
        if m_time:
            current_time = m_time.group(1)
            
        m_f = firing_re.search(line)
        if m_f:
            events.append({
                'type': 'FIRING',
                'alert': m_f.group(1),
                'time': current_time or 'N/A',
                'raw_line': line.strip()
            })
            continue
            
        m_r = resolved_re.search(line)
        if m_r:
            events.append({
                'type': 'RESOLVED',
                'alert': m_r.group(1),
                'time': current_time or 'N/A',
                'raw_line': line.strip()
            })
            continue

        if '[Warn:' in line or '[Triggered:' in line:
            events.append({'type': 'FIRING', 'alert': 'Datadog_Alert', 'time': current_time or 'N/A', 'raw_line': line.strip()})
        elif '[Recovered:' in line:
            events.append({'type': 'RESOLVED', 'alert': 'Datadog_Alert', 'time': current_time or 'N/A', 'raw_line': line.strip()})

    stats = defaultdict(lambda: {'firing': 0, 'resolved': 0, 'samples': []})
    for e in events:
        name = e['alert']
        if e['type'] == 'FIRING':
            stats[name]['firing'] += 1
        else:
            stats[name]['resolved'] += 1
        if len(stats[name]['samples']) < 3:
            stats[name]['samples'].append(f"{e['time']} ({e['type']})")

    vhosts = Counter(vhost_re.findall(text))
    queues = Counter(queue_re.findall(text))

    return {
        "mode": "alerts_digest",
        "channel": channel,
        "environment": env,
        "total_events": len(events),
        "total_firing": sum(s['firing'] for s in stats.values()),
        "total_resolved": sum(s['resolved'] for s in stats.values()),
        "stats": dict(stats),
        "top_vhosts": dict(vhosts.most_common(5)),
        "top_queues": dict(queues.most_common(5))
    }

def format_report_markdown(data):
    md = []
    env = data.get("environment", "PRD")
    ch = data.get("channel", "N/D")

    env_badges = {
        "PRD": "[ 🔴 PRODUÇÃO - PRD ]",
        "STG": "[ 🟡 STAGING - STG ]",
        "DEV": "[ 🔵 DESENVOLVIMENTO - DEV ]",
        "SVC": "[ 🟣 SHARED SERVICES - SVC ]",
        "GERAL": "[ 🏛️ COMUNICAÇÃO GLOBAL - GERAL ]"
    }

    badge = env_badges.get(env, f"[ {env} ]")

    if data.get("mode") == "general_broadcast":
        md.append(f"### 📢 COMUNICADOS GERAIS & INSTATUS — CANAL `#{ch}` {badge}")
        md.append(f"> **Total de Mensagens Analisadas:** `{data['total_notices']}`\n")
        md.append("| Categoria | Emissor | Horário / Data | Resumo do Comunicado |")
        md.append("| :--- | :--- | :---: | :--- |")
        for n in data["notices"]:
            md.append(f"| **{n['category']}** | `{n['author']}` | `{n['time']}` | {n['summary']} |")
        md.append("")
        md.append("#### 💡 Impacto para a Operação SRE")
        md.append("- Verificar se as manutenções corporativas afetam links de VPN, instatus de cloud (GCP) ou deploys em andamento.")
        return "\n".join(md)

    # Alerts Digest Mode
    md.append(f"### 📊 SRE ALERT DIGEST — CANAL `#{ch}` {badge}")
    md.append(f"> **Total Eventos:** `{data['total_events']}` | **Disparos (FIRING):** `{data['total_firing']}` | **Resoluções (RESOLVED):** `{data['total_resolved']}`\n")
    
    md.append("| Alerta | Disparos (FIRING) | Resoluções (RESOLVED) | Exemplos de Timestamps |")
    md.append("| :--- | :---: | :---: | :--- |")
    
    for alert, s in sorted(data['stats'].items(), key=lambda x: x[1]['firing'], reverse=True):
        samples_str = ", ".join(s['samples'])
        md.append(f"| **`{alert}`** | {s['firing']} | {s['resolved']} | {samples_str} |")
    md.append("")

    if data.get('top_vhosts'):
        md.append("#### 🎯 VHosts Ofensores Identificados")
        for vh, count in data['top_vhosts'].items():
            md.append(f"- **VHost `{vh}`**: {count} ocorrências no log")
        md.append("")

    if data.get('top_queues'):
        md.append("#### 🎯 Filas Ofensoras Identificadas")
        for q, count in data['top_queues'].items():
            md.append(f"- **Fila `{q}`**: {count} ocorrências no log")
        md.append("")

    return "\n".join(md)

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description="Parser e Digest de Alertas Slack Lab Platform")
    parser.add_argument("file", nargs="?", help="Arquivo contendo o dump do Slack (ou lê do stdin)")
    parser.add_argument("--channel", help="Força a identificação do canal (ex: lab-app-system-alerts-prd, general)")
    parser.add_argument("--json", action="store_true", help="Retorna saída em JSON estruturado")

    args = parser.parse_args()

    if args.file and os.path.exists(args.file):
        with open(args.file, 'r', encoding='utf-8') as f:
            text = f.read()
    else:
        text = sys.stdin.read()

    data = parse_alert_dump(text, explicit_channel=args.channel)

    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print(format_report_markdown(data))
