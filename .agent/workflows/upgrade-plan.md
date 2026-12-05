---
description: Estruturador sistêmico e rigoroso para desenhar arquiteturas de migração ou cirurgias de atualização de plataforma Kubernetes sem Downtime.
---
# Workflow: Platform Upgrade Planning & Cirurgia Segura

O ecossistema Kubernetes Kustomize possui componentes "vivos" na borda. Esse workflow desenha upgrades controlados.

## Phase 1: Mapeamento Síncrono da Malha Atual
**Goal:** Investigar qual a fundação instalada de Base em DEV/STG e PRD.
**Action (The Delegation):**
- Invoque imediatamente a Skill Tática `platform-engineer` com ordem de escavar nos diretórios Helm e Config Connector originais (com suporte do `PROJECT_MAP.md`).
- A Skill deve entregar a versão "Da Matriz" instalada vs. a Versão Target exigida no Request humano.

## Phase 2: Construção da Matriz de Quebra (Breaking Changes)
**Goal:** Isolar o risco da cirurgia nas veias do tráfego.
**Action (The Delegation):**
- Force a `platform-engineer` a analisar as Release Notes conhecidas ou impactos nas bibliotecas associadas (Ex: Atualizei o NGINX e a label mudou no Datadog).

## Phase 3: Plano Diretor de Rollout com Fatiamento
**Goal:** Escrever o documento passível de "Rollback".
**Action (The Delegation):**
- Utilizando a Skill orientadora `plan-writing`, decomponha a visão técnica obtida da `platform-engineer` em um `implementation_plan.md` listando ordem cega de Deployment, pontos de Checagem Green/Blue, e principalmente: O Comando Instantâneo Pânico/Rollback caso o pipeline não reaja como previsto na janela.
