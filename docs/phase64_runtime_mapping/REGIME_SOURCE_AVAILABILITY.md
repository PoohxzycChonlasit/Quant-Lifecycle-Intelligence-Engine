# Phase 64F Regime Source Availability

Target contradiction: `CM-20260525-CA5703`

Probe: `regime`

Decision scope: `APPROVED_READ_ONLY`

Safety: read-only source availability probe; no replay, no bot, no runtime mutation, no log mutation, no contradiction resolution, no truth promotion.

## Source Availability

| Source found? | Source path | Usable fields | Quality | Remaining gap | Next operator action |
|---|---|---|---|---|---|
| YES | `docs/research/full_day_regime_audit_2026_05_23.md` | `hour_utc`, trades, BTC/ETH, TP/SL, OPENING/ACTIVE TP rates, quote age, dominant skip, classification, market shape | HIGH for audit-derived regime shape | Single-day audit; not canonical runtime model truth | Use as advisory regime context only |
| YES | `docs/research/session_pressure_comparison_audit.md` | session label, lifecycle split, asset split, side split, quote staleness, date trend, final classification | HIGH for session pressure context | Session pressure is not serialized runtime regime | Pair with full-day regime audit |
| YES | `docs/research/session_09h10h_structural_edge.md` | target 09h10h lifecycle/asset/price/quote context | HIGH for target session structure | Structural edge audit, not runtime regime model output | Use for target-specific advisory context |
| YES, not opened | `runtime/quant_data/decision_log/*.jsonl` | decision diagnostics and candidate block context availability | MEDIUM raw; requires field inspection | Runtime source content not opened in this phase; `market_regime` may be absent/UNKNOWN | Future approved probe may inspect named date/window only |

## Key Available Evidence

| Finding | Source |
|---|---|
| 09h was classified as trend/continuation-friendly, with 4 / 4 TP, BTC and ETH contribution, and OPENING plus ACTIVE winners | `docs/research/full_day_regime_audit_2026_05_23.md` |
| 02h was classified as mean reversion / adverse chop, with 8 / 8 SL and both lifecycle buckets failing | `docs/research/full_day_regime_audit_2026_05_23.md` |
| 00h and 04h-08h were no-trade/dead-market states with `delta_extreme` dominant skip, not negative trade evidence | `docs/research/full_day_regime_audit_2026_05_23.md` |
| 10h-23h had no source events in that audit and should remain `no source events yet` rather than inferred regime | `docs/research/full_day_regime_audit_2026_05_23.md` |
| `09h10h` remains `SESSION_EDGE_CANDIDATE`; `02h` remains `HOSTILE_SESSION_CANDIDATE` | `docs/research/session_pressure_comparison_audit.md` |

## Probe Result

`regime` source availability is confirmed for advisory, audit-derived context. The remaining gap is source class: audit-derived regime labels must not replace runtime `UNKNOWN` values or become model truth. Recommended next action is to keep `regime_source` explicit in any future intake row.
