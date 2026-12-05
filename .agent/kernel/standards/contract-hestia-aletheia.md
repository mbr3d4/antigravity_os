# Héstia ↔ Aletheia Interoperability Contract
**Standard ID:** KRN-STD-005
**Scope:** Multi-Agent Triage Layer (Incident & Deep RCA)

## 1. Purpose
This contract establishes the mandatory communication protocol and dependency chain between **Héstia** (Memory / Context Provider) and **Aletheia** (Independent Auditor) before **Zeus** or any Specialist can execute an action in the Antigravity OS.

## 2. The Interaction Loop
Whenever the `intelligent-routing` skill determines that a request is an `INCIDENT` or `DEEP_RCA`, the Triage Layer MUST enforce this sequence:

### Phase 1: Héstia (Knowledge Bundle Generation)
**Input:** Raw Incident Data
**Output:** `Knowledge Bundle` (JSON or Structured Markdown)
**Constraints:**
- Héstia must query the Operational Ledger and historical runs.
- Héstia is forbidden from generating "probable causes" that are not backed by historical evidence.

```json
{
  "bundle_version": "1.0",
  "historical_matches": ["INC-20240315-001", "INC-20250102-003"],
  "cmdb_topology": ["ingress-nginx", "auth-service"],
  "past_successful_actions": ["Restart Pod", "Scale Replicas"]
}
```

### Phase 2: Aletheia (Evidence Scoring)
**Input:** `Knowledge Bundle` (from Héstia) + `Formulated Hypothesis` (from Specialist/Zeus)
**Output:** `Triple Score Validation`
**Constraints:**
- Aletheia must independently evaluate if the proposed Hypothesis aligns with Héstia's Knowledge Bundle.
- Aletheia generates a Verification Score.

```json
{
  "evidence_score": 85,
  "confidence_score": 90,
  "verification_score": 95,
  "is_approved": true,
  "rejection_reason": null
}
```

### Phase 3: Zeus / Specialist (Execution Gate)
**Input:** Aletheia's Validation Object
**Constraints:**
- **Zeus / Specialist CANNOT EXECUTE commands or modify files** if Aletheia's `is_approved` is `false`.
- If `is_approved` is `false`, Zeus must fall back to asking the Human Operator for permission or request the Debugger agent to gather more live evidence.

## 3. Operational Learning DB Integration
This entire contract execution must be flushed to the Operational Learning Database (`schema_operational_learning.json`).
Each agent (Héstia, Aletheia, Zeus) generates one row in the `operational_learning.jsonl` log, documenting their specific input, internal reasoning, and output.
