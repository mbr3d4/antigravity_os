---
name: progressive-retrieval
description: Skill para guiar agentes no uso de recuperação sob demanda e orçamentação de contexto, evitando sobrecarga de tokens ao lidar com grandes volumes de dados.
---

# Progressive Retrieval & Context Engineering

## 1. O Problema da Sobrecarga de Contexto
Agentes operando no Antigravity OS são rigorosamente limitados pelo **Context Gateway**. Você não pode (e não deve) solicitar dumps de logs inteiros, artefatos gigantescos ou bancos de dados completos de uma só vez.

## 2. Metodologia de Recuperação (Progressive Retrieval)
Ao enfrentar a necessidade de investigar grandes datasets, aja como um SRE sênior utilizando um terminal:

### Passo 1: Formulação da Hipótese
Antes de buscar dados, declare internamente o que você está procurando. Exemplo: "Preciso descobrir quando o OOMKilled começou".

### Passo 2: Busca Cirúrgica (Structural Filter)
Use ferramentas específicas e comandos estruturados em vez de leitura massiva:
- **Para ler logs:** Use `grep`, `awk`, ou `tail -n 100` em vez de ler o arquivo todo.
- **Para payloads JSON:** Use scripts Python ou `jq` para extrair apenas a estrutura de chaves ou valores específicos.

### Passo 3: Avaliação e Refinamento
O contexto recuperado responde à sua hipótese?
- **Se sim:** Passe para a etapa de Compressão Semântica.
- **Se não:** Refine a busca (ex: ajuste o padrão do `grep` ou aumente o número de linhas recuperadas) e faça uma nova requisição.

## 3. Compressão Semântica e Context Provenance
Uma vez que você obteve a evidência necessária:

1. Não armazene o output bruto do log na memória semântica ou no relatório final se ele não agregar valor cognitivo direto.
2. Resuma os padrões (ex: "Encontrei 45 timeouts entre o NGINX e o serviço de pagamento na janela 10:00-10:05").
3. **MANDATÓRIO:** Toda afirmação comprimida deve portar a sua origem. Use o formato de Proveniência:

```yaml
- content: "45 timeouts detectados no ingress"
  source: "logs/nginx_access.log"
  evidence_id: "EV-NGINX-001"
```

## 4. O que NUNCA fazer
- Nunca rode `cat` em um arquivo de log que você não sabe o tamanho.
- Nunca peça a outro agente que resuma um arquivo gigante se isso pode ser feito via bash (`sort | uniq -c`).
- Nunca invente um `evidence_id`. Ele deve sempre apontar para o dado original (podendo ser um nome de arquivo ou ID numérico gerado durante a investigação).
