# Phase 64F Loss Cluster Source Availability

Target contradiction: `CM-20260525-CA5703`

Probe: `loss_cluster`

Decision scope: `APPROVED_READ_ONLY`

Safety: read-only source availability probe; no replay, no bot, no runtime mutation, no log mutation, no contradiction resolution, no truth promotion.

## Source Availability

| Source found? | Source path | Usable fields | Quality | Remaining gap | Next operator action |
|---|---|---|---|---|---|
| YES | `docs/research/no_side_weakness_audit.md` | `session_window`, `asset`, `side`, `lifecycle_phase`, `price_bucket`, `sample_count`, `loss_count`, `median_hold`, `fast_close`, `hold_buckets`, `path_truth_coverage` | HIGH for audit-derived loss context | `loss_cluster` is derived, not a raw runtime field | Approve derived cluster method before dashboard use |
| YES | `docs/research/session_pressure_comparison_audit.md` | `session_window`, `trades`, `TP`, `SL`, `fast_SL <=15s`, `fast_SL %`, `median_hold`, `truth_mix`, lifecycle/asset/side splits | HIGH for target/control sessions | Does not produce a canonical cluster id | Use as primary SESSION_EDGE cluster source |
| YES | `docs/research/full_day_regime_audit_2026_05_23.md` | hour, trades, BTC/ETH, TP/SL, lifecycle TP rates, market shape, explicit 02h loss cluster note | MEDIUM-HIGH | Single-day context; audit-derived | Use as regime-linked loss context |
| YES | `docs/research/positive_expectancy_zone_deep_dive.md` | target/control bucket loss comparison, mean SL, fast SL, lifecycle/asset/side splits | HIGH for 09h10h vs 02h bucket comparison | Bucket-specific, not full corpus | Use to separate 09h10h candidate from 02h negative control |
| YES, not opened | `runtime/quant_data/path_truth/*.jsonl` | direct path-truth candidate availability | MEDIUM; sparse by prior audit | Runtime source content not opened in this phase | Future approved probe may inspect named date/window only |
| YES, not opened | `runtime/quant_data/trade_journal/*.jsonl` | raw trade outcome/PnL/hold source availability | HIGH raw; requires joins | Runtime source content not opened in this phase | Future approved probe may inspect named date/window only |

## Key Available Evidence

| Finding | Source |
|---|---|
| Recent NO window: 85 NO trades, 26 TP / 59 SL, fast close 97.6%, path truth 12 / 85 | `docs/research/no_side_weakness_audit.md` |
| Path-truth-backed NO subset: 12 trades, 1 TP / 11 SL, path truth 12 / 12 | `docs/research/no_side_weakness_audit.md` |
| `09h10h + NO`: 9 trades, 4 TP / 5 SL, fast close 100%, path truth 0 / 9 | `docs/research/no_side_weakness_audit.md` |
| `02h + NO`: 5 trades, 0 TP / 5 SL, fast close 100%, path truth 1 / 5 | `docs/research/no_side_weakness_audit.md` |
| Session pressure: `09h10h` 16 trades, 8 TP / 8 SL, 7 / 8 SL <=15s | `docs/research/session_pressure_comparison_audit.md` |
| Session pressure: `02h` 12 trades, 0 TP / 12 SL, 8 / 12 SL <=15s | `docs/research/session_pressure_comparison_audit.md` |

## Probe Result

`loss_cluster` source availability is confirmed for advisory, audit-derived use. The field remains derived because no canonical runtime `loss_cluster` field was found or opened. Recommended next action is operator approval of the derived cluster method and named source window before any deeper read-only source inspection.
