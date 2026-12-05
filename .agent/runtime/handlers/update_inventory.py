import os
import subprocess


def execute(cli, step):
    """Sincroniza inventario de topologia via hooks de discovery."""
    hook = step.get("hook")
    source = step.get("source")
    target = step.get("target")
    cli.log(f"Acionando Hook de Topologia: {hook}")
    cmd = ["python", os.path.join(".antigravity", "hooks", hook), source, target]
    subprocess.run(cmd)
    cli.log("SSOT Inventario de Topologia sincronizado.")
