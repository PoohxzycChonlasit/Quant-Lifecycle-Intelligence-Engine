# Start Here For All Agents

This is the first file every AI agent must read before working in the Quant Lifecycle Intelligence Engine workspace.

## Required Startup Order

1. Read this file first.
2. Read `C:\quant\Quant-Lifecycle-Intelligence-Engine\shared_ai_bootstrap\SKILL.md`.
3. Read `C:\quant\Quant-Lifecycle-Intelligence-Engine\obsidian_quant_research_os\90_MASTER_INDEX\QUANT_OS_COMPACT_STATE.md`.
4. Read `C:\quant\Quant-Lifecycle-Intelligence-Engine\obsidian_quant_research_os\90_MASTER_INDEX\MASTER_QUANT_OS_INDEX.md`.
5. Read exactly one task-relevant skill only if the task requires it.

Startup is capped at 4 files before task-skill selection. Do not exceed this limit without operator approval.

## Workspace Anchors

- Workspace root: `C:\quant\Quant-Lifecycle-Intelligence-Engine`
- Protected runtime repo: `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1`
- Obsidian vault: `C:\quant\Quant-Lifecycle-Intelligence-Engine\obsidian_quant_research_os`
- Hermes research worker: `C:\quant\Quant-Lifecycle-Intelligence-Engine\hermes_research_worker`
- Control layer: `C:\quant\Quant-Lifecycle-Intelligence-Engine\QUANT_RESEARCH_OS`
- Shared AI bootstrap: `C:\quant\Quant-Lifecycle-Intelligence-Engine\shared_ai_bootstrap`
- Decision Memory: `C:\quant\Quant-Lifecycle-Intelligence-Engine\obsidian_quant_research_os\57_DECISION_MEMORY`

## Non-Negotiable Rules

- No runtime authority.
- No live trading.
- No wallet handling.
- No secret handling.
- Do not modify trading runtime files.
- Do not modify strategy files.
- Do not modify replay files.
- Do not modify wallet, risk, or execution files.
- Preserve uncertainty.
- Do not promote hypotheses into facts without validation.
- Do not create duplicate notes.
- Full vault scans are forbidden without operator approval.
- Use exactly one primary skill per task.
- If task type is unclear, use `TASK_QUEUE_SKILL.md` first.
- Skills are guidance only and do not authorize runtime changes.
- Shared memory is advisory only.
- Shared memory does not promote truth.
- Shared memory does not authorize trading, replay, runtime mutation, or protected repo access.
- Durable decisions require operator review before they can govern future research behavior.

## Context Budgets

- Startup: 4 files maximum.
- Normal task: 7 files maximum.
- Deep research: 15 files maximum and requires operator approval.
- Full vault scan: forbidden without explicit operator approval.

## Operating Principle

Research outputs may summarize evidence, identify uncertainty, and recommend next safe actions. They must not create feedback loops into runtime trading behavior.

## Phase 57C Shared Memory Layer

The research-only memory flow is:

```text
Research -> Memory -> Agents -> Durable decisions
```

Agents may read shared memory to preserve continuity, but they must treat it as advisory context. Memory records can organize people, companies, concepts, ideas, projects, and operations; they cannot create facts, execute replay, or change trading behavior.
