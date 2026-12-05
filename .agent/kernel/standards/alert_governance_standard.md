# 📜 Regimento Interno de Governança de Alertas SRE
> **Antigravity OS // Kernel Standard (Tier-0 Enforced)**  
> **Norma Regulamentadora:** `STD-SRE-ALERT-V8` • **Versão:** `8.0.0` • **Data:** `2026-09-22`  
> **Base de Dados Vinculada:** [`.agent/knowledge/cmdb/alert_governance.yaml`](file:///home/marcelo/Documentos/Analise%20alertas/.agent/knowledge/cmdb/alert_governance.yaml)

---

## 1. Princípio Fundamental e Finalidade
Este regimento interno institui a **Arquitetura V8 de Notificações e Engenharia de Alertas** da Lab Platform.  
Todo alerta de PrometheusRule ou rota de Alertmanager mantido no ecossistema deixa de ser um arquivo livre ou sugestão informal e passa a ser regido como **código crítico de infraestrutura (Policy Engine as Code)**.

Nenhum alerta pode ser criado, refatorado ou homologado sem atender estritamente às normas deste regimento e aos registros do CMDB.

---

## 2. O Contrato Agnostico de 4 Pilares (Agnostic Alert Contract)
As PrometheusRules **NUNCA** devem referenciar integrações físicas (como canais específicos de Slack ou webhooks diretos). As regras descrevem apenas o fato técnico e as políticas abstratas de entrega. A Policy Engine do Alertmanager decide o destino.

| Pilar | Dimensão | Responsabilidade / Invariante | Labels Canônicas Obrigatórias |
| :--- | :--- | :--- | :--- |
| **1. Contexto** | *Onde & O Quê* | Isola o componente afetado. Não afeta roteamento. | `lab-app_app`, `namespace`, `pod`, `node`, `cluster` |
| **2. Classificação** | *Gravidade & SLO* | Define urgência e severidade visual (`critical`, `warning`, `info`, `vulnerability`). | `priority` (`P1`-`P4`), `lab-app_severity` |
| **3. Responsabilidade** | *Quem Atua* | Determina o squad proprietário indexado no CMDB. | `responder_team` (opcionais: `responder_user`, `responder_escalation`) |
| **4. Política de Notificação** | *Como Entregar* | Define a estratégia abstrata de comunicação. | `delivery_policy` (`oncall`, `internal`, `executive`), `notification_template` (`observability`) |

> 🚫 **Labels Depreciadas / Proibidas na V8:** `target` (usar `delivery_policy`), `lab-app_route` (usar `delivery_policy`), `observability: "true"` (usar `notification_template: observability`).

---

## 3. Padrão de UX Operacional das Annotations (Slack & Pager)
Alertas são lidos durante o estresse de incidentes. O padrão de texto deve ser cirúrgico:

1. **`summary`:** Frase negritada e compacta:  
   `*[<priority>] [<severity>] <lab-app_app>: <Impacto> em {{ $labels.namespace }}*`
2. **`description` (6 Seções Obrigatórias):**
   - `*Contexto:*` Valor acionador cru (`{{ $value }}`), limiar de disparo e namespace real.
   - `*Causas Prováveis:*` 2 a 3 hipóteses técnicas concretas.
   - `*Diagnóstico Imediato:*` Comandos `kubectl` EXATOS, SEGUROS e com namespaces validados do repositório (terminantemente proibidos placeholders como `<namespace>` ou `<pod>` e proibidos aliases pessoais como `kubectl`).
   - `*Drill-Down PromQL (Grafana Explore):*` URL codificada no parâmetro `panes` contendo query de drill-down analítico (ex: `topk(10, ...)`, quebra por HTTP status code ou percentis P95/P99).
   - `*Dashboards Recomendados:*` Links diretos para dashboards oficiais mapeados no CMDB.
   - `*Runbook:*` URL com âncora verificada (`id='NomeDoAlerta'`) em `docs/runbooks/`.

---

## 4. Lei de Engenharia PromQL & Metrologia (Cassandra Invariants)
1. **Proibição Absoluta de Blind Queries:** Toda métrica utilizada em expressões DEVE existir no catálogo de métricas (`data/metrics_catalog/` ou `.agent/knowledge/metrics/`). É proibido inferir métricas por intuição.
2. **Proibição de Queries Redundantes:** Links de diagnóstico NUNCA devem repetir a condição do alerta (`expr > threshold`). Devem prover isolamento de causa raiz.
3. **Calibração de Drift de Capacidade:** Todo threshold deve ser calibrado com base no histórico real dos últimos 7 a 30 dias (baseline + margem estatística), prevenindo saturações fantasmas ou alert fatigue decorrentes do crescimento do cluster.
4. **Human Cluster Probe Gate:** Quando TSDB atingir o teto de evidência, Cassandra e Aletheia DEVEM pausar o fluxo e solicitar ao SRE Humano a execução de comandos read-only específicos (logs, describe pod) para elevação mandatória a `RCA-L5`.

---

## 5. Blindagem Estrutural de Kustomize & Patches (JSON6902 Safety Lock)
1. **Mandatory Test-Before-Replace:** Todo patch JSON6902 baseado em índice numérico de array (`/spec/groups/0/rules/N`) DEVE conter obrigatoriamente uma operação `- op: test` verificando o nome do alerta antes do `- op: replace`.
2. **Proibição de Replace no Path Raiz:** É proibido aplicar replace em `/spec/templates/0/values/alerts_settings`, pois destrói configurações filhas.
3. **Invariante de Consistência Entre Ambientes:** Se PRD tiver threshold ou duração divergente de STG ou DEV, o agente está terminantemente proibido de unificar silenciosamente. A divergência deve ser apresentada ao operador humano.
4. **Higiene de Layout:** Recursos e patches ativos devem permanecer no topo do arquivo; blocos desativados devem ser isolados no rodapé sob `# === LEGADO / DESATIVADOS ===`.

---

## 6. Governança da Esteira Quad-Gate (Rule 14 Enforcement)
Toda criação ou refatoração de alertas deve seguir a esteira sequencial e obrigatória de 4 especialistas:
1. **Cassandra:** Metrologia, validação de catálogo dimensional, calibração de threshold e query de drill-down.
2. **Héstia:** Validação no CMDB de squad proprietário (`responder_team`), políticas de escalonamento e canais oficiais.
3. **Aletheia:** Auditoria IVP emitindo o Scorecard Oficial de RCA (`RCA-L1` a `RCA-L5`) com Triple Score (Confidence, Evidence, Verification Score 1.0).
4. **Zeus:** Aplicação do patch físico, atualização do Diário SRE (`docs/journal/`) e disparo do pipeline de versionamento Git com System Version Card emitido por Héstia.
