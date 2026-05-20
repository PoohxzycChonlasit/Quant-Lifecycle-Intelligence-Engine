# Frontier Priority Model

## Purpose

Define advisory priority scoring for active frontiers.

## Priority Inputs

- evidence gap severity
- contradiction pressure
- staleness pressure
- operator attention need
- linkage quality
- replay cognition impact
- continuity impact

## Priority Output

- `P0_BLOCKING`: blocks promotion or continuity integrity
- `P1_NEXT_SESSION`: should be routed into next research session
- `P2_NORMAL_REVIEW`: review during regular cadence
- `P3_MONITOR`: keep linked but no immediate action

## Current Example Priorities

- [[PRESSURE_EV_BLINDNESS]]: `P1_NEXT_SESSION`
- [[PRESSURE_CONTRADICTION_ZONES]]: `P0_BLOCKING`
- [[PRESSURE_CONTINUITY_GAPS]]: `P1_NEXT_SESSION`

## Non-Authority

Priority is not approval. It only routes operator attention.

## Timestamp

Added: 2026-05-19 (Phase 27)
