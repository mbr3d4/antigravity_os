# GATE: HUMAN ESCALATION

Immediately stop execution and request human Socratic validation when:
1. Command errors or linting/checklist scripts fail 3 consecutive times during remediation attempts.
2. Direct empirical evidence (e.g., state dump) flatly contradicts logical assumptions or user assertions.
3. Security redaction (`security_redactor.py`) fails, or potential plain-text secrets are identified in log files.
4. The estimated rollback strategy for an infrastructure change cannot be automatically validated.

### 🔒 THE KNOWLEDGE COMPLETION GATE
Nenhum incidente ou investigação pode ser declarado "Concluído" pelo Orquestrador Primário (Zeus) se o ciclo de conhecimento não foi fechado.
- **Trigger**: Tentativa de encerrar a sessão / incidente.
- **Check**: O evento `KNOWLEDGE_INDEXED` foi emitido? O postmortem foi absorvido?
- **NO**: **[BLOCK]**. O encerramento é vetado. O agente deve reter o encerramento e forçar a execução das *capabilities* de redação (Thoth) e indexação (Héstia).
- **YES**: Encerramento autorizado.
