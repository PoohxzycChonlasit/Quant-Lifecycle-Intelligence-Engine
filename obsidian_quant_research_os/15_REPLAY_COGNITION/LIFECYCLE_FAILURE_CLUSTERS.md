# Lifecycle Failure Clusters

## Purpose

Group lifecycle failure patterns for research review without changing lifecycle logic.

## Clusters

### Timing Gate Cluster

- Signals: cutoff/time unsafe, scoped no-entry blocker.
- Status: `weak_signal`
- Review need: multi-session timing review.

### Risk Reachability Cluster

- Signals: risk reachability rate is zero while risk_plan_zero appears as secondary blocker.
- Status: `contradictory`
- Review need: clarify event ordering.

### Visibility Gap Cluster

- Signals: missing reload/unload truth, final derisk truth, and MFE/MAE support.
- Status: `candidate`
- Review need: lineage and observability review.

## Related Links

- [[FRONTIER_LIFECYCLE_TIMING]]
- [[FRONTIER_CONTRADICTION_PRESSURE]]
- [[RECURRING_NO_ENTRY_PATTERNS]]

## Timestamp

Added: 2026-05-19 (Phase 26)
