# ⚖️ A Lei da Evidência (Evidence Gate & Trust Contract)

## Princípio Fundamental
No Antigravity OS, o código não é confiável apenas porque um agente especialista o escreveu. Ele é confiável porque é **explicável, matematicamente rastreável e auditável**. 

Toda passagem de bastão (Handoff) de código (YAML, PromQL, Kustomize, JSON) de um Especialista (ex: Cassandra, Argos) para o Orquestrador (Zeus) DEVE, **obrigatoriamente**, ser empacotada dentro de um "Contrato de Confiança Explicável" (Evidence Gate Contract). 

## 🛡️ O Formato Obrigatório do Contrato

Sempre que concluir uma tarefa de geração de código, o agente deve produzir a seguinte estrutura na sua comunicação de saída:

```markdown
### 🛡️ Evidence Gate Contract (Trust Score: XX%)

**1. Artefato Final:** 
[Apresentação do código ou do arquivo gerado (ex: o Dashboard JSON ou a Recording Rule)]

**2. Composição da Confiança Matemática:**
*A soma deve refletir a confiança empírica do Agente no que foi gerado.*
- `+40%`: Métrica/Recurso validado positivamente contra o Dicionário CMDB ou Inventário oficial.
- `+20%`: Ausência estrita de "Métricas Fantasmas" (Regra No Blind Queries perfeitamente respeitada).
- `+20%`: Agregação/Dimensionalidade eficiente (ex: uso correto de `sum by`, `rate`, exclusão de nulos/idle).
- `+10%`: Alinhamento total com as regras visuais de Governança (Zero Emojis, Tier-0 acatado).
- `+10%`: Thresholds embasados em histórico do Héstia Ledger.

**3. Justificativa Técnica (Explainability):**
[Breve parágrafo explicando a lógica matemática, a arquitetura escolhida e como falsos positivos/negativos foram mitigados na query.]

**4. OPA Check (Tier-0 Hard Gates):**
- [ ] Zero comandos destrutivos injetados.
- [ ] Formatação Kubernetes estrita acatada.

**5. Verificação Mecânica (Artifact Validator):**
- [ ] O script `.agent/runtime/gates/artifact_validator.py` foi executado via `run_command` para validar a integridade física do artefato.
- [ ] Saída determinística do validador: `Exit 0 (PASS)`.
> *Atenção: A ausência de validação mecânica ou falha no validador (`Exit 1`) causa a reprovação imediata (Hard Fail) da tarefa para o estado `FAILED`, invalidando qualquer narrativa ou Trust Score.*
```

## A Regra de Bloqueio (Human-in-the-loop)
Se, por qualquer motivo de ausência de dados, o Agente Especialista compor o seu *Trust Score* e a soma final for **menor que 80%** (exemplo: teve que adivinhar uma label PromQL, ou não encontrou a métrica no CMDB), **Zeus é obrigado a interromper a esteira**.
Zeus deve apresentar o *Evidence Gate Contract* incompleto para o Operador Humano e solicitar autorização manual explícita antes de prosseguir com a aplicação, teste ou aprovação do artefato.
