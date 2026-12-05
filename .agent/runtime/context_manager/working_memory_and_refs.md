# WORKING MEMORY & REFS

### 1. Working Memory
O espaço efêmero onde o SO carrega as *capabilities* do Registry e as Personas ativas necessárias para o passo atual do Workflow. É deletado a cada transição de `trace_id` ou encerramento de evento.

### 2. Artifact Refs
O Context Manager é estritamente proibido de armazenar textos de logs de erro, YAMLs de Kubernetes ou retornos de curl.
- Todo dado externo DEVE ser escrito (pelo Humano ou Héstia/Scripts) fisicamente no `.agent/data/artifacts/<trace_id>/`.
- O Context Manager manterá apenas o ponteiro. Exemplo: `{"artifact_ref": ".agent/data/artifacts/INC-999/ingress_error.log"}`.
- O Agente Especialista encarregado de processar a evidência usará suas próprias tools (ex: `view_file`) para ler o arquivo *on-demand*.
