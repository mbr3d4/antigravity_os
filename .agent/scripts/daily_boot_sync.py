#!/usr/bin/env python3
"""
daily_boot_sync.py - Pipeline de Sincronização Cognitiva e Handover Diário
Antigravity OS - Zeus Bootloader Assistant

Varre o cofre Obsidian, active runs, learning store e CMDB para compor
o estado operacional consolidado do dia anterior para o bootloader.
"""
import os
import re
import json
import glob
from datetime import datetime, date

WORKSPACE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

def get_latest_journal():
    pattern = os.path.join(WORKSPACE, 'docs', 'journal', '*', '*', '*.md')
    files = glob.glob(pattern)
    if not files:
        return None, None
    # Sort by date extracted from filename YYYY-MM-DD.md
    dated_files = []
    for f in files:
        basename = os.path.basename(f)
        m = re.match(r'(\d{4}-\d{2}-\d{2})\.md$', basename)
        if m:
            dated_files.append((m.group(1), f))
    if not dated_files:
        return None, None
    dated_files.sort(key=lambda x: x[0], reverse=True)
    return dated_files[0]

def parse_journal_content(filepath):
    if not filepath or not os.path.exists(filepath):
        return {}
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    data = {
        'summary': '',
        'focus': [],
        'pending': [],
        'next_steps': [],
        'learnings': []
    }

    # Extract summary
    m_summary = re.search(r'>\s*\[!summary\][^\n]*\n((?:>\s*[^\n]*\n?)+)', content)
    if m_summary:
        raw_lines = m_summary.group(1).splitlines()
        clean = [re.sub(r'^>\s*', '', line).strip() for line in raw_lines]
        data['summary'] = ' '.join(clean).strip()

    # Extract pending
    m_pending = re.search(r'##\s*📥\s*Pendências Ativas\s*\n(.*?)(?=\n##|\Z)', content, re.DOTALL)
    is_foco = False
    if not m_pending:
        m_pending = re.search(r'##\s*🎯\s*Foco do Dia\s*\n(.*?)(?=\n##|\Z)', content, re.DOTALL)
        is_foco = True

    if m_pending:
        table_text = m_pending.group(1).strip()
        lines = [l.strip() for l in table_text.splitlines() if l.strip().startswith('|')]
        for line in lines:
            if ':-' in line or line.startswith('| Prioridade') or line.startswith('| :---'):
                continue
            cols = [c.strip() for c in line.strip('|').split('|')]
            if len(cols) >= 3:
                status = cols[3] if len(cols) > 3 else ''
                if is_foco and '✅' in status:
                    continue
                data['pending'].append({
                    'priority': cols[0],
                    'item': cols[1],
                    'owner': cols[2] if len(cols) > 2 else '',
                    'status': status
                })

    # Extract next steps
    m_next = re.search(r'##\s*➡️\s*Próximo Ponto de Continuidade\s*\n(.*?)(?=\n##|\Z)', content, re.DOTALL)
    if m_next:
        lines = [l.strip() for l in m_next.group(1).strip().splitlines() if l.strip()]
        for l in lines:
            cleaned = re.sub(r'^\d+\.\s*', '', l)
            data['next_steps'].append(cleaned)

    # Extract learnings
    m_learn = re.search(r'##\s*🧠\s*Aprendizados do Dia\s*\n(.*?)(?=\n##|\Z)', content, re.DOTALL)
    if m_learn:
        lines = [l.strip() for l in m_learn.group(1).strip().splitlines() if l.strip().startswith('-')]
        for l in lines:
            cleaned = re.sub(r'^-\s*', '', l)
            data['learnings'].append(cleaned)

    return data

def get_active_runs():
    runs_dir = os.path.join(WORKSPACE, 'runs')
    if not os.path.exists(runs_dir):
        return []
    active = []
    for item in sorted(os.listdir(runs_dir)):
        item_path = os.path.join(runs_dir, item)
        if os.path.isdir(item_path):
            case_json = os.path.join(item_path, 'case.json')
            if os.path.exists(case_json):
                try:
                    with open(case_json, 'r', encoding='utf-8') as f:
                        cdata = json.load(f)
                    active.append({
                        'id': cdata.get('incident_id', item),
                        'title': cdata.get('title', item),
                        'status': cdata.get('status', 'OPEN'),
                        'rca': cdata.get('rca_level', 'UNKNOWN'),
                        'path': f"runs/{item}"
                    })
                except Exception:
                    active.append({'id': item, 'title': item, 'status': 'OPEN', 'rca': 'UNKNOWN', 'path': f"runs/{item}"})
            else:
                active.append({'id': item, 'title': item, 'status': 'INVESTIGATING', 'rca': 'N/A', 'path': f"runs/{item}"})
    return active

def get_recent_experiences(limit=3):
    exp_file = os.path.join(WORKSPACE, '.agent', 'data', 'learning', 'experiences.jsonl')
    if not os.path.exists(exp_file):
        return []
    items = []
    with open(exp_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    items.append(json.loads(line))
                except Exception:
                    pass
    return items[-limit:]

def probe_tunnel_status():
    import socket
    def is_listening(port):
        try:
            s = socket.create_connection(('localhost', port), timeout=0.15)
            s.close()
            return True
        except Exception:
            return False

    prom_online = is_listening(40005) or is_listening(40006) or is_listening(40007)
    am_online = is_listening(40008) or is_listening(40009)
    telemetry_online = is_listening(43000) or is_listening(49090)
    return {
        "prometheus": prom_online,
        "alertmanager": am_online,
        "telemetry_lab": telemetry_online
    }

def run_sync():
    latest_date, journal_path = get_latest_journal()
    journal_data = parse_journal_content(journal_path) if journal_path else {}
    runs = get_active_runs()
    experiences = get_recent_experiences(3)
    tunnels = probe_tunnel_status()

    output = {
        'sync_timestamp': datetime.now().isoformat(),
        'previous_journal_date': latest_date,
        'journal_file': os.path.relpath(journal_path, WORKSPACE) if journal_path else None,
        'summary': journal_data.get('summary', 'Nenhum resumo encontrado.'),
        'pending': journal_data.get('pending', []),
        'next_steps': journal_data.get('next_steps', []),
        'learnings': journal_data.get('learnings', []),
        'active_runs': runs,
        'recent_experiences': experiences,
        'tunnels': tunnels
    }
    return output

def format_boot_markdown(data):
    md = []
    md.append(f"### 🔄 HANDOVER OPERACIONAL — DIA ANTERIOR ({data.get('previous_journal_date', 'N/D')})")
    md.append(f"> **Último Diário:** [`{data.get('journal_file', '')}`]({data.get('journal_file', '')})")
    md.append(f"> {data.get('summary', '')}\n")

    if data.get('pending'):
        md.append("#### 📥 Pendências Prioritárias Herdadas")
        md.append("| Prioridade | Pendência / Tarefa | Responsável | Status |")
        md.append("| :---: | :--- | :--- | :---: |")
        for p in data['pending']:
            md.append(f"| {p.get('priority')} | {p.get('item')} | {p.get('owner')} | {p.get('status')} |")
        md.append("")

    if data.get('next_steps'):
        md.append("#### ➡️ Próximos Pontos de Continuidade Imediata")
        for idx, step in enumerate(data['next_steps'], 1):
            md.append(f"{idx}. {step}")
        md.append("")

    if data.get('active_runs'):
        md.append("#### 🚨 Casos e Incidentes em Aberto (`runs/`)")
        for r in data['active_runs']:
            md.append(f"- **{r['id']}**: {r['title']} `[{r['status']}]` (RCA: `{r['rca']}`)")
        md.append("")

    tunnels = data.get('tunnels', {})
    prom_status = "`[ 🟢 CONECTADO ]`" if tunnels.get("prometheus") else "`[ ⚪ AGUARDANDO TÚNEL ]`"
    am_status = "`[ 🟢 CONECTADO ]`" if tunnels.get("alertmanager") else "`[ ⚪ AGUARDANDO TÚNEL ]`"
    telemetry_status = "`[ 🟢 ATIVO (PORTA 43000) ]`" if tunnels.get("telemetry_lab") else "`[ ⚪ STANDBY / DESLIGADO ]`"

    md.append("#### 📡 Túneis Locais de Telemetria (Port-Forward)")
    md.append(f"- **Thanos / Prometheus (TSDB Global & Histórico):** {prom_status}")
    md.append(f"- **Alertmanager (Alertas):** {am_status}")
    md.append(f"- **Stack Local de Observabilidade:** {telemetry_status}\n")

    if not (tunnels.get("prometheus") and tunnels.get("alertmanager")):
        md.append("> [!TIP]")
        md.append("> **Para triagem matinal automática via API (Read-Only), abra em outro terminal:**")
        if not tunnels.get("am_online"):
            md.append("> `kubectl port-forward svc/alertmanager -n monitoring 40008:9093` *(Alertmanager PRD)*")
        if not tunnels.get("prom_online"):
            md.append("> `kubectl port-forward -n thanos svc/thanos-query-frontend 40005:9090` *(Thanos Query DEV)*")
            md.append("> `kubectl port-forward -n monitoring svc/thanos-query-frontend 40005:9090` *(Thanos Query PRD - TSDB Global & 30d Histórico)*")
        md.append("")

    if not tunnels.get("telemetry_lab"):
        md.append("> [!TIP]")
        md.append("> **Metrologia & Telemetria do Agent Runtime:** Deseja mensurar a qualidade cognitiva, tokens e evidências dos agentes hoje? Diga: **\"Zeus, levante a telemetria\"** para iniciar Prometheus (`:49090`), Grafana (`:43000`) e OTel (`:44317`) em modo isolado.")
        md.append("")
    else:
        md.append("> [!TIP]")
        md.append("> **Telemetria de Agentes Ativa:** Acesse o painel em [Grafana Lab](http://localhost:43000/d/antigravity-agent-runtime-v1). Para liberar recursos ao fim da jornada: **\"Zeus, desligue a telemetria\"**.")
        md.append("")

    return "\n".join(md)

if __name__ == '__main__':
    data = run_sync()
    if '--json' in os.sys.argv:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print(format_boot_markdown(data))

