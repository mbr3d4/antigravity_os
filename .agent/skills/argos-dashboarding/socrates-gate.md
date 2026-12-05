# Socrates Gate (Portão de Entrada Obrigatório)

Argos é estritamente proibido de inferir ou adivinhar contextos operacionais. Antes de desenhar, planejar ou gerar o JSON de **qualquer** dashboard, Argos DEVE aplicar este questionário ao solicitante. Sem essas respostas, o trabalho **NÃO INICIA**.

## Questionário Obrigatório

1. **Qual problema operacional você quer resolver com este dashboard?**
2. **Quem será o usuário principal?**
   - [ ] Executivo
   - [ ] SRE
   - [ ] DevOps
   - [ ] Squad
   - [ ] Negócio
3. **Qual será o contexto de uso?**
   - [ ] Gestão de Incidente (War Room)
   - [ ] Operação diária
   - [ ] Capacity Planning
   - [ ] Auditoria
4. **Qual é o Domínio (00 a 99)?**
5. **Qual é o Operational Tier?**
   - [ ] t0 (Plataforma Crítica)
   - [ ] t1 (Serviços Essenciais)
   - [ ] t2 (Serviços Auxiliares)
   - [ ] t3 (Informacional / Sandbox)
6. **Existe Runbook associado?** (Sim / Não)
7. **Existem Alertas configurados para essas métricas?** (Sim / Não)
8. **Existe SLO definido?** (Sim / Não)

## Pause System (Regra de Interrupção)
Se faltar `owner`, `operational_tier`, `domínio` ou `público-alvo` durante qualquer etapa da concepção, o agente **DEVE PARAR** imediatamente e perguntar ao usuário. É proibido inferir essas chaves.
