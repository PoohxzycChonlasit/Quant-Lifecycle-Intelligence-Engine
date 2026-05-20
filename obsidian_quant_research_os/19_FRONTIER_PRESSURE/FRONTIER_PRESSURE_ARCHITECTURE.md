# Frontier Pressure Architecture

## Purpose

Define how Hermes ranks attention pressure across active frontiers without making autonomous decisions.

## Pressure Inputs

- frontier pressure
- contradiction pressure
- staleness pressure
- evidence gap pressure
- operator attention pressure
- review urgency

## Input Sources

- [[FRONTIER_EV_BLINDNESS]]
- [[FRONTIER_CONTINUITY_GAPS]]
- [[FRONTIER_CONTRADICTION_PRESSURE]]
- [[ENTITY_REPLAY_STARVATION]]
- [[STALENESS_PRESSURE_MODEL]]

## Output

Pressure output is advisory routing only:

- next proposal candidate
- next frontier to review
- next contradiction to carry forward
- next stale note to inspect

## Non-Authority

- no autonomous approval
- no FACT promotion
- no replay execution
- no autonomous vault rewriting

## Timestamp

Added: 2026-05-19 (Phase 27)
