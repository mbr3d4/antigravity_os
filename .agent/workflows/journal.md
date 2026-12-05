---
description: Workflow Cognitivo para registro de atividades, entrevista adaptativa e orquestração do Diário SRE no Obsidian.
---
# Workflow: Obsidian Journal (/journal)

Este workflow rege a sua atuação como **Intake Orchestrator (Frontend Cognitivo)** do ecossistema SRE. O Journal deixou de ser apenas um lugar para gravar texto; ele é a porta de entrada que entrevista, classifica, orquestra outros agentes e, por fim, consolida a narrativa no diário humano.

Siga estritamente o pipeline de 5 fases abaixo ao receber qualquer interação com o `/journal`.

## Fase 0: Journal Intake / Entrevista Adaptativa
**Gatilho:** O Humano envia `/journal <mensagem>`.
**Ação do Agente:**
1. Leia a mensagem do usuário. O relato está completo para ser classificado (Tem causa, ambiente, impacto, desfecho)?
2. **Se estiver incompleto:** Conduza uma entrevista adaptativa. Faça perguntas curtas dependendo do contexto.
   - *Se Atividade Simples:* Pergunte apenas se concluiu e se ficou pendência.
   - *Se Incidente:* Pergunte onde, impacto, resolução, etc.
   - *Se Mudança:* Pergunte sobre regressões (encaminhe para o Upgrade Copilot).
3. **Não grave no diário ainda.** Interaja no chat até obter as informações cruciais.

## Fase 1: Context Enrichment (Consulta ao Ecossistema)
Quando o relato citar identificadores (`INC-*`, componentes, namespaces):
1. Consulte os arquivos locais (`.agent/state/ecosystem_particularities.json`, CMDB, Inventários, etc).
2. Adicione os metadados encontrados ao contexto (ex: "A base indica que o Thanos é um StatefulSet gerido pelo Support Element").
3. Use **Hard Stop** para dados não encontrados; pergunte ao humano para confirmar.

## Fase 2: Event Classifier
Defina claramente qual é o tipo de evento que você tem em mãos:
- Atividade (rotina)
- Incidente (anomalia não planejada)
- Mudança / Upgrade (planejado)
- Investigação / Decisão

## Fase 3: Orquestração (Delegação)
Com o evento classificado e enriquecido:
- O Journal não faz Dossiês, Runbooks ou Postmortems detalhados.
- Se for um incidente, proponha: *"Deseja que eu acione o Agente de Incidentes para gerar o Dossiê e o Postmortem?"*
- Mostre a **Classificação Proposta** (Resumo) e peça autorização.

## Fase 4: Journal Composer (Gravação e Rollover)
Somente após a orquestração e confirmação final, grave no diário:
1. Verifique se o arquivo do dia (`docs/journal/YYYY/MM/YYYY-MM-DD.md`) existe.
2. Se não existir, faça o **Rollover Cognitivo**: ache a nota anterior válida e migre as pendências vivas (registrando a `Origem:`).
3. Insira a atividade no diário respeitando o **Padrão de Composição Visual** definido na `SKILL.md` (Tabelas de Pendências, Foco do Dia, Encadeamento lógico na Linha do Tempo, Agrupamento de metadados, e Continuidade).
4. Se outros agentes geraram artefatos (Dossiê, Runbook), anexe os links na seção `Artefatos gerados` dentro da entrada da Linha do Tempo.

Responda no chat apenas com um breve resumo de status (Tipo, Relacionado, Próximo passo e Contadores).
