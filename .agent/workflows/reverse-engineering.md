---
description: Pipeline de Engenharia Reversa Web & Reconstrução Clean-Room, orquestrado por Zeus com Daedalus (Recon/OpenAPI) e Hephaestus (Angular 21/PO-UI/DDD).
---
# Workflow: Web Reverse Engineering & Platform Clean-Room Reconstruction

Sua missão é atuar como **Zeus** (Orquestrador Supremo) para governar o ciclo completo de engenharia reversa de sistemas web (ex: Instatus, dashboards externos, SPAs) e reconstrução limpa ("Clean-Room") integrada ao ecossistema corporativo da Lab Platform (`web-portal-ui`).

---

## Phase 1: Recon, Dissecação e Extração de Contratos (Daedalus)
**Goal:** Obter radiografia técnica, fluxos de API, design tokens e máquinas de estado sem violar segredos proprietários.
**Action:** Invoque **Daedalus** (`.agent/agents/daedalus/persona.md`):
- **Ingestão de Telemetria / HAR:** Executar dissecação de tráfego de rede via `.agent/scripts/web_recon_engine.py --har <caminho.har> --output <openapi.yaml>`.
- **Síntese OpenAPI 3.0:** Extrair paths normalizados, métodos (`GET`, `POST`, `PUT`, `DELETE`), schemas de payload e formatos de resposta.
- **Design Tokens Harvesting:** Extrair tokens visuais (paleta de cores, tipografia, elevação, borders, espaçamentos).
- **Máquina de Estados de Domínio:** Mapear o ciclo de vida das entidades (`OPERATIONAL`, `DEGRADED`, `PARTIAL_OUTAGE`, `MAJOR_OUTAGE`, `MAINTENANCE`) e os 4 estados visuais de tela (Empty, Loading, Error, Success).
- **Relatório Clean-Room:** Emitir o documento de especificação pura isento de código minificado ou credenciais.

---

## Phase 2: Mapeamento CMDB e Governança Institucional (Héstia)
**Goal:** Vincular a nova capacidade aos squads, times e políticas do ecossistema Lab Platform.
**Action:** Invoque **Héstia**:
- Catalogar o novo componente em `.agent/knowledge/cmdb/components.yaml`.
- Validar squad responsável (`squad-devops` / `squad-sre`), canais de notificação (`alert_channel`) e políticas de escalonamento.
- Definir o escopo do BFF (Backend for Frontend) e registrar o mapeamento de proxy em `proxy.config.js`.

---

## Phase 3: Forjamento Arquitetural no Portal (Hephaestus)
**Goal:** Gerar o módulo Angular 21 em padrão estrito de DDD corporativo.
**Action:** Invoque **Hephaestus** (`.agent/agents/hephaestus/persona.md`):
- Executar scaffolding automatizado:
  `python3 .agent/scripts/web_recon_engine.py --scaffold-portal <module-name> --target-dir <destino>`
- Implementar as 4 camadas do DDD corporativo em `features/management/<module-name>/`:
  1. `domain/contracts/`: Interfaces puras de Domain Entity e DTOs de API.
  2. `domain/repositories/`: Repositórios `@Injectable` estendendo `ManagementHttpBaseService`.
  3. `domain/use-cases/`: Casos de uso atômicos (1 ação por arquivo) com fixtures mockadas para testes.
  4. `domain/utils/`: Mapeadores puros DTO <-> Entity.
- Configurar Navigation e Guards:
  - Definir `paths.ts` e `routes.ts` com proteção `AuthGuard`, `PermissionGuard` e `TapRole.ADM`.
- Montar UI com Componentes PO-UI (`@lab/thf-components ~21.19`):
  - Tabelas de listagem (`po-table`, `po-page-list`), formulários em modais (`po-modal`) e tags de estado (`po-tag`).

---

## Phase 4: Observabilidade, Telemetria e Alertas (Cassandra & Argos)
**Goal:** Garantir que o novo sistema seja 100% observável desde o D0.
**Action:** Invoque **Cassandra** e **Argos**:
- **Cassandra (Métricas & Webhooks):** Mapear métricas de saúde da plataforma (latência de status page, incident count, uptime ratio) e integrar alertas do Prometheus/Alertmanager aos webhooks de notificação do Instatus.
- **Argos (Dashboards Grafana):** Desenhar painéis no Grafana espelhando a saúde das páginas e métricas de MTTR/MTTA.

---

## Phase 5: Auditoria Independente de Paridade e Segurança (Aletheia)
**Goal:** Validar compliance Clean-Room, ausência de credenciais e conformidade de tipos.
**Action:** Invoque **Aletheia**:
- Emitir o **Scorecard de Auditoria Clean-Room**:
  - Compliance Legal & Ético: 100% (Zero código decompilado em produção).
  - Type-Safety & DDD Conformity: 100% (Zero vazamento de dependências PO-UI no Domain).
  - Paridade Funcional: Validação dos use-cases contra os contratos OpenAPI sintetizados.
  - Segurança de Segredos: Verificação contra hardcoded tokens e Gitleaks.

---

## Phase 6: Handover, Journaling & Sincronização Git (Zeus & Héstia)
**Goal:** Persistir o histórico operacional e comitar a evolução no Antigravity OS.
**Action:**
1. Atualizar o Diário SRE no Obsidian (`docs/journal/YYYY/MM/YYYY-MM-DD.md`) documentando os novos componentes.
2. Registrar a linhagem em `.agent/data/learning/io_trace.jsonl`.
3. Executar o pipeline de versionamento:
   `python3 .agent/scripts/versioning_pipeline.py "Zeus" "Implementacao de modulo de engenharia reversa e scaffolding do portal"`
4. Héstia emite o **System Version Card** com hashes de rollback.
5. Boomerang: Héstia devolve o token para Zeus apresentar o relatório executivo ao SRE humano.
