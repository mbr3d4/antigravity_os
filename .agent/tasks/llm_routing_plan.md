# Task: LLM Routing Configuration

## Objetivo
Implementar a matriz de roteamento de inteligência para que o sistema aloque automaticamente o LLM correto (Deep Think, Gemini 3.1 Pro, Flash, etc.) baseado na persona (Agent) ou na Skill ativada, otimizando custo cognitivo e latência.

## Fases de Implementação
1. **Definição Global (GEMINI.md)**: Mapear os Tiers 1 a 4.
2. **Intelligent Routing (`.agent/skills/intelligent-routing/SKILL.md`)**: Atualizar a matriz de decisão.
3. **Frontmatters (`.agent/*.md`)**: Adicionar a chave `default_llm_tier` nos agentes principais.
4. **Workflows`: Adicionar regras de Tier máximo em workflows críticos como `/incident`.

## Status
- [x] Planejamento
- [x] Execução
- [x] Verificação (Checklist)
