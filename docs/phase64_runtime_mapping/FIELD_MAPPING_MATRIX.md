# Phase 64A Field Mapping Matrix

Target contradiction: `CM-20260525-CA5703`

Target schema: Hermes SESSION_EDGE intake fields.

## Mapping

| Field | Runtime source exists? | Runtime field/source name | Path | Quality | Gap | Recommendation |
|---|---|---|---|---|---|---|
| `session_window` | YES | session buckets: `09h10h`, `02h`, `16h`, `01h`, `other` | `docs/research/dynamic_executable_expectancy_audit.md`; `docs/research/session_pressure_comparison_audit.md`; `docs/research/session_09h10h_structural_edge.md` | HIGH | Exact raw derivation is embedded in audits, not normalized as a reusable intake file. | Map `09h10h` as target window and preserve negative-control windows. |
| `asset` | YES | `BTC`, `ETH` asset splits | `docs/research/session_09h10h_structural_edge.md`; `docs/research/positive_expectancy_zone_deep_dive.md`; `runtime/quant_data/trade_journal/*.jsonl` | HIGH | Raw JSONL still requires run/key joins for full rows. | Map asset from audit splits; future intake should use trade journal open/close rows. |
| `lifecycle_phase` | YES | `OPENING`, `ACTIVE`; raw `OPENING_SCAN`, `ACTIVE_INVENTORY_TRADING` | `docs/research/dynamic_executable_expectancy_audit.md`; `docs/research/opening_scan_policy_replay_feasibility_audit.md`; `runtime/quant_data/trade_journal/*.jsonl`; `runtime/quant_data/execution_log/*.jsonl` | HIGH | `trade_close.lifecycle_phase` is known unreliable/UNKNOWN; entry source required. | Use `trade_open.payload.lifecycle_phase` or entry `paper_fill.lifecycle_phase`, not close payload. |
| `signal_pnl` | YES | signal-mode paper PnL / `pnl_usdc` | `docs/research/dynamic_executable_expectancy_audit.md`; `docs/research/session_09h10h_structural_edge.md`; `runtime/quant_data/trade_journal/*.jsonl` | HIGH | Signal PnL is dust-dominated and must not imply executable edge. | Store as `signal_pnl` with `source_type = SIGNAL_MODE`. |
| `executable_pnl` | PARTIAL | executable overlay result: `N/A`, executable trades `0` | `docs/research/dynamic_executable_expectancy_audit.md`; `docs/research/minimum_executable_reality_audit.md`; `docs/research/executable_reality_monitor.md` | HIGH for absence, LOW for value | No executable-realistic PnL sample exists; every matched trade is below MOS overlays. | Map value as `N/A` or null and include blocker `NO_EXECUTABLE_EDGE_ESTABLISHED`. |
| `dust_ratio` | YES | dust ratio, MOS eligibility, DUST_ZONE | `docs/research/dynamic_executable_expectancy_audit.md`; `docs/research/session_pressure_comparison_audit.md`; `docs/research/executable_reality_monitor.md` | HIGH | Dust ratio is audit-derived, not emitted as a canonical raw field in all rows. | Map `100%` for compared buckets; keep source audit lineage. |
| `loss_cluster` | PARTIAL | fast SL counts, hostile sessions, path-truth NO weakness | `docs/research/no_side_weakness_audit.md`; `docs/research/full_day_regime_audit_2026_05_23.md`; `docs/research/positive_expectancy_zone_deep_dive.md` | MEDIUM | No single canonical `loss_cluster` field; clusters are derived from SL counts, hold buckets, and session grouping. | Represent as derived evidence with method notes, not raw truth. |
| `regime` | PARTIAL | hour market shape: trend, adverse chop, opening dislocation, dead/no-admission | `docs/research/full_day_regime_audit_2026_05_23.md`; `docs/research/session_pressure_comparison_audit.md`; `runtime/quant_data/decision_log/*.jsonl` | MEDIUM | Runtime `market_regime` may be UNKNOWN or diagnostic; audit-level regime is descriptive. | Map as descriptive `regime_shape` until canonical regime serialization exists. |
| `price_bucket` | YES | `0.30-0.50`, `0.50-0.70`, `0.70+`; target `0.50-0.70` | `docs/research/dynamic_executable_expectancy_audit.md`; `docs/research/session_09h10h_structural_edge.md`; `docs/research/positive_expectancy_zone_deep_dive.md` | HIGH | Raw entry prices require bucketing rules to reproduce. | Map target as `0.50-0.70`; include raw range where available. |
| `sample_count` | YES | trades, TP, SL, matched paper trades | `docs/research/dynamic_executable_expectancy_audit.md`; `docs/research/session_pressure_comparison_audit.md`; `docs/research/session_09h10h_structural_edge.md` | HIGH | Counts vary by audit window: five-day, three-day, target bucket. | Preserve source-specific count and window; do not merge without lineage. |
| `source_type` | YES | read-only audit, signal-mode paper, executable overlay, path-truth subset | all mapped docs; `runtime/quant_data/*.jsonl` | HIGH | Source taxonomy is not yet stored as a normalized runtime field. | Use `READ_ONLY_AUDIT`, `SIGNAL_MODE`, `EXECUTABLE_OVERLAY`, `PATH_TRUTH_SUBSET`. |
| `evidence_quality` | YES | audit verdicts, caveats, sample and executable warnings | all mapped docs | MEDIUM-HIGH | Quality labels are interpretive and must remain advisory. | Use `HIGH_MAPPING / MEDIUM_CLAIM / EXECUTABLE_GAP` style tiers. |

## Key Mapped Evidence

| Evidence item | Value |
|---|---|
| Target positive signal bucket | `09h10h + 0.50-0.70` |
| Structural edge sample | `27` trades, `15 TP / 12 SL`, signal PnL `+$0.069378` |
| Wider session sample | `09h10h`: `29` trades, `16 TP / 13 SL`, signal PnL `+$0.072870` |
| Three-day session pressure | `09h10h`: `16` trades, `8 TP / 8 SL`, signal PnL `+$0.02647529` |
| Negative control | `02h + 0.50-0.70`: `13` trades, `0 TP / 13 SL`, signal PnL `-$0.099767` |
| Executable state | executable PnL `N/A`, executable trade count `0`, dust ratio `100%` |

## Mapping Conclusion

Existing runtime evidence can fill all schema fields at least partially. The only hard blocker is executable-realistic PnL: the available evidence supports `SIGNAL_MODE / DUST_ZONE`, not runtime promotion or executable edge.
