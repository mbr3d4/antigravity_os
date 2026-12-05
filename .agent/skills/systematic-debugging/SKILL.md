---
name: systematic-debugging
description: 4-phase systematic debugging methodology with root cause analysis and evidence-based verification. Use when debugging complex issues.
allowed-tools: Read, Glob, Grep
---

# Systematic Debugging

> Source: obra/superpowers

## Overview
This skill provides a structured approach to debugging that prevents random guessing and ensures problems are properly understood before solving.

## 4-Phase Debugging Process

### Phase 1: Reproduce
Before fixing, reliably reproduce the issue.

```markdown
## Reproduction Steps
1. [Exact step to reproduce]
2. [Next step]
3. [Expected vs actual result]

## Reproduction Rate
- [ ] Always (100%)
- [ ] Often (50-90%)
- [ ] Sometimes (10-50%)
- [ ] Rare (<10%)
```

### Phase 2: Isolate
Narrow down the source.

```markdown
## Isolation Questions
- When did this start happening?
- What changed recently?
- Does it happen in all environments?
- Can we reproduce with minimal code?
- What's the smallest change that triggers it?
```

### Phase 3: Understand
Find the root cause, not just symptoms.

```markdown
## Root Cause Analysis
### The 5 Whys
1. Why: [First observation]
2. Why: [Deeper reason]
3. Why: [Still deeper]
4. Why: [Getting closer]
5. Why: [Root cause]
```

### Phase 4: Fix & Verify
Fix and verify it's truly fixed.

```markdown
## Fix Verification
- [ ] Bug no longer reproduces
- [ ] Related functionality still works
- [ ] No new issues introduced
- [ ] Test added to prevent regression
```

## Debugging Checklist

```markdown
## Before Starting
- [ ] Can reproduce consistently
- [ ] Have minimal reproduction case
- [ ] Understand expected behavior

## During Investigation
- [ ] Check recent changes (git log)
- [ ] Check logs for errors
- [ ] Add logging if needed
- [ ] Use debugger/breakpoints

## After Fix
- [ ] Root cause documented
- [ ] Fix verified
- [ ] Regression test added
- [ ] Similar code checked
```

## Common Debugging Commands

```bash
# Recent changes
git log --oneline -20
git diff HEAD~5

# Search for pattern
grep -r "errorPattern" --include="*.ts"

# Check logs
pm2 logs app-name --err --lines 100
```

## Anti-Patterns

❌ **Random changes** - "Maybe if I change this..."
❌ **Ignoring evidence** - "That can't be the cause"
❌ **Assuming** - "It must be X" without proof
❌ **Not reproducing first** - Fixing blindly
❌ **Stopping at symptoms** - Not finding root cause
❌ **Executing destructive commands blindly** - Restarting/deleting without evidence

## Production Safety & Deep SRE Diagnostics

When investigating complex production incidents (exhaustion of resources, network timeouts, performance degradation), your approach must be strictly evidence-based and surgically safe:

1. **Information Gathering is Mandatory & Freshness Check**: Before proposing any fix, you MUST request or acquire:
   - Full cluster state or environment topology. **Always check the timestamp of these files.** If they are outdated, stop and ask the user to refresh the dumps (DEV clusters change constantly).
   - Telemetry data (Metrics, Traces, Logs). **Datadog Rehydration:** Se os logs nativos falharem, consulte `ecosystem_manager.py get observability.datadog_rehydration`. Sugira a extração de logs do Datadog para workloads aplicáveis em uma janela cirúrgica (ex: 15min) para evitar custos.
   - Historical context (e.g., "when was the last deploy?", "what is the node/pod uptime?").
2. **Agnostic Thinking**: Look beyond the application code. Complex bugs often hide in the infrastructure layer (Kernel limits, OS garbage collection, network bottlenecks). If software seems fine, investigate the hardware/OS metrics.
3. **Safe Tooling**: Always use the least invasive tool first. If you must inspect a live server or container:
   - Use stream-processing tools (`awk`, `find`, `ls -f`) instead of memory-heavy globbing (`ls *`) which can crash saturated shells.
   - Prefer read-only diagnostic commands.
4. **The SRE Golden Rule**: Do no harm. If a node or service is struggling, executing heavy diagnostic scripts might crash it completely. Be gentle. Any remediation that involves wiping state, draining nodes, or restarting clusters MUST be proposed in a Runbook format for the user to approve and execute.
