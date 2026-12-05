#!/usr/bin/env python3
"""
alertmanager_ingest_client.py - Triador Matinal e Roteador de Canais do Alertmanager
Antigravity OS - SRE Observability Tooling (Tier-0 Safe / Read-Only)

Conecta à API do Alertmanager via port-forward local, analisa alertas ativos e
ocorrências noturnas (off-hours), filtra e categoriza estritamente pelos canais
oficiais da Lab Platform (separados por ambiente PRD, STG, DEV, SVC e GERAL), cruza
com o CMDB para mapear squads e tech leads, e emite o briefing operacional matinal.
"""
import os
import sys
import json
import re
import urllib.request
import urllib.parse
import urllib.error
import argparse
from datetime import datetime, timedelta, timezone

WORKSPACE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

DEFAULT_URLS = [
    "http://localhost:40008",  # Alertmanager PRD (docs/sre-analysis/Roadmap/observability_endpoints.md)
    "http://localhost:9093",   # Alertmanager nativo
    "http://localhost:40009"   # Alertmanager Ops
]

PORTFORWARD_HELP = """
⚠️ NÃO FOI POSSÍVEL CONECTAR AO ALERTMANAGER LOCAL.
Para abrir o túnel seguro de leitura (Read-Only), execute em um terminal:

# Opção 1 (Produção - Alertmanager Principal):
kubectl port-forward svc/alertmanager -n monitoring 40008:9093

# Opção 2 (Alertmanager porta nativa):
kubectl port-forward svc/alertmanager -n monitoring 9093:9093

# Opção 3 (Alertmanager Ops):
kubectl port-forward svc/alertmanager-operated -n monitoring 40009:9093
"""

def detect_live_endpoint(candidate_urls):
    for u in candidate_urls:
        try:
            req = urllib.request.Request(f"{u.rstrip('/')}/api/v2/status", headers={"User-Agent": "Antigravity-AlertClient/1.0"})
            with urllib.request.urlopen(req, timeout=1.5) as resp:
                if resp.status == 200:
                    return u
        except Exception:
            try:
                req2 = urllib.request.Request(f"{u.rstrip('/')}/api/v2/alerts", headers={"User-Agent": "Antigravity-AlertClient/1.0"})
                with urllib.request.urlopen(req2, timeout=1.5) as resp2:
                    if resp2.status == 200:
                        return u
            except Exception:
                continue
    return None

def load_cmdb():
    cmdb = {
        "components": {},
        "teams": {},
        "people": {},
        "channels": {}
    }
    cmdb_dir = os.path.join(WORKSPACE, ".agent", "knowledge", "cmdb")
    if not os.path.exists(cmdb_dir):
        return cmdb

    try:
        import yaml
        comp_file = os.path.join(cmdb_dir, "components.yaml")
        if os.path.exists(comp_file):
            with open(comp_file, 'r', encoding='utf-8') as f:
                cdata = yaml.safe_load(f) or {}
                cmdb["components"] = cdata.get("components", cdata)

        teams_file = os.path.join(cmdb_dir, "teams.yaml")
        if os.path.exists(teams_file):
            with open(teams_file, 'r', encoding='utf-8') as f:
                tdata = yaml.safe_load(f) or {}
                cmdb["teams"] = tdata.get("teams", tdata)

        people_file = os.path.join(cmdb_dir, "people.yaml")
        if os.path.exists(people_file):
            with open(people_file, 'r', encoding='utf-8') as f:
                pdata = yaml.safe_load(f) or {}
                cmdb["people"] = pdata.get("people", pdata)

        ch_file = os.path.join(cmdb_dir, "slack_channels.yaml")
        if os.path.exists(ch_file):
            with open(ch_file, 'r', encoding='utf-8') as f:
                chdata = yaml.safe_load(f) or {}
                cmdb["channels"] = chdata.get("channels", {})
    except Exception:
        pass
    return cmdb

def parse_iso_time(t_str):
    if not t_str or t_str.startswith("0001-01-01"):
        return None
    try:
        clean_str = re.sub(r'\.\d+', '', t_str).replace('Z', '+00:00')
        return datetime.fromisoformat(clean_str)
    except Exception:
        return None

def fetch_alerts(base_url, timeout=15):
    url = f"{base_url.rstrip('/')}/api/v2/alerts"
    req = urllib.request.Request(url, headers={"User-Agent": "Antigravity-AlertClient/1.0", "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            return {"status": "success", "alerts": data}
    except urllib.error.HTTPError as e:
        return {"status": "error", "message": f"HTTP {e.code}"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

def resolve_channel_and_env(labels, cmdb):
    cmdb_channels = cmdb.get("channels", {})
    env_label = (labels.get("lab-app_environment") or labels.get("environment") or labels.get("env") or "").upper()

    # Fallback heurístico via k8s_cluster ou grafana_url se label de ambiente não foi injetado
    if not env_label:
        cluster = (labels.get("k8s_cluster") or labels.get("cluster") or "").lower()
        if "dev" in cluster:
            env_label = "DEV"
        elif "stg" in cluster or "staging" in cluster:
            env_label = "STG"
        elif "prd" in cluster or "prod" in cluster:
            env_label = "PRD"
        elif "svc" in cluster:
            env_label = "SVC"
        else:
            grafana = (labels.get("grafana_url") or "").lower()
            if "grafana.dev." in grafana:
                env_label = "DEV"
            elif "grafana.stg." in grafana:
                env_label = "STG"
            elif "grafana.prd." in grafana:
                env_label = "PRD"

    raw_ch = labels.get("alert_channel") or labels.get("channel") or ""
    if raw_ch in ("<no value>", "dev", "prd", "stg", "svc", ""):
        # Tenta canal privado específico caso o slack_channel seja genérico
        raw_ch = labels.get("lab-app_private_channel") or raw_ch

    if raw_ch and raw_ch != "<no value>":
        if "${SLACK_CHANNEL}" in raw_ch:
            target_env = env_label.lower() if env_label in ("PRD", "STG", "DEV", "SVC") else "dev"
            raw_ch = raw_ch.replace("${SLACK_CHANNEL}", target_env)
        raw_ch = raw_ch.lstrip("#")
        
        if raw_ch in cmdb_channels:
            return raw_ch, cmdb_channels[raw_ch].get("environment", env_label or "DEV")

        # Check suffixes case-insensitively
        raw_ch_lower = raw_ch.lower()
        for e in ("PRD", "STG", "DEV", "SVC"):
            if raw_ch_lower.endswith(f"-{e.lower()}"):
                return raw_ch_lower, e
        if raw_ch_lower in ("general", "platform-message-broker", "lab-platform-sre-ops", "upgrades"):
            return raw_ch_lower, "GERAL"
        
        # Se temos canal definido mas sem sufixo de ambiente
        if env_label:
            return f"{raw_ch_lower}-{env_label.lower()}", env_label

    # Fallback to deduction by component and environment
    comp = (labels.get("lab-app_app") or labels.get("app") or labels.get("service") or "").lower()
    env = env_label if env_label in ("PRD", "STG", "DEV", "SVC") else "DEV"
    
    if "message-broker" in comp or "rabbitmq" in comp:
        deduced = f"message-broker-alerts-{env.lower()}"
    elif "reactive-webhook" in comp:
        deduced = f"webhook-service-alerts-{env.lower()}"
    elif "swiftmessenger" in comp:
        deduced = f"platform-service-swiftmessenger-alerts-{env.lower()}"
    elif any(k in comp for k in ("metric", "thanos", "grafana", "observability")):
        deduced = f"lab-platform-observability-{env.lower()}"
    else:
        deduced = f"lab-app-system-alerts-{env.lower()}"
        
    return deduced, env

def enrich_alert_with_cmdb(labels, cmdb):
    app_name = labels.get("lab-app_app") or labels.get("app") or labels.get("service") or labels.get("component")
    namespace = labels.get("namespace")
    
    match_comp = None
    if app_name and app_name in cmdb["components"]:
        match_comp = cmdb["components"][app_name]
    elif namespace:
        for cname, cinfo in cmdb["components"].items():
            if cinfo.get("namespace") == namespace or cinfo.get("k8s_namespace") == namespace:
                match_comp = cinfo
                break

    team_name = None
    if match_comp:
        team_name = match_comp.get("team") or match_comp.get("squad")

    channel_name, env = resolve_channel_and_env(labels, cmdb)
    team_info = cmdb["teams"].get(team_name, {}) if team_name else {}
    tech_lead = team_info.get("tech_lead") or team_info.get("lead")

    return {
        "app": app_name or namespace or "Plataforma/Core",
        "squad": team_name or "SRE / Framework Core",
        "slack_channel": channel_name,
        "environment": env,
        "tech_lead": tech_lead or "N/D"
    }

def analyze_alerts(raw_alerts, cmdb, since_dt=None, filter_env=None, filter_channel=None):
    now_utc = datetime.now(timezone.utc)
    if not since_dt:
        since_dt = now_utc - timedelta(hours=16)

    categorized = {
        "PRD": {"critical": [], "warning": [], "resolved": []},
        "STG": {"critical": [], "warning": [], "resolved": []},
        "DEV": {"critical": [], "warning": [], "resolved": []},
        "SVC": {"critical": [], "warning": [], "resolved": []},
        "GERAL": {"critical": [], "warning": [], "resolved": []}
    }
    silenced_list = []

    for a in raw_alerts:
        labels = a.get("labels", {})
        annotations = a.get("annotations", {})
        status = a.get("status", {})
        state = status.get("state", "active")
        
        starts_at = parse_iso_time(a.get("startsAt"))
        ends_at = parse_iso_time(a.get("endsAt"))
        
        is_active = (state == "active") and (not ends_at or ends_at > now_utc)
        is_silenced = bool(status.get("silencedBy"))
        
        severity = labels.get("lab-app_severity") or labels.get("severity", "warning").lower()
        cmdb_meta = enrich_alert_with_cmdb(labels, cmdb)
        env = cmdb_meta["environment"]
        ch = cmdb_meta["slack_channel"]

        # Filter by environment or channel if requested
        if filter_env and env != filter_env:
            continue
        if filter_channel and ch != filter_channel:
            continue

        item = {
            "alertname": labels.get("alertname", "UnknownAlert"),
            "severity": severity,
            "environment": env,
            "slack_channel": ch,
            "starts_at": starts_at.strftime("%H:%M") if starts_at else "N/D",
            "ends_at": ends_at.strftime("%H:%M") if ends_at else "N/D",
            "summary": annotations.get("summary") or annotations.get("description", "Sem descrição"),
            "labels": labels,
            "cmdb": cmdb_meta
        }

        if is_silenced:
            silenced_list.append(item)
            continue

        target_bucket = categorized.get(env, categorized["PRD"])
        if is_active:
            if severity in ("critical", "crit", "error", "high"):
                target_bucket["critical"].append(item)
            else:
                target_bucket["warning"].append(item)
        else:
            ref_time = ends_at or starts_at
            if ref_time and ref_time >= since_dt:
                target_bucket["resolved"].append(item)

    total_active = sum(len(b["critical"]) + len(b["warning"]) for b in categorized.values())
    total_resolved = sum(len(b["resolved"]) for b in categorized.values())

    return {
        "since_window": since_dt.strftime("%Y-%m-%d %H:%M UTC"),
        "filter_env": filter_env or "TODOS",
        "filter_channel": filter_channel or "TODOS",
        "total_active": total_active,
        "total_resolved_offhours": total_resolved,
        "total_silenced": len(silenced_list),
        "categorized": categorized,
        "silenced": silenced_list
    }

def save_snapshot(raw_data, report_data):
    snap_dir = os.path.join(WORKSPACE, ".agent", "data", "learning", "telemetry")
    os.makedirs(snap_dir, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = os.path.join(snap_dir, f"alertmanager_morning_snapshot_{ts}.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump({
            "timestamp": datetime.now().isoformat(),
            "report_summary": report_data,
            "raw_alerts_count": len(raw_data)
        }, f, indent=2, ensure_ascii=False)
    return os.path.relpath(filepath, WORKSPACE)

def format_markdown_report(data, snapshot_path=None):
    md = []
    md.append("### 🔔 TRIAGEM MATINAL DO ALERTMANAGER — POR AMBIENTE E CANAL SLACK")
    md.append(f"> **Janela de Coleta:** Desde `{data['since_window']}` | **Ambiente:** `{data['filter_env']}` | **Snapshot:** [`{snapshot_path or 'Memória'}`]({snapshot_path or ''})")
    md.append(f"> **Total Ativos:** `{data['total_active']}` | **Ocorrências Resolvidas no Turno Noturno:** `{data['total_resolved_offhours']}` | **Silenciados:** `{data['total_silenced']}`\n")

    env_badges = {
        "PRD": "🔴 PRODUÇÃO (PRD) — PRIORIDADE MÁXIMA",
        "STG": "🟡 STAGING (STG)",
        "DEV": "🔵 DESENVOLVIMENTO (DEV)",
        "SVC": "🟣 SHARED SERVICES (SVC)",
        "GERAL": "🏛️ CANAIS GERAIS & GOVERNANÇA (GENERAL / OPS / UPGRADES)"
    }

    cat = data["categorized"]
    # Order environments: PRD first, then GERAL, STG, SVC, DEV
    ordered_envs = ["PRD", "GERAL", "STG", "SVC", "DEV"]
    if data["filter_env"] in ordered_envs:
        ordered_envs = [data["filter_env"]]

    has_rendered_any = False
    for env in ordered_envs:
        bucket = cat.get(env, {})
        crit = bucket.get("critical", [])
        warn = bucket.get("warning", [])
        res = bucket.get("resolved", [])

        if not (crit or warn or res):
            continue

        has_rendered_any = True
        md.append(f"#### {env_badges.get(env, env)}")

        # Critical Table
        if crit:
            md.append("##### 🚨 Alertas Críticos Ativos (Ação Imediata)")
            md.append("| Canal Slack | Alerta | Aplicação | Squad / Owner | Início |")
            md.append("| :--- | :--- | :--- | :--- | :---: |")
            for a in crit:
                md.append(f"| `#{a['slack_channel']}` | **`{a['alertname']}`** | `{a['cmdb']['app']}` | `{a['cmdb']['squad']}` | `{a['starts_at']}` |")
            md.append("")

        # Warnings Table
        if warn:
            md.append(f"##### ⚠️ Alertas de Advertência ({len(warn)} ativos)")
            md.append("| Canal Slack | Alerta | Aplicação | Squad | Resumo |")
            md.append("| :--- | :--- | :--- | :--- | :--- |")
            for a in warn[:8]:
                sum_clean = a['summary'].split('\n')[0][:70]
                md.append(f"| `#{a['slack_channel']}` | **`{a['alertname']}`** | `{a['cmdb']['app']}` | `{a['cmdb']['squad']}` | {sum_clean} |")
            if len(warn) > 8:
                md.append(f"> *... mais {len(warn) - 8} alertas de advertência omitidos no ambiente {env}.*")
            md.append("")

        # Off-hours resolved
        if res:
            md.append(f"##### 🌙 Ocorrências Noturnas Resolvidas ({len(res)} eventos)")
            md.append("| Canal Slack | Alerta | Aplicação | Duração / Horários | Squad |")
            md.append("| :--- | :--- | :--- | :---: | :--- |")
            for a in res[:6]:
                md.append(f"| `#{a['slack_channel']}` | **`{a['alertname']}`** | `{a['cmdb']['app']}` | `{a['starts_at']} ➔ {a['ends_at']}` | `{a['cmdb']['squad']}` |")
            if len(res) > 6:
                md.append(f"> *... mais {len(res) - 6} ocorrências noturnas catalogadas no ambiente {env}.*")
            md.append("")

    if not has_rendered_any:
        md.append("✅ **Nenhum alerta ativo ou ocorrência noturna encontrada para os filtros aplicados.**\n")

    md.append("#### 🎯 DIRETRIZES OPERACIONAIS SRE")
    md.append("1. **Ambiente PRD:** Prioridade absoluta de contenção caso haja alertas em `lab-app-system-alerts-prd` ou `alerts-critical-prd`.")
    md.append("2. **Canal `#general`:** Acompanhar comunicados corporativos, instatus e janelas globais de manutenção da Lab.")
    md.append("3. **Canal `#upgrades`:** Alinhar pré-requisitos para a janela de atualização do Kubernetes 1.33 de sábado.")
    md.append("4. **Contatos de Squads:** Utilize os canais do Slack indicados na tabela para acionar diretamente os tech leads.")

    return "\n".join(md)

def main():
    parser = argparse.ArgumentParser(description="Triador Matinal Read-Only do Alertmanager segmentado por Canais do Slack")
    parser.add_argument("--url", default=None, help="URL base do Alertmanager (ex: http://localhost:40008)")
    parser.add_argument("--env", choices=["PRD", "STG", "DEV", "SVC", "GERAL"], help="Filtra por ambiente específico")
    parser.add_argument("--channel", help="Filtra por um canal específico do Slack (ex: lab-app-system-alerts-prd)")
    parser.add_argument("--since-hours", type=float, default=16.0, help="Horas retroativas para analisar eventos (padrão: 16h)")
    parser.add_argument("--json", action="store_true", help="Retorna saída em JSON estruturado")
    parser.add_argument("--timeout", type=int, default=15, help="Timeout da requisição em segundos")

    args = parser.parse_args()

    am_url = args.url or os.environ.get("ALERTMANAGER_URL")
    if not am_url:
        am_url = detect_live_endpoint(DEFAULT_URLS)

    if not am_url:
        print(PORTFORWARD_HELP, file=sys.stderr)
        if args.json:
            print(json.dumps({"error": "connection_refused", "message": "Nenhum endpoint Alertmanager acessível", "help": PORTFORWARD_HELP}))
        sys.exit(2)

    cmdb = load_cmdb()
    res = fetch_alerts(am_url, timeout=args.timeout)
    if res.get("status") != "success":
        print(f"❌ Erro ao consultar Alertmanager: {res.get('message')}", file=sys.stderr)
        sys.exit(1)

    raw_alerts = res.get("alerts", [])
    since_dt = datetime.now(timezone.utc) - timedelta(hours=args.since_hours)
    analysis = analyze_alerts(raw_alerts, cmdb, since_dt=since_dt, filter_env=args.env, filter_channel=args.channel)
    
    snapshot_file = save_snapshot(raw_alerts, analysis)

    if args.json:
        analysis["snapshot_file"] = snapshot_file
        print(json.dumps(analysis, indent=2, ensure_ascii=False))
    else:
        print(format_markdown_report(analysis, snapshot_file))

if __name__ == '__main__':
    main()
