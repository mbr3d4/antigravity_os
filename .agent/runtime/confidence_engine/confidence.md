# CONFIDENCE ENGINE

A Confiança não é mais um valor único. Ela é avaliada em duas camadas distintas e complementares: a sistêmica (Runtime) e a cognitiva (Agent).

### 1. Runtime Confidence (Data Quality)
O Runtime avalia se as condições materiais para a execução de um passo existem, **antes** de acionar qualquer agente.
- **Checagem:** Tenho contexto suficiente? Os arquivos no Artifact Store não estão corrompidos? O Trace ID é válido? O evento que recebi contém os metadados exigidos no schema?
- **Se falhar:** O Runtime suspende o workflow e emite `DATA_GATHERING_REQUIRED` (ex: aciona o Clarification Workflow com o usuário).

### 2. Agent Confidence (Diagnostic Quality)
O Agente Especialista avalia a certeza técnica de sua conclusão **após** processar os dados, devolvendo este score dentro do seu *Decision Object*.
- **Checagem:** Minha hipótese de Root Cause é sólida? Eu encontrei evidências cabais no Blackboard/Artifacts ou estou apenas deduzindo baseado em heurísticas?
- **Se falhar (< 0.85):** O Agente deve emitir um `Decision Object` sinalizando baixa confiança e recomendando escalonamento humano, em vez de postar um "Fato" forçado no Blackboard.
