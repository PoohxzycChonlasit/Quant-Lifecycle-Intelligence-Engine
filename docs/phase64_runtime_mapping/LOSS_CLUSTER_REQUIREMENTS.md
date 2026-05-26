# Loss Cluster Requirements

Field: `loss_cluster`

Contradiction: `CM-20260525-CA5703`

## Current Evidence Status

Status: PARTIAL.

Phase 64A found loss-cluster evidence in fast SL counts, hostile session buckets, and path-truth-backed NO weakness, but no canonical `loss_cluster` field exists.

## Missing Source

Missing source: a reproducible read-only loss-cluster table by session, asset, lifecycle, side, and price bucket.

## Minimum Required Fields

| Required field | Purpose |
|---|---|
| `session_window` | Separates 09h10h from outside-session controls. |
| `asset` | BTC/ETH split. |
| `side` | YES/NO split where available. |
| `lifecycle_phase` | OPENING/ACTIVE loss concentration. |
| `price_bucket` | Prevents price-region confounding. |
| `sample_count` | Denominator for cluster quality. |
| `loss_count` | Total loss count. |
| `fast_loss_count` | Losses inside defined fast-close window. |
| `fast_loss_threshold_seconds` | Method transparency. |
| `loss_cluster_count` | Canonical derived count. |
| `median_hold_seconds` | Fast-loss behavior evidence. |
| `path_truth_coverage` | Directness of evidence. |
| `source_path` | Audit/source lineage. |

## Suggested Read-Only Source Path

- `docs/research/no_side_weakness_audit.md`
- `docs/research/full_day_regime_audit_2026_05_23.md`
- `docs/research/positive_expectancy_zone_deep_dive.md`
- `docs/research/session_pressure_comparison_audit.md`
- Future read-only source inspection only: `runtime/quant_data/path_truth/*.jsonl`
- Future read-only source inspection only: `runtime/quant_data/trade_journal/*.jsonl`

## Acceptance Criteria

| Criterion | Required result |
|---|---|
| Cluster method documented | Required. |
| Fast-loss threshold stated | Required. |
| Counts include denominator | Required. |
| Path-truth coverage visible | Required. |
| Session controls included | Required: at least 09h10h and one outside-session control. |
| Derived vs raw label | Required. |
| Runtime mutation | None. |
| Contradiction resolution | None from this field alone. |

## Operator Action

Approve a derived `loss_cluster` method before using the field in the SESSION_EDGE dashboard. Treat the field as advisory until path-truth coverage is sufficient across target and control sessions.
