# Phase 64F Loss / Regime Probe Result

Target contradiction: `CM-20260525-CA5703`

Approved probes:

- `loss_cluster`
- `regime`

Explicitly excluded:

- `executable_pnl`

Safety: read-only probe against approved docs/source availability only. No replay, no bot, no runtime mutation, no log mutation, no executable PnL probe, no contradiction resolution, no truth promotion.

## Result Table

| Field | Source found? | Source path | Usable fields | Quality | Remaining gap | Next operator action |
|---|---|---|---|---|---|---|
| `loss_cluster` | YES | `docs/research/no_side_weakness_audit.md`; `docs/research/session_pressure_comparison_audit.md`; `docs/research/full_day_regime_audit_2026_05_23.md`; `docs/research/positive_expectancy_zone_deep_dive.md` | session, asset, side, lifecycle, price bucket, TP/SL, fast SL, median hold, path truth coverage | HIGH for advisory audit-derived context | No canonical raw `loss_cluster` field; direct runtime files not opened | Approve derived cluster method and named window before deeper read-only inspection |
| `regime` | YES | `docs/research/full_day_regime_audit_2026_05_23.md`; `docs/research/session_pressure_comparison_audit.md`; `docs/research/session_09h10h_structural_edge.md` | hour/session, market shape, classification, dominant skip, lifecycle split, asset split, quote age, sample count | HIGH for advisory audit-derived context; MEDIUM for runtime truth | Audit-derived labels must remain separate from runtime model/UNKNOWN values | Require `regime_source` in future intake rows |

## Runtime Source Availability

| Source family | Availability | Opened? | Notes |
|---|---|---|---|
| `runtime/quant_data/path_truth/*.jsonl` | YES | NO | Available for future named-window loss-cluster probe. |
| `runtime/quant_data/trade_journal/*.jsonl` | YES | NO | Available for future named-window loss-cluster context. |
| `runtime/quant_data/decision_log/*.jsonl` | YES | NO | Available for future named-window regime-source probe. |

## Interpretation

`loss_cluster` and `regime` can be used as advisory diagnostic/context fields for SESSION_EDGE review. They are not sufficient for contradiction resolution or truth promotion.

`executable_pnl` was not probed and remains blocked by Phase64E scope.

## Next Operator Action

1. Approve or revise the derived `loss_cluster` method.
2. Require `regime_source = AUDIT_DERIVED | DECISION_LOG | SIGNAL_DIAGNOSTIC | UNKNOWN` in any future intake.
3. Keep `CM-20260525-CA5703` in REVIEWING until executable scope is separately defined or operator resolves as governance clarification.
