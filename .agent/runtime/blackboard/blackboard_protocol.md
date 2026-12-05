# BLACKBOARD PROTOCOL

O **Blackboard** é o espaço de memória global compartilhado passivamente por todos os agentes em uma sessão. Os agentes NUNCA conversam entre si. Eles apenas lêem o quadro negro, processam internamente, e escrevem novos fatos.

### Regras do Blackboard:
1. **Append-Only Factual:** Agentes escrevem apenas `[Fact]`, `[Evidence]`, `[Hypothesis]` ou `[Status]`.
2. **Strict Evidence Rule (Motor Bayesiano):** Uma `[Hypothesis]` no Blackboard NUNCA pode ter seu *Confidence Score* aumentado por dedução lógica. O aumento de confiança requer obrigatoriamente a citação de um `[Fact]` empírico extraído de um artefato pelo Operador ou Hook.
3. **Desacoplamento Absoluto:** Uma postagem no Blackboard nunca é endereçada a um agente. (Ex: Errado: "Éolo, veja essa rede". Certo: `[Fact] Network Health: Degradation detected at ingress level.`)
4. **Workflow Watcher:** O Workflow Engine (e o Kernel) observa o Blackboard. Quando as condições de um passo são atingidas (ex: *Root Cause Hypothesis* postada e *Confidence* alta), o Workflow emite o evento para avançar a máquina de estados.
5. **Lifecycle:** O Blackboard é limpo no início de cada novo trace_id (Incidente/Tarefa).
