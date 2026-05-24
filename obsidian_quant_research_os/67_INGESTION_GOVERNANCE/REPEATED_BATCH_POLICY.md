# Repeated Batch Policy

## Audit: Phase 60B — 2026-05-24

Policy for handling repeated research query batches and frontier re-ingestion loops.

---

## Problem Statement

The Phase 60A governance audit identified the root cause of the 85.5% external duplication rate: the **discovery bridge pipeline ingests the same frontier topics repeatedly** with no dedup gate. Each pipeline run generates new cluster variants for the same topics, inflating the external queue without adding new information.

Observed data:
- 344 total external notes
- 294 duplicates (85.5% redundancy)
- Largest cluster: 68 notes
- 35 distinct clusters with ≥2 notes

---

## What Counts as a Repeated Batch

A **repeated batch** occurs when:

1. **Same cluster key resubmitted** — a note whose cluster key already exists in vault is submitted again (any source type)
2. **Same query string resubmitted** — the same research query string is submitted within the cooldown window
3. **Frontier threshold exceeded** — a cluster key has been ingested ≥3 times from frontier sources (bridge or discovery)

Any of these conditions triggers a gate check failure.

---

## Repeated Frontier Check

The `check_repeated_frontier` gate check counts how many notes in the vault share the same cluster key and were sourced from frontier pipelines (bridge or discovery). When the count reaches `REPEATED_FRONTIER_THRESHOLD = 3`, the check returns **BLOCK**.

This is a hard block — the frontier has already extracted all available signal from this topic cluster. Additional ingestion adds noise, not signal.

**Override**: Operator may override this block when genuinely new information exists for the frontier topic. This should be documented in the operator interaction memory.

---

## Same Query Batch Check

The `check_same_query_batch` gate check compares the proposed query string against `_query_history` in `cooldown_state.json`. If the same query (case-insensitive, normalized) was submitted within `cooldown_hours` (default: 24), the check returns **COOLDOWN**.

This prevents the pipeline from looping on the same research queries within a single day's run cycle.

**Query history format** (stored in `cooldown_state.json`):
```json
{
  "_query_history": [
    {
      "query": "btc momentum signal",
      "submitted_at": 1748000000,
      "submitted_iso": "2026-05-23T10:00:00"
    }
  ]
}
```

---

## Cooldown Escalation on Repeated BLOCK

When `record_gate_decision()` records a **BLOCK** for a cluster key:
1. A 24-hour cooldown is set in `cooldown_state.json`
2. All subsequent gate checks for the same cluster key return **COOLDOWN** until expiry
3. The cluster key is added to `_representative_registry`

This means a repeatedly-blocked cluster key will self-suppress for 24 hours without requiring operator intervention.

---

## Operator Action

When `repeated_frontier` check fires:

1. Run `python hermes_worker.py --blocked-ingestions` to see which cluster keys are repeatedly blocked
2. Run `python hermes_worker.py --ingestion-gate-status` to see gate health and top clusters
3. Decide per cluster:
   - **Archive excess duplicates** via [[COMPRESSION_REVIEW_QUEUE]] process
   - **Stop querying this frontier topic** — mark as SATURATED in operator notes
   - **Accept override** — submit note with operator justification

---

## Saturation Concept

A frontier topic is **saturated** when:
- The cluster has ≥3 ingested notes (frontier threshold), OR
- Compression review finds no new facts across cluster variants

Saturated topics should not be re-submitted to the discovery bridge pipeline. The operator should document saturation in [[05_ACTIVE_FRONTIERS]].

---

## Related Policies

- [[INGESTION_GATE_POLICY]] — Master gate policy and thresholds
- [[SOURCE_DEDUP_RULES]] — Per-source deduplication rules
- [[QUERY_COOLDOWN_POLICY]] — Cooldown window management
- [[EXTERNAL_DEDUP_POLICY]] — External queue compression policy
- [[COMPRESSION_REVIEW_QUEUE]] — How to handle existing duplicate clusters
