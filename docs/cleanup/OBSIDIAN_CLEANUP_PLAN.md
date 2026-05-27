# Obsidian Cleanup Plan

## Rule

Planning only. No cleanup action is authorized by this document.

## Recommended Cleanup Order

### Phase A: Indexes

Goal: add navigation without moving anything.

Candidate index notes:

- `69_COMPRESSION_EXECUTOR/INDEX.md`
- `50_EXTERNAL_RESEARCH/INDEX.md`
- `76_CONTRADICTION_MEMORY/INDEX.md`
- `82_SESSION_EDGE_REVIEW/INDEX.md`
- `86-96 executable cognition rollup index`
- `53_EMERGENT_FRONTIERS/INDEX.md`
- `57_DECISION_MEMORY/INDEX.md`

Why first: indexes reduce search/navigation pain without altering file paths or breaking links.

### Phase B: Dashboards

Goal: create operator-facing rollups after indexes exist.

Candidate dashboards:

- external research ingestion dashboard
- archive isolation dashboard
- contradiction memory state dashboard
- SESSION_EDGE review dashboard
- executable cognition unified dashboard
- frontier pressure dashboard

Why second: dashboards need stable indexes and source lists before they can be trusted.

### Phase C: Archive

Goal: only after indexes/dashboards prove what is inactive.

Archive planning candidates:

- registered archived duplicates
- old ingestion queue items
- stale generated proposals
- superseded review notes
- root phase checkpoint/handoff files

Rules:

- No archive until operator approval.
- No archive unless source has an index link.
- No archive if the note is an active review dependency.
- Preserve audit lineage.

### Phase D: Folder Normalization

Goal: normalize future structure without breaking current vault.

Candidate future buckets:

- `archive/`
- `phase_freeze/checkpoint/`
- `phase_freeze/handoff/`
- `governance/`
- `executables/`
- `session_edge/`
- `runtime_mapping/`
- `review/`
- `memory/`
- `frontiers/`

Rules:

- Normalize future files first.
- Do not move existing files until link mapping is tested.
- Create redirect/index notes before any future migration.

## Cleanup Decision Gates

| gate | required before action |
|---|---|
| Index gate | Operator approves target index list. |
| Dashboard gate | Indexes exist and source counts are stable. |
| Archive gate | Archive candidates are registered and linked. |
| Normalization gate | Future topology approved and link risk reviewed. |

## No-Go Conditions

- Active contradiction or SESSION_EDGE review dependency.
- Active executable blocker or governance dependency.
- Unlinked checkpoint/handoff note.
- Any note needed for audit trail.
- Any uncertain archive registration.

## Recommended Next Step

Create Phase A index plan only. Do not move or archive files.

## Safety

No file moves, renames, deletes, archives, rewrites, dashboard changes, master index edits, runtime access, replay, bot operation, truth promotion, or push are authorized.
