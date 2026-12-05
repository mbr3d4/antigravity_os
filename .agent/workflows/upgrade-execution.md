---
description: Orquestrador interativo (Human-in-the-loop) para governar atualizações de plataforma. O agente lê o plano do upgrade e estrutura as evidências humanas em arquivos JSON de auditoria.
---
# Workflow: Upgrade Execution (Human-in-the-loop)

O comando `/upgrade-execution <ID_DO_DOSSIÊ>` aciona o `upgrade-copilot` para governar uma janela de manutenção. O workflow é **agnóstico**: funciona para upgrades de Kubernetes, de um addon isolado, de uma stack de logs, ou de qualquer componente de plataforma.

## Fase 0: Ingestão e Gap Analysis
**Trigger:** O Humano invoca `/upgrade-execution <ID>`.
**Ação do Agente:**
1. Ler o `README.md` do dossiê `docs/upgrades/<ID>/` (que contém o plano bruto do provedor).
2. Extrair a lista completa de componentes, versões de/para, addons novos e removidos.
3. Para **cada componente**, consultar a base de conhecimento (Tier 1 → Tier 2 → Tier 3) para resolver:
   - Namespace no cluster.
   - Identidade (Time/Donos) cruzando obrigatoriamente com o CMDB em `.agent/knowledge/cmdb/` (`teams.yaml` e `components.yaml`).
   - Versão atualmente conhecida (se houver no inventário).
   - Postmortems ou runbooks relevantes.
4. Para cada componente **não encontrado** na base: acionar **HARD STOP** e perguntar ao Humano.
5. Identificar dependências lógicas (ex: se Kubernetes muda, Cilium deve ser checado antes de validar rede).
**Output:** Lista estruturada de gaps e perguntas pendentes ao Humano.

## Fase 1: Geração do Playbook Tático
**Pré-requisito:** Todos os gaps da Fase 0 foram resolvidos (pelo Humano).
**Ação do Agente:**
1. Gerar o arquivo `docs/upgrades/<ID>/playbook_tatico.md` contendo:
   - Comandos `kubectl` exatos com namespaces reais e redirecionamento (`>`).
   - Comandos de **Baseline de Telemetria**: PromQL queries para Golden Signals (CPU, RAM, Latência, Erros) e agregações de Logs da última hora.
   - Agrupados por Stacks (Core, Monitoring, Logs, Service Mesh, etc.), espelhando a estrutura do plano do provedor.
   - Ordem de execução respeitando dependências técnicas.
2. Apresentar o Playbook ao Humano para revisão antes de prosseguir.
**Output:** Arquivo `playbook_tatico.md` pronto para execução.

## Fase 2: Pre-Flight (Snapshot Base)
**Ação do Agente:**
1. Guiar o Humano para executar os comandos do Playbook Tático (Seção Pre-Flight), um bloco por vez.
2. Após cada confirmação do Humano ("salvei o arquivo"), ler o arquivo bruto e gerar/atualizar o `pre_flight/agent_audit_log_pre.json` (estruturado por Stacks).
3. Exigir o depósito dos arquivos de telemetria: `telemetry_pre.json` e `logs_pre.json`.
**Objetivo:** Obter evidências imutáveis do estado basal estrutural e comportamental (Performance/Erros).
**Output:** Pasta `pre_flight/` populada com outputs brutos + `agent_audit_log_pre.json` + `telemetry_pre.json` + `logs_pre.json`.

## Fase 3: Janela de Manutenção + Post-Flight
**Janela (Live Cockpit & Acompanhamento Tático):**
1. **Ativação Obrigatória do Placar Executivo CLI:**
   - O SRE Humano deve ativar o Placar em tempo real via Cockpit Interativo:
     ```bash
     python3 .agent/scripts/sre_maintenance_cockpit.py --env <stg|prd>
     ```
   - Ou executar o comando `watch` autônomo (single-pass query contra o API server com `state delta logging` ativado em `scratch_space/maintenance_<env>.log`).
   - Monitorar a taxa de cruzamento de curvas: nós legados sendo cordonados e esvaziados vs nós novos subindo como `Ready`.
   - O arquivo de log registra cada transição de estado (nós cordonados, pods em drain, instâncias deletadas na GCP), servindo como evidência cronológica para o Postmortem.

**Post-Flight (Auditoria Holística de Workloads & Paridade Integral):**
1. Guiar o Humano para reexecutar os comandos do Playbook Tático (Seção Post-Flight) incluindo a coleta de telemetria atualizada (`telemetry_post.json` e `logs_post.json`).
2. Gerar `post_flight/agent_audit_log_post.json`.
3. **Auditoria Holística de Workloads (Deployments, StatefulSets, DaemonSets & Pods):**
   - Executar a checagem automática via Cockpit:
     ```bash
     python3 .agent/scripts/sre_maintenance_cockpit.py --env <stg|prd> --mode workloads
     ```
   - Inspecionar se há Deployments ou StatefulSets com réplicas indisponíveis (`readyReplicas < replicas`).
   - Inspecionar pods em fases não-terminais anômalas (`Pending`, `CrashLoopBackOff`, `Error`, `OOMKilled`).
4. **Diff Analytics Holístico (Paridade Integral do Cluster — Regra 17):**
   - **Execução Mandatória:** Rodar `python3 .agent/scripts/cluster_parity_diff.py --pre pre_flight/pods_pre.txt --post post_flight/pods_post.txt`.
   - **Auditoria de Delta Líquido:** Verificar se $\Delta_{\text{Unhealthy}} \le 0$. Se houver qualquer novo pod em `Pending`, `CrashLoop` ou `Error`, o Gate Go/No-Go é **BLOQUEADO (`[ 🔴 GATE BLOCKED ]`)**.
   - É terminantemente proibido desconsiderar pods em `Pending` como "apenas autoscaler" ou aprovar "GO" com workloads fora do ar.
   - Validar convergência de versões (cada componente atingiu a versão target?).
   - Validar paridade de recursos (quantidade de nós, PVCs bound, capacidade de computação).
   - **Telemetry Parity:** Cruzar `telemetry_pre.json` vs `telemetry_post.json` para detectar regressões de performance.
   - **Log Divergence:** Cruzar `logs_pre.json` vs `logs_post.json` para detectar novas exceptions ou anomalias.
**Output:** Laudo SRE (artefato Markdown) com o veredito matemático do `cluster_parity_diff.py` e relatório de integridade de workloads.

## Fase 4: Propagação de Aprendizado
**Ação do Agente:**
1. Identificar mudanças de topologia detectadas no Post-Flight (ex: `istio-operator` removido, `sail-operator` adicionado, `traefik` introduzido).
2. Para cada mudança, emitir um bloco de **Correction Proposal** (conforme Regra 5 do ecossistema) para o Humano aprovar.
3. Somente após aprovação:
   - Atualizar `.agent/state/ecosystem_particularities.json` (estado do cluster).
   - Registrar tupla de aprendizado em `.agent/runtime/database/operational_learning.jsonl`.
4. Atualizar o Activity Log (`activities/<ID>/<ID>_log.json`) com o resumo final.
**Output:** Base de conhecimento atualizada e auditável.
