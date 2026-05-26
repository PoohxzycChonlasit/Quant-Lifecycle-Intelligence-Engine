# Loss Cluster Probe Plan

Field: `loss_cluster`

Plan status: design only.

## Expected Runtime Source

Expected source is a read-only combination of existing session/loss audits, trade journal rows, and path-truth-backed evidence if later source inspection is authorized.

## Candidate Paths

| Candidate path | Role |
|---|---|
| `docs/research/no_side_weakness_audit.md` | NO/session/path-truth weakness and loss clustering context. |
| `docs/research/full_day_regime_audit_2026_05_23.md` | Hourly loss clusters and market-shape context. |
| `docs/research/positive_expectancy_zone_deep_dive.md` | Positive bucket and negative-control loss comparison. |
| `docs/research/session_pressure_comparison_audit.md` | Fast SL and session pressure comparison. |
| `runtime/quant_data/path_truth/*.jsonl` | Future direct path-truth support. |
| `runtime/quant_data/trade_journal/*.jsonl` | Future raw loss/PnL/hold source. |

## Required Fields

| Field | Required |
|---|---|
| `session_window` | Yes |
| `asset` | Yes |
| `side` | Preferred |
| `lifecycle_phase` | Yes |
| `price_bucket` | Yes |
| `sample_count` | Yes |
| `loss_count` | Yes |
| `fast_loss_count` | Yes |
| `fast_loss_threshold_seconds` | Yes |
| `loss_cluster_count` | Yes |
| `median_hold_seconds` | Yes |
| `path_truth_coverage` | Yes |
| `source_path` | Yes |

## Probe Method

1. Use existing docs to define cluster method before any runtime source inspection.
2. Require target session `09h10h` plus at least one outside-session control.
3. Separate raw losses from derived fast-loss clusters.
4. Preserve path-truth coverage as an evidence-quality field.
5. Report whether the cluster is audit-derived or direct-source-derived.

## Acceptance Criteria

| Criterion | Required result |
|---|---|
| Runtime mutation | None |
| Replay execution | None |
| Cluster method documented | Required |
| Denominator retained | Required |
| Target/control sessions included | Required |
| Path-truth coverage visible | Required |
| Derived label preserved | Required |

## Confidence

Confidence: MEDIUM-HIGH for source existence; MEDIUM for directness because `loss_cluster` is not a canonical runtime field.

## Blocker

The field is derived from losses, fast-close behavior, and path-truth coverage rather than emitted directly.

## Operator Action

Approve the derived cluster definition before any dashboard or contradiction review uses `loss_cluster` as evidence.
