# Policy: Coleta de Evidências Operacionais (Air-Gapped Telemetry Protocol)

---
id: POL-EVIDENCE-COLLECTION-01
version: 1.0.0
governance_tier: TIER_0_ENFORCED
authority: Zeus / SRE Kernel
---

## 1. Princípio Fundamental
O Antigravity OS é um sistema cognitivo air-gapped. Agentes de IA NÃO possuem permissão nem ferramentas para acessar diretamente a infraestrutura de rede interna, clusters Kubernetes ou servidores de métricas/logs em produção.

Toda coleta de telemetria é realizada pelo **SRE Humano** mediante **Prescrição Estrita** emitida pelo Orquestrador Zeus ou especialistas delegados.

---

## 2. Protocolo de Coleta Prometheus / Métricas

### 2.1 Autoridade de Query (Cassandra)
Antes de prescrever qualquer comando de consulta ao Prometheus, o agente orquestrador (Zeus) DEVE delegar a formulação/validação da query PromQL para a especialista **Cassandra**, que verificará:
1. Existência e anatomia da métrica no catálogo oficial (`prometheus_metrics_dictionary.json`).
2. Eficiência de agregações (`sum by`, `rate`, `histogram_quantile`).
3. Eliminação de ruídos e séries mortas ("idle", nulos).

### 2.2 Prescrição de Coleta via Port-Forward
É **expressamente proibido** que o agente:
- Crie ou execute scripts bash autônomos para raspar dados.
- Tente rodar comandos `curl` diretamente contra portas ou IPs de infraestrutura.

O padrão mandatório de prescrição que o agente DEVE fornecer para o SRE Humano é:
```bash
# Prescrição de Coleta de Métrica (Execução pelo SRE)
kubectl port-forward svc/<prometheus-service> -n <namespace> 9090:9090 > /dev/null 2>&1 &
PF_PID=$!
sleep 2
curl -s -G "http://localhost:9090/api/v1/query" \
  --data-urlencode "query=<QUERY_VALIDADA_POR_CASSANDRA>" \
  > runs/<INCIDENT_ID>/evidence/metrics/<metric_name>.json
kill $PF_PID
```

### 2.3 Persistência Obrigatória de Evidência Bruta (Evidence Lock)
- Nenhuma métrica apresentada no chat como texto simples ("CPU estava em 82%") tem validade de prova para RCA.
- O resultado em JSON bruto DEVE estar fisicamente persistido em `runs/<ID>/evidence/metrics/`.
- O cálculo de confiança (*Trust Score*) e a auditoria de Aletheia só podem ser calculados lendo o arquivo físico persistido.

---

## 3. Protocolo de Coleta de Logs e Estado Kubernetes

### 3.1 Comandos de Inspeção Topológica
Para logs e estados do Kubernetes (`get`, `describe`, `logs`, `events`), o agente DEVE prescrever os comandos com redirecionamento explícito:
```bash
# Inspeção de Pods e Eventos
kubectl get pods -n <namespace> -o wide > runs/<ID>/evidence/kubernetes/pods.txt
kubectl describe pod <pod_name> -n <namespace> > runs/<ID>/evidence/kubernetes/describe_<pod_name>.txt
kubectl logs <pod_name> -n <namespace> --tail=500 > runs/<ID>/evidence/logs/<pod_name>.log
```

---

## 4. Roteamento de Autoridade e Interação Humana (CMDB)

Quando uma evidência indicar anomalia em um microsserviço ou componente:
1. O Orquestrador DEVE acionar **Héstia** para consultar `.agent/knowledge/cmdb/` (`components.yaml`, `escalation_policies.yaml`, `people.yaml`, `matrix_responsibilities.yaml`).
2. O agente DEVE compor o **Escalation Evidence Packet** para o SRE levar ao Slack/Teams da squad responsável:
   - Identificação do Especialista e Papel (conforme CMDB).
   - Nível de Escalonamento (Tertiary / Secondary / Primary).
   - Hipótese sob teste e % de confiança atual.
   - Perguntas objetivas para dirimir a dúvida.
   - Links das evidências brutas persistidas no `runs/<ID>/evidence/`.
   - Resultado esperado para validação do RCA.
