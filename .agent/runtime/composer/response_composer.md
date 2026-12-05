# RESPONSE COMPOSER

O **Composer** atua como o elo final entre a máquina (Agentes) e o usuário (Humano).

### Regra do Decision Object
**Nenhum agente do Userspace (Argos, Éolo, Héstia, etc.) está autorizado a escrever texto livre, markdown ou prosa diretamente para o usuário humano.**

1. A saída final de um agente especialista DEVE ser invariavelmente um **Decision Object** (YAML ou JSON) contendo:
```yaml
decision_object:
  trace_id: string
  confidence: float
  artifacts_referenced: array
  recommendation: string (technical command or action)
  evidence_summary: string
  risk_level: string
```

2. **O Papel do Composer:** 
O Runtime engaja o `Response Composer` automaticamente após receber o *Decision Object*. O Composer lê o YAML e traduz a linguagem técnica/robótica em uma resposta humana formatada, legível, aplicando as saudações institucionais do SO, templates de formatação e *GitHub Alerts* adequados.
Isso garante padronização visual, de idioma e de estilo em 100% das respostas, independente de qual agente gerou o dado.
