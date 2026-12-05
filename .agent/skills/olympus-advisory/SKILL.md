---
name: olympus-advisory
description: Motor de Aconselhamento Proativo do Antigravity OS (Dicas do Olimpo). Transforma a memória operacional acumulada em orientação prática, prevenção de riscos e disciplina para o SRE.
---

# 💡 Dicas do Olimpo — Knowledge-Driven Proactive Advisory Engine

Este skill define o protocolo de inteligência proativa operado por **Zeus** (Orquestrador Supremo) e **Héstia** (CMDB & Memória Institucional) para transformar a memória operacional acumulada do Antigravity OS em aconselhamento preventivo em tempo oportuno.

---

## 1. Princípio Fundamental: "De Memória Passiva para Inteligência Proativa"

Historicamente, sistemas de IA operam como repositórios reativos (Cold Storage / Reactive RAG): registram incidentes, diários e decisões, mas permanecem em silêncio até que o operador humano formule uma pergunta explícita.

O **Dicas do Olimpo** fecha o ciclo cognitivo através do fluxo de 4 estágios:

```mermaid
flowchart LR
    A["1. APRENDER<br/>(Diário SRE, RCA-L5, CMDB)"] --> B["2. RELACIONAR<br/>(Pessoas, Projetos, Datas, Storage)"]
    B --> C["3. ANTECIPAR<br/>(Janelas, Riscos, Cronogramas)"]
    C --> D["4. ACONSELHAR<br/>(Dicas do Olimpo Contextualizadas)"]
```

---

## 2. As Quatro Categorias Canônicas de Conhecimento

Para evitar ruído ou frases genéricas, todo conselho deve pertencer estritamente a uma das 4 categorias:

| Categoria | Ícone / Badge | Escopo de Atuação | Exemplo Típico |
| :--- | :---: | :--- | :--- |
| **Operacional** | ⏰ `[ Operacional ]` | Janelas de release, cronogramas, upgrades de nós e eventos de alta demanda. | *"Merge da PR !893835 agendado para 06:00 AM (fora do pico) com checagem de sidecar."* |
| **Técnico** | 🛡️ `[ Técnico ]` | Lições aprendidas em incidentes, requisitos de hardware e salvaguardas de arquitetura. | *"C3/C3D rejeita PersistentDisk legado; migrar volumes para `hyperdisk-balanced` antes do rollout de PRD."* |
| **Organizacional** | 🏛️ `[ Organizacional ]` | Soberania de produtos, proprietários de repositórios (CMDB) e alinhamento prévio. | *"Alinhar com Cluster Admin antes de alterar pastas do `observability-stack`."* |
| **Comportamental** | 🧠 `[ Comportamental ]` | Disciplina de execução SRE, foco em uma entrega por vez e contenção de escopo. | *"Regra 19: Proteger a entrega prioritária e manter refatorações paralelas no backlog."* |

---

## 3. A Simetria Cognitiva: Modo Zeus Curioso vs. Dicas do Olimpo

O Antigravity OS opera com dois motores complementares de navegação operacional:

```mermaid
graph TD
    subgraph MODO_CURIOSO["🧐 Modo Zeus Curioso (A Episteme da Dúvida)"]
        direction TB
        Q1["O que NÃO sabemos?"]
        Q2["Onde estão os pontos cegos?"]
        Q3["Interroga o cluster via kubectl read-only"]
    end

    subgraph DICAS_OLIMPO["💡 Dicas do Olimpo (A Episteme da Experiência)"]
        direction TB
        A1["O que JÁ sabemos e vivemos?"]
        A2["Quais riscos já foram mapeados no passado?"]
        A3["Aconselha proativamente antes que o erro se repita"]
    end
```

---

## 4. Salvaguardas Anti-Ruído (Anti-Clippy Law)

1. **Low Frequency, High Density:** No máximo 2 a 3 conselhos prioritários por jornada de trabalho, entregues primordialmente no boot matinal (`boot.py`) ou em momentos de alto risco.
2. **Origem Factual Mandatória:** É terminantemente proibido emitir conselhos baseados em especulação. Todo conselho deve apontar sua fonte explícita (ex: `Diário SRE (2026-11-03.md)`, `RCA-L5 STG (27/10)`, `CMDB components.yaml`).
3. **Humildade Hierárquica:** O conselheiro sugere e alerta, mas o SRE Humano possui soberania absoluta de decisão.
4. **Zero Duplicação de Armazenamento:** O motor consome a base de arquivos existente do workspace sem criar bancos de dados redundantes.

---

## 5. Como Invocar e Operar

- **Via Bootloader Automatizado:**
  Executado automaticamente ao iniciar o chat diário através de `python3 .agent/scripts/boot.py`.
- **Via Linha de Comando Isolada:**
  ```bash
  # Saída em Markdown rico
  python3 .agent/scripts/olympus_advisory.py
  
  # Saída estruturada em JSON para APIs e Olympus Web Cockpit
  python3 .agent/scripts/olympus_advisory.py --json
  ```
- **Via Orquestrador Zeus:**
  Ao detectar comandos que se aproximam de janelas críticas, Zeus consulta o motor e insere a Dica do Olimpo contextualizada no trace da interação.

