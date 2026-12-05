---
description: Planejador preemptivo de redimensionamento em massa focado nas extremidades Cloud (Node Limits & Cluster Autoscaler).
---
# Workflow: Capacity Planning & Cloud Elasticity

Prevenção massiva contra escassez de provisionamento da AWS ou GCP. Foco em Hardware, não em Software.

## Phase 1: Sensoriamento Termal Físico do Cluster
**Goal:** Entender onde batem os telhados virtuais (limites) e físicos da infraestrutura cloud.
**Action (The Delegation):**
- Invoque a Skill `cloud-architect` para inspecionar métricas ativas ou antigas sobre o *Cluster Autoscaler* (Pods não agendáveis, Node Group max_size limitations). 
- Levante o retrato em bloco dos Limites Node-to-Pod globais usando o que a Skill técnica sugerir ser correto pelo SO.

## Phase 2: Diagnóstico Preditivo (Capacity Plan)
**Goal:** Emitir previsão clara de choque e insuficiência latente.
**Action (The Delegation):**
- A Skill cruzada ao `plan-writing` deverá formatar um laudo indicando quando a atual configuração AWS/GCP (Hard limits) colapsará a alocação de pods "Pending", exigindo uma elevação manual de NodeGroups ou a troca dos Types EC2/GCE.
