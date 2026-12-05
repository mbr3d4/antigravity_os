# GATE: ARCHITECTURAL GROUNDING (KERNEL GATES)

**MANDATORY: Nenhum agente (Zeus, Cassandra, Argos, Aletheia, Debugger) pode emitir diagnóstico de causa raiz, calibrar alertas PromQL ou criar/refatorar dashboards para qualquer componente ou namespace sem antes cumprir o Gate de Ancoragem Arquitetural.**

---

## 1. O Contrato de Ancoragem Arquitetural Pré-Voo
Antes de analisar métricas ou propor alterações no cluster, o agente deve emitir internamente o objeto de ancoragem:

```yaml
architectural_grounding:
  target_component: webhook-service
  namespace: webhook-service
  sources_consulted:
    - docs/architectures/reactive_webhook_architecture.md
    - docs/architectures/reactive-webhook/
  status: GROUNDED # [GROUNDED | GAP_DETECTED_CURIOSITY_ACTIVE]
  key_findings:
    topology:
      active_deployments: [api3, logs2, manager2, worker-flow, worker-receiver-amqp, worker-receiver-validator-amqp, worker-sender-rest, worker-writer2]
      deprecated_deployments: [frontend, api2, client, manager, worker, worker-writer, worker2]
    queues:
      writer2_queue: on_demand_mongodb_writes # Backlog 0 is normal and expected
      receiver_amqp_queue: high_throughput_consumed_instantly
    ingress:
      active: [api3, api3-legacy-compatibility, logs2]
      deprecated: [frontend, client]
```

---

## 2. As 3 Leis da Ancoragem Arquitetural
1. **Design precede Métrica:** A métrica não mente, mas é cega. Uma fila com zero mensagens pode ser um desastre em um pipeline síncrono ou a perfeição operacional em uma fila sob demanda. O design pretendido é o padrão-ouro de comparação.
2. **Topologia Viva vs Resíduos:** Nenhuma métrica de erro (ex: 503) pode ser atribuída à instabilidade do sistema sem antes verificar se o componente gerador é parte da arquitetura ativa ou um resíduo de versão (zombie resource).
3. **Curiosidade Ativa em Caso de Gap:** Se o componente não possuir blueprint no acervo local, o agente deve suspender conclusões definitivas, acionar o Modo Zeus Curioso e mapear a arquitetura via cluster probes e comunicação com o operador.

