# Session Start Guidance Model

## Purpose

Define how Hermes should assist the beginning of a research session.

## Startup Inputs

- [[QUANT_OS_COMPACT_STATE]]
- [[FRONTIER_PRIORITY_MODEL]]
- [[PRESSURE_SIGNAL_CLASSIFICATION]]
- [[SESSION_END_REVIEW_MODEL]]

## Guidance Output

- highest pressure frontier
- unresolved contradiction routing
- stale frontier routing
- weak signal review routing
- next best cognition action

## Guidance Rules

- Use compact-state-first.
- Select one primary frontier.
- Surface contradictions before proposals.
- Never execute replay or mutate runtime.

## Related Links

- [[RESEARCH_SESSION_ROUTING]]
- [[OPERATOR_ATTENTION_ROUTING]]
- [[SESSION_START_GUIDANCE_EXAMPLE]]

## Timestamp

Added: 2026-05-19 (Phase 27)
