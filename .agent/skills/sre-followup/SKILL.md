---
name: sre-followup
description: Motor de Rastreamento de Compromissos Externos e Cobrança Baseada em Evidências para SREs e Squads.
---

# SRE Commitment & Evidence-Backed Follow-Up Engine

Este skill define o protocolo de governança operado por **Héstia** (CMDB & Memória Institucional) e **Zeus** (Orquestrador) para gerenciar o ciclo de vida de promessas de resolução, prazos de squads e re-auditoria de evidências no Antigravity OS.

---

## 1. Princípio Fundamental: "Never Follow Up Without Fresh Evidence"
Nenhum agente do Antigravity OS deve cobrar um SRE ou squad sem antes executar a **Receita de Verificação (Verification Recipe)** para checar se o problema já foi resolvido.

```text
Prazo Vencido -> Executa Receita de Prova -> Ainda Quebrado?
                                                |
                                    +-----------+-----------+
                                    |                       |
                                   SIM                     NÃO
                                    |                       |
                        Gera Follow-Up Packet     Marca como RESOLVIDO
                        com logs/métricas         no Ledger & Diário
```

---

## 2. Máquina de Estados Operacional (Explicit State Machine)

O ciclo de vida de cada compromisso no `ledger.jsonl` obedece rigorosamente ao seguinte grafo de transições:

```mermaid
stateDiagram-v2
    [*] --> REGISTERED: Registro de Promessa
    REGISTERED --> WAITING_DUE: SLA Definido
    WAITING_DUE --> DUE: Prazo Atingido (Boot / Trigger)
    DUE --> VERIFICATION_PENDING: Enfileirado para Auditoria
    VERIFICATION_PENDING --> VERIFYING: Executando Receita de Prova
    
    VERIFYING --> VERIFIED_RESOLVED: Problema Sanado (Sucesso)
    VERIFYING --> VERIFICATION_INCONCLUSIVE: Dados Ambíguos / Timeout
    VERIFYING --> VERIFIED_PERSISTING: Anomalia Continua Ativa
    
    VERIFIED_PERSISTING --> FOLLOWUP_REQUIRED: Gera Pacote de Cobrança
    FOLLOWUP_REQUIRED --> WAITING_DUE: Novo Prazo Acordado
    FOLLOWUP_REQUIRED --> ESCALATION_REQUIRED: Reincidência / SLA Estourado
    
    VERIFIED_RESOLVED --> [*]: Arquivado no Diário SRE
    ESCALATION_REQUIRED --> [*]: Escalonamento para Liderança / Gerente
```

### 📋 Tabela de Estados do Ledger

| Estado | Significado Operacional | Ação do Sistema |
| :--- | :--- | :--- |
| `REGISTERED` | Compromisso acabou de ser capturado de uma conversa/Jira | Valida campos no CMDB e calcula timestamp do SLA |
| `WAITING_DUE` | Aguardando a data limite do SLA | Em repouso; monitorado nos relatórios periódicos |
| `DUE` | Data limite atingida ou ultrapassada | Destacado no Boot Diagnostic de Zeus / Diário SRE |
| `VERIFICATION_PENDING` | Selecionado pelo operador para checagem | Prepara os comandos da Receita de Prova |
| `VERIFYING` | Receita de prova em execução (API / logs / PromQL) | Coleta dados frescos sem interagir com o time |
| `VERIFIED_RESOLVED` | Evidência comprova 100% de normalização | Gera agradecimento, encerra no ledger e registra no diário |
| `VERIFIED_PERSISTING` | Evidência comprova que a falha continua ocorrendo | Bloqueia encerramento e anexa métricas recentes |
| `VERIFICATION_INCONCLUSIVE` | Falha na coleta de provas (ex: port-forward down) | Solicita ao SRE acesso à telemetria antes de cobrar |
| `FOLLOWUP_REQUIRED` | Pacote de cobrança formal pronto para envio | Apresenta a mensagem estruturada ao operador humano |
| `ESCALATION_REQUIRED` | Squad não respondeu ou estourou múltiplos SLAs | Escala para a Liderança Técnica / Gerente via CMDB |

---

## 3. Gatilhos Epistêmicos de Ativação (Wake-Up Architecture)

> [!IMPORTANT]
> **Invariante Epistêmica (Zeus Invariant: Confidence ≠ Truth):**
> O sistema não alega possuir cronômetros autônomos mágicos em background se não houver um runtime ativo. A ativação do motor de follow-up opera através de 3 gatilhos determinísticos reais:
> 1. **Bootloader Scan (Conversational Wake-up):** No início de cada nova sessão de chat, Héstia varre o `ledger.jsonl` e destaca itens com `follow_up_due <= now()`.
> 2. **SRE Journaling Intake (`/journal`):** Durante a rotina diária de fechamento, o motor atualiza o estado de todas as pendências ativas.
> 3. **Background Scheduled Timer (`/schedule`):** Caso o operador utilize a ferramenta de agendamento explícita para criar lembretes baseados em cron/timer.

---

## 4. Níveis de SLA (SLA Tiers)

| Tier | Prazo Padrão | Cenário Típico | Ação de Follow-Up |
| :--- | :---: | :--- | :--- |
| `HOT_FIX_24H` | 24h | Fix de variável, hotfix em CD ou reinício de pod | Re-auditar logs de entrega no Alertmanager |
| `HOT_FIX_48H` | 48h | Correção de Kustomize, liberação de canal Slack ou triage de incidentes | Re-auditar contagem de alertas ativos |
| `SPRINT_CYCLE_7D` | 7 a 14 dias | Issues priorizadas em sprint Jira (ex: refatoração de regras) | Checar status da issue no Jira e validar telemetria |
| `STRATEGIC_30D` | 30 dias | Resolução de débitos arquiteturais, CVEs e grandes gaps de observabilidade | Re-varredura geral do cluster |

---

## 5. Estrutura do Ledger (`.agent/data/commitments/ledger.jsonl`)

Cada compromisso registrado deve conter:
- `commitment_id`: Identificador único (`COM-YYYYMMDD-SQUAD-TOPIC`)
- `incident_id`: Incidente de origem (`INC-YYYYMMDD-...`)
- `created_at`: Timestamp ISO-8601 de criação
- `squad`: Identificador da squad no CMDB
- `sre_contact`: ID do SRE no `people.yaml`
- `external_ref`: Link Jira, mensagem Slack ou PR
- `promise`: Resumo factual do que o time prometeu
- `sla_tier`: Categoria de SLA (`HOT_FIX_24H`, `HOT_FIX_48H`, `SPRINT_CYCLE_7D`, `STRATEGIC_30D`)
- `follow_up_due`: Timestamp ISO-8601 da data de verificação
- `verification_recipe`: Definição determinística de como testar a solução
- `status`: Estado atual da máquina de estados

---

---

## 6. Socratic Stakeholder Communication Engine (Interlocução Não-Agressiva & Investigação Conjunta)

Nas investigações SRE que envolvem fronteiras entre múltiplos times (Cloud/Redes, Mensageria, Squads de Aplicação e Provedores Externos), **afirmações categóricas precoces colocam as partes na defensiva e paralisam o diagnóstico**. 

Este módulo estabelece o protocolo de comunicação socrática operado pelos agentes do Antigravity OS: **formular perguntas abertas e reflexivas que conduzam o interlocutor ao seu próprio raciocínio e verificação independente, eliminando qualquer tom acusatório.**

---

### 🧠 Regra de Ouro: Descompressão Temporal & Empatia Operacional
Antes de enviar qualquer solicitação ou apontamento técnico, avalie o contexto emocional e a urgência real:
1. **Se não for um SEV-1/P1 com clientes fora do ar:** Inicie a mensagem despressurizando a urgência imediatamente:
   > *"Não é nada urgente para agora, podemos olhar amanhã com calma quando tiver um tempo..."*
2. **Respeito aos compromissos do interlocutor:** Se o stakeholder informar que está em reuniões de projeto ou focado em entrega, acolha prontamente e remarque para a manhã seguinte ou horário conveniente.
3. **Presunção de Competência:** Trate os dados como sintomas de um sistema dinâmico complexo, nunca como falha de indivíduos ou de configurações deliberadas.

---

### 🎭 Matriz de Adaptação por Persona (Stakeholder Taxonomy)

| Persona / Interlocutor | Vetor de Interesse Técnico | Estilo de Abordagem | Formulação Socrática Recomendada |
| :--- | :--- | :--- | :--- |
| **Engenharia de Cloud & Redes** *(ex: Cloud NAT, GCP, Cilium)* | Alocação de portas/VM, conntrack, limites físicos de nós, cotas regionais. | Neutro, baseado em dados brutos de gráficos e logs de infraestrutura compartilhada. | *"Pelo comportamento observado no gráfico de descartes no intervalo X, faria sentido darmos uma olhada juntos na alocação de portas mínimas por VM ou verificar se algum nó específico atingiu o limite de portas atribuídas?"* |
| **Liderança & Coordenação** *(Tech Leads, Gerentes, Coordenadores)* | Impacto no negócio, riscos sistêmicos, SLAs, prazos confortáveis e mitigação. | Executivo, sintético, com opções claras e sem criar alarde desnecessário. | *"Estamos consolidando os fatos com os especialistas técnicos para entender os pontos de melhoria; faria sentido alinharmos um cronograma confortável para essa adequação?"* |
| **Squads de Aplicação & Devs** *(Engenheiros de Software, Lab Sign, Portal)* | Pool de conexões, retry policies, backoff exponencial, sockets TCP, resiliência de SDK. | Parceiro e consultivo, oferecendo suporte de telemetria e análise lado a lado. | *"Identificamos tentativas frequentes de handshake TCP nesse período; teria algo na configuração do pool ou na política de reconexão da lib cliente que poderíamos testar juntos para dar mais resiliência ao pod?"* |
| **Provedores de Mensageria / Brokers** *(RabbitMQ, CloudAMQP, MongoDB)* | Heartbeat timeouts, picos de handshake, fechamento de canais, limites de conexões. | Investigativo, focado em logs internos e diagnósticos do próprio broker gerenciado. | *"Existe algum log interno de fechamento de canal (como heartbeat miss ou TCP reset) registrado nessa janela que pudesse nos ajudar a entender o motivo da desconexão?"* |

---

### 🔄 Catálogo de Conversão: Afirmação Categórica ➔ Pergunta Socrática

| ❌ Afirmação Categórica (Anti-Pattern / Rejeitado em DPO) | ✅ Pergunta Socrática Investigativa (Padrão SRE / Escolhido em DPO) |
| :--- | :--- |
| *"O Cloud NAT descartou 11,4 mil pacotes e derrubou a comunicação com o broker."* | *"Notamos um registro de descartes no painel de NAT exatamente na janela das 13h. Faria sentido checarmos se a alocação de portas mínimas por nó foi suficiente para o volume de conexões simultâneas daquele momento?"* |
| *"A aplicação de vocês está em loop abrindo conexões e gerando DDoS no RabbitMQ."* | *"Observamos um volume elevado de novas conexões por segundo originadas de pods desse namespace. Conseguem nos ajudar a entender como o SDK gerencia o pool de conexões e o backoff em caso de falha de socket?"* |
| *"O RabbitMQ desconectou os clientes do nada e a culpa é do broker."* | *"Pelo que vocês conseguem ver nos logs detalhados do broker gerenciado, houve algum motivo explícito de encerramento reportado (como timeout de heartbeat ou cancelamento abrupto de canal)?"* |
| *"O nó 77hh está com o kernel degradado e precisa ser reiniciado agora."* | *"Identificamos que as desconexões coincidem majoritariamente com workloads alocados no nó 77hh. Teria como analisarmos juntos os contadores de conntrack e métricas de sistema desse nó comparado a nós vizinhos?"* |

---

### 📦 Protocolo do Evidence Packet Neutro (Zero-Bias)
Ao enviar dados para apoiar uma pergunta socrática, o agente DEVE fornecer o pacote de evidências estruturado sem adjetivos:
1. **Janela Temporal Unificada:** Especificar horários exatos em UTC e no horário local (BRT).
2. **Nome da Métrica & Filtros:** Especificar a query exata, agregador e dimensões analisadas.
3. **Trecho Cru dos Logs/Métricas:** Anexar os logs e gráficos sem cortes seletivos ou conclusões forçadas.
4. **Abertura para Hipótese Alternativa:** Encerrar sempre solicitando a percepção técnica do interlocutor: *"Qual a sua visão sobre esses pontos? Faria sentido investigarmos outro ângulo?"*

---

## 7. Templates Operacionais de Follow-Up

### Quando a Evidência Comprova que Ainda Não Foi Resolvido (`FOLLOWUP_REQUIRED`):
```markdown
Olá @[SRE_CONTACT], tudo bem?

Realizamos a re-auditoria de rotina referente ao compromisso sobre [TÓPICO / JIRA_REF] (acordado em [DATA_ORIGEM]). Não é nada urgente para o minuto, apenas para alinharmos quando você tiver um tempo:

Identificamos que a anomalia ainda persiste em Produção:
- **Evidência Atual:** [X] ocorrências registradas nas últimas 24 horas.
- **Log / Métrica Recente:** `[TRECHO_DO_LOG_OU_EXPR]`

Poderia nos compartilhar como vocês estão planejando essa intervenção ou se gostariam que o time de SRE apoiasse com mais telemetria?
```

### Quando a Evidência Comprova que Foi Resolvido com Sucesso (`VERIFIED_RESOLVED`):
```markdown
Olá @[SRE_CONTACT]!

Confirmamos na re-auditoria do Alertmanager/Prometheus que o alerta [NOME_DO_ALERTA] foi normalizado com sucesso após a intervenção do time.

Compromisso encerrado no nosso painel de observabilidade. Muito obrigado pela agilidade e parceria! 🚀
```
