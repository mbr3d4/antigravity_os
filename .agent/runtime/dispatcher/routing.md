# DISPATCHER & CAPABILITY RESOLVER

O Dispatcher é o motor de Inversão de Controle do SO. Ele reage a "Intents" (Intenções) geradas pelos Workflows e converte isso em execuções de Agentes, sem que os Agentes ou o Workflow se conheçam.

### 1. Fluxo de Resolução (Capability Resolver)
Quando um Workflow emite `emit_intent: DOCUMENT_REQUIRED`:
1. O **Dispatcher** intercepta o Intent.
2. Aciona o **Capability Resolver**.
3. O Resolver traduz a Intenção para a Capability correspondente (ex: `knowledge-publication`).
4. O Resolver consulta o `Capability Registry` e retorna o Agente (ex: `thoth`).
5. O Dispatcher acorda o Agente, provendo o `trace_id`.

### 2. Cegueira Sistêmica
Agentes operam em isolamento. Eles lêem as `refs` no Context Manager, observam o **Blackboard**, executam sua rotina e geram o seu **Decision Object**. O Dispatcher toma a saída, alimenta o Composer e emite o próximo Evento.

