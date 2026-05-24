# Query Cooldown Policy

## Audit: Phase 60B — 2026-05-24

Cooldown window management for the ingestion dedup gate.

---

## Purpose

The cooldown mechanism prevents the same cluster or query from being re-submitted within a short time window. It acts as a **rate limiter** for ingestion, separate from hard BLOCK decisions. Cooldown is automatic and requires no operator action to lift — it expires after the configured window.

---

## Cooldown State Storage

Cooldown state is persisted in `outputs/ingestion_gate/cooldown_state.json`:

```json
{
  "CLUSTER-KEY-ONE": {
    "until_epoch": 1748086400,
    "until_iso": "2026-05-24T10:00:00",
    "set_at": 1748000000,
    "hours": 24,
    "reason": "BLOCK decision recorded"
  },
  "_representative_registry": ["CLUSTER-KEY-ONE", "CLUSTER-KEY-TWO"],
  "_query_history": [
    {
      "query": "btc momentum signal",
      "submitted_at": 1748000000,
      "submitted_iso": "2026-05-23T10:00:00"
    }
  ]
}
```

Keys without leading `_` are active cluster cooldowns. `_representative_registry` and `_query_history` are metadata fields.

---

## When Cooldown Is Applied

| Trigger | Cooldown Duration | Scope |
|---------|-------------------|-------|
| BLOCK decision recorded | `cooldown_hours` (default 24h) | Per cluster key |
| Same query within window | `cooldown_hours` (default 24h) | Per query string |

Cooldown is **not applied** for WARNING or ALLOW decisions — only for BLOCK.

---

## Cooldown Check Logic

`check_cooldown(cluster_key, cooldown_state)` reads the cooldown state for the cluster key and checks if `until_epoch > time.time()`. If active, returns:

```json
{
  "passed": false,
  "check": "recent_ingestion_window",
  "category": "COOLDOWN",
  "reason": "Cooldown active until 2026-05-24T10:00:00 (24.0h remaining)",
  "until_iso": "2026-05-24T10:00:00",
  "hours_remaining": 24.0
}
```

---

## Same-Query Cooldown Logic

`check_same_query_batch(query, query_history, cooldown_hours=24)` normalizes the query string (lowercase, stripped) and scans `_query_history` for matches submitted within the cooldown window. If found, returns COOLDOWN category.

The query history is not pruned automatically — it accumulates. The check uses epoch time comparison so old entries are ignored without deletion.

---

## Expiry Behavior

Cooldown entries are **read-only until expiry**. The gate check reads `until_epoch` and compares to `time.time()`. Expired entries are ignored at read time but not deleted from storage. This provides a permanent audit trail of all BLOCK decisions.

To clear expired entries explicitly (for storage hygiene), the operator can manually remove entries from `cooldown_state.json` where `until_epoch < time.time()`. This is optional and purely cosmetic.

---

## Custom Cooldown Windows

The `cooldown_hours` parameter on `check_gate()` and `record_gate_decision()` allows per-call override:

```python
# 48-hour cooldown for bridge synthesis clusters
result = check_gate(
    cluster_key="BTC-MOMENTUM-SIGNAL",
    source_type="bridge",
    cooldown_hours=48,
)
```

The value stored in `cooldown_state.json` reflects the `hours` used when the BLOCK was recorded, not the default.

---

## Representative Registry

`_representative_registry` in `cooldown_state.json` is a list of all cluster keys that are known to have at least one note in the vault. It is populated by `build_gate_status()` on full vault scan.

This registry is used by `check_same_representative()` as a fast O(1) lookup, avoiding a full vault scan on every gate check. It is authoritative after `build_gate_status()` runs; before that, the gate falls back to the live cluster key index.

**Refresh**: Run `python hermes_worker.py --ingestion-gate-status` to trigger `build_gate_status()` and refresh the registry.

---

## CLI

```bash
# View cooldown windows and registry
python hermes_worker.py --cooldown-status

# Full gate status (also refreshes representative registry)
python hermes_worker.py --ingestion-gate-status
```

---

## Operator Override

To manually lift a cooldown before expiry, remove the cluster key entry from `cooldown_state.json`. This is an operator-level action that bypasses the gate's advisory recommendation. Document the override reason in operator notes.

---

## Related Policies

- [[INGESTION_GATE_POLICY]] — Master gate policy and thresholds
- [[SOURCE_DEDUP_RULES]] — Per-source deduplication rules
- [[REPEATED_BATCH_POLICY]] — Repeated query batch handling
- [[EXTERNAL_DEDUP_POLICY]] — External queue compression policy
