# Ingestion Gate Policy

## Audit: Phase 60B — 2026-05-24

Pre-ingestion advisory gate for all external research notes entering the vault.

---

## Purpose

The ingestion gate prevents repeated ingestion of duplicate content into the vault. Root cause context: 294 of 344 external notes (85.5%) were identified as duplicates in the Phase 60A governance audit, with the largest single cluster at 68 notes. The gate runs **before** a note reaches the vault — it does not delete, archive, or mutate existing content.

---

## Gate States

| State | Meaning | Operator Action |
|-------|---------|-----------------|
| `ALLOW` | No matching content found — safe to ingest | Proceed with ingestion |
| `WARNING` | Low-level overlap detected (1 existing match) | Review before ingesting |
| `BLOCK` | High overlap (2+ matches) or repeated frontier (3+ matches) | Do not ingest — resolve cluster first |
| `COOLDOWN` | Recent ingestion window active for this cluster | Defer ingestion — cooldown expires automatically |

**Priority**: `BLOCK > COOLDOWN > WARNING > ALLOW`

---

## Decision Thresholds

| Parameter | Value | Meaning |
|-----------|-------|---------|
| `WARN_THRESHOLD` | 1 | Warn when ≥1 cluster key match exists |
| `BLOCK_THRESHOLD` | 2 | Block when ≥2 cluster key matches exist |
| `REPEATED_FRONTIER_THRESHOLD` | 3 | Block when frontier has been ingested ≥3 times |
| `COOLDOWN_HOURS_DEFAULT` | 24 | Default cooldown window after a BLOCK decision |

---

## Gate Checks (8 total)

1. **duplicate_cluster_key** — cluster key already has notes in vault (WARNING@1, BLOCK@2+)
2. **repeated_frontier** — cluster key ingested ≥3 times from frontier (BLOCK)
3. **recent_ingestion_window** — cluster key is in active cooldown state (COOLDOWN)
4. **same_query_batch** — same research query submitted within cooldown window (COOLDOWN)
5. **same_source** — same source type + cluster key already present (WARNING)
6. **same_title** — proposed title normalizes to existing cluster key (BLOCK)
7. **same_url** — proposed URL already exists in vault (BLOCK)
8. **same_representative** — cluster key already has a representative note (BLOCK)

---

## Advisory-Only Enforcement

The gate is **advisory only**:
- It does not delete notes
- It does not move notes
- It does not rewrite links
- It does not archive content
- It does not halt automation pipelines

Gate decisions are **recommendations** to the operator. The operator retains final authority to override any BLOCK or COOLDOWN decision.

---

## Cluster Key Semantics

A **cluster key** is the normalized stem of a note filename after stripping:
1. Hash suffixes (trailing `-[0-9a-f]{8,}`)
2. Whitespace
3. Uppercasing

Examples:
- `btc-momentum-signal-a1b2c3d4` → `BTC-MOMENTUM-SIGNAL`
- `eth price discovery 2026` → `ETH-PRICE-DISCOVERY-2026`
- `my_topic_note` → `MY_TOPIC_NOTE`

Notes sharing a cluster key are considered **semantically equivalent** and should not be re-ingested.

---

## Cooldown Behavior

When a BLOCK decision is recorded via `record_gate_decision()`:
- A 24-hour (default) cooldown entry is written to `cooldown_state.json`
- Subsequent gate checks for the same cluster key return `COOLDOWN` during the window
- Cooldown expires automatically — no operator action required
- Cooldown window can be extended per note via the `cooldown_hours` parameter

---

## Output Files

| File | Contents |
|------|----------|
| `ingestion_gate_status.json` | Overall gate health, cluster index stats, cooldown summary |
| `blocked_ingestions.json` | Log of all recorded BLOCK/WARNING decisions |
| `cooldown_state.json` | Active cooldown entries + `_representative_registry` + `_query_history` |
| `dedup_gate_report.json` | Full cluster key index, top repeated clusters, URL coverage stats |

---

## CLI

```bash
# Gate health summary (read-only)
python hermes_worker.py --ingestion-gate-status

# View blocked/warned ingestion log
python hermes_worker.py --blocked-ingestions

# Cooldown window status
python hermes_worker.py --cooldown-status
```

---

## Related Policies

- [[SOURCE_DEDUP_RULES]] — Per-source deduplication rules
- [[REPEATED_BATCH_POLICY]] — Repeated query batch handling
- [[QUERY_COOLDOWN_POLICY]] — Cooldown window management
- [[EXTERNAL_DEDUP_POLICY]] — External queue compression dedup
- [[REPEATED_INGESTION_POLICY]] — Vault-level repeated ingestion prevention
