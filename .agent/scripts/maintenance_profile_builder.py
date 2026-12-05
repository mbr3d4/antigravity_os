#!/usr/bin/env python3
"""
maintenance_profile_builder.py — Generator & Validator for SRE Maintenance Profiles
Part of Antigravity OS SRE Toolkit (Tier-0 Kernel Law & Rule 17)

Permite criar, listar e validar perfis descritivos em YAML para janelas de manutenção,
tornando o Cockpit 100% adaptável e desacoplado de código fixo.
"""

import os
import sys
import argparse
import yaml
from datetime import datetime

PROFILES_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'maintenance_profiles'))

DEFAULT_TEMPLATE = {
    "version": "1.0.0",
    "profile_id": "PROFILE-ID-PLACEHOLDER",
    "title": "Janela de Manutenção Programada",
    "environment": "prd",
    "target_cluster": "tab1784",
    "kubeconfig": "/home/marcelo/.kube/config-prd",
    "kubectl_alias": "kubectl",
    "start_time": datetime.now().isoformat(),
    "sla_max_minutes": 40,
    "sla_budget_note": "Teto estrito de SLA de indisponibilidade",
    "unified_log": {
        "file_path": "/home/marcelo/Documentos/antigravity-os-lab/scratch_space/maintenance_unified.log",
        "flush_interval_seconds": 2
    },
    "hardware_migration": {
        "enabled": True,
        "target_pool": "worker-pool",
        "source_instance_family": "n2d",
        "target_instance_family": "c3d",
        "target_instance_type": "c3d-standard-4",
        "source_node_count": 10,
        "target_node_count_base": 5,
        "target_node_count_max": 10,
        "target_k8s_version": "v1.33",
        "parallel_rollback_pool_maintained": True
    },
    "workload_targets": [
        {
            "namespace": "default",
            "kind": "Deployment",
            "name": "target-deployment",
            "label_selector": "app=target-app",
            "hpa_name": "target-hpa",
            "hpa_min_replicas": 10,
            "hpa_max_replicas": 20,
            "target_pods_per_node": 2,
            "anti_affinity_mode": "preferred",
            "check_host_port": False,
            "ports": [80, 443]
        }
    ],
    "telemetry": {
        "thanos_url": "http://localhost:40005",
        "grafana_url": "http://localhost:43000",
        "dashboard_uid": "sre-maintenance-custom",
        "metrics": [
            {
                "id": "error_5xx",
                "label": "Taxa de Erros 5xx",
                "expr": 'sum(rate(nginx_ingress_controller_requests{status=~"5.."}[5m])) or vector(0)',
                "unit": "req/s",
                "threshold_warn": 0.01,
                "threshold_crit": 0.05
            },
            {
                "id": "p95",
                "label": "Latência P95",
                "expr": 'histogram_quantile(0.95, sum(rate(nginx_ingress_controller_request_duration_seconds_bucket[5m])) by (le)) or vector(0)',
                "unit": "s",
                "threshold_warn": 0.200,
                "threshold_crit": 0.500
            }
        ]
    }
}

def list_profiles():
    os.makedirs(PROFILES_DIR, exist_ok=True)
    files = sorted([f for f in os.listdir(PROFILES_DIR) if f.endswith(('.yaml', '.yml'))])
    print(f"\n📁 Perfis de Manutenção Disponíveis em: {PROFILES_DIR}")
    print("=" * 80)
    if not files:
        print("  (Nenhum perfil cadastrado)")
        return
    for idx, f in enumerate(files, 1):
        path = os.path.join(PROFILES_DIR, f)
        try:
            with open(path, 'r', encoding='utf-8') as yf:
                data = yaml.safe_load(yf) or {}
                pid = data.get("profile_id", "N/A")
                title = data.get("title", "Sem título")
                env = data.get("environment", "N/A").upper()
                sla = data.get("sla_max_minutes", "N/A")
                print(f"  [{idx}] {f:<40} | ENV: {env:<4} | SLA: {sla:>2}m | {title} ({pid})")
        except Exception as e:
            print(f"  [{idx}] {f:<40} | (Erro ao ler: {e})")
    print("=" * 80 + "\n")

def validate_profile(filepath):
    if not os.path.exists(filepath):
        print(f"❌ Erro: Arquivo de perfil não encontrado: {filepath}")
        return False
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        required_keys = ["profile_id", "title", "environment", "kubeconfig", "unified_log"]
        missing = [k for k in required_keys if k not in data]
        if missing:
            print(f"❌ Erro de validação: Chaves obrigatórias ausentes: {missing}")
            return False
        print(f"✅ Perfil válido: {data.get('profile_id')} — {data.get('title')}")
        return True
    except Exception as e:
        print(f"❌ Erro na leitura do YAML: {e}")
        return False

def create_profile(args):
    os.makedirs(PROFILES_DIR, exist_ok=True)
    today_str = datetime.now().strftime("%Y%m%d")
    env = args.env.lower()
    slug = (args.slug or "maintenance").lower().replace(" ", "_")
    filename = f"profile_{today_str}_{slug}_{env}.yaml"
    dest_path = os.path.join(PROFILES_DIR, filename)

    data = dict(DEFAULT_TEMPLATE)
    data["profile_id"] = f"{slug.upper()}-{env.upper()}-{today_str}"
    data["title"] = args.title or f"Janela de Manutenção — {slug.upper()}"
    data["environment"] = env
    data["kubeconfig"] = f"/home/marcelo/.kube/config-{env}"
    data["kubectl_alias"] = f"k{env}"
    data["sla_max_minutes"] = args.sla
    data["unified_log"]["file_path"] = f"/home/marcelo/Documentos/antigravity-os-lab/scratch_space/maintenance_unified_{env}_{today_str}.log"

    if args.pool:
        data["hardware_migration"]["target_pool"] = args.pool
    if args.target_type:
        data["hardware_migration"]["target_instance_type"] = args.target_type

    with open(dest_path, 'w', encoding='utf-8') as f:
        yaml.dump(data, f, sort_keys=False, allow_unicode=True)

    print(f"\n✅ Perfil gerado com sucesso: {dest_path}")
    print(f"💡 Para executar o cockpit com este perfil:")
    print(f"   python3 .agent/scripts/sre_maintenance_cockpit.py --profile \"{dest_path}\"\n")

def main():
    parser = argparse.ArgumentParser(description="SRE Maintenance Profile Builder & Validator")
    parser.add_argument("--list", action="store_true", help="Lista todos os perfis disponíveis")
    parser.add_argument("--validate", help="Valida um arquivo de perfil YAML")
    parser.add_argument("--create", action="store_true", help="Cria um novo perfil")
    parser.add_argument("--env", choices=["prd", "stg", "dev"], default="prd", help="Ambiente alvo")
    parser.add_argument("--title", help="Título descritivo da janela")
    parser.add_argument("--slug", help="Slug identificador (ex: ingress_c3d, datadog_c3d)")
    parser.add_argument("--sla", type=int, default=40, help="SLA máximo em minutos (Default: 40)")
    parser.add_argument("--pool", help="Node pool alvo")
    parser.add_argument("--target-type", help="Tipo de máquina alvo (ex: c3d-highcpu-4)")

    args = parser.parse_args()

    if args.list:
        list_profiles()
    elif args.validate:
        validate_profile(args.validate)
    elif args.create:
        create_profile(args)
    else:
        list_profiles()

if __name__ == "__main__":
    main()

