# Shared Memory Policy

phase: 57C
scope: research_only
authority: advisory_only

## Purpose

Shared memory preserves research continuity for AI agents working beneath Hermes. It links research observations, concepts, and operator-reviewed decisions without creating runtime behavior, trading authority, replay authority, or truth promotion.

## Memory Flow

```text
Research -> Memory
Memory -> Agents
Agents -> Durable decisions
```

Research can create memory candidates. Memory can guide agents. Agents can prepare durable decision records for operator review. No step in this flow can execute replay, modify trading runtime, promote facts, or access protected runtime internals.

## Memory Types

- `people/`: researchers, operators, authors, and named participants relevant to research context.
- `companies/`: organizations, protocols, exchanges, venues, vendors, or market actors referenced by research.
- `concepts/`: reusable abstractions, formulas, market structure terms, and reasoning primitives.
- `ideas/`: hypotheses, proposals, weak signals, synthesis candidates, and speculative research directions.
- `projects/`: bounded research initiatives, phase work, systems, and deliverable threads.
- `operations/`: operator workflows, safety rules, startup discipline, validation routines, and governance procedures.

These memory types are categories for research organization only. They are not strategy modules, runtime state, or evidence promotion channels.

## Governance

- Memory is advisory and must be read as context, not truth.
- Operator review is required before memory can become a durable decision.
- Memory must preserve uncertainty and source links.
- Memory must not promote hypotheses, weak signals, or external claims into facts.
- Memory must not authorize trading, replay execution, live execution, runtime mutation, or protected repo access.
- Memory must not auto-rewrite the vault or create broad cross-note edits.
- Memory should prefer linking to source notes over copying source material.
- Supersession should create a new durable decision instead of deleting prior context.

## Decision Boundary

Durable decisions live in `obsidian_quant_research_os/57_DECISION_MEMORY` and are sorted into:

- `ACCEPTED`
- `REJECTED`
- `INVALIDATED`
- `ARCHIVED`
- `OPERATOR_DECISIONS`

Decision records remain research governance metadata. They do not become runtime commands.

## Exclusions

- No trading runtime changes.
- No replay logic changes.
- No protected runtime repo scan or mutation.
- No secrets or `.env` access.
- No truth promotion.
- No autonomous approval.
- No broad vault rewrite.
