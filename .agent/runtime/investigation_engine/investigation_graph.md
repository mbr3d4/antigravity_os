# INVESTIGATION GRAPH PATTERN

O Antigravity OS não trata incidentes como eventos isolados, mas como cadeias topológicas de dependência. Toda investigação deve construir, manter e persistir um **Grafo Causal** em `runs/<INCIDENT_ID>/investigation_state.json`.

### Regras de Topologia
1. **Ponto de Entrada (Root Node):** A investigação começa no recurso exato onde o alerta disparou (Ex: O Pod `datadog-agent-q2rhm`).
2. **Expansão Horizontal (Peers):** Se o pod falhou, verifique se outros pods no mesmo DaemonSet/Deployment também falharam.
3. **Expansão Vertical (Dependencies):** Mapear as camadas debaixo (Node, CNI, Kubelet) e de cima (Service, Ingress, LoadBalancer).
4. **Estados do Nó:** Cada nó no grafo deve possuir um `status` claro (`healthy`, `degraded`, `suspect`, `offline`).

### Exemplo de Expansão de Arestas (Edges)
Se um Pod está reiniciando:
`Alert ➔ Pod (Suspect) ➔ Node (Healthy) ➔ DaemonSet (Degraded) ➔ API Server (Unknown)`

Os agentes consultarão o grafo para decidir onde aplicar os comandos de extração de evidências (ex: Não perca tempo puxando logs do Ingress se a falha está confinada a um único Node isolado do CNI).
