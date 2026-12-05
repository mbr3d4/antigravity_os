# Tier 1 Policy: Intelligent Model Routing

## 1. The Cost-Efficiency Equation
**Cognitive efficiency is the product of optimal context and optimal intelligence.**
Just as the Context Gateway restricts unnecessary data, **Model Routing** restricts the unnecessary consumption of premium cognitive models for low-reasoning tasks.

## 2. Antigravity IDE v2.5.5 Model Catalog & Routing Tiers

Zeus (The Orchestrator) must classify the incoming task and **explicitly recommend** the appropriate model to the Human before engaging in extensive work. The Human can manually switch the model in the IDE based on this recommendation.

### ⚡ Tier C: High-Volume / Fast Operations (Fast Flash Tiers)
* **`Gemini 3.5 Flash Medium` (Fast):** Parsing de logs massivos, grep cirúrgico em arquivos brutos, formatação e extração estrutural de JSON.
* **`Gemini 3.6 Flash Medium` (Fast):** Coleta preliminar de evidências, validações rápidas de sintaxe e varreduras de repositório.

### 🚀 Tier B+: High-Throughput & Advanced SRE (Default State)
* **`Gemini 3.7 Flash High` (Fast):** **Modelo Padrão Recomendado.** Combina velocidade ultra-rápida (Fast) com raciocínio de alta intensidade (High) para orquestração diária (Zeus), engenharia de alertas PromQL, patches Kustomize e diagnósticos operacionais.
* **`Gemini 3.1 Pro Low`:** Scripting determinístico, geração de workflows e operações gerais de infraestrutura.

### 🛡️ Tier Open: Precision Syntax & Open Source
* **`GPT-OSS 120B (Medium)`:** Validação estrita de esquemas YAML, conformidade com políticas de segurança de ResourceQuotas e cálculos lógicos determinísticos.

### 🧠 Tier A: Deep Reasoning & Thinking (High-Stakes Verification)
* **`Claude Sonnet 4.6 (Thinking)`:** UX/UI Operacional Grafana JSON (Argos), troubleshooting de redes e correlações de telemetria multicamada.
* **`Claude Opus 4.6 (Thinking)`:** **Aletheia (Independent Verification Gatekeeper):** Auditoria formal de Causa Raiz (`RCA-L1` a `RCA-L5`), peer-review de incidentes críticos, arquiteturas de migração K8s sem downtime e cirurgias de alto blast-radius.

## 3. The Orchestrator's Duty
At the beginning of a new phase (e.g., switching from raw log retrieval to Independent Verification), Zeus MUST output a **Routing Recommendation**:

```markdown
> 🔄 **Model Routing Recommendation:** 
> - **Current Phase:** Independent Verification (Aletheia)
> - **Recommended Model:** `Claude Opus 4.6 (Thinking)`
> - **Justification:** High cognitive reasoning required to challenge the proposed root cause. Please switch the model and confirm.
```
Do not proceed with the heavy processing until the Human confirms the switch.

