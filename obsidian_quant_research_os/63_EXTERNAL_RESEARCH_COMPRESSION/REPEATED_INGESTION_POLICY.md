# Repeated Ingestion Policy

## Status: ACTIVE — Phase 59F

## Definition

**Repeated ingestion** occurs when the same topic or source is ingested into the vault across multiple discovery runs, producing multiple notes with the same cluster key. A cluster with size ≥ 3 is treated as a repeated ingestion batch.

## Detection

Run `python hermes_worker.py --external-ingestion-repeat-report` to see current repeated ingestion batches. Batches are reported in `outputs/external_compression/external_repeated_ingestion_report.json`.

Each batch entry includes:
- `cluster_key`: the shared topic key
- `size`: number of duplicate notes
- `source_type`: where the notes live
- `ingestion_repeat_signal`: HIGH / MEDIUM / LOW priority

## Root Causes

| Root Cause                        | Example                                          |
|-----------------------------------|--------------------------------------------------|
| Discovery loop runs same query    | 3 GITHUB notes for `AVELLANEDA_STOIKOV` query    |
| Bridge synthesis topic escalation | 68 notes for `FRONTIER_CONTINUITY_GAPS`          |
| Mock provider deduplication gap   | MOCK and GITHUB versions of same topic           |
| Multiple ingestion pipeline paths | Same URL via watchlist AND direct discovery      |

## Prevention

1. **Ingestion dedup gate** (future): before writing a new note, check if a note with the same cluster key already exists
2. **Query cooldown**: don't re-run the same discovery query within N days
3. **Source registry check**: verify URL is not already in `SOURCE_REGISTRY.md` before ingestion

## Current Action (Operator-Only)

Until an ingestion dedup gate is built:
1. After each discovery run, check `--external-ingestion-repeat-report`
2. If new repeated batches appear, archive the excess notes immediately
3. Keep the first chronologically (or highest-linked if links exist)

## Safety

No automatic archival. All actions are manual and operator-initiated.
