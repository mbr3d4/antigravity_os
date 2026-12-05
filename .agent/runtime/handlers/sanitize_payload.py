import os
import subprocess
import sys


def execute(cli, step):
    """Aciona o Hook pre-analyze.py para neutralizar segredos antes da analise."""
    hook = step.get("hook", "pre-analyze.py")
    source = step.get("source")
    target = step.get("target")
    cli.log(f"Acionando Hook de Redacao Nativo: {hook}")
    hook_path = os.path.join(".antigravity", "hooks", hook)

    try:
        subprocess.run(["python", hook_path, source], check=True)
        cli.log(f"Segredos neutralizados. Estado seguro emitido em {target}.")
    except subprocess.CalledProcessError as e:
        cli.log(f"CRITICO: Hook de Sanitizacao falhou ({e}). Abortando pipeline.")
        sys.exit(1)
    except Exception as e:
        cli.log(f"CRITICO: Erro estrutural no Sanitizador: {e}")
        sys.exit(1)
