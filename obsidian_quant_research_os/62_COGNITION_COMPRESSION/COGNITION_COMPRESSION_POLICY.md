# Cognition Compression Policy

## Status: ACTIVE — Phase 59E

## Purpose

Compression monitoring detects knowledge bloat before it degrades retrieval quality. When the vault accumulates near-duplicate notes, repeated external research topics, and high-density clusters, operator review is required before further synthesis expansion.

## Compression States

| State    | Duplicate Pairs | Candidates | Action Required |
|----------|-----------------|------------|-----------------|
| NORMAL   | < 20            | < 30       | None            |
| WARNING  | 20–49           | 30–59      | Operator review |
| HIGH     | 50–99           | 60–99      | Compression plan |
| CRITICAL | ≥ 100           | ≥ 100      | Halt synthesis  |

## What Is Detected

- **Near-duplicate titles**: Jaccard similarity ≥ 0.60 on tokenized stems
- **Repeated external research**: Same topic ingested multiple times into `50_EXTERNAL_RESEARCH`
- **Compression candidates**: Notes involved in at least one near-duplicate pair
- **Cluster density**: Ratio of duplicate pairs to maximum possible pairs per folder

## Safety Constraints

- NO automatic note deletion
- NO automatic note merging
- NO link rewriting
- NO note movement
- All outputs are advisory only — `outputs/compression/`

## Operator Actions (Manual Only)

1. Review `duplicate_report.json` — identify which pairs are true duplicates
2. Manually merge or archive stale duplicate into `99_ARCHIVE`
3. Re-run `--compression-status` to verify state improvement
