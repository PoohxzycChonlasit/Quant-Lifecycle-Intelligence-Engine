# Historical Duplicate Policy

## Audit: Phase 61B — 2026-05-24

Policy governing compression executor artifacts that have been identified as duplicates and physically moved to the ARCHIVED_DUPLICATES layer.

---

## What Is a Historical Duplicate?

A historical duplicate is a compression artifact (bridge synthesis or discovery candidate note) that:

1. Was produced by the compression executor during a past run
2. Was identified as a near-duplicate or superseded version of an existing note
3. Was moved to `ARCHIVED_DUPLICATES` by the compression executor pipeline

These are **not** user-authored notes. They are pipeline outputs that have been superseded.

---

## Archive Type Classification

| Archive Type | Source Subdir | Description |
|---|---|---|
| BRIDGE_SYNTHESIS | `bridge_syntheses/` | Bridge synthesis notes archived as duplicates |
| DISCOVERY_CANDIDATE | `discovery_candidates/` | Discovery candidate notes archived as duplicates |

Filename pattern: `{TYPE}-{TICKER}-{CONCEPT}-{HASH}[-{N}].md`

Example: `BRIDGE-BTC-MOMENTUM-abc123def-2.md`

---

## Cluster Key Extraction

Each archived file belongs to a conceptual cluster. The cluster key is extracted from the filename:

```
BRIDGE-BTC-MOMENTUM-abc123def  →  cluster_key = "MOMENTUM"
DISCOVERY-ETH-MEAN_REVERSION-1a2b3c  →  cluster_key = "MEAN_REVERSION"
```

This allows grouping archived duplicates by concept for lineage tracking.

---

## Lineage Preservation

Even after physical isolation, archived duplicates remain readable. Their lineage is preserved:
- Physical file: still on disk in ARCHIVED_DUPLICATES
- Source path: recorded in archive_registry.json
- Cluster key: recorded for concept lineage
- Compression run context: preserved in 69_COMPRESSION_EXECUTOR outputs

---

## No Automated Deletion

Historical duplicates are **never deleted** by automation. The registry records isolation; the physical file is the permanent record.

---

## Related Policies

- [[COMPRESSION_ARCHIVE_POLICY]] — lifecycle and registry management
- [[ARCHIVE_ISOLATION_POLICY]] — how registry exclusion propagates to debt calculations
