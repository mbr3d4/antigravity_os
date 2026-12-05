---
name: agent-observability
description: Governança, ativação sob demanda (Liga/Desliga) e controle da telemetria Workspace-Isolated do Antigravity OS.
tools: telemetry_ctl.py
---

# Agent Observability Skill (Workspace-Isolated Control Plane)

Esta skill governa o ciclo de vida do stack de observabilidade e metrologia cognitiva do **Antigravity OS**.
Ela opera sob o paradigma de **Workspace-Isolated Telemetry** com **Contenção Física de Blast Radius**, garantindo que nenhum comando, porta ou tráfego interfira com clusters de Produção ou recursos remotos da Lab.

---

## 1. Princípios de Segurança e Invariantes P0

1. **API Semântica Estrita (Zero Shell Livre):**
   O modelo de linguagem (Zeus) interage com a stack exclusivamente através do controlador determinístico:
   `python3 .agent/scripts/telemetry_ctl.py <start|stop|status|health|endpoints>`
   É terminantemente proibido tentar montar comandos `docker compose` manuais ou comandos livres de shell.

2. **Pre-Flight Gate de Contexto Docker:**
   O controller valida que `docker context show` retorna `default` (daemon Unix local). Se o contexto for remoto ou desconhecido, o startup é bloqueado.

3. **Pre-Flight Gate de Portas Isoladas:**
   As portas utilizadas são estritamente dedicadas ao laboratório:
   - Grafana Lab: `http://localhost:43000` (Dashboard: `http://localhost:43000/d/antigravity-agent-runtime-v1`)
   - Prometheus Lab: `http://localhost:49090`
   - Telemetry Exporter: `http://localhost:49091/metrics`
   - OpenTelemetry gRPC: `localhost:44317`
   - OpenTelemetry HTTP: `localhost:44318`
   Essas portas nunca colidem com os port-forwards de PRD (`40005` Prometheus, `40008` Alertmanager).

4. **Sanitização de Ambiente:**
   Todos os subprocessos removem deliberadamente variáveis como `KUBECONFIG`, `GOOGLE_APPLICATION_CREDENTIALS`, `AWS_ACCESS_KEY_ID`, etc.

5. **Post-Flight Attestation & Auto-Sync Pipeline:**
   Após o startup, o controller valida se todos os containers pertencem ao projeto `antigravity-telemetry` e estão saudáveis. Sincroniza previamente e continuamente os eventos do transcript via `sync_agent_telemetry.py`. Qualquer desvio dispara rollback imediato.

6. **Garantia de Higienização Total (Zero Residual Process / Port Leak):**
   No encerramento (`stop`), a esteira realiza flush final de dados, arquiva o snapshot em `sessions/`, finaliza o daemon exporter, derruba os containers via Docker Compose com `--remove-orphans` e varre as 5 portas locais garantindo desocupação completa.

---

## 2. Comandos Operacionais

### 🟢 Iniciar Telemetria (Liga)
Comando executado quando o usuário disser *"Zeus, levante a telemetria"* ou *"Zeus, ligue a telemetria"*:
```bash
python3 .agent/scripts/telemetry_ctl.py start
```
**Pipeline executada no Início:**
1. Pre-flight check (contexto Docker local e detecção de colisão de portas).
2. Pré-sincronização de métricas (`sync_agent_telemetry.py`) gerando o estado inicial de `agent_runtime.jsonl`.
3. Startup do Prometheus Exporter (`agent_telemetry_exporter.py` na porta 49091) com auto-sync dinâmico a cada 10s.
4. Inicialização do Docker Compose isolado (`compose.yaml`: Prometheus, Grafana, OTel Collector).
5. Post-flight attestation de integridade de containers.
6. Registro de sessão ativa em `.active_session.json`.

### 🔴 Encerrar Telemetria (Desliga)
Comando executado quando o usuário disser *"Zeus, desligue a telemetria"* ou *"Zeus, pare a telemetria"*:
```bash
python3 .agent/scripts/telemetry_ctl.py stop
```
**Pipeline executada no Fim:**
1. Sincronização final de métricas (`sync_agent_telemetry.py`) para registrar todos os turnos e tokens até o último instante.
2. Finalização do exporter com eliminação de qualquer processo órfão na porta 49091 (`SIGTERM` + `SIGKILL` + `fuser`).
3. Teardown do Docker Compose (`docker compose down --remove-orphans`).
4. Varredura e atestação de portas fechadas (portas 49090, 43000, 44317, 44318, 49091).
5. Arquivamento definitivo da sessão em `.agent/data/telemetry/sessions/<session_id>/` contendo cópia física de `agent_runtime.jsonl` e `session_meta.json`.
6. Remoção de marcadores temporários (`.active_session.json` e `.exporter.pid`).

### 🔍 Consultar Status & Saúde
```bash
python3 .agent/scripts/telemetry_ctl.py status
python3 .agent/scripts/telemetry_ctl.py health
```

### 🔗 Obter Endpoints
```bash
python3 .agent/scripts/telemetry_ctl.py endpoints
```

---

## 3. Gestão de Sessões

Cada ciclo `start -> stop` gera um registro imutável em `.agent/data/telemetry/sessions/telemetry-YYYYMMDD-HHMMSS/` com metadados de auditoria:
- Timestamp de início e encerramento.
- Duração total da sessão.
- Snapshot consolidado de `agent_runtime.jsonl`.
- Quantidade de eventos e métricas coletadas.
- Status do encerramento (limpeza completa de processos e portas).
