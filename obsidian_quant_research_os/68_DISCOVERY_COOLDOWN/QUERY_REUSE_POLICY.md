# Query Reuse Policy

## Audit: Phase 60C — 2026-05-24

Policy governing when a discovery query string may be reused and when it triggers a cooldown.

---

## Purpose

The query dimension tracks the **specific research query string** submitted to the discovery pipeline, independent of the frontier key it maps to. A frontier topic may have many valid query strings; this policy governs when those strings have been used too recently to be resubmitted without operator review.

---

## Query Normalization

Query strings are normalized to query keys using the same rules as frontier keys:
- Uppercase
- Spaces and underscores → hyphens
- Special characters stripped
- Hash suffixes stripped

Example:
- `"btc price action in May 2026"` → `"BTC-PRICE-ACTION-IN-MAY-2026"`
- `"ETH momentum signal"` → `"ETH-MOMENTUM-SIGNAL"`
- `"defi liquidity analysis"` → `"DEFI-LIQUIDITY-ANALYSIS"`

---

## Query Cooldown States

| Submissions | Query State | Meaning |
|-------------|-------------|---------|
| 0 | OPEN | Never used — submit freely |
| 1 | WARNING | Used once — review before resubmitting |
| 2 | COOLDOWN | Used twice — 24h cooldown active |
| 3+ | BLOCKED | Used 3+ times — 48h cooldown, review required |

---

## When Query Reuse Is Acceptable

Query reuse is acceptable when:
1. The query maps to a **different frontier** than prior uses (the query dimension is separate from the frontier dimension)
2. The frontier is in `OPEN` or `WARNING` state overall
3. The operator has reviewed prior results and determined no new information was found last time

Query reuse is **not acceptable** when:
- The overall discovery decision is COOLDOWN or BLOCKED (any dimension)
- The same query was submitted within the active cooldown window
- The frontier mapped by the query is in BLOCKED state

---

## Query vs. Frontier Dimension

The query dimension and frontier dimension track different things:

| Dimension | Tracks | Example |
|-----------|--------|---------|
| `frontier` | The topic cluster being researched | `BTC-MOMENTUM-SIGNAL` |
| `query` | The specific search string | `BTC-PRICE-ACTION-IN-2026` |

Multiple query strings can map to the same frontier. Both dimensions are checked independently. The **worst-case** decision wins.

Example:
- Frontier `BTC-MOMENTUM-SIGNAL` is in WARNING (1 prior note)
- Query `BTC-PRICE-ACTION` is in COOLDOWN (submitted twice)
- Overall decision: COOLDOWN (query wins over frontier)

---

## Source Dimension

The `source` dimension tracks the combination of `source_type:frontier_key`. This catches cases where:
- The same frontier is queried again from the same source pipeline
- The bridge generator is re-running the same frontier via the same provider

Source key format: `{source_type}:{frontier_key}` (e.g., `bridge:BTC-MOMENTUM-SIGNAL`)

---

## Batch Dimension

The `batch` dimension tracks batch identifiers (if provided). A batch ID represents a group of queries submitted together. If the same batch is submitted again, the cooldown fires. This prevents identical batch re-runs without requiring the operator to check each query individually.

---

## Operator Override

To allow a query that is in COOLDOWN or BLOCKED state:
1. Remove the query key entry from `query_cooldown_registry.json` under `"queries"`
2. Document the reason for the override in operator notes
3. Rerun `--cooldown-frontiers` to refresh all output files

This is an operator-level action that bypasses the advisory recommendation.

---

## Related Policies

- [[DISCOVERY_COOLDOWN_POLICY]] — Master cooldown policy
- [[FRONTIER_SATURATION_POLICY]] — Frontier-level saturation
- [[COOLDOWN_ESCALATION]] — Escalation thresholds and timers
- [[REPEATED_BATCH_POLICY]] — Batch-level repeated ingestion
