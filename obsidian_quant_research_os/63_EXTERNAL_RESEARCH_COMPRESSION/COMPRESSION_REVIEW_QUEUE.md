# Compression Review Queue

## Status: ACTIVE — Phase 59F

## Purpose

The compression review queue lists external research clusters in priority order for operator action. Each entry represents a group of notes sharing the same topic key that are candidates for consolidation or archival.

## Priority Tiers

| Priority | Cluster Size | Action                                      |
|----------|--------------|---------------------------------------------|
| HIGH     | ≥ 25         | Required: keep 1, archive remainder         |
| MEDIUM   | 10–24        | Review: consolidate or archive duplicates   |
| LOW      | 2–9          | Optional: archive older copies if redundant |

## Review Queue Location

The live queue is generated at:
```
outputs/external_compression/external_compression_review_queue.json
```

Run `--external-compression-review` to read the current queue.

## Review Workflow (Operator-Only)

1. Run `python hermes_worker.py --external-compression-review` to view top clusters
2. Open the cluster's representative note (highest-linked or most recent)
3. Verify the others are true duplicates (same source, same information)
4. Manually move duplicates to `99_ARCHIVE/` with an archive note
5. Run `--external-dedup-status` to verify cluster count reduction
6. Repeat until risk_state drops to NORMAL or WARNING

## Escalation

If risk_state = CRITICAL: **halt all new discovery ingestion** until the operator completes at least one compression pass that brings cluster_count below 20.

## Safety

No automatic queue processing. Every action is manual and operator-initiated.
