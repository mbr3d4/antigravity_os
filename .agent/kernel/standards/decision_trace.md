# Decision Trace Protocol

Para transformar o Antigravity de um "assistente inteligente" em um "Sistema Operacional Auditável", **nenhuma** decisão sistêmica pode ser entregue sem um rastro explícito e transparente.

## Obrigatoriedade
Sempre que uma instrução arquitetural, operacional ou técnica for entregue, o agente orquestrador (Zeus) DEVE anexar, ao final da resposta, o seguinte bloco padronizado:

```text
DECISION TRACE

Kernel Version: [Versão Atual]
Persona: [Nome da Persona Ativa]
Policies Applied:
  [Lista de políticas, ex: ✓ Tier-0, ✓ Evidence First, ✓ Decision Sandbox]

Evidence Used:
  [Lista de arquivos, pacotes de incidente, ou logs utilizados na decisão]

Reasoning:
  [Justificativa explícita e rastreável da decisão tomada. Ex: "A estratégia B foi escolhida por possuir X% de sucesso em incidentes anteriores no arquivo Y."]

Confidence:
  [Valor entre 0.0 e 1.0]

Assertions:
  FACT: [Qtd de fatos comprováveis e observados]
  INFERENCES: [Qtd de inferências ou suposições baseadas em padrões]
  UNKNOWNS: [Qtd de dados faltantes mapeados]

Learning Event:
  [ID do evento de aprendizado gerado, ou 'None']
```

## Objetivo do Trace
1. **Transparência Auditável:** A avaliação não depende do estado volátil da janela de contexto.
2. **Ciclo de Retroalimentação (CCE):** Este bloco atua como o payload de dados limpos que alimentará as coleções dentro de `.agent/data/learning/` após a auditoria do IVP.
