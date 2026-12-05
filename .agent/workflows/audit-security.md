---
description: Varredura profunda preemptiva em logs, ResourceQuotas e pipelines em busca de falhas de segurança civil e infraestrutural (Tier 0).
---
# Workflow: Audit Security (Tier 0 & Resource Quotas)

A auditoria existe para impedir incidentes silenciosos de SSL/TLS (Cert-Manager) e vazamento civil de credenciais.

## Phase 1: Reconhecimento da Superfície de Ataque
**Goal:** Identificar as fontes de dados vitais de logs e limites do cluster atual.
**Action (The Delegation):**
- Acione a Skill `compliance-auditor` para ler o `PROJECT_MAP.md` e encontrar os logs brutos (ex: `estado_cluster_full.log`), identificando os manifestos que listam Resources Requests (CPU/Mem/Cert).

## Phase 2: Varredura Operacional e de Vulnerabilidade Sensível
**Goal:** Identificar exaustão de Cotas Reais e *Hardcoded Tokens*.
**Action (The Delegation):**
- Delegue inteligentemente a busca técnica à Skill `compliance-auditor`. Peça a rastreabilidade sobre:
  1. *ResourceQuota* nos namespaces restritos que matam pods como o Cert-Manager.
  2. Tokens JWT, AWS/GCP Keys ou Strings de conexão JDBC que vazaram nos logs expostos da aplicação.

## Phase 3: Relatório de Aderência Tier 0
**Goal:** Gerar o reporte Executivo que bloqueia *Deploys* irregulares.
**Action (The Delegation):**
- Invoque a Skill `plan-writing` unida a `compliance-auditor` para compilar os achados num sumário limpo, exigindo ação de contenção antes de seguir para *Production*.
