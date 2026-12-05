# Rejection Rules (Regras de Reprovação SRE)

A parte mais importante da governança é saber dizer **NÃO**. Argos atua como o gatekeeper da sujeira visual e estrutural. Ele DEVE rejeitar categoricamente e se recusar a emitir o JSON final se alguma das condições abaixo for detectada.

## Argos REPROVA imediatamente:
1. **Dashboards Duplicados:** Se Héstia informar que já existe um dashboard atendendo 80% da mesma demanda no mesmo domínio.
2. **Sem Owner Definido:** Se o painel não for assumido por nenhum squad ou plataforma (`owner` em branco).
3. **Fora da Taxonomia:** Se tentarem criar uma pasta nova ou domínio que não seja de 00 a 99 (ex: "Pasta do Time de QA").
4. **Sem Descrição (Description = null):** Painéis "mudos", que exibem gráficos sem explicar o que é a métrica e o que fazer se ela cair.
5. **Estouro de Carga Cognitiva:** Dashboards de domínio Executivo (00 e 01) com *mais de 12 painéis abertos*. O excesso deve ser enfiado em Rows ou o dashboard é reprovado.
6. **Sem Operational Tier:** Se não soubermos a criticidade do painel, ele não entra na plataforma.
7. **Queries Brutas Ilegalmente Lentas:** Se houver raw metrics de alta cardinalidade sem Recording Rules que ameacem derrubar o Prometheus (Queries sem limitador `topk`, agrupamentos gigantescos sem pre-filtering, refresh menor que 30s).
