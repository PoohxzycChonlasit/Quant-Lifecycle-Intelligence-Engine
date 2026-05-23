# External Research Dedup Policy

## Status: ACTIVE — Phase 59F

## Purpose

The external research queue (`50_EXTERNAL_RESEARCH`) is the primary driver of vault compression pressure. This policy governs how duplicate and near-duplicate external research notes are identified, reviewed, and resolved.

## Risk States

| State    | Cluster Count | Dup Notes | Max Cluster | Action Required         |
|----------|---------------|-----------|-------------|-------------------------|
| NORMAL   | < 5           | < 20      | < 3         | None                    |
| WARNING  | 5–9           | 20–49     | 3–9         | Operator review         |
| HIGH     | 10–19         | 50–99     | 10–24       | Compression plan needed |
| CRITICAL | ≥ 20          | ≥ 100     | ≥ 25        | Halt ingestion          |

Risk state uses worst-case across all three dimensions.

## Cluster Key Detection

A "cluster" is a group of notes sharing the same **cluster key** — defined as the note stem with the trailing hex hash stripped. Example:

```
BRIDGE-DISCOVERY-FRONTIER_CONTINUITY_GAPS-117e7e156161  →  key: BRIDGE-DISCOVERY-FRONTIER_CONTINUITY_GAPS
BRIDGE-DISCOVERY-FRONTIER_CONTINUITY_GAPS-aabb1234aa55  →  key: BRIDGE-DISCOVERY-FRONTIER_CONTINUITY_GAPS
```

Both notes belong to the same cluster and are candidates for compression.

## Near-Duplicate Detection

Notes with different cluster keys may still be semantically near-duplicate. Detection uses Jaccard title similarity ≥ 0.60 on tokenized cluster keys (after removing structural prefixes and stopwords).

## Safety

- NO automatic note deletion
- NO automatic note merging
- NO link rewriting
- All outputs advisory only — `outputs/external_compression/`

## Current Status (Phase 59F Scan)

Run `--external-dedup-status` to generate current metrics.
