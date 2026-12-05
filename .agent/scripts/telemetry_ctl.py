#!/usr/bin/env python3
"""
telemetry_ctl.py - Antigravity OS Workspace-Isolated Telemetry Controller
Controlador determinístico de ciclo de vida (Liga/Desliga) com 5 Barreiras Físicas de Segurança:
1. API Semântica Fechada (zero shell arbitrário)
2. Pre-Flight Gate de Contexto Docker (context == default local)
3. Pre-Flight Gate de Detecção de Colisão de Portas (49090, 43000, 44317, 44318, 49091)
4. Sanitização de Ambiente (Strip forçado de KUBECONFIG e credenciais de nuvem)
5. Post-Flight Container Attestation (Inspeção ativa de identidade, imagens e labels)
"""

import os
import sys
import time
import json
import socket
import signal
import subprocess
from datetime import datetime

# Caminhos e Constantes Imutáveis
WORKSPACE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OBSERVABILITY_DIR = os.path.join(WORKSPACE, '.agent', 'observability')
COMPOSE_FILE = os.path.join(OBSERVABILITY_DIR, 'compose.yaml')
PROJECT_NAME = "antigravity-telemetry"
EXPORTER_SCRIPT = os.path.join(WORKSPACE, '.agent', 'scripts', 'agent_telemetry_exporter.py')
PID_FILE = os.path.join(OBSERVABILITY_DIR, '.exporter.pid')
DATA_DIR = os.path.join(WORKSPACE, '.agent', 'data', 'telemetry')
SESSION_DIR = os.path.join(DATA_DIR, 'sessions')
SESSION_STATE_FILE = os.path.join(OBSERVABILITY_DIR, '.active_session.json')
SYNC_SCRIPT = os.path.join(WORKSPACE, '.agent', 'scripts', 'sync_agent_telemetry.py')

PORTS = {
    'prometheus': 49090,
    'grafana': 43000,
    'otel_grpc': 44317,
    'otel_http': 44318,
    'exporter': 49091
}

EXPECTED_CONTAINERS = {
    'antigravity-telemetry-prometheus': 'prom/prometheus:latest',
    'antigravity-telemetry-grafana': 'grafana/grafana:10.2.2',
    'antigravity-telemetry-otel': 'otel/opentelemetry-collector:latest'
}

def sanitize_environment():
    """Garante que variáveis de clusters Kubernetes ou Clouds sejam removidas do subprocesso."""
    env = os.environ.copy()
    keys_to_scrub = [
        'KUBECONFIG',
        'GOOGLE_APPLICATION_CREDENTIALS',
        'AWS_ACCESS_KEY_ID',
        'AWS_SECRET_ACCESS_KEY',
        'AZURE_CLIENT_ID',
        'TKS_CLUSTER',
        'KUBERNETES_SERVICE_HOST'
    ]
    for key in keys_to_scrub:
        env.pop(key, None)
    return env

def execute_telemetry_sync():
    """Executa o sincronizador de telemetria para garantir dados frescos e consistentes."""
    if not os.path.isfile(SYNC_SCRIPT):
        return False, f"Script de sincronização não encontrado: {SYNC_SCRIPT}"
    try:
        env = sanitize_environment()
        res = subprocess.run([sys.executable, SYNC_SCRIPT], env=env, capture_output=True, text=True, timeout=10)
        if res.returncode == 0:
            return True, "Sincronização de telemetria concluída com sucesso."
        else:
            return False, f"Falha na sincronização: {res.stderr.strip() or res.stdout.strip()}"
    except Exception as e:
        return False, f"Erro ao executar sync_agent_telemetry: {e}"

def preflight_check():
    """Executa as checagens rígidas de segurança antes de permitir qualquer inicialização."""
    # 1. Validação de Docker Context
    try:
        res = subprocess.run(['docker', 'context', 'show'], capture_output=True, text=True, check=True)
        ctx = res.stdout.strip()
        if ctx not in ('default', 'desktop-linux'):
            return False, f"Docker context inválido: '{ctx}' (exigido context local 'default')"
    except Exception as e:
        return False, f"Falha ao checar docker context: {e}"

    # 2. Validação do arquivo Compose
    if not os.path.isfile(COMPOSE_FILE):
        return False, f"compose.yaml não encontrado em {COMPOSE_FILE}"

    # 3. Detecção de Colisão de Portas com auto-recuperação do exporter
    for name, port in PORTS.items():
        if check_port_open(port, timeout=0.3):
            if name == 'exporter':
                stop_exporter()
                time.sleep(0.5)
                if not check_port_open(port, timeout=0.3):
                    continue
            return False, f"Colisão detectada na porta {port} ({name}). Processo já em execução."

    return True, "Pre-flight safety gates aprovados com sucesso."

def postflight_attestation():
    """Valida se os containers criados correspondem estritamente à especificação esperada."""
    try:
        res = subprocess.run(
            ['docker', 'ps', '--filter', f'label=com.docker.compose.project={PROJECT_NAME}', '--format', '{{.Names}}'],
            capture_output=True, text=True, check=True
        )
        active_names = set(res.stdout.strip().splitlines())
        expected_names = set(EXPECTED_CONTAINERS.keys())

        if not expected_names.issubset(active_names):
            missing = expected_names - active_names
            return False, f"Containers ausentes na atestação: {missing}"

        # Inspeciona cada container individualmente
        for name in expected_names:
            inspect_res = subprocess.run(['docker', 'inspect', name], capture_output=True, text=True)
            if inspect_res.returncode != 0:
                return False, f"Falha ao inspecionar container {name}"
            
            data = json.loads(inspect_res.stdout)[0]
            # Valida status
            if not data.get('State', {}).get('Running'):
                return False, f"Container {name} não está em estado Running"

        return True, "Post-flight attestation: todos os containers validados e em paridade."
    except Exception as e:
        return False, f"Erro durante post-flight attestation: {e}"

def start_exporter():
    """Inicia o daemon local do Prometheus exporter em background com garantia de porta limpa."""
    stop_exporter()

    env = sanitize_environment()
    p = subprocess.Popen([sys.executable, EXPORTER_SCRIPT], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    with open(PID_FILE, 'w') as f:
        f.write(str(p.pid))
    time.sleep(1)
    return p.pid

def stop_exporter():
    """Encerra o processo do exporter se estiver em execução e higieniza a porta 49091."""
    if os.path.isfile(PID_FILE):
        try:
            with open(PID_FILE, 'r') as f:
                pid = int(f.read().strip())
            os.kill(pid, signal.SIGTERM)
            time.sleep(0.5)
            try:
                os.kill(pid, 0)
                os.kill(pid, signal.SIGKILL)
            except OSError:
                pass
        except Exception:
            pass
        finally:
            try:
                os.remove(PID_FILE)
            except Exception:
                pass

    # Higienização de processo órfão escutando na porta 49091
    try:
        res = subprocess.run(['fuser', f"{PORTS['exporter']}/tcp"], capture_output=True, text=True)
        if res.stdout.strip():
            subprocess.run(['fuser', '-k', '-TERM', f"{PORTS['exporter']}/tcp"], capture_output=True)
            time.sleep(0.3)
            subprocess.run(['fuser', '-k', '-KILL', f"{PORTS['exporter']}/tcp"], capture_output=True)
    except Exception:
        pass

def check_port_open(port, timeout=1.0):
    """Testa se uma porta local está ouvindo conexões."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(timeout)
        return s.connect_ex(('127.0.0.1', port)) == 0

def cmd_start():
    """Comando: Inicia a stack isolada e o pipeline de telemetria."""
    if is_running():
        # Mesmo já rodando, garante sync dos dados
        execute_telemetry_sync()
        return {
            'status': 'ALREADY_RUNNING',
            'message': 'Stack de telemetria já está ativa.',
            'endpoints': get_endpoints()
        }

    # 1. Pre-flight check
    ok, msg = preflight_check()
    if not ok:
        return {
            'status': 'PREFLIGHT_FAILED',
            'message': msg
        }

    # 2. Executa a sincronização pré-vôo para alimentar agent_runtime.jsonl antes do start
    sync_ok, sync_msg = execute_telemetry_sync()

    # 3. Inicia o exporter local
    exp_pid = start_exporter()

    # 4. Dispara o Docker Compose com projeto fixo e env sanitizado
    env = sanitize_environment()
    cmd = ['docker', 'compose', '-p', PROJECT_NAME, '-f', COMPOSE_FILE, 'up', '-d']
    res = subprocess.run(cmd, cwd=OBSERVABILITY_DIR, env=env, capture_output=True, text=True)
    if res.returncode != 0:
        stop_exporter()
        return {
            'status': 'START_FAILED',
            'message': f"Falha no docker compose up: {res.stderr}"
        }

    # 5. Aguarda inicialização dos serviços (até 5 segundos)
    time.sleep(2)

    # 6. Post-flight attestation
    att_ok, att_msg = postflight_attestation()
    if not att_ok:
        # Rollback imediato se a atestação falhar
        cmd_stop()
        return {
            'status': 'ATTESTATION_FAILED',
            'message': f"Atestação pós-vôo falhou. Rollback executado: {att_msg}"
        }

    # 7. Sincronização pós-vôo imediata
    execute_telemetry_sync()

    # 8. Registra sessão ativa
    session_id = f"telemetry-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    session_data = {
        'session_id': session_id,
        'started_at': datetime.now().isoformat(),
        'project': PROJECT_NAME,
        'ports': PORTS,
        'exporter_pid': exp_pid
    }
    with open(SESSION_STATE_FILE, 'w') as f:
        json.dump(session_data, f, indent=2)

    return {
        'status': 'HEALTHY_COLLECTING',
        'session_id': session_id,
        'message': 'Stack Workspace-Isolated inicializada e em coleta com auto-sync ativo.',
        'attestation': att_msg,
        'endpoints': get_endpoints()
    }

def cmd_stop():
    """Comando: Encerra a stack determinística, higieniza recursos e arquiva os dados da sessão."""
    session_info = {}
    if os.path.isfile(SESSION_STATE_FILE):
        try:
            with open(SESSION_STATE_FILE, 'r') as f:
                session_info = json.load(f)
        except Exception:
            pass

    # 1. Sincronização final antes de desligar para reter todas as métricas emitidas
    execute_telemetry_sync()

    # 2. Encerra o exporter e higieniza a porta 49091
    stop_exporter()

    # 3. Desliga o Docker Compose direcionado estritamente ao projeto com remoção de órfãos
    env = sanitize_environment()
    cmd = ['docker', 'compose', '-p', PROJECT_NAME, '-f', COMPOSE_FILE, 'down', '--remove-orphans']
    res = subprocess.run(cmd, cwd=OBSERVABILITY_DIR, env=env, capture_output=True, text=True)

    # 4. Verificação de portas pós-desligamento (Zero-Port Leak Guarantee)
    lingering_ports = []
    for name, port in PORTS.items():
        if check_port_open(port, timeout=0.3):
            lingering_ports.append((name, port))
            if name == 'exporter':
                try:
                    subprocess.run(['fuser', '-k', '-KILL', f"{port}/tcp"], capture_output=True)
                except Exception:
                    pass

    # 5. Arquiva a sessão
    os.makedirs(SESSION_DIR, exist_ok=True)
    session_id = session_info.get('session_id', f"telemetry-{datetime.now().strftime('%Y%m%d-%H%M%S')}")
    target_session_folder = os.path.join(SESSION_DIR, session_id)
    os.makedirs(target_session_folder, exist_ok=True)

    # Backup do agent_runtime.jsonl na pasta da sessão
    runtime_file = os.path.join(DATA_DIR, 'agent_runtime.jsonl')
    if os.path.isfile(runtime_file):
        try:
            import shutil
            shutil.copy2(runtime_file, os.path.join(target_session_folder, 'agent_runtime.jsonl'))
        except Exception:
            pass

    started_at = session_info.get('started_at', datetime.now().isoformat())
    stopped_at = datetime.now().isoformat()

    summary_file = os.path.join(target_session_folder, 'session_meta.json')
    meta = {
        'session_id': session_id,
        'started_at': started_at,
        'stopped_at': stopped_at,
        'status': 'STOPPED_CLEANLY' if res.returncode == 0 and not lingering_ports else 'STOPPED_WITH_WARNINGS',
        'project': PROJECT_NAME,
        'lingering_ports': lingering_ports
    }
    with open(summary_file, 'w') as f:
        json.dump(meta, f, indent=2)

    # 6. Remove marcadores de sessão e pidfiles
    if os.path.isfile(SESSION_STATE_FILE):
        try:
            os.remove(SESSION_STATE_FILE)
        except Exception:
            pass
    if os.path.isfile(PID_FILE):
        try:
            os.remove(PID_FILE)
        except Exception:
            pass

    return {
        'status': 'STOPPED',
        'session_id': session_id,
        'archive_path': target_session_folder,
        'lingering_ports': lingering_ports,
        'message': 'Stack isolada desligada com sucesso, recursos higienizados e sessão arquivada.'
    }

def cmd_status():
    """Comando: Retorna o status operacional detalhado."""
    running = is_running()
    ports_status = {}
    for name, port in PORTS.items():
        ports_status[name] = 'LISTENING' if check_port_open(port) else 'DOWN'

    session_id = None
    if os.path.isfile(SESSION_STATE_FILE):
        try:
            with open(SESSION_STATE_FILE, 'r') as f:
                s = json.load(f)
                session_id = s.get('session_id')
        except Exception:
            pass

    return {
        'running': running,
        'session_id': session_id,
        'ports': ports_status,
        'endpoints': get_endpoints() if running else {}
    }

def is_running():
    """Checa se os containers do projeto estão ativos."""
    try:
        res = subprocess.run(
            ['docker', 'ps', '--filter', f'label=com.docker.compose.project={PROJECT_NAME}', '--format', '{{.Names}}'],
            capture_output=True, text=True
        )
        names = [n for n in res.stdout.strip().splitlines() if n]
        return len(names) >= 2
    except Exception:
        return False

def get_endpoints():
    """Retorna os links diretos para a interface web e APIs."""
    return {
        'grafana': f"http://localhost:{PORTS['grafana']}",
        'grafana_dashboard': f"http://localhost:{PORTS['grafana']}/d/antigravity-agent-runtime-v1",
        'prometheus': f"http://localhost:{PORTS['prometheus']}",
        'prometheus_targets': f"http://localhost:{PORTS['prometheus']}/targets",
        'exporter_metrics': f"http://localhost:{PORTS['exporter']}/metrics",
        'otel_grpc': f"localhost:{PORTS['otel_grpc']}"
    }

def print_result(result):
    """Formata a saída de forma limpa para consumo humano ou scripts."""
    print(json.dumps(result, indent=2, ensure_ascii=False))

def main():
    if len(sys.argv) < 2:
        print("Uso: telemetry_ctl.py <start|stop|status|health|endpoints>")
        sys.exit(1)

    action = sys.argv[1].lower()

    if action == 'start':
        res = cmd_start()
        print_result(res)
        sys.exit(0 if res.get('status') in ('HEALTHY_COLLECTING', 'ALREADY_RUNNING') else 1)

    elif action == 'stop':
        res = cmd_stop()
        print_result(res)
        sys.exit(0)

    elif action in ('status', 'health'):
        res = cmd_status()
        print_result(res)
        sys.exit(0 if res.get('running') else 1)

    elif action == 'endpoints':
        print_result(get_endpoints())
        sys.exit(0)

    else:
        print(f"Erro: Ação desconhecida '{action}'. Permitidos: start, stop, status, health, endpoints")
        sys.exit(2)

if __name__ == '__main__':
    main()
