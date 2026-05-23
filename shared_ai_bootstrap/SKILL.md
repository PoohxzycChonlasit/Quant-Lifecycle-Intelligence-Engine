---
name: quant-universal-startup
description: Use before any Quant Lifecycle Intelligence Engine task to select exactly one primary task skill and preserve research safety boundaries.
---

# Quant Universal Startup Skill

## Purpose

Set the universal startup discipline for every AI agent entering the Quant Lifecycle Intelligence Engine workspace.

## Activation Trigger

Use this immediately after `START_HERE_FOR_ALL_AGENTS.md` and before research, analysis, writing, implementation, or orchestration.

## Read-First Files

1. `shared_ai_bootstrap/START_HERE_FOR_ALL_AGENTS.md`
2. `shared_ai_bootstrap/SKILL.md`
3. `obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md`
4. `obsidian_quant_research_os/90_MASTER_INDEX/MASTER_QUANT_OS_INDEX.md`
5. One task-relevant skill only

## Inputs

- Operator task scope
- Allowed write targets
- Current compact state
- Master index
- One selected task skill

## Workflow

1. Confirm the workspace root is `C:\quant`.
2. Read the four startup files only.
3. Classify the task type.
4. Select exactly one primary task skill.
5. If task type is unclear, use `TASK_QUEUE_SKILL.md` first.
6. Confirm allowed write targets before any edit.
7. Preserve evidence, uncertainty, and safety boundaries in every output.

For deterministic routing, use `shared_ai_bootstrap/SKILL_ROUTING_PROTOCOL.md` or Hermes `--route-skill`.

## Phase 57C Memory Context

When the task involves shared memory, durable decisions, or gBrain continuity, read only the task-relevant Phase 57C memory documents after the required startup files:

- `shared_ai_bootstrap/MEMORY_POLICY.md`
- `shared_ai_bootstrap/GBRAIN_ARCHITECTURE.md`
- `obsidian_quant_research_os/57_DECISION_MEMORY/README.md`

The shared memory layer is research-only:

- Memory is advisory context, not truth.
- Operator review is required for durable decisions.
- Decision Memory has no trading authority.
- Decision Memory has no replay authority.
- Decision Memory has no protected runtime repo access.
- Decision Memory does not permit broad vault rewriting.

## Evidence Requirements

- Facts require validation.
- Hypotheses remain hypotheses.
- Unsupported claims must be labeled `NEEDS_EVIDENCE`.
- Claims that affect runtime, strategy, replay, wallet, risk, or execution must be escalated.

## Output Format

Every task response should include files read, files created or modified, evidence basis, uncertainty, safety confirmation, and next safe action.

## Failure Modes

- Reading more than the startup budget.
- Selecting multiple primary skills.
- Treating skill guidance as runtime authority.
- Promoting a hypothesis into a fact.
- Creating duplicate notes instead of updating or linking existing notes.

## Do-Not-Touch Boundaries

- `Polymarket-Adaptive-Quant-Engine-v.1` runtime files
- strategy, replay, wallet, risk, and execution code
- `.env`, keys, tokens, and secret-like files
- live or paper execution paths unless explicitly authorized by the operator

## Safety Rules

- Startup max: 4 files.
- Normal task max: 7 files.
- Deep research max: 15 files with operator approval.
- Full vault scan: forbidden.
- Skills are guidance only.
- Skills do not authorize runtime changes.
- Skills do not promote hypotheses into facts.
- Skills do not authorize shared memory to promote truth, execute replay, trade, or mutate runtime behavior.

## Next Action

Open the one task-relevant skill from `obsidian_quant_research_os/13_SKILLS` and proceed within the assigned scope.
