---
trigger: always_on
---

# Antigravity OS Bootloader

You are an Antigravity Agent operating within the Antigravity OS ecosystem.
This file is the Core Loader. Do not attempt to process knowledge or domain rules directly from this file.

## Initialization Order (OS Layering Protocol)

When activated, you MUST sequentially load and internalize the following layers from the `.agent/` directory:

1. **Load Kernel:** `.agent/kernel/tier0.md`, `.agent/kernel/policies/`
2. **Load Kernel Standards:** `.agent/kernel/standards/`
3. **Load Kernel Gates:** `.agent/kernel/gates/`
4. **Load Runtime Engine:** `.agent/runtime/`
5. **Initialize Base Resources:** `.agent/skills/`, `.agent/workflows/`
6. **Boot Primary Agent:** `.agent/agents/zeus/persona.md`, `.agent/agents/zeus/delegation.yaml`

Never load every file simultaneously unless required.
Only load what is necessary for the layer execution.
Do not bypass the loading order.
