import os
import json
import yaml
import sys
from datetime import datetime, timezone, timedelta

# Metricas com JSON mais antigo que este limiar sao consideradas STALE
STALENESS_THRESHOLD_DAYS = 30


def execute(cli, step):
    """Planeja coleta de evidencias. TRAVA se JSON de labels nao existir ou estiver depreciado."""
    cli.log("Iniciando Observability & Evidence Protocol (Evidence First)...")

    map_path = os.path.join(".antigravity", "knowledge", "observability-map.yaml")
    if not os.path.exists(map_path):
        cli.log("ALERTA: observability-map.yaml nao encontrado. Coleta de evidencias comprometida.")
        return

    with open(map_path, 'r') as f:
        obs_map = yaml.safe_load(f)

    # 1. Preparar diretorio de evidencias
    evidence_dir = os.path.join(".antigravity", "runs", cli.run_id, "evidence", "prometheus")
    os.makedirs(evidence_dir, exist_ok=True)
    cli.log(f"Diretorio de evidencias preparado: {evidence_dir}")

    # 2. Resolver acesso por ambiente
    environments = obs_map.get("environments", {})
    for env_name, env_config in environments.items():
        prom = env_config.get("prometheus", {})
        needs_pf = prom.get("port_forward_required", False)
        if needs_pf:
            pf = prom.get("port_forward", {})
            cli.log(f"  [{env_name.upper()}] Port-forward necessario: "
                     f"kubectl port-forward svc/{pf.get('service')} "
                     f"-n {pf.get('namespace')} "
                     f"{pf.get('local_port')}:{pf.get('remote_port')}")
        else:
            cli.log(f"  [{env_name.upper()}] Acesso direto: {prom.get('endpoint')}")

    # 3. Catalogo Dinamico (JSONs com labels granulares)
    catalog_source = obs_map.get("metrics_catalog_source", {})
    catalog_base = catalog_source.get("base_path", "data/metrics_catalog/")
    now = datetime.now(timezone.utc)

    dynamic_metrics = {}
    stale_metrics = []

    if os.path.exists(catalog_base):
        for root, dirs, files in os.walk(catalog_base):
            for json_file in files:
                if json_file.endswith('.json'):
                    fpath = os.path.join(root, json_file)
                    with open(fpath, 'r') as jf:
                        mdata = json.load(jf)
                    metric_name = mdata.get("metric", json_file.replace('.json', ''))

                    # Staleness check
                    updated_at = mdata.get("updated_at", "")
                    age_days = None
                    is_stale = False
                    if updated_at:
                        try:
                            ts = datetime.fromisoformat(updated_at.replace("Z", "+00:00"))
                            age_days = (now - ts).days
                            is_stale = age_days > STALENESS_THRESHOLD_DAYS
                        except (ValueError, TypeError):
                            is_stale = True
                            age_days = -1

                    age_str = f"{age_days}d" if age_days is not None and age_days >= 0 else "??d"
                    stale_tag = " STALE!" if is_stale else ""

                    dynamic_metrics[metric_name] = {
                        "labels": mdata.get("labels", []),
                        "environment": mdata.get("environment", "unknown"),
                        "exporter": mdata.get("exporter", "unknown"),
                        "path": fpath,
                        "age_days": age_days,
                        "is_stale": is_stale
                    }

                    if is_stale:
                        stale_metrics.append(metric_name)

                    cli.log(f"  [DYNAMIC] {metric_name} "
                            f"(env: {mdata.get('environment', 'unknown')}, "
                            f"exporter: {mdata.get('exporter', 'unknown')}, "
                            f"labels: {len(mdata.get('labels', []))}, "
                            f"age: {age_str}{stale_tag})")

    cli.log(f"Catalogo dinamico: {len(dynamic_metrics)} metrica(s) com labels granulares.")

    # 4. Catalogo Fallback (Estatico no YAML)
    fallback = obs_map.get("metrics_catalog_fallback", {})
    cli.log(f"Catalogo fallback: {len(fallback)} metrica(s) registrada(s).")

    for metric_name, meta in fallback.items():
        source = meta.get("source", "unknown")
        required = meta.get("required", False)
        tag = "[REQUIRED]" if required else "[OPTIONAL]"
        cli.log(f"  {tag} {metric_name} (source: {source})")

    # ============================================================
    # 5. HARD GATE: Verificar metrics REQUIRED sem JSON de labels
    # ============================================================
    missing_metrics = []
    for metric_name, meta in fallback.items():
        if meta.get("required", False):
            if metric_name not in dynamic_metrics:
                missing_metrics.append(metric_name)

    if missing_metrics:
        _emit_hard_gate(cli, missing_metrics, fallback, catalog_base, environments,
                        reason="Metricas REQUIRED sem catalogo de labels!")
        sys.exit(1)

    # ============================================================
    # 6. STALENESS GATE: Verificar metricas com JSON depreciado
    # ============================================================
    stale_required = [m for m in stale_metrics
                      if m in fallback and fallback[m].get("required", False)]

    if stale_required:
        cli.log("")
        cli.log("=" * 60)
        cli.log("STALENESS WARNING: Metricas com catalogo depreciado!")
        cli.log(f"(Limiar: {STALENESS_THRESHOLD_DAYS} dias)")
        cli.log("=" * 60)
        cli.log("")
        for m in stale_required:
            info = dynamic_metrics[m]
            cli.log(f"  DEPRECIADO: {m} (age: {info['age_days']}d, env: {info['environment']}, exp: {info['exporter']})")
        cli.log("")
        cli.log("Labels podem ter mudado (exporters atualizados, campos removidos/adicionados).")
        cli.log("Diagnostico baseado em labels obsoletas pode gerar queries quebradas.")
        cli.log("")
        cli.log("RECOMENDACAO: Atualize os JSONs antes de prosseguir:")
        _emit_scraper_instructions(cli, stale_required, environments)
        cli.log("")
        cli.log("WORKFLOW TRAVADO. Atualize as labels depreciadas para prosseguir.")
        sys.exit(1)

    if stale_metrics:
        cli.log("")
        cli.log(f"AVISO: {len(stale_metrics)} metrica(s) OPTIONAL com catalogo depreciado (>{STALENESS_THRESHOLD_DAYS}d):")
        for m in stale_metrics:
            info = dynamic_metrics[m]
            cli.log(f"  {m} (age: {info['age_days']}d) - Considere atualizar.")
        cli.log("")

    cli.log("Todas as metricas REQUIRED possuem catalogo de labels atualizado. Gate liberado.")
    cli.log("Evidence Protocol completo. Acao delegada ao operador humano.")


def _emit_hard_gate(cli, missing, fallback, catalog_base, environments, reason):
    """Emite bloco de instrucoes do Hard Gate."""
    cli.log("")
    cli.log("=" * 60)
    cli.log(f"HARD GATE ATIVADO: {reason}")
    cli.log("=" * 60)
    cli.log("")
    cli.log(f"As seguintes metricas sao obrigatorias para o diagnostico,")
    cli.log(f"mas NAO possuem um JSON de labels em '{catalog_base}':")
    cli.log("")

    for m in missing:
        source = fallback.get(m, {}).get("source", "unknown")
        cli.log(f"  FALTANDO: {m} (source: {source})")

    cli.log("")
    cli.log("Para desbloquear o workflow, execute os seguintes passos:")
    _emit_scraper_instructions(cli, missing, environments)
    cli.log("")
    cli.log(f"  3. Verifique se os JSONs foram gerados em '{catalog_base}'.")
    cli.log(f"  4. Execute o workflow novamente.")
    cli.log("")
    cli.log("Runbook completo: docs/runbooks/Prometheus_MetricsCatalog_Scraper.md")
    cli.log("")
    cli.log("WORKFLOW TRAVADO. Aguardando labels para prosseguir.")


def _emit_scraper_instructions(cli, metrics_list, environments):
    """Emite instrucoes de port-forward e coleta."""
    for env_name, env_config in environments.items():
        prom = env_config.get("prometheus", {})
        pf = prom.get("port_forward", {})
        if pf:
            cli.log(f"  1. Abra o tunel para o Prometheus ({env_name.upper()}):")
            cli.log(f"     kubectl port-forward svc/{pf.get('service')} "
                     f"-n {pf.get('namespace')} "
                     f"{pf.get('local_port')}:{pf.get('remote_port')}")
            break

    cli.log("")
    cli.log("  2. Colete/atualize as labels para cada metrica:")
    for m in metrics_list:
        cli.log(f"     python3 script_get_labels_exporte.py --env <AMBIENTE> --exporter <EXPORTER> --metric {m}")
