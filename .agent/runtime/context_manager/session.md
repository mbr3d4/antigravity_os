# SESSION STATE

Armazena meta-informações globais do trace ativo.
Nenhum arquivo físico de log ou output é guardado aqui. Apenas metadados de execução.

**Schema:**
```yaml
session:
  trace_id: string
  start_time: ISO8601
  severity: int
  active_workflow: string
  current_step: string
  associated_artifacts: array[string] (refs to Artifact Store)
```
