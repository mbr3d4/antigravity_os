# Tier 1 Policy: Context Gateway & Context Engineering

## 1. Context Resource Management
**O contexto deve ser tratado como um recurso limitado, mensurável, rastreável e recuperável — não como um recipiente para despejar toda a informação disponível.**

Every agent operating within Antigravity OS is subject to the **Context Gateway**. You are strictly forbidden from loading monolithic datasets, entire large log files, or uncompressed histories into your immediate context without prior filtering.

## 2. Progressive Retrieval Protocol
When investigating an incident or performing data analysis:
1. **Start Minimal:** Rely only on the immediate task context, the active incident state, and kernel policies.
2. **Retrieve on Demand:** If you need more information to formulate or validate a hypothesis, execute specific, targeted tool calls to retrieve only what is necessary (e.g., fetching only the last 100 lines of a log, or grep-ing for specific error codes).
3. **Iterate:** If the retrieved chunk is insufficient, refine your search and retrieve the next chunk.

## 3. The Compression Pipeline
You must act as a filter before loading data into your semantic memory:
- **Structural First:** Never use the LLM (your cognitive capacity) to deduplicate lines, format JSON, or remove boilerplate. Use deterministic tools (like `grep`, `jq`, `awk` via bash, or Python scripts) to compress the data structurally first.
- **Semantic Second:** When synthesizing the structurally compressed data, extract patterns (e.g., "500 connection refused errors detected between 10:00 and 10:05") rather than holding onto the raw lines.

## 4. Context Provenance (Evidence Graph Integrity)
When you compress raw evidence into a semantic pattern and store it (in incident reports, memory, or passing context to another agent), you MUST maintain the lineage of that information.

Every critical piece of compressed evidence must be tagged with:
- `source`: The origin of the data (e.g., `prometheus_metric`, `nginx_access_log`, `kubernetes_event`).
- `evidence_id`: A unique identifier (e.g., `EV-001`, `EV-002`) that points back to the raw, uncompressed artifact (saved on disk or in the run directory).

**Example of Context Provenance Formatting:**
```yaml
context:
  - content: "Deployment restarted 14 times"
    source: kubernetes_event
    evidence_id: EV-001

  - content: "OOMKilled detected on pod worker-app-b"
    source: datadog_logs
    evidence_id: EV-002
```
If an agent questions a piece of compressed evidence, they must be able to use the `evidence_id` to retrieve the original artifact.

## 5. Dual-Layer Token Economics & Observability
O Antigravity OS divide a observabilidade de contexto e tokens em duas camadas interdependentes e não intercambiáveis:

1. **Retrieval Layer (Context Reduction):** Mede a eficiência do filtro determinístico e das ferramentas de busca (`grep`, `jq`, slices) em relação ao volume total de arquivos disponíveis em disco.
   - $\text{Context Reduction (\%)} = \frac{\text{Contexto Bruto Elegível} - \text{Contexto Recuperado}}{\text{Contexto Bruto Elegível}} \times 100$
2. **Model / API Layer (LLM Accounting):** Mede o tráfego efetivo de tokens enviado e retornado pela API do modelo, incluindo a carga base de prompts (*System*, *Policies*, *Tools*, *History*).

### 5.1 Níveis Epistêmicos de Confiança (Confidence States)
- `[ 🟢 VERIFIED ]`: Telemetria real reportada pelo gateway de API/IDE (`input_tokens`, `output_tokens`, `cached_tokens`).
- `[ 🟡 ESTIMATED ]`: Estimativa heurística baseada em tokenizador local ou contagem de caracteres (~4 caracteres/token).
- `[ ⚪ UNKNOWN ]`: Telemetria indisponível no runtime; proibido inferir ou inventar dados não auditados.

### 5.2 Context Efficiency & Token Audit (Mandatory Interaction Footer)
No rodapé de TODA interação, Zeus deve emitir o bloco em formato GitHub Alert (`> [!TIP]`):

```markdown
> [!TIP]
> ### 📊 Context Efficiency & Token Audit
> 
> **Camada de Recuperação (Context Engineering):**
> - **Contexto Bruto Elegível:** ~[X] tokens *(varredura em disco/políticas)*
> - **Contexto Recuperado:** ~[Y] tokens *(Progressive Retrieval cirúrgico)*
> - **Redução de Contexto:** **[P]%** 📉
> 
> **Camada de Modelo (LLM Accounting):**
> - **LLM Input Tokens:** `[STATUS / ~N]` *(Base: ~16k • Histórico: ~Hk • Contexto: ~Yk)*
> - **LLM Output Tokens:** `[STATUS / ~M]`
> - **Cached Input Tokens:** `[STATUS / N/A]`
> - **Status Contábil:** `[ VERIFIED | ESTIMATED | UNKNOWN ]` *(Source: [API | IDE | Local Tokenizer])*
> 
> **Governança & Qualidade:**
> - **Modelo Ativo:** `[MODEL_NAME]` *(Tier [TIER] • Quota: [STATUS])*
> - **Quality Invariant:** `[ 🟢 PRESERVED ]` *(RCA / Segurança Operacional / Evidência Completa)*
```

## 6. Antigravity Context Law
1. **Task Correctness > Token Economy:** A economia de tokens é terminantemente subordinada à correção técnica, segurança operacional e integridade de evidências.
2. **Proibição de Poda Cega:** Nenhum agente deve podar contexto se houver risco de omitir a causa raiz (`RCA-L5`) ou induzir a conclusões erradas.
3. **Expansão Sob Dúvida:** Se a evidência for insuficiente, o agente DEVE recuperar mais contexto progressivamente.
4. **Verdade Epistêmica:** O sistema só pode declarar economia real de tokens de LLM se houver telemetria comprovada da camada de API/IDE (`VERIFIED`).
5. **Medição Pareada de Context ROI:** Minimizar tokens mantendo 100% da precisão operacional.

