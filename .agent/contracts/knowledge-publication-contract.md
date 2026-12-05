# Juramento do Conhecimento Institucional (Knowledge Publication Contract)

**Entidades Envolvidas:** Thoth (Autoria), Héstia (Governança e Indexação), Zeus (Orquestração).

Este contrato rege a imutabilidade e a validade epistemológica de todo conhecimento gerado no ecossistema Antigravity. Nenhum agente técnico está autorizado a driblar este fluxo.

## 1. O Princípio da Existência
Nenhum artefato produzido por Thoth (ou por engenheiros humanos que comitam no repositório) é considerado **Publicado** ou **Válido** para tomada de decisão autônoma de IA até que seja formalmente ingerido e indexado por Héstia.

## 2. O Fluxo de Handoff (The Knowledge Loop)
O ciclo de vida de qualquer inteligência SRE deve respeitar os seguintes estados obrigatórios:

1. **Geração (Thoth)**: O Agente Arquivista gera o documento (`Postmortem.md`, `Runbook.md`, `Knowledge Item.md` ou `Architecture Decision.md`).
2. **Status Inicial (PENDING_INGESTION)**: Thoth salva o documento na respectiva pasta (ex: `/docs/postmortems/`) obrigatoriamente com o frontmatter:
   ```yaml
   ---
   status: PENDING_INGESTION
   ---
   ```
3. **Notificação (Zeus)**: Thoth devolve o controle para Zeus, informando que há conhecimento pendente na Sandbox / Fila.
4. **Ingestão (Héstia)**: Zeus invoca Héstia. Héstia realiza a varredura (`curator.py`), extrai os relacionamentos (Graph), vetoriza o conteúdo semântico (ChromaDB) e insere no Catálogo (SQLite).
5. **Carimbo Oficial (INDEXED)**: Após o sucesso da curadoria, a Héstia (ou o Job de Reconciliação atrelado a ela) substitui o frontmatter do arquivo para:
   ```yaml
   ---
   status: INDEXED
   ---
   ```
6. **Encerramento (AVAILABLE)**: Zeus é notificado de que o `status` virou `INDEXED` e declara o ciclo de vida do incidente/artefato 100% encerrado. A partir deste segundo, os Agentes Técnicos (como Éolo) poderão usar este conhecimento em suas investigações.

## 3. Sandboxing (Em Implementação - Fase 2)
Arquivos PENDING_INGESTION estão sujeitos a redação de segurança (`security_redactor.py`) antes do indexamento definitivo de Héstia. Nenhuma credencial plana escapará para os embeddings vetoriais.
