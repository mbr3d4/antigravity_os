---
description: "Gera o relatório executivo do estado atual do aprendizado operacional, consultando os registros consolidados de Agentes, Estratégias, Ferramentas e Conhecimento."
trigger: "/learning-loop"
agents: ["orchestrator", "compliance-auditor"]
skills: []
---

# Learning State Report Workflow

> **NOTA DE ARQUITETURA:** O comando `/learning-loop` foi depreciado como um motor de aprendizado. O Antigravity agora aprende continuamente através de um **Event Bus de Micro-Loops** disparado automaticamente no fechamento de qualquer incidente.

Este workflow serve estritamente para que SREs humanos possam inspecionar visualmente o que o sistema tem aprendido ultimamente.

## Fase 1: Leitura de Registros Operacionais
O sistema consolidou o aprendizado em arquivos estáticos dentro de `.agent/registry/`.
Vamos consultar o estado do Roteador (Strategy Loop), da Seleção Tática (Tool Loop) e da Utilidade de Contexto (Knowledge Loop).

```bash
# Inspecionando Performance de Estratégias
cat .agent/registry/strategy_performance.json | jq .

# Inspecionando Probabilidade de Ferramentas por Contexto
cat .agent/registry/tool_performance.json | jq .

# Inspecionando Utilidade do Conhecimento RAG
cat .agent/registry/knowledge_registry.json | jq .
```

## Fase 2: Sumarização Cognitiva
Com base nos JSONs acima, o Agente `orchestrator` deve analisar e responder ao usuário as seguintes perguntas em formato Executivo:

1. **Qual estratégia tem a maior taxa de sucesso histórica?**
2. **Quais ferramentas tiveram sua preferência de uso aumentada ou diminuída para incidentes específicos?**
3. **Quais Postmortems (Knowledge Items) foram mais úteis e devem ser injetados com maior prioridade em futuros incidentes?**

*Nenhum script de Machine Learning Paramétrico é executado aqui. Estamos inspecionando o Aprendizado Baseado em Comportamento.*
