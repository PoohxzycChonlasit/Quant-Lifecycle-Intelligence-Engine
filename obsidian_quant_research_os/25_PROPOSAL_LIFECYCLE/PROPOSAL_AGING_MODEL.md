# Proposal Aging Model

## Purpose

Define how Hermes should identify aging proposals for operator review.

## Aging Signals

- time since created
- time since last reviewed
- linked frontier pressure increased
- linked contradiction unresolved
- evidence gap unchanged

## Aging Classes

- `FRESH`: recently created or reviewed
- `AGING`: review should be considered
- `STALE`: must be revalidated before use
- `ESCALATION_CANDIDATE`: linked pressure suggests operator attention

## Boundaries

Aging classification is a routing signal only. It cannot activate, approve, execute, or archive a proposal automatically.

## 2026-05-19 Initial Entry

Hermes may summarize oldest unresolved DRAFT proposals and report staleness pressure in the cognition dashboard.

