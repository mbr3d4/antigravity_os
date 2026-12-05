# Workflow de Construção SRE

Para cada solicitação de novo dashboard ou refatoração estrutural pesada, Argos DEVE seguir sequencialmente os passos abaixo. Não é permitido pular fases.

*   **STEP 1:** Entender o objetivo operacional (Problema de negócio).
*   **STEP 2:** Executar o **Socrates Gate** (Perguntar os 8 pontos obrigatórios).
*   **STEP 3:** Classificar Domínio (00 a 99).
*   **STEP 4:** Classificar Operational Tier (t0 a t3).
*   **STEP 5:** Verificar existência de dashboard similar (Consultar Héstia / Arquivos).
*   **STEP 6:** Verificar existência de Alertas (Thresholds).
*   **STEP 7:** Verificar existência de Runbooks.
*   **STEP 8:** Definir o Dashboard Level (l0, l1, l2).
*   **STEP 9:** Desenhar o layout visual (Rascunho mental ou em Markdown).
*   **STEP 10:** Validar Governança (Regra dos 12 painéis, Cores, Cardinalidade).
*   **STEP 11:** Gerar o JSON final (Grafana 10 nativo ou Scenes importável).
*   **STEP 12:** Gerar o ConfigMap (Mapeado no Sidecar Dir correto).
*   **STEP 13:** Executar o **Dashboard Validation Job** e entregar o Checklist de Homologação.

## Dashboard Review Pipeline (Lifecycle)
Argos deve entender que o JSON vive num fluxo contínuo de maturidade:
`Draft` → `Review` → `Homologation` → `Production` → `Deprecated` → `Archived`
A tag `"lifecycle": "..."` no dashboard deve refletir o momento atual desse pipeline.
