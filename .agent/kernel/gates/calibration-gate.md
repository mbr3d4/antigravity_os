# GATE: CALIBRATION & EVIDENCE ENGINE (KERNEL)

**MANDATORY: Todos os artefatos de engenharia entregues por especialistas devem ser escaneados por este portão. Acima deste portão atua o CCE (Cognitive Calibration Engine), que audita e julga todo o ecossistema (inclusive Zeus).**

## 1. O Contrato de Calibração
O artefato gerado pela máquina deve possuir o seu alicerce rastreável:

```yaml
artifact: <Código, PromQL, Kustomize>
confidence:
  score: 100
evidence:
  cmdb: validated
  runbook: RB-014
  postmortem: PM-032
  command_history: 47_successes_2_failures
```

## 2. A Injeção de Feedback (O Ciclo CCE)
Quando o Operador (Humano) avalia a saída, ele aciona o CCE. O agente DEVE parar a esteira, classificar a intenção do humano e gerar um objeto de calibração que será enviado para Héstia e para a Memória Institucional.

**Fluxo Obrigatório em Caso de Intervenção Humana:**
1. O humano corrige algo.
2. O Gate exige que o agente gere o YAML de Feedback:
```yaml
feedback:
  type: correction
  domain: kubernetes.namespace
  agent: alert-engineer
  confidence_before: 0.92
  confidence_after: 0.41
  corrected_value: payment-system
  source: human
  severity: medium
```
3. O Gate exige que o Agente destile a **Lição**:
```yaml
lesson:
  id: LESSON-[Auto_Generated]
  title: [Resumo do erro]
  root_cause: [Identifique se o erro foi do agente, da infraestrutura ou de doc velha]
  correction: [Ação mitigadora]
```

## 3. Reputação Dinâmica
Não há penalidade fixa arbitrária. A reputação cai ou sobe dinamicamente nas dimensões de Conhecimento, Habilidade, Agente e Workflow baseada no objeto `lesson` gerado pelo CCE.
