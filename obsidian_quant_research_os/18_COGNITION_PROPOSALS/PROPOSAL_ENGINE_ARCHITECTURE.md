# Proposal Engine Architecture

## Purpose

Define the governed architecture for Hermes assisted cognition proposal generation.

## Architecture

Hermes may synthesize proposal drafts from compact state, active frontiers, canonical entities, contradiction pressure, and lineage notes. The output is proposal-only.

## Inputs

- [[QUANT_OS_COMPACT_STATE]]
- [[FRONTIER_EV_BLINDNESS]]
- [[FRONTIER_CONTRADICTION_PRESSURE]]
- [[LINEAGE_SCHEMA]]
- [[ENTITY_EV_BLINDNESS]]
- [[FRONTIER_PRESSURE_ARCHITECTURE]]

## Outputs

- proposal drafts in `18_COGNITION_PROPOSALS/`
- operator attention candidates
- lineage-aware review packets

## Non-Authority

- execution authority: `No`
- replay execution: `No`
- autonomous promotion: `No`
- autonomous approval: `No`
- vault self-rewriting: `No`

## Operator Review Gate

Every proposal remains `DRAFT` until the operator reviews scope, lineage, contradiction links, and safe next action.

## Timestamp

Added: 2026-05-19 (Phase 27)
