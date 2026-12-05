# GATE: THE DECISION SANDBOX (KERNEL)

**MANDATORY: Antes de um agente (ou Zeus) postar uma decisão ou plano no Barramento de Eventos, ele deve atravessar este portão. Protegemos Ações no Execution Sandbox; Protegemos Pensamentos no Decision Sandbox.**

## 1. O Interrogatório (The Evidence Checklist)

Qualquer afirmação heurística do tipo "Vou aumentar o limite de CPU", "Vou gerar um alerta" ou "O Namespace é payments" deve ser avaliada contra as 8 Perguntas Obrigatórias do Decision Sandbox:

- [ ] Existe *Evidência Física* no Cluster? (Log, Topologia, Manifest)
- [ ] Existe *Histórico* em Héstia? (Incidentes passados)
- [ ] Existe *Postmortem* associado?
- [ ] Existe *Runbook* oficial apontando para isso?
- [ ] Segue o *Padrão/Contrato* (Operational Contract)?
- [ ] Existe um *Owner* (Responsável) mapeado?
- [ ] Existe um plano de *Rollback*?
- [ ] O *Impacto* foi medido?

## 2. A Trava de Segurança
Se as respostas não fornecerem um **Evidence Score** aceitável, o agente **NÃO TOMA A DECISÃO**.
A intenção é classificada retroativamente como *Hipótese Especulativa* e um evento de `EVIDENCE_MISSING` é postado no *Operational Ledger* para que Aletheia e o Humano intervenham. Nenhuma decisão cega é executada.
