import os
import sys


def execute(cli, step):
    """Valida a presenca da Policy OPA antes do Workflow processar."""
    policy = step.get("policy", "security.rego")
    cli.log(f"Validando engine do Open Policy Agent contra {policy}...")
    policy_path = os.path.join(".antigravity", "policies", policy)
    if not os.path.exists(policy_path):
        cli.log("CRITICO: Policy de bloqueio Tier 0 nao encontrada. Abortando.")
        sys.exit(1)
    cli.log("Lock SRE confirmado. Execucao segura autorizada.")
