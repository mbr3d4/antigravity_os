import os


def execute(cli, step):
    """Verifica se existem dumps reais do cluster para alimentar a pipeline."""
    source_dir = step.get("source")
    cli.log(f"Verificando inputs reais disponiveis em {source_dir}...")
    if not os.path.exists(source_dir) or not os.listdir(source_dir):
        cli.log(f"Nenhum dump SRE detectado em {source_dir}. Aguardando ingestao do mundo real.")
    else:
        files = os.listdir(source_dir)
        cli.log(f"Arquivos detectados para processamento: {len(files)} arquivo(s).")
