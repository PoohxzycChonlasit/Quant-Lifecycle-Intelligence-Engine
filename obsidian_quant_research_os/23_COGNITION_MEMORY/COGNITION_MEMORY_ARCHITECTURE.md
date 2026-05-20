# Cognition Memory Architecture

## Purpose

Define bounded persistent cognition memory for Hermes and the Obsidian Quant Research OS.

## Governance Status

- status: `GOVERNED_MEMORY_MODEL`
- authority: `ADVISORY_ONLY`
- persistence: `APPEND_FIRST`
- autonomous_truth_mutation: `PROHIBITED`
- autonomous_governance_mutation: `PROHIBITED`
- autonomous_replay_execution: `PROHIBITED`

## Memory Scope

Hermes may persist compact cognition snapshots that summarize frontier pressure, proposal lifecycle, contradiction pressure, timeline drift, and operator review state. These snapshots are cognition history only. They do not approve facts, execute replays, change strategy, or mutate runtime behavior.

## Allowed Inputs

- [[FRONTIER_PRESSURE_ARCHITECTURE]]
- [[PROPOSAL_REVIEW_LIFECYCLE]]
- [[COGNITIVE_TIMELINE_ARCHITECTURE]]
- [[CONTINUOUS_COGNITION_LOOP]]
- [[QUANT_OS_COMPACT_STATE]]

## Memory Ledgers

- [[FRONTIER_MEMORY_LEDGER]]
- [[PROPOSAL_MEMORY_LEDGER]]
- [[CONTRADICTION_MEMORY_LEDGER]]
- [[OPERATOR_REVIEW_MEMORY]]

## Runtime Output Model

Hermes writes append-first snapshots under its own output directory. The latest summary may be overwritten as a convenience view, but the longitudinal ledger remains append-only.

## Operator Review

Operator review is required before any memory-derived observation becomes a research conclusion, FACT candidate, or next approved replay plan.

## 2026-05-19 Addition

Phase 29 establishes persistent cognition memory as bounded history, not autonomous cognition. The memory layer supports longitudinal awareness while preserving the existing no-runtime-authority boundary.
