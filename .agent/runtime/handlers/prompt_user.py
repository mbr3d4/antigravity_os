def execute(cli, step):
    """Envia solicitacao de input ao operador humano."""
    message = step.get("message", step.get("prompt", "Aguardando interacao do usuario..."))
    print("\n" + "=" * 50)
    print(f"  SOLICITACAO SRE: {message}")
    print("=" * 50 + "\n")
    cli.log("Solicitacao de input enviada ao usuario.")
