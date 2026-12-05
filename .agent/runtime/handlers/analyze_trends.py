import os
import json
from datetime import datetime, timedelta


def execute(cli, step):
    """Analisa tendencias temporais das Runs e do indice para detectar padroes preditivos."""
    cli.log("Iniciando Trend Analysis (Predictive Alerting)...")

    index_path = os.path.join(".antigravity", "memory", "incident-index.json")
    runs_dir = os.path.join(".antigravity", "runs")

    if not os.path.exists(index_path):
        cli.log("Sem base historica para analise de tendencias.")
        return

    # 1. Carregar indice
    with open(index_path, 'r', encoding='utf-8') as f:
        index_data = json.load(f)

    incidents = index_data.get("incidents", [])

    # 2. Agrupar incidentes por componente
    component_freq = {}
    for inc in incidents:
        comp = inc.get("affected_component", "unknown")
        if comp not in component_freq:
            component_freq[comp] = []
        component_freq[comp].append(inc)

    # 3. Detectar componentes com incidentes recorrentes
    cli.log("Analise de Frequencia por Componente:")
    hot_components = []
    for comp, comp_incidents in sorted(component_freq.items(), key=lambda x: -len(x[1])):
        count = len(comp_incidents)
        if count >= 2:
            hot_components.append(comp)
            dates = [i.get("date", "?") for i in comp_incidents]
            causes = list(set(i.get("root_cause_category", "?") for i in comp_incidents))
            cli.log(f"  HOTSPOT: {comp} ({count}x)")
            cli.log(f"    Datas: {', '.join(dates[-5:])}")
            cli.log(f"    Causas: {', '.join(causes)}")

    # 4. Detectar padroes sazonais (mesmo mes, diferentes anos)
    monthly_pattern = {}
    for inc in incidents:
        date_str = inc.get("date", "")
        if date_str and date_str != "unknown":
            try:
                month = date_str[5:7]
                comp = inc.get("affected_component", "unknown")
                key = f"{month}-{comp}"
                if key not in monthly_pattern:
                    monthly_pattern[key] = []
                monthly_pattern[key].append(inc)
            except (IndexError, ValueError):
                pass

    seasonal_alerts = {k: v for k, v in monthly_pattern.items() if len(v) >= 2}
    if seasonal_alerts:
        cli.log("ALERTAS SAZONAIS DETECTADOS:")
        for key, incs in seasonal_alerts.items():
            month, comp = key.split("-", 1)
            years = [i.get("date", "?")[:4] for i in incs]
            cli.log(f"  Mes {month} | {comp} | Anos: {', '.join(years)}")

    # 5. Contagem de runs recentes (atividade operacional)
    if os.path.exists(runs_dir):
        runs = sorted(os.listdir(runs_dir))
        cli.log(f"Total de Runs executadas: {len(runs)}")
        if len(runs) > 3:
            cli.log(f"  Ultimas 3: {', '.join(runs[-3:])}")

    # 6. Resumo executivo
    if hot_components:
        cli.log(f"RESUMO PREDITIVO: {len(hot_components)} componente(s) com padrao de falha recorrente.")
        cli.log(f"  Componentes criticos: {', '.join(hot_components)}")
        cli.log("  RECOMENDACAO: Revisar thresholds de alerta e capacity planning para estes componentes.")
    else:
        cli.log("Nenhum padrao preditivo critico identificado nesta analise.")

    cli.log("Trend Analysis concluida.")
