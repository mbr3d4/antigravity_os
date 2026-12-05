---
description: "Operational Learning Loop (Incident-to-Observability) - Gera painéis diagnósticos e fechamento de gaps de observabilidade baseados em investigações empíricas pós-incidente."
trigger: "/diagnostic-loop"
agents: ["orchestrator", "argos", "hestia"]
skills: ["argos-dashboarding", "architecture", "systematic-debugging"]
---

# Operational Learning Loop (Diagnostic Dashboard Engine)

Este workflow (acionável via `/diagnostic-loop <INCIDENT_ID>`) é a ponte entre a **Memória Operacional** (Postmortems/Incidentes) e a **Inteligência Operacional** (Dashboards Diagnósticos). 
Seu objetivo primário NÃO é despejar métricas genéricas (como CPU/Memória), mas sim **responder arquiteturalmente ao gap diagnóstico**: *"O que faltou para diagnosticar este problema mais rápido?"* e modelar a cadeia causal de falha visualmente.

> 🛑 **CRITICAL RULE (Governança Experimental - Sandbox Mandatory)**: O agente JAMAIS sobrescreve o dashboard oficial de um componente automaticamente. Todo JSON gerado por este workflow DEVE OBRIGATORIAMENTE nascer no domínio `99 - Experimental / Sandbox` (`domain:99-experimental`). Apenas um humano aprova a promoção para o domínio oficial.

## The 10-Step Operational Learning Pipeline

### 1. Context Ingestion
**Goal**: Carregar a memória do incidente.
**Action**: Héstia (Knowledge Curator) é invocada para ler os dados do incidente fornecido: `investigation_state.json`, `features.json`, linha do tempo no `events.jsonl` e as evidências brutas de `runs/<INCIDENT_ID>/`.

### 2. Incident Signal Extraction
**Goal**: Extrair sinais específicos (OOMKilled, HTTP 5xx, Eviction) que ocorreram no incidente.
**Action**: Extrair as palavras-chave operacionais exatas das falhas. O agente não busca "CPU", busca o mecanismo exato do sintoma registrado no Postmortem.

### 3. Diagnostic Gap Analysis
**Goal**: Identificar o que dificultou ou alongou a investigação empírica.
**Action**: Avaliar o incidente e construir um objeto de Gap. Exemplo:
```json
{
  "gap": "Não havia correlação visual entre memória do pod e reinícios",
  "evidence": "Investigação precisou consultar 4 dashboards diferentes",
  "impact": "Aumentou o tempo de diagnóstico em 15 minutos",
  "recommendation": "Criar painel combinado de memory pressure + restarts"
}
```

### 4. Dashboard Audit
**Goal**: Evitar duplicação cognitiva.
**Action**: Héstia escaneia os dashboards existentes (via repositório ou ConfigMaps). Se um painel de gap já existir em outro lugar, ele será importado ou referenciado em vez de duplicado.

### 5. Metric Correlation
**Goal**: Vincular sinais empíricos (Sintomas) às métricas Prometheus reais (Mapeamento do Catálogo).
**Action**: O Agente consulta o catálogo `data/metrics/` para traduzir o sinal para queries. (ex: `OOM` -> `kube_pod_container_status_last_terminated_reason`).

### 6. Diagnostic Model Construction
**Goal**: Desenhar a Cadeia Causal Diagnóstica ANTES de desenhar o Grafana.
**Action**: O agente constrói um modelo intermediário que mapeia a investigação:
```json
{
  "component": "<NOME_COMPONENTE>",
  "incident": "<INCIDENT_ID>",
  "diagnostic_chain": [
    { "signal": "memory_pressure", "metric": "container_memory_working_set_bytes" },
    { "signal": "restarts", "metric": "kube_pod_container_status_restarts_total" }
  ]
}
```

### 7. Dashboard Generation (Argos Execution)
**Goal**: Argos aplica a skill `argos-dashboarding`.
**Action**: Gera o layout visual refletindo a Cadeia Diagnóstica. O Dashboard DEVE conter obrigatoriamente as tags de rastreabilidade:
```json
"tags": [
  "domain:99-experimental",
  "diagnostic",
  "generated-by-antigravity",
  "incident:<INCIDENT_ID>",
  "requires-human-review"
]
```

### 8. Validation
**Goal**: Garantir que as queries do JSON refletem as labels corretas para não falharem.
**Action**: Auditoria nas queries (uso de `rate()` adequado, agregação por namespace).

### 9. Sandbox Publication (JSON & ConfigMap)
**Goal**: Disponibilizar o código em formato IaC.
**Action**: O agente deve gerar DOIS artefatos primários na pasta apropriada:
1. `diagnostic-<component>-v1.json` (Para Grafana API import)
2. `diagnostic-<component>-configmap.yaml` (Para GitOps/Kubernetes)

### 10. Human Review & Promotion
**Goal**: Handoff final de Governança.
**Action**: O Workflow notifica o Humano (via Chat/Prompt) sobre a existência do novo dashboard diagnóstico gerado no Sandbox. Exige a aprovação (APPROVE/REJECT) para promovê-lo no futuro ao domínio principal do componente.
