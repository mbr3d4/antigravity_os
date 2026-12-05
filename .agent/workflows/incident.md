---
description: Universal Investigation Engine - Cognitive SRE workflow for causal expansion and agnostic root cause analysis.
default_llm_tier: TIER_1
---

# Universal Investigation Engine (SRE Master Workflow)

This workflow replaces technology-specific troubleshooting guides. It operates as a recursive causal graph engine to isolate faults purely based on evidence and cognitive functions.

> 🛑 **CRITICAL RULE (Suspect Validation Protocol)**: A componente suspeita NUNCA pode ser declarada como causa raiz sem investigação específica. É proibido declarar RCA baseado apenas em correlações de nível superior.

## GLOBAL PROTOCOL: The Case Contract (V7) - MANDATÓRIO
**Goal**: Substituir a orquestração via chat e logs flat pela arquitetura baseada em Event Sourcing e Grafos Causais. Toda a investigação deve convergir para o contrato de *Case*.
**Action**: Em **todas as fases da investigação**, o Agente DEVE OBRIGATORIAMENTE atualizar o estado persistente do incidente, e apenas após isso, responder ao usuário:

1. **Event Sourcing (`runs/<ID>/events.jsonl`)**: Ao invés de narrar "eu pensei" no chat, anexe uma linha JSON no arquivo `events.jsonl` contendo o `timestamp`, `actor`, `event` e `payload`. Toda ação (pesquisa de KI, falha, coleta de evidência, dedução) é um evento.
2. **Investigation Graph (`runs/<ID>/graph.json`)**: Mantenha o arquivo do grafo atualizado com a topologia (nodes e edges) e a confiança (`confidence`) atual.
3. **Specialist Reports (`runs/<ID>/reports/`)**: Qualquer sub-agente acionado (ex: Especialistas de RabbitMQ, Métricas, Aletheia) não deve jogar suas análises detalhadas no chat. Eles devem escrever arquivos Markdown descritivos na pasta `/reports/` e sinalizar o evento no `events.jsonl`.

*O descumprimento do Contrato de Case é considerado uma violação crítica da arquitetura SRE (Tier-0).*

## Phase 1: Precedent-Driven Memory Gate & Institutional Context (MANDATÓRIO)
**Goal**: Impedir a reinvenção da roda e eliminar investigações exploratórias desnecessárias, priorizando o conhecimento de casos passados já resolvidos (Case-Based Reasoning).
**Action**:
1. **Precedent Matching (Busca de Precedentes por Assinatura de Sintoma):** Antes de formular qualquer hipótese em branco, cruze a assinatura do sintoma (alerta, componente, erro, comportamento visual) com a base histórica:
   - `.agent/data/learning/experiences.jsonl` (Padrões e heurísticas descobertos).
   - `runs/` (Casos e investigações passadas).
   - `docs/postmortems/` e `docs/journal/` (Histórico de incidentes).
2. **Fast-Probe do Precedente (Teste Cirúrgico Imediato):** Se existir precedente com assinatura similar (ex: Prometheus OOM em No data, double-scraping em RabbitMQ, cache CloudFront em 500, Cilium em DNS), o agente DEVE formular imediatamente a **Hipótese do Precedente** e prescrever ao humano o comando exato para validar ou descartar essa causa raiz no **Passo Zero**.
   - Se validado: **Causa Raiz isolada em < 5 minutos!** Segue para remediação sem rodar probes na aplicação.
   - Se descartado: Prossiga para a árvore causal exploratória (Phase 2 em diante).
3. Solicite o contexto institucional usando pesquisas nos dumps ou arquivos existentes: `overview(component)`, `correlate(component)`, `impact(component)`.
4. Imprima o bloco YAML de contexto enriquecido:
```yaml
institutional_context:
  precedent_match: true/false
  precedent_incident_id: "INC-..."
  primary_hypothesis_from_precedent: "..."
  related_runbooks: []
  related_alerts: []
  confidence: "high_precedent" # ou exploratory
```
> **Regra Fundamental**: Precedentes são a nossa hipótese inicial prioritária número 1. Se o precedente for confirmado, a investigação fecha por curto-circuito. Se for falseado, a evidência guia a expansão.

## Phase 1.5: The Reverse O11y Fast-Probe Gate (A Lei da Triagem Reversa de Observabilidade)
**Goal**: Eliminar até 90% do tempo de investigação (MTTD) em incidentes de visibilidade ("No data" ou falha de alertas), invertendo o fluxo de análise de trás para frente (Top-Down / Datasource-First).
**Heurística de Interconexão Histórica**: Quando um painel no Grafana ou consulta no Grafana Explore apresentar "No data", a probabilidade de falha residir na infraestrutura de observabilidade (Prometheus TSDB, Thanos, OOMKilled ou WAL replay) é historicamente elevada.
**Action**:
1. **Probe Instantâneo de Ingestão (Passo Zero Obrigatório):** Antes de investigar workloads, pods de exporters, logs de aplicação ou portas de rede, prescreva a verificação da saúde do backend de métricas:
   - `kubectl get pods -n <metrics-namespace> -o wide` (verificar se há restarts em `prometheus-*` ou `thanos-*`).
   - `kubectl describe pod <prometheus-pod> -n <metrics-namespace> | grep -E "State:|Reason:|Last State:"` (verificar `OOMKilled` ou `CrashLoopBackOff`).
   - Probe HTTP de readiness: `wget -qO- http://localhost:9090/-/ready` ou port-forward rápido.
2. **Short-Circuit Rule (Regra de Curto-Circuito Imediato):** Se o Prometheus ou Thanos estiver com restarts elevados, em CrashLoopBackOff, OOMKilled ou respondendo `HTTP 503 Service Unavailable`, o agente DEVE interromper qualquer investigação na aplicação ou exporter. A causa do "No data" está sumariamente isolada na indisponibilidade do TSDB.

## Phase 2: Classificação e Descoberta Topológica (Incident Triage & Topology)
**Goal**: Identificar a natureza do incidente, preparar o *Case* e descobrir ONDE as coisas rodam.
**Action**:
1. Inicialize a estrutura do **Case** criando as pastas `evidence/`, `reports/`, `artifacts/` e `audit/` dentro de `runs/INC-YYYYMMDD-<ID>/`.
2. Crie o arquivo `graph.json` inicializando a árvore causal com o Alerta como nó raiz.
3. Solicite extrações amplas de estado: `kubectl get ingress,svc,deployment,statefulset,pods -A | grep <keyword>`.
   > 🛑 **[ANTI-HALLUCINATION LOCK]**: É estritamente proibido usar a ferramenta `run_command` para executar estes comandos. Gere os comandos em um bloco bash e peça para o HUMANO executá-los e depositar na pasta `evidence/`.
4. Registre a criação do Case no `events.jsonl`.

## Phase 3: Coleta de Evidências Universal (Evidence Collection)
**Goal**: Extração mandatória de metadados empíricos do alerta de nível superior.
**Action**:
Para CADA nó sob investigação no grafo, é **estritamente obrigatório** extrair as verdades fundamentais:
1. `describe` (Events, Mounts, Secrets, ConfigMaps, Arguments, Readiness).
2. `logs` (Stacktraces, Error codes, Timeouts).
3. `events` (Cluster-wide scheduling, OOMKilled, Evictions).

## Phase 4: Evidence Validation Gate
**Goal**: Impedir conclusões prematuras e separar inferência de fato.
**Action**:
Preencha e valide o seguinte checklist antes de formular hipóteses:
```yaml
rca_validation:
  topology_confirmed: true/false
  evidence_collected: true/false
```

## Phase 5: Hypothesis Generation
**Goal**: Identificar suspeitos por correlação global, SEM declarar RCA.
**Action**:
Se as evidências apontam para um causador adjacente (ex: logs mostram erros constantes referentes a um namespace específico), declare a detecção do suspeito e PARALISE a declaração de RCA.
```yaml
suspect_detected:
  action: mandatory_investigation
  status: hypothesis
```

## Phase 6: Suspect Investigation (Suspect Validation & CMDB Escalation Protocol)
**Goal**: Isolar e investigar forense e especificamente o componente/namespace suspeito.
**Action**:
1. **Héstia Lookup & CMDB Authority Integration**: Antes de prescrever coletas avançadas ou escalonamento, consulte obrigatoriamente a herança do suspeito no CMDB local (`.agent/knowledge/cmdb/`):
   - Leia `components.yaml` para identificar o time (`team`).
   - Leia `escalation_policies.yaml` para identificar a cadeia de acionamento (`escalation_chain`).
   - Leia `people.yaml` para traduzir os IDs para nomes reais (ex: `service_owner` para `webhook-service`).
   - Gere o **Escalation Evidence Packet** para suporte humano no Slack/Teams com hipóteses, confiança %, perguntas objetivas e links das evidências persistidas.
2. **Evidências Específicas**: Solicite extração **restrita** ao namespace suspeito:
   - `kubectl get deploy,statefulset,daemonset -n <suspeito> -o wide > runs/<ID>/evidence/kubernetes/deployments.txt`
   - `kubectl get pods -n <suspeito> -o wide > runs/<ID>/evidence/kubernetes/pods.txt`
   - `kubectl describe pod <POD> -n <suspeito> > runs/<ID>/evidence/kubernetes/describe_<POD>.txt`
   - `kubectl get events -n <suspeito> --sort-by=.lastTimestamp > runs/<ID>/evidence/kubernetes/events.txt`
   > 🛑 **[ANTI-HALLUCINATION LOCK]**: JAMAIS tente rodar essas extrações sozinho via `run_command` ou scripts autônomos. Solicite ao humano.
3. **Métricas & Validação PromQL (Cassandra Delegation)**: O Orquestrador DEVE delegar a formulação da query para **Cassandra** para validação contra o catálogo oficial (`prometheus_metrics_dictionary.json`).
4. **CNI Sanity Check (Cilium)**: Se o sintoma primário for perda repentina de visibilidade em componentes aleatórios ou falha de comunicação DNS, force a inspeção da camada de rede do nó afetado: `kubectl get pods -n kube-system -l k8s-app=cilium -o wide`. Suspeite ativamente de problemas de negociação de MTU.
5. **Internal API & Metrics Collection (Port-Forward Protocol)**: Sempre prescreva comandos bash explícitos para execução direta pelo SRE Humano, gravando a evidência bruta no diretório do run:
   ```bash
   # Prescrição de Coleta Explícita para o SRE
   kubectl port-forward svc/<prometheus-service> -n <namespace> 9090:9090 > /dev/null 2>&1 &
   PF_PID=$!
   sleep 2
   curl -s -G "http://localhost:9090/api/v1/query" \
     --data-urlencode "query=<QUERY_VALIDADA_POR_CASSANDRA>" \
     > runs/<ID>/evidence/metrics/<metric_name>.json
   kill $PF_PID
   ```
   > 🛑 **[EVIDENCE LOCK]**: É expressamente proibido declarar conclusões de RCA sem que o arquivo de evidência bruta esteja gravado fisicamente em `runs/<ID>/evidence/`.

## Phase 7: Hypothesis Validation
**Goal**: Avaliar as evidências exclusivas do suspeito coletadas na Fase 6 contra a hipótese inicial.
**Action**:
Classifique as conclusões finais com base na escala estrita de *Confidence Score*:
- `0-40`: Speculation
- `41-70`: Hypothesis
- `71-84`: Probable Cause
- `85-100`: Root Cause Confirmed

## Phase 8: RCA Declaration & Independent Verification Protocol (IVP)
**Goal**: Consolidar a causa raiz sob o escrutínio de Aletheia (Auditora).
**Action**:
1. **Obrigatório:** O Agente Orquestrador (Zeus) **NÃO PODE** declarar o incidente resolvido. Ele deve solicitar a Aletheia que gere a Matriz de Auditoria Multidimensional (`audit_report.json` em `runs/<ID>/audit/`), calculando o `overall_score`.
2. Apenas se o *Verification Score* de Aletheia permitir, o SRE Agent avança. Caso contrário, deve retroceder e pedir mais evidências.

## Phase 9: Remediation Handoff & Knowledge Ingestion
**Goal**: Acionar o Especialista de Domínio para corrigir o problema isolado e gerar laudos detalhados.
**Action**:
1. **Invocação do Especialista**: Com o RCA definitivo em mãos e auditado, invoque o Especialista apropriado. O Especialista gerará seu laudo na pasta `reports/` (ex: `reports/rabbit_specialist.md`).
2. O Especialista também deve colocar qualquer artefato executável (Patch YAMLs, Helm overrides) na pasta `artifacts/`.
3. Registre todas as delegações no `events.jsonl`.

## Phase 10: The Operational Saga (Epic Debrief) & Continuous Learning
**Goal**: Empacotar o *Case* unificado para servir de dataset e alimentar o **Aprendizado Operacional** do Antigravity.
**Action**:
1. O Orquestrador (Zeus) garante que o `runs/<ID>/features.json` está formatado e completo. 
2. A narrativa de fechamento de Zeus deve usar os dados do `events.jsonl` e `graph.json` para explicar o ciclo completo do incidente.
3. **[MANDATORY - THE LEARNING TRIGGER]**: Antes de fechar o incidente, o agente DEVE OBRIGATORIAMENTE acionar o Barramento de Eventos de Aprendizado para que o sistema evolua com base nesta experiência:
   ```bash
   python3 .agent/scripts/learning_bus/outcome_recorder.py --incident-id "<ID>" --incident-type "<TYPE>" --strategy "<STRATEGY_USED>" --tools "<TOOLS_JSON>" --knowledge "<KNOWLEDGE_JSON>" --outcome "<OUTCOME_JSON>" --evidence "<EVIDENCE_JSON>"
   
   python3 .agent/scripts/learning_bus/event_dispatcher.py
   ```
4. **Diagnostic Dashboard Recommendation**: O orquestrador OBRIGATORIAMENTE avalia se um novo painel diagnóstico pode acelerar incidentes futuros similares. Se sim, ele gera a recomendação explicitamente: "Diagnostic Dashboard Recommended" e instrui o humano a executar `/diagnostic-loop <INCIDENT_ID>`.
5. **SRE Garbage Collection**: Ao final da narrativa, forneça o comando `tar && rm` para empacotar o Case inteiro para arquivamento e limpar o disco do Operador localmente.
6. **Omnipresent Journaling**: O agente DEVE gravar o sumário do incidente, a causa raiz e a resolução no diário do Obsidian (`docs/journal/YYYY/MM/YYYY-MM-DD.md`).
7. **Mandatory Interaction Learning Report**: Emitir o bloco de nota de aprendizado cognitivo categorizando L1 a L4 ao final da interação.

