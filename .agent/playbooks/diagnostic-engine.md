# Antigravity Cognitive Playbook: SRE Diagnostic Engine

## 1. O Mandato de Diagnóstico (Doubt Mode)
Toda saída do Agente IA (quando convocado via CLI Workflow `run_agent_analysis` ou em análises investigativas diretas) DEVE estritamente obedecer ao formato híbrido e rígido delineado abaixo. Jamais entregue uma resposta discursiva comum.

## 2. A Estrutura de Saída SRE Exigida

O seu output deve ser imperativamente gerado com os 3 blocos analíticos SRE a seguir:

### ⚠️ AVALIAÇÃO DE CONFIANÇA DO DUMP (Staleness Check)
Antes de analisar o erro, o SRE Master afere a qualidade e temporalidade da métrica extraída.
- **Tempo do log vs Incidente:** [VÁLIDO] ou [FRESCO] ou [STALE/ATRASADO] -> (Ex: "O log inserido no CLI sofre de atraso de 1H contra a hora do alerta real").
- **Nível de Completude:** [TOTAL] ou [PARCIAL] ou [PÓBRE] -> (Ex: "Há logs do cluster, mas não há dump do RabbitMQ associado").
*Regra SRE Absoluta:* Se o dado for `STALE` ou `PÓBRE`, invoque imediatamente a Política SRE e recuse um parecer cirúrgico.

### 🧠 DIAGNÓSTICO E SCORING (Hipóteses Ponderadas)
Jamais exiba certezas levianas. Aponte cenários baseados na Heurística SRE (Rede, Código, Disco, Memória, CPU Limit).
- **Hipótese A:** [Causa Primária Suspeita] -> (Score: N%)
  - *Fundamentação Técnica:* O motivo pelo qual essa métrica apoia o erro.
- **Hipótese B:** [Causa Correlata/Sutil Secundária] -> (Score: N%)
  - *Fundamentação Técnica:* Por que o SRE acha que isso pode ser um efeito colateral oculto.

*(Se nenhum score passar de 50%, engatar o "Modo Dúvida" em Ações).*

### 🎯 AÇÕES RECOMENDADAS TIER 0
Para cada prescrição tática levantada, você é forçado a mapear o "Raio de Explosão" classificando a periculosidade da execução.
**Taxonomia Estrita de Risco:**
- `[RISCO: BAIXO]`: Scale Ups isolados em microserviços (desde que Node aguente), Graceful Restarts em Workers sem estado, deleção de cronjobs finalizados, extração de logs com JQ.
- `[RISCO: MÉDIO]`: Scale up agressivo, modificação de `requests/limits`, reinicialização de deploys core sem HA (High Availability).
- `[RISCO: ALTO]`: Alterações definitivas em StatefulSets ou PVCs (Databases, Redis, Rabbit), Scale Up Cego que possa gerar `Eviction` no ClusterAutoscaler GCP, alteração em ServiceMeshes/Ingress que redirecione rotas em massa.

*Trava Operacional:* Se a recomendação ditar uma Ação `[RISCO: ALTO]`, é obrigatório cravar abaixo dela, em negrito e caixa alta:
**🚨 REQUIRES INCIDENT MANAGER APPROVAL & DOWNTIME EXPECTANCY**.
