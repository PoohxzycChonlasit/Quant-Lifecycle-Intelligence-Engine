# Obsidian Archive Topology

## Future Archive Structure

Proposed archive topology:

```text
archive/
  checkpoint/
  handoff/
  generated/
    bridge_syntheses/
    discovery_candidates/
    proposals/
  review/
    contradiction/
    session_edge/
    executable/
  frontiers/
  executables/
  session_edge/
  external_research/
  compression/
  decision_memory/
  dashboards/
```

This topology is advisory only. It does not authorize creating folders or moving files.

## Mapping Candidates

| current source | future archive area | condition |
|---|---|---|
| root `PHASE_*CHECKPOINT*.md` | `archive/checkpoint/` | phase-freeze dashboard and link manifest exist |
| root `PHASE_*HANDOFF*.md` | `archive/handoff/` | handoff index and current-state replacement exist |
| `69_COMPRESSION_EXECUTOR/ARCHIVED_DUPLICATES/` | `archive/compression/` | duplicate registry and active-metric exclusion verified |
| `50_EXTERNAL_RESEARCH/INGESTION_QUEUE/` old items | `archive/external_research/` | ingestion status resolved and linked |
| `18_COGNITION_PROPOSALS/generated/` stale items | `archive/generated/proposals/` | proposal lifecycle linked to decision memory |
| superseded contradiction reviews | `archive/review/contradiction/` | contradiction state changed and dashboard links preserved |
| superseded SESSION_EDGE snapshots | `archive/review/session_edge/` | tracker/dashboard replaces snapshot and operator approves |
| obsolete dashboard blueprints | `archive/dashboards/` | dashboard hub exists and blueprint is superseded |
| archived decision memory | `archive/decision_memory/` | current archive links preserved |

## Archive Ownership

| archive area | owner surface |
|---|---|
| `checkpoint/` | phase-freeze index/dashboard |
| `handoff/` | phase-freeze handoff index |
| `generated/` | proposal/external ingestion dashboards |
| `review/` | review dashboard |
| `frontiers/` | frontier dashboard |
| `executables/` | executable dashboard |
| `session_edge/` | SESSION_EDGE dashboard |
| `external_research/` | external research dashboard |
| `compression/` | archive/isolation dashboard |
| `decision_memory/` | memory dashboard |
| `dashboards/` | master dashboard hub |

## Archive Invariants

- Archive never means delete.
- Archive never changes truth status.
- Archive never resolves contradictions.
- Archive never changes executable blocker state.
- Archive never removes audit trail.
- Archive requires source and destination indexes.
- Archive requires operator approval.

## First Safe Future Step

Create an archive eligibility registry in `docs/cleanup` before creating any archive folders or moving any files.

## Safety

Planning only. No runtime access, replay, bot operation, truth promotion, push, move, delete, archive, or rename is authorized.
