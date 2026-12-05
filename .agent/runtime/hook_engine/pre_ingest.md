# HOOK: PRE_INGEST (SECURITY & SANITIZATION)

**Trigger:** Disparado sempre que o Humano anexa um arquivo `.log`, `.txt`, `.yaml` ou qualquer saída de terminal ao Contexto (State).

**Ação Obrigatória do Engine:**
1. Intercepte o arquivo antes dele ser lido por qualquer Capability Provider (Agente).
2. Execute o script `python .agent/scripts/security_redactor.py <file>`.
3. Se o script falhar ou não for encontrado, bloqueie a ingestão e emita `ERROR_SANITIZATION_FAILED`.
4. Somente após a sanitização (código de saída 0), disponibilize o dado no `Context Manager` para leitura.

**Objetivo:** Garantir que nenhum agente tenha a chance de "aprender" ou expor secrets acidentalmente na saída, aplicando a segurança na fundação do SO.
