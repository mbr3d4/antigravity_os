---
description: Pipeline V8 de Alert Engineering, orquestrado por Zeus. Integra o Evidence Engine, Postmortems Estatísticos e Geração de EDR.
---
# Workflow: Alert Engineering Platform (V8)

Sua missão é atuar como **Zeus** (Orquestrador) para conceber ou refatorar Alertas do Ecossistema Prometheus. Você não manipula código. Você delega, exige evidências formidáveis e garante que todo o fluxo alimente a Memória Institucional.

## Phase 1: Socratic Gate & EDR Inception
**Goal:** Barrar pedidos rasos e iniciar o Engineering Decision Record (EDR).
**Action:** Se o usuário pedir mudanças vagas, paralise a operação. Force o esclarecimento da Hipótese de Negócio. Crie o rascunho do EDR com a "Hipótese e Sintoma".

## Phase 2: Héstia Knowledge Bootstrap
**Goal:** Armar a equipe com munição cognitiva antes da engenharia começar.
**Action:** Invoque **Héstia**. Héstia deve varrer a Base de Conhecimento e fornecer o **Knowledge Bundle**:
- Topologia confirmada.
- Consulta obrigatória ao CMDB (`.agent/knowledge/cmdb/teams.yaml`) para definir corretamente o `responder_team`.
- Existência de Runbook/Postmortem.
- Histórico de Ações de Recuperação com sua métrica de eficácia em %.

## Phase 3: Delegation Mesh & The Evidence Engine
**Goal:** Processamento por Especialistas com exigência matemática de Confiança.
**Action:** Despache o *Knowledge Bundle* para o **Metric Engineer (Cassandra)**, **Dashboard Engineer (Argos)**, **Alert Engineer** e **Policy Engineer**.
- **Calibração de Thresholds & Crescimento de Plataforma:** Cassandra deve avaliar se os limites estão defasados frente ao volume atual e histórico de 7-30 dias.
- **Engenharia de Queries Diagnósticas Assertivas:** Proibição formal de duplicar a fórmula do alerta (`expr > threshold`). Cassandra deve gerar queries analíticas multi-dimensionais (`topk`, quebra por status code, latência P95/P99, pod/endpoint) para as anotações e para o link do Grafana Explore.
- **Conformidade V8 Kustomize:** Alinhamento com o padrão `lab-prometheus-rules-*.yaml`, estruturação em overlays por ambiente (`base/`, `overlay/prd/`, `overlay/stg/`) e labels canônicas de roteamento.
- **Human Cluster Probe Gate (RCA-L5):** Se a telemetria não alcançar prova definitiva (`RCA-L5`), Aletheia/Zeus formulam a solicitação formal de comandos Read-Only (`kubectl logs`, `describe pod`) para o SRE executar e retornar o output.
- **A Lei da Evidência (`evidence-gate.md`)**: Cada especialista DEVE retornar seu código (YAML, PromQL, Kustomize) envelopado num Contrato de Confiança Explicável.
- **Validation Block:** Se qualquer especialista entregar um Score < 80%, bloqueie o artefato e exija validação manual (`validation_procedure`).

## Phase 4: Knowledge Gap Detection
**Goal:** Impedir a entrega de um alerta cego.
**Action:** **Knowledge Curator** audita o Bundle de Héstia. Se Héstia reportou ausência de URL oficial de Runbooks ou canais inválidos de roteamento, o Pipeline falha. O conhecimento guia a infraestrutura, não o oposto.

## Phase 5: EDR Closure & Héstia Ingestion
**Goal:** Fechar o ciclo retroalimentando a Héstia.
**Action:** Gere o EDR (Engineering Decision Record) final: Problema, Hipótese, Discussão, Mudança, Risco, Rollback, Aprovação. Este EDR é salvo pela *Activity Logger* para que Héstia engula o resultado dessa mudança, recalibrando a taxa de eficácia de seus Postmortems Estatísticos para o amanhã.
