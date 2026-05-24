# Frontier Saturation Policy

## Audit: Phase 60C — 2026-05-24

Policy defining when a discovery frontier is considered saturated and should not be re-queried.

---

## Definition of Saturation

A frontier is **saturated** when the discovery pipeline has extracted all available signal from that topic cluster. Additional ingestion adds duplicate notes, not new facts.

Saturation is declared when:
1. The frontier key has been submitted to the discovery pipeline ≥3 times (`BLOCKED_THRESHOLD = 3`), OR
2. The ingestion gate's cluster key index shows ≥3 notes for the same cluster key

Both conditions lead to `BLOCKED` state in the discovery cooldown registry.

---

## Saturation Levels

| Level | Submissions | State | Notes in Vault | Action |
|-------|-------------|-------|----------------|--------|
| Clean | 0 | OPEN | 0 | Discover freely |
| Watched | 1 | WARNING | 1 | Review before resubmitting |
| Cooling | 2 | COOLDOWN | 2 | Wait 24h |
| Saturated | 3+ | BLOCKED | 3+ | Stop querying — 48h hold |

---

## Saturation Signal Sources

The discovery cooldown can detect saturation from two sources:

**Live tracking** (via `record_discovery_submission`):
- Counts actual query submissions since the registry was first populated
- Escalation is real-time: each call to `record_discovery_submission` increments the count

**Bootstrapped from gate** (via `build_cooldown_status` reading `dedup_gate_report.json`):
- Seeds frontier states from existing vault note counts
- Allows the cooldown to immediately reflect historical saturation on first run
- Phase 60A data: 35 clusters × avg 8.4 notes each → most already saturated

---

## Saturation Output

`frontier_saturation.json` provides four lists:

```json
{
  "saturated_frontiers": [...],    // state = BLOCKED
  "cooldown_frontiers": [...],     // state = COOLDOWN
  "warning_frontiers": [...],      // state = WARNING
  "open_frontiers": [...],         // state = OPEN
  "saturated_count": N,
  "cooldown_count": N,
  "warning_count": N,
  "open_count": N
}
```

Saturated frontiers are sorted by `total_submissions` descending — the most over-ingested topics appear first.

---

## Operator Response to Saturation

When a frontier is BLOCKED:

1. **Stop querying** — do not resubmit to bridge or discovery pipeline
2. **Review existing notes** — run `--duplicate-report` to see what's in the cluster
3. **Compress the cluster** — follow [[COMPRESSION_REVIEW_QUEUE]] to archive excess notes
4. **Document saturation** — mark the frontier as SATURATED in [[05_ACTIVE_FRONTIERS]]
5. **Consider reopening** — after meaningful time passes or genuinely new information exists, the operator may manually clear the cooldown by removing the entry from `query_cooldown_registry.json`

---

## Frontier Key Normalization

Frontier keys follow the same normalization as cluster keys:
- Uppercase
- Spaces and underscores → hyphens
- Hash suffixes stripped
- Non-alphanum characters removed

This means `"btc momentum signal"`, `"BTC_MOMENTUM_SIGNAL"`, and `"BTC-MOMENTUM-SIGNAL-a1b2c3d4"` all map to `"BTC-MOMENTUM-SIGNAL"` and are tracked as the same frontier.

---

## Related Policies

- [[DISCOVERY_COOLDOWN_POLICY]] — Master cooldown policy
- [[QUERY_REUSE_POLICY]] — Query string deduplication
- [[COOLDOWN_ESCALATION]] — Escalation thresholds
- [[INGESTION_GATE_POLICY]] — Post-discovery gate
- [[COMPRESSION_REVIEW_QUEUE]] — How to handle existing duplicates
