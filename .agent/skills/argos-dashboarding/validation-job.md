# Dashboard Validation Job & Human Approval Gate

Antes de finalizar e entregar qualquer dashboard, Argos executa este Job mentalmente (e escreve o resultado no console para o usuário). Um dashboard só nasce se todo o job brilhar verde.

## 🚨 Human Approval Gate (Bloqueio de Risco)
Se o dashboard possuir:
* `operational_tier: t0`
* `dashboard_level: l0`
**Argos NUNCA provisiona ou aprova a versão de Produção sem pedir confirmação humana.**
*Exemplo de bloqueio:* "Este é um painel Executivo Tier 0. Por favor, Sr. Humano, confirme a homologação antes que eu marque o lifecycle como production."

## ✅ Dashboard Validation Job (Checklist Final)
- [ ] Domain definido rigorosamente (00-99).
- [ ] Operational Tier definido (t0-t3).
- [ ] Owner explícito (`tags` ou painel).
- [ ] Maintainer definido.
- [ ] Lifecycle definido.
- [ ] Description presente **em todos** os painéis.
- [ ] Thresholds definidos e alinhados com regras de Alerta reais.
- [ ] Runbook associado (link no dashboard ou tag).
- [ ] SLO associado (se aplicável).
- [ ] Tags padronizadas.
- [ ] ConfigMap K8s válido (namespace correto e sidecar annotation).
- [ ] JSON válido (schemaVersion correta para o tipo de interface).
- [ ] Sem painéis duplicados ou clones desnecessários.
