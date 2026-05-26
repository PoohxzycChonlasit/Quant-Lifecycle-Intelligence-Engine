# Phase 64B Evidence Gap Closure Plan

Scope: plan-only closure path for partial SESSION_EDGE fields from Phase 64A.

Target contradiction: `CM-20260525-CA5703`

Safety: no runtime repo mutation, no replay execution, no bot run, no log mutation, no contradiction resolution, no truth promotion.

## Partial Field Closure Summary

| Field | Current evidence status | Missing source | Minimum required fields | Suggested read-only source path | Acceptance criteria | Operator action |
|---|---|---|---|---|---|---|
| `executable_pnl` | PARTIAL: absence proven; value unavailable | Executable-realistic trade ledger above minimum-share/notional threshold | `run_id`, `paper_trade_replay_key`, `entry_price`, `shares`, `mos_threshold`, `executable_eligible`, `pnl_usdc`, `fees_or_slippage_assumption`, `source_window` | `docs/research/dynamic_executable_expectancy_audit.md`; future read-only overlay from `runtime/quant_data/trade_journal/*.jsonl` and `runtime/quant_data/execution_log/*.jsonl` | At least one documented executable-eligible sample window; signal PnL and executable PnL separated; dust rows excluded from executable PnL | Review executable PnL requirements before any SESSION_EDGE resolution. |
| `loss_cluster` | PARTIAL: derived from fast SL/session/path-truth audits | Canonical loss-cluster table by session, asset, lifecycle, price bucket | `session_window`, `asset`, `lifecycle_phase`, `price_bucket`, `loss_count`, `fast_loss_count`, `loss_cluster_count`, `median_hold_seconds`, `path_truth_coverage`, `sample_count` | `docs/research/no_side_weakness_audit.md`; `docs/research/full_day_regime_audit_2026_05_23.md`; future read-only path-truth summary | Cluster definition documented; counts reproducible from existing audit/source paths; fast-loss and path-truth coverage visible | Approve derived cluster method before using field in dashboard. |
| `regime` | PARTIAL: descriptive audit labels; runtime truth not canonical | Stable regime-source mapping that distinguishes audit regime from runtime `market_regime` | `session_window`, `hour_utc`, `regime_label`, `regime_source`, `dominant_skip_reason`, `quote_stale_ms`, `asset_mix`, `lifecycle_mix`, `sample_count` | `docs/research/full_day_regime_audit_2026_05_23.md`; `runtime/quant_data/decision_log/*.jsonl` for future read-only inspection | Regime labels marked descriptive unless directly serialized; UNKNOWN preserved; no model-truth promotion | Keep `regime` advisory until canonical runtime regime evidence exists. |

## Closure Order

1. Close `loss_cluster` first because it can be defined from existing read-only audit evidence.
2. Close `regime` second by separating descriptive regime shape from serialized runtime regime.
3. Close `executable_pnl` last because it requires executable-eligible samples, not just mapping.

## Dashboard Impact

The SESSION_EDGE dashboard should keep `resolution_allowed = false` until `executable_pnl` has a non-dust, executable-realistic source or the operator explicitly resolves the contradiction as a governance clarification rather than an edge proof.

## Operator Guidance

Use this plan to request a future read-only intake artifact. Do not run replay, mutate runtime, resolve the contradiction, or promote truth from these planning documents.
