def execute(cli, step):
    """Dispara analise ponderada da IA (Scoring & Doubt Mode)."""
    playbook = step.get("playbook")
    output = step.get("output", "").replace("{{RUN_ID}}", cli.run_id)
    cli.log(f"Carregando Playbook Cognitivo SRE: {playbook}")
    cli.log(f"Diagnostic Engine ativo: Scoring & Doubt Mode habilitado.")
    cli.log(f"Output projetado em: {output}")
