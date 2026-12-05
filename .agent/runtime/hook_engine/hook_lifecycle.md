# HOOK LIFECYCLE ENGINE

Inspirado em Webhooks de repositórios, o Antigravity OS implementa Middlewares compulsórios em cada etapa da vida do dado.

### Fases do Hook

- `PRE_RECEIVE`: Dispara no ato do upload. Rejeita arquivos binários não suportados ou com tamanho excessivo antes mesmo de encostar no *Artifact Store*.
- `PRE_PARSE`: Dispara após o arquivo estar no *Artifact Store*. **(Onde o `security_redactor.py` habita)**. Mascara senhas e limpa PII.
- `PRE_CONTEXT`: Valida se o dado se aplica à sessão atual antes de criar um `ref` no Context Manager.
- `PRE_AGENT`: Injeta variáveis de ambiente e diretivas globais no prompt do agente antes da inferência.
- `POST_RESPONSE`: Executado após o agente soltar o *Decision Object*. Valida o schema (YAML/JSON malformado) antes de entregar ao `Response Composer`.
- `POST_WORKFLOW`: Gatilho de encerramento que faz o lixo (limpeza do *Working Memory* e *Blackboard*).
