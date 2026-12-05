---
name: datadog-troubleshooting
description: Habilidade do Argos para guiar o Troubleshooting no Datadog, identificar ofensores de logs/APM e investigar alertas de Quotas de Indexação.
---

# Datadog Troubleshooting Skill

**Propósito:** Especializar o agente Argos (ou o Ecossistema SRE) na investigação interativa e passo a passo de incidentes e alertas provenientes do Datadog (especialmente saturação de quotas de logs e ofensores de volumetria).

**Usuários Frequentes:** `argos`
**Regra Mestra:** Nunca jogue a resposta final de cara. Guie o operador humano pelos painéis e dashboards do Datadog, exigindo feedback empírico (Socratic Gate de Observabilidade).

---

## Passo 1: Triagem do Alerta (Focalização Inicial)

Quando o humano invocar um problema de Datadog (ex: "Esgotamento de cota de indexação de logs em STG"), você **DEVE** inquirir:

1. **Impacto:** Em qual ambiente (STG, PRD, DEV) ocorreu o alerta?
2. **Horizonte:** Qual foi o exato momento de estouro (timeframe) para isolar na busca?

## Passo 2: O Protocolo de Identificação de Ofensor (Logs Quota)

Se o incidente for de **Indexação de Logs**, instrua o humano a executar a identificação cruzada.

**Forneça este bloco de instruções exato para o humano seguir:**

> 👁️ **As Lentes de Argos - Passo a Passo para Identificar Ofensor de Logs:**
>
> 1. **Dash Customizado Lab:**
>    - Acesse: [Dashboard Consumo Datadog Lab](https://app.datadoghq.com/dashboard/gjt-san-piw/consumo-datadog---lab)
>    - Ajuste o timeframe para o momento da anomalia ou para as últimas horas.
>    - Analise o painel de Top Services. Qual serviço está monopolizando a ingestão?
>
> 2. **Dash Nativo Datadog (Integration Usage):**
>    - Acesse: [Logs Estimated Usage](https://app.datadoghq.com/dash/integration/logs_estimated_usage)
>    - Verifique qual index (`logs-stg`, `logs-prd`) bateu a *Quota*.
>    - Valide o pico no gráfico de volumetria. Corrobora com o serviço encontrado no passo anterior?
>
> 3. **Retorne o veredicto:** Quem é o ofensor listado no topo?

## Passo 3: Avaliação de Impacto e Solução de Contorno (Remediação Temporária)

Quando o humano informar o serviço ofensor (ex: `se-smartlink-bs-service-core`):

1. Confirme se é um serviço Crítico ou Não-Crítico.
2. **Cota:** Lembrete de Sistema -> A cota de indexação do Datadog, caso esgotada, **só é renovada diariamente às 11:00 AM (Horário Padrão verificado)**. Até lá, o ambiente fica sem ingestão de logs do indexador afetado.
3. **Plano de Contenção Imediata:** 
   - Propor a **desativação temporária da telemetria (Datadog Agent/Annotations)** no Deployment do ofensor via Kubernetes (para evitar o consumo imediato da nova cota assim que renovar) ou reduzir drasticamente o *log level* via ConfigMap/Variáveis de Ambiente.
4. Instruir que a equipe responsável (Squad) seja acionada para consertar a tagarelice (excesso de logs, verbosidade `DEBUG` indevida).

## Passo 4: Registro em Memória

Todo incidente resolvido usando este playbook deve ter seus artefatos exportados para um `.md` na pasta `runs/INC-*/`, contendo quem foi o ofensor, como foi descoberto e o workaround, marcados com `status: PENDING_INGESTION` para que Héstia os arquive na memória do ecossistema.

## Passo 5: Controle Cirúrgico de Ingestão (Autodiscovery)

Caso seja necessário conter o vazamento ou tagarelice de logs diretamente na fonte, guie o humano a utilizar o **Datadog Autodiscovery**:

1. **Inspecionar:** Instrua o humano a rodar `kubectl get pod <pod-ofensor> -n <namespace> -o yaml | grep datadog`.
2. **Roteamento de Logs (`ad.datadoghq.com`):** Para desativar a coleta de logs de um container específico, a anotação `ad.datadoghq.com/<container-name>.logs` deve ser removida do *Deployment*, ou seu valor deve ser alterado para configurar filtros de exclusão.
3. **Unified Tagging (`tags.datadoghq.com`):** Lembre o humano que as métricas de APM dependem das labels `tags.datadoghq.com/env`, `service` e `version`. Modificar essas tags afeta os dashboards, mas não para a volumetria de logs.
4. **Ação:** O humano deve aplicar a remoção da anotação de logs via Kustomize ou edição direta (em caso de emergência SEV-1) para estancar o consumo da Cota instantaneamente.
