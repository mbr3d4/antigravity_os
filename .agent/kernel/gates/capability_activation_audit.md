# Capability Activation Audit

Esta auditoria dinâmica valida rigorosamente cada capacidade do sistema (Agente, Skill, Workflow, Policy). Nenhuma capacidade pode ser assumida como verdadeira apenas por existir um arquivo Markdown.

## Dynamic Audit Loop
Para cada capacidade, o ciclo obrigatório de validação é:
`Discover -> Load -> Invoke -> Execute -> Observe -> Validate`

### Resultados Permitidos (Validação Estrita)
O resultado de uma auditoria de ativação DEVE ser um dos seguintes. O valor `UNKNOWN` é expressamente tratado como `FAIL`.

- **PASS**: A capacidade foi descoberta, carregada, invocada com sucesso, sua execução foi observada e o resultado final foi validado de acordo com o contrato.
- **FAIL**: A capacidade falhou em qualquer um dos passos do ciclo ou seu status é desconhecido.
- **PARTIAL**: A capacidade executou, mas o resultado validado atendeu apenas parcialmente ao contrato.
- **NOT_TESTED**: A capacidade foi registrada, mas ainda não foi submetida ao loop de auditoria dinâmica.
