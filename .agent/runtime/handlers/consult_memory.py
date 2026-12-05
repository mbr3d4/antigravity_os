import os
import json


def execute(cli, step):
    """Consulta a memória de incidentes passados para enriquecer o diagnóstico atual."""
    cli.log("Consultando Memoria de Longo Prazo (Closed-Loop Learning)...")

    index_path = os.path.join(".antigravity", "memory", "incident-index.json")
    patterns_path = os.path.join(".antigravity", "memory", "pattern-signatures.json")

    if not os.path.exists(index_path):
        cli.log("ALERTA: Nenhum indice de incidentes encontrado. Operando sem memoria historica.")
        return

    # 1. Carregar banco de memoria
    with open(index_path, 'r', encoding='utf-8') as f:
        index_data = json.load(f)

    with open(patterns_path, 'r', encoding='utf-8') as f:
        patterns_data = json.load(f)

    incidents = index_data.get("incidents", [])
    patterns = patterns_data.get("patterns", [])
    cli.log(f"Base de memoria carregada: {len(incidents)} incidentes | {len(patterns)} padroes.")

    # 2. Extrair contexto do alerta atual (do step ou do context.json)
    alert_component = step.get("alert_component", "")
    alert_symptoms = step.get("alert_symptoms", [])
    alert_environment = step.get("alert_environment", "")

    # 3. Buscar incidentes similares por componente
    matches_by_component = [
        inc for inc in incidents
        if alert_component and alert_component.lower() in inc.get("affected_component", "").lower()
    ]

    if matches_by_component:
        cli.log(f"MATCH HISTORICO: {len(matches_by_component)} incidente(s) anterior(es) no componente '{alert_component}':")
        for match in matches_by_component[-3:]:  # Ultimos 3
            cli.log(f"  [{match['date']}] {match['title'][:60]}")
            cli.log(f"    Causa raiz: {match['root_cause_category']}")
            cli.log(f"    Resolucao: {match['resolution_summary'][:120]}...")
    else:
        cli.log(f"Nenhum incidente historico encontrado para o componente '{alert_component}'.")

    # 4. Buscar padroes de sintomas
    if alert_symptoms:
        for pattern in patterns:
            sig = set(pattern.get("signature", []))
            symptoms_set = set(alert_symptoms)
            overlap = sig.intersection(symptoms_set)
            if len(overlap) >= 2:
                boost = pattern.get("confidence_boost", 20)
                cli.log(f"PADRAO RECORRENTE DETECTADO (Overlap: {overlap}):")
                cli.log(f"  Causa conhecida: {pattern['known_cause']}")
                cli.log(f"  Match historico: {pattern['historical_matches']}")
                cli.log(f"  Confidence Boost: +{boost}%")

    # 5. Verificar recorrencia (mesmo componente > 2x)
    if len(matches_by_component) >= 2:
        cli.log(f"ALERTA PREDITIVO: Componente '{alert_component}' "
                f"tem {len(matches_by_component)} incidentes historicos. "
                f"Padrao RECORRENTE confirmado. Considere acao preventiva permanente.")

    cli.log("Consulta a memoria concluida. Contexto historico injetado no diagnostico.")
