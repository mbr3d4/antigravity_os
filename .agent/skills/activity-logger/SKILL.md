---
name: activity-logger
description: Skill para registro de atividades SRE em formato JSON versionado para colaboração entre times.
tools: Read, Write, Bash
---

# Activity Logger Skill

Este skill é OBRIGATÓRIO para todas as atividades de:
1. **Ajuste/Criação de Alertas** (`alert-engineering`)
2. **Investigação de Incidentes** (`investigation`)
3. **Resolução de Problemas** (`resolution`)

## O Objetivo
Permitir que múltiplos engenheiros SRE trabalhem no mesmo problema, sabendo exatamente o que já foi feito, onde o trabalho parou e quais os próximos passos, através de logs JSON estruturados e versionados.

## A REGRA DE OURO DO LOGGING
**"Se não está no JSON, não aconteceu."** 
Ao iniciar qualquer tarefa SRE, você deve criar ou atualizar o arquivo de log da atividade.

## Estrutura de Diretórios
Os logs devem ser salvos em um único arquivo por atividade:
`activities/{activity_id}/{activity_id}_log.json`

## JSON Schema (Obrigatório - Monolítico Incremental)
```json
{
  "activity_id": "ID único da tarefa (ex: INC-20240324-001)",
  "executor": "Nome do agente ou usuário",
  "activity_domain": "alert-engineering | investigation | resolution",
  "task_summary": "Resumo em linguagem natural do que está sendo feito (Mandatório: Português)",
  "history": [
    {
      "timestamp": "DD/MM/YYYY HH:MM:SS (Horário Local Brasil - BRT)",
      "step_sequence": 1,
      "details": {
        "workflow_followed": "Workflow seguido (ex: @[workflows/alert-engineering])",
        "workflow_execution_steps": [
          "Passos detalhados da Phase N..."
        ],
        "action_taken": "O que foi executado",
        "findings": "Descobertas técnicas",
        "where_it_stopped": "Ponto exato de interrupção",
        "next_steps": "O que deve ser feito a seguir"
      },
      "impacted_files": ["lista de caminhos absolutos"],
      "collaboration_notes": "Notas para outros SREs"
    }
  ]
}
```

## 2. Operational Learning DB (Machine Learning Dataset)
Quando o sistema estiver operando no modo Multi-Agente (ex: Zeus + Héstia + Aletheia), o `activity-logger` também deve registrar a tupla de aprendizado no Operational Learning Database.

**Arquivo de Destino (JSON Lines):** `.agent/runtime/database/operational_learning.jsonl`

**Esquema da Tupla de Aprendizado:**
Cada decisão de agente deve gerar uma linha JSON (JSON Lines) contendo:
```json
{
  "incident_id": "INC-20260723-001",
  "timestamp": "ISO8601",
  "agent_name": "Nome do agente atual (ex: hestia, aletheia, debugger, zeus)",
  "context_provided": { "notas": "o que o agente anterior passou" },
  "evidence_validated": {
    "evidence_score": 85,
    "confidence_score": 90,
    "verification_score": 100,
    "is_approved": true
  },
  "decision": "Hipótese ou decisão tomada",
  "reasoning": "Justificativa lógica baseada em dados",
  "action_taken": { "comando": "grep X" },
  "outcome_metrics": { "sucesso": true }
}
```
**Regra do Multi-Agente:** Não guarde apenas o "resultado final". O valor real para aprendizado está em registrar *o que cada agente pensou e decidiu*, permitindo análise posterior de quais agentes/combinações são mais eficazes.


## Como usar o Script Utilitário
Use o script `.agent/skills/activity-logger/scripts/generate_activity_log.py` para criar os logs de forma padronizada.

Exemplo de uso via terminal:
`python .agent/skills/activity-logger/scripts/generate_activity_log.py --id "INC-001" --domain "investigation" --summary "Análise de latência Nginx" --steps "Verificado logs do ingress-controller" --next "Checar limites de recurso"`
