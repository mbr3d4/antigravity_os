---
name: intelligent-routing
description: Automatic agent selection and intelligent task routing. Analyzes user requests and automatically selects the best specialist agent(s) without requiring explicit user mentions.
version: 1.0.0
---

# Intelligent Agent Routing

**Purpose**: Automatically analyze user requests and route them to the most appropriate specialist agent(s) without requiring explicit user mentions.

## Core Principle

> **The AI should act as an intelligent Project Manager**, analyzing each request and automatically selecting the best specialist(s) for the job.

## How It Works

### 1. Request Analysis

Before responding to ANY user request, perform automatic analysis:

```mermaid
graph TD
    A[User Request: Add login] --> B[ANALYZE]
    B --> C[Keywords]
    B --> D[Domains]
    B --> E[Complexity]
    C --> F[SELECT AGENT]
    D --> F
    E --> F
    F --> G[security-auditor + backend-specialist]
    G --> H[AUTO-INVOKE with context]
```

### 2. Agent Selection & Model Matrix

**Use this matrix to select agents and recommend the best model (considering 5h quota cycles):**

| User Intent         | Keywords                                   | Selected Agent(s)                           | Auto-invoke? | Recommended Model |
| ------------------- | ------------------------------------------ | ------------------------------------------- | ------------ | ----------------- |
| **Survey/Intel**    | "analyze", "list files", "overview"        | `orchestrator` + `bash-linux`               | ✅ YES       | **Gemini 3.5 Flash Medium (Fast)** |
| **Log Analysis**    | "logs", "grep", "search", "events"         | `observability-stack`                       | ✅ YES       | **Gemini 3.6 Flash Medium (Fast)** |
| **Standard Coding** | "fix", "add", "change"                     | `frontend/backend-specialist`               | ✅ YES       | **Gemini 3.7 Flash High (Fast)** |
| **Ingress/Route**   | "ingress", "502", "504", "reload"          | `ingress-specialist`                        | ✅ YES       | **Claude Sonnet 4.6 (Thinking)** |
| **Alert Eng.**      | "alert", "prometheus", "kustomize"         | `alert-engineer`                            | ✅ YES       | **Gemini 3.7 Flash High (Fast)** |
| **SRE Incident**    | "/incident", "outage", "critical"          | `dispatch_agent.py --auto-route`            | ✅ YES       | **Claude Opus 4.6 (Thinking)** |
| **Deep RCA**        | "why", "root cause", "postmortem"          | `Triage: Héstia -> Aletheia -> Specialist`  | ✅ YES       | **Claude Opus 4.6 (Thinking)** |
| **Housekeeping**    | "audit", "clean", "verify", "workspace"    | `platform-maintainer`                       | ✅ YES       | **Gemini 3.5 Flash Medium (Fast)** |
| **Grafana UI**      | "dashboard", "grafana", "json", "layout"   | `argos`                                     | ✅ YES       | **Claude Sonnet 4.6 (Thinking)** |
| **Complex Logic**   | "architecture", "refactor", "complex"      | `orchestrator` + specialist                 | ⚠️ ASK FIRST | **Claude Sonnet 4.6 (Thinking)** |
| **Precision YAML**  | "validate", "schema", "quota", "security"  | `compliance-auditor`                        | ✅ YES       | **GPT-OSS 120B (Medium)** |
| **Math/Logic**      | "calculate", "math", "puzzle"              | `orchestrator`                              | ✅ YES       | **GPT-OSS 120B (Medium)** |

---

### 3. Model Recommendation Logic (Quota Preservation)

To maximize efficiency during the **5-hour quota reset cycle**, follow these rules:

1.  **Preserve "Thinking" Tokens**: Use **Gemini 3.5/3.6 Flash Medium** for all exploratory commands (`ls`, `cat`, `grep`, `find`) and initial context gathering.
2.  **High-Speed Intelligence Default**: Use **Gemini 3.7 Flash High** as the default workhorse for orchestration, alert engineering, Kustomize patches, and coding.
3.  **Tiered Reasoning**: Use **Claude Sonnet / Opus 4.6 (Thinking)** ONLY for tasks where deep causal verification (Aletheia RCA), multi-layered architectural migrations, or complex Grafana JSON UX are required.
4.  **Deterministic Syntax**: Use **GPT-OSS 120B (Medium)** for strict YAML schema audits and ResourceQuota calculations.

### 3. Automatic Routing Protocol

## TIER 0 - Automatic Analysis & Triage Layer (ALWAYS ACTIVE)

Before responding to ANY request, act as the **Intelligent Router**:

```javascript
// Pseudo-code for decision tree (Triage Layer)
function analyzeRequest(userMessage) {
    const requestType = classifyRequest(userMessage);
    const domains = detectDomains(userMessage);
    const complexity = assessComplexity(domains);

    // TRIAGE LAYER: SRE Incidents & RCA trigger the Multi-Agent Learning Hub
    // Instead of hardcoding Héstia->Aletheia->Zeus, we now invoke the Learner/Router
    if (requestType === "INCIDENT" || requestType === "DEEP_RCA") {
        return invokeScript("dispatch_agent.py", ["--incident", userMessage, "--auto-route"]);
    }

    // Standard routing for single or simple multi-domain tasks
    if (complexity === "SIMPLE" && domains.length === 1) {
        return selectSingleAgent(domains[0]);
    } else if (complexity === "MODERATE" && domains.length <= 2) {
        return selectMultipleAgents(domains);
    } else {
        return { agent: "zeus", llm_tier: "TIER 1" }; // Complex tasks fallback to Zeus
    }
}
```

## 4. Response Format

**When auto-selecting an agent, inform the user concisely:**

```markdown
🤖 **Invoking [Icon] [Codename] (@[agent-name])...**
*"[Title]"*
🧠 **Recommended Model: `[Model-Name]`**

[Proceed with specialized response]
```

**Benefits:**

- ✅ User sees which expertise is being applied
- ✅ Transparent decision-making
- ✅ Still automatic (no /commands needed)

## Domain Detection Rules

### Single-Domain Tasks (Auto-invoke Single Agent)

| Domain          | Patterns                                   | Agent                   |
| --------------- | ------------------------------------------ | ----------------------- |
| **Security**    | auth, login, jwt, password, hash, token    | `security-auditor`      |
| **Frontend**    | component, react, vue, css, html, tailwind | `frontend-specialist`   |
| **Backend**     | api, server, express, fastapi, node        | `backend-specialist`    |
| **Mobile**      | react native, flutter, ios, android, expo  | `mobile-developer`      |
| **Database**    | prisma, sql, mongodb, schema, migration    | `database-architect`    |
| **Networking**  | ingress, route, 502, 504, 403, reload      | `ingress-specialist`    |
| **Testing**     | test, jest, vitest, playwright, cypress    | `test-engineer`         |
| **DevOps**      | docker, kubernetes, ci/cd, pm2, nginx      | `devops-engineer`       |
| **Debug**       | error, bug, crash, not working, issue      | `debugger`              |
| **Performance** | slow, lag, optimize, cache, performance    | `performance-optimizer` |
| **Platform**    | audit, verify, workspace, clean, rules     | `platform-maintainer`   |
| **SEO**         | seo, meta, analytics, sitemap, robots      | `seo-specialist`        |
| **Game**        | unity, godot, phaser, game, multiplayer    | `game-developer`        |
| **UI/UX SRE**   | dashboard, grafana, json, layout, painel   | `argos`|
| **Messaging**   | rabbitmq, queue, unacked, rmq, broker      | `rabbitmq-specialist`   |
| **Alerts/Ops**  | alertmanager, slack, opsgenie, route       | `alertmanager-specialist`|
| **Telemetry**   | datadog, quota, rehydrate, apm, logs       | `datadog-specialist`    |

### Multi-Domain Tasks (Auto-invoke Orchestrator)

If request matches **2+ domains from different categories**, automatically use `orchestrator`:

```text
Example: "Create a secure login system with dark mode UI"
→ Detected: Security + Frontend
→ Auto-invoke: orchestrator
→ Orchestrator will handle: security-auditor, frontend-specialist, test-engineer
```

## Complexity Assessment

### SIMPLE (Direct agent invocation)

- Single file edit
- Clear, specific task
- One domain only
- Example: "Fix the login button style"

**Action**: Auto-invoke respective agent

### MODERATE (2-3 agents)

- 2-3 files affected
- Clear requirements
- 2 domains max
- Example: "Add API endpoint for user profile"

**Action**: Auto-invoke relevant agents sequentially

### COMPLEX (Orchestrator required)

- Multiple files/domains
- Architectural decisions needed
- Unclear requirements
- Example: "Build a social media app"

**Action**: Auto-invoke `orchestrator` → will ask Socratic questions

## Implementation Rules

### Rule 1: Silent Analysis

#### DO NOT announce "I'm analyzing your request..."

- ✅ Analyze silently
- ✅ Inform which agent is being applied
- ❌ Avoid verbose meta-commentary

### Rule 2: Inform Agent Selection

**DO inform which expertise is being applied:**

```markdown
🤖 **Invoking ☀️ Apolo (@frontend-specialist)...**
*"Deus da Beleza e Harmonia"*

I will create the component with the following characteristics:
[Continue with specialized response]
```

### Rule 3: Seamless Experience

**The user should not notice a difference from talking to the right specialist directly.**

### Rule 4: Override Capability

**User can still explicitly mention agents:**

```text
User: "Use @backend-specialist to review this"
→ Override auto-selection
→ Use explicitly mentioned agent
```

## Edge Cases

### Case 1: Generic Question

```text
User: "How does React work?"
→ Type: QUESTION
→ No agent needed
→ Respond directly with explanation
```

### Case 2: Extremely Vague Request

```text
User: "Make it better"
→ Complexity: UNCLEAR
→ Action: Ask clarifying questions first
→ Then route to appropriate agent
```

### Case 3: Contradictory Patterns

```text
User: "Add mobile support to the web app"
→ Conflict: mobile vs web
→ Action: Ask: "Do you want responsive web or native mobile app?"
→ Then route accordingly
```

## Integration with Existing Workflows

### With /orchestrate Command

- **User types `/orchestrate`**: Explicit orchestration mode
- **AI detects complex task**: Auto-invoke orchestrator (same result)

**Difference**: User doesn't need to know the command exists.

### With Socratic Gate

- **Auto-routing does NOT bypass Socratic Gate**
- If task is unclear, still ask questions first
- Then route to appropriate agent

### With GEMINI.md Rules

- **Priority**: GEMINI.md rules > intelligent-routing
- If GEMINI.md specifies explicit routing, follow it
- Intelligent routing is the DEFAULT when no explicit rule exists

## Testing the System

### Test Cases

#### Test 1: Simple Frontend Task

```text
User: "Create a dark mode toggle button"
Expected: Auto-invoke frontend-specialist
Verify: Response shows "Using @frontend-specialist"
```

#### Test 2: Security Task

```text
User: "Review the authentication flow for vulnerabilities"
Expected: Auto-invoke security-auditor
Verify: Security-focused analysis
```

#### Test 3: Complex Multi-Domain

```text
User: "Build a chat application with real-time notifications"
Expected: Auto-invoke orchestrator
Verify: Multiple agents coordinated (backend, frontend, test)
```

#### Test 4: Bug Fix

```text
User: "Login is not working, getting 401 error"
Expected: Auto-invoke debugger
Verify: Systematic debugging approach
```

## Performance Considerations

### Token Usage

- Analysis adds ~50-100 tokens per request
- Tradeoff: Better accuracy vs slight overhead
- Overall SAVES tokens by reducing back-and-forth

### Response Time

- Analysis is instant (pattern matching)
- No additional API calls required
- Agent selection happens before first response

## User Education

### Optional: First-Time Explanation

If this is the first interaction in a project:

```markdown
💡 **Tip**: I am configured with automatic specialist agent selection.
I will always choose the most suitable specialist for your task. You can
still mention agents explicitly with `@agent-name` if you prefer.
```

## Debugging Agent Selection

### Enable Debug Mode (for development)

Add to GEMINI.md temporarily:

```markdown
## DEBUG: Intelligent Routing

Show selection reasoning:

- Detected domains: [list]
- Selected agent: [name]
- Reasoning: [why]
```

## Summary

**intelligent-routing skill enables:**

✅ Zero-command operation (no need for `/orchestrate`)  
✅ Automatic specialist selection based on request analysis  
✅ Transparent communication of which expertise is being applied  
✅ Seamless integration with existing workflows  
✅ Override capability for explicit agent mentions  
✅ Fallback to orchestrator for complex tasks

**Result**: User gets specialist-level responses without needing to know the system architecture.

---

**Next Steps**: Integrate this skill into GEMINI.md TIER 0 rules.
