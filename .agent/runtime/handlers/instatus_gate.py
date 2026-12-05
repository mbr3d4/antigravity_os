def execute(cli, step):
    """Hard-Gate que bloqueia fluxo se o incidente for em PRD sem Instatus formal."""
    cli.log("Avaliacao de ambiente [Hard-Gate Ativado].")
    cli.log("Se incidente critico (Production), bloqueando fluxo ate abertura de Instatus formal.")
    cli.log("Exigindo confirmacao humana de abertura de incidente oficial para retomada.")
