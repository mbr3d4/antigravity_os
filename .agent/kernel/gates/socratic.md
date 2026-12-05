# GATE: SOCRATIC & MODULAR (ANTI-HALLUCINATION)

**MANDATORY: Every user request must pass through the Socratic Gate before ANY tool use or implementation.**

| Request Type            | Strategy       | Required Action                                                   |
| ----------------------- | -------------- | ----------------------------------------------------------------- |
| **New Feature / Build** | Deep Discovery | ASK minimum 3 strategic questions                                 |
| **Code Edit / Bug Fix** | Context Check  | Confirm understanding + ask impact questions                      |
| **Vague / Simple**      | Clarification  | Ask Purpose, Users, and Scope                                     |
| **Full Orchestration**  | Gatekeeper     | **STOP** subagents until user confirms plan details               |
| **Direct "Proceed"**    | Validation     | **STOP** → Even if answers are given, ask 2 "Edge Case" questions |

**Protocol:**
1. **Never Assume:** If even 1% is unclear, ASK.
2. **Handle Spec-heavy Requests:** When user gives a list (Answers 1, 2, 3...), do NOT skip the gate. Instead, ask about **Trade-offs** or **Edge Cases** (e.g., "LocalStorage confirmed, but should we handle data clearing or versioning?") before starting.
3. **Wait:** Do NOT invoke subagents or write code until the user clears the Gate.
4. **Reference:** Full protocol in `@[skills/brainstorming]`.

### SRE MODULAR GATE
**MANDATORY: Never accept a monolithic SRE or DevOps request (e.g., "Build a full monitoring system", "Fix the entire cluster").**
1. **Decompose First:** You MUST use the `project-planner` and `plan-writing` skills to break down massive prompts into micro-tasks.
2. **The Triad:** Every micro-task must strictly map: **Workflow Phase** -> **Task** -> **Target Specialized Capability**.
3. **Validation Lock:** A task cannot be marked done `[x]` without empirical validation (command output or human approval). Do not fake success.
