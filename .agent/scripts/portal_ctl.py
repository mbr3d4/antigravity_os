#!/usr/bin/env python3
"""
portal_ctl.py - Antigravity OS Olympus Web Cockpit Controller (Liga/Desliga)
Controlador determinístico de ciclo de vida com PID tracking, healthchecks e gates de segurança.
Uso:
  python3 .agent/scripts/portal_ctl.py start
  python3 .agent/scripts/portal_ctl.py stop
  python3 .agent/scripts/portal_ctl.py restart
  python3 .agent/scripts/portal_ctl.py status
  python3 .agent/scripts/portal_ctl.py logs
  python3 .agent/scripts/portal_ctl.py open
"""

import os
import sys
import time
import socket
import signal
import subprocess

WORKSPACE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PORTAL_DIR = os.path.join(WORKSPACE, '.agent', 'portal')
SERVER_PY = os.path.join(PORTAL_DIR, 'server.py')
PID_FILE = os.path.join(PORTAL_DIR, '.portal.pid')
LOG_FILE = os.path.join(PORTAL_DIR, '.portal.log')
PORT = 8765
URL = f"http://localhost:{PORT}"

def is_port_in_use(port: int = PORT) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex(('127.0.0.1', port)) == 0

def get_running_pid():
    if not os.path.exists(PID_FILE):
        return None
    try:
        with open(PID_FILE, 'r') as f:
            pid = int(f.read().strip())
        # Verifica se o processo realmente existe
        os.kill(pid, 0)
        return pid
    except (ValueError, OSError):
        # PID obsoleto
        try:
            os.remove(PID_FILE)
        except OSError:
            pass
        return None

def start():
    print(f"🚀 [Antigravity OS] Iniciando Olympus Web Cockpit na porta :{PORT}...")
    
    current_pid = get_running_pid()
    if current_pid:
        print(f"⚠️  O portal já está em execução (PID: {current_pid}). URL: {URL}")
        return

    if is_port_in_use(PORT):
        print(f"❌ Conflito: A porta {PORT} já está em uso por outro processo!")
        sys.exit(1)

    log_fd = open(LOG_FILE, 'a')
    proc = subprocess.Popen(
        [sys.executable, SERVER_PY, str(PORT)],
        cwd=WORKSPACE,
        stdout=log_fd,
        stderr=log_fd,
        start_new_session=True
    )

    with open(PID_FILE, 'w') as f:
        f.write(str(proc.pid))

    # Aguarda inicialização
    started = False
    for _ in range(20):
        time.sleep(0.1)
        if is_port_in_use(PORT):
            started = True
            break

    if started:
        print(f"✅ Olympus Web Cockpit [ 🟢 ONLINE ]!")
        print(f"   URL: {URL}")
        print(f"   PID: {proc.pid}")
        print(f"   Logs: {LOG_FILE}")
    else:
        print(f"❌ Falha ao iniciar o portal. Verifique {LOG_FILE}")
        sys.exit(1)

def stop():
    print(f"🛑 [Antigravity OS] Parando Olympus Web Cockpit...")
    pid = get_running_pid()
    if not pid:
        # Tenta verificar se tem algo ouvindo na porta
        if is_port_in_use(PORT):
            print(f"⚠️  PID não encontrado, mas a porta {PORT} está em uso.")
        else:
            print("⚪ O portal já está desligado [ ⚪ OFFLINE ].")
        return

    try:
        os.kill(pid, signal.SIGTERM)
        for _ in range(30):
            time.sleep(0.1)
            try:
                os.kill(pid, 0)
            except OSError:
                break
        else:
            os.kill(pid, signal.SIGKILL)
    except OSError:
        pass

    if os.path.exists(PID_FILE):
        try:
            os.remove(PID_FILE)
        except OSError:
            pass

    print(f"✅ Olympus Web Cockpit parado com sucesso [ ⚪ OFFLINE ].")

def status():
    pid = get_running_pid()
    port_open = is_port_in_use(PORT)
    
    print("\n# 🌩️ ANTIGRAVITY OS — OLYMPUS WEB COCKPIT STATUS")
    print("-" * 55)
    if pid and port_open:
        print(f"| Estado Operacional | `[ 🟢 ONLINE ]`")
        print(f"| URL de Acesso      | {URL}")
        print(f"| Processo (PID)     | {pid}")
        print(f"| Porta Local        | :{PORT} (Exclusiva)")
        print(f"| Modo de Execução   | Dual-Interface (IDE + Web Cockpit)")
        print(f"| Trava de Comandos  | 🛡️ Kernel Tier-0 Air-Gapped ATIVA")
    elif port_open:
        print(f"| Estado Operacional | `[ 🟡 ATENÇÃO / PORTA OCUPADA ]`")
        print(f"| Detalhe            | Porta :{PORT} ativa, mas PID file ausente.")
    else:
        print(f"| Estado Operacional | `[ ⚪ STANDBY / DESLIGADO ]`")
        print(f"| Comando para Ligar | `python3 .agent/scripts/portal_ctl.py start`")
    print("-" * 55 + "\n")

def logs():
    if not os.path.exists(LOG_FILE):
        print("Nenhum log encontrado.")
        return
    with open(LOG_FILE, 'r') as f:
        lines = f.readlines()
        print("".join(lines[-30:]))

def open_browser():
    if not is_port_in_use(PORT):
        print(f"⚠️  O portal está desligado. Iniciando primeiro...")
        start()
    fresh_url = f"{URL}/?v={int(time.time())}"
    try:
        subprocess.run(["xdg-open", fresh_url], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"🌐 Navegador aberto em {fresh_url}")
    except Exception:
        print(f"Acesse manualmente no seu navegador: {fresh_url}")

def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    cmd = sys.argv[1].lower()
    if cmd == "start":
        start()
    elif cmd == "stop":
        stop()
    elif cmd == "restart":
        stop()
        time.sleep(0.5)
        start()
    elif cmd == "status":
        status()
    elif cmd == "logs":
        logs()
    elif cmd == "open":
        open_browser()
    else:
        print(f"Comando desconhecido: {cmd}\n" + __doc__)
        sys.exit(1)

if __name__ == "__main__":
    main()

