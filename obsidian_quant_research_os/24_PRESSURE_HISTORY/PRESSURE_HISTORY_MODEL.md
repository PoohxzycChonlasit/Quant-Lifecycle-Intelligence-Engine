# Pressure History Model

## Purpose

Define longitudinal pressure tracking for frontier pressure, contradiction pressure, staleness pressure, and evidence-gap pressure.

## Governance Status

- status: `PRESSURE_HISTORY_MODEL`
- authority: `ADVISORY_ONLY`
- autonomous_correction: `NO`
- runtime_authority: `NO`

## Pressure Dimensions

- frontier pressure
- contradiction pressure
- evidence gap pressure
- staleness pressure
- operator attention pressure

## Tracked Metrics

- current urgency
- prior urgency
- unresolved duration
- review frequency
- escalation history
- age since last review

## Linked Notes

- [[FRONTIER_PRESSURE_ARCHITECTURE]]
- [[PRESSURE_SIGNAL_CLASSIFICATION]]
- [[FRONTIER_PRIORITY_MODEL]]
- [[STALENESS_PRESSURE_MODEL]]

## 2026-05-19 Initial Entry

Pressure history starts as an advisory trend layer. Hermes may detect escalation and aging, but cannot correct, resolve, or promote any pressure signal.

