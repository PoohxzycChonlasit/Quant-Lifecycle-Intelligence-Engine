# gBrain Shared Memory Architecture

phase: 57C
mode: research_only
runtime_authority: none

## Purpose

gBrain is the shared research memory layer beneath Hermes. Its job is to preserve continuity between research notes, agent startup context, and operator-reviewed durable decisions.

## Architecture

```text
Research sources
  -> shared memory categories
  -> agent startup and task context
  -> operator-reviewed durable decisions
  -> future research guidance
```

The layer is intentionally one-way with respect to runtime safety: research memory may inform research agents, but it may not write to trading runtime, run replay, alter strategy, change risk settings, or promote claims into facts.

## Components

- `shared_ai_bootstrap/START_HERE_FOR_ALL_AGENTS.md`: universal agent entry point and safety boundary.
- `shared_ai_bootstrap/SKILL.md`: startup skill and routing discipline.
- `shared_ai_bootstrap/MEMORY_POLICY.md`: governance for memory types and advisory-only use.
- `shared_ai_bootstrap/GBRAIN_ARCHITECTURE.md`: architecture for shared memory beneath Hermes.
- `obsidian_quant_research_os/57_DECISION_MEMORY`: durable decision memory folder tree.
- `obsidian_quant_research_os/13_SKILLS`: task skill index and routing references.
- `obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md`: compact state reference for agents.

## Shared Memory Categories

- `people/`
- `companies/`
- `concepts/`
- `ideas/`
- `projects/`
- `operations/`

These categories describe future memory organization. Phase 57C documents the architecture only and does not create autonomous memory ingestion or runtime behavior.

## Agent Contract

Agents may:

- read shared memory as bounded context;
- cite memory records as advisory background;
- propose durable decisions for operator review;
- link decisions back to source research notes;
- preserve uncertainty and evidence status.

Agents must not:

- treat memory as truth;
- execute replay;
- change trading runtime;
- scan or mutate the protected runtime repo;
- edit secrets or `.env`;
- auto-rewrite the vault broadly;
- approve their own decisions.

## Durable Decision Flow

1. Research note, synthesis, frontier, or operator instruction creates a decision candidate.
2. Agent writes or routes the candidate as advisory context only.
3. Operator reviews the candidate.
4. Accepted, rejected, invalidated, archived, or operator decision records are stored under `57_DECISION_MEMORY`.
5. Future agents consult the durable decision as governance context, not runtime authority.
