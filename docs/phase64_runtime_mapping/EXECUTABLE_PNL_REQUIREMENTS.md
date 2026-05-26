# Executable PnL Requirements

Field: `executable_pnl`

Contradiction: `CM-20260525-CA5703`

## Current Evidence Status

Status: PARTIAL.

Phase 64A found strong evidence that executable PnL is absent in current mapped evidence. Existing audits report executable trades `0`, executable PnL `N/A`, and dust ratio `100%` under practical MOS overlays.

## Missing Source

Missing source: a read-only executable-realistic ledger that excludes dust rows and computes PnL only for rows meeting minimum executable share/notional assumptions.

## Minimum Required Fields

| Required field | Purpose |
|---|---|
| `run_id` | Runtime window lineage. |
| `paper_trade_replay_key` | Join identity between trade and execution evidence. |
| `session_window` | SESSION_EDGE grouping. |
| `asset` | BTC/ETH split. |
| `lifecycle_phase` | Entry lifecycle split. |
| `entry_price` | Minimum notional and price bucket basis. |
| `shares` | Minimum-share eligibility basis. |
| `mos_threshold` | Executable threshold used by the audit. |
| `executable_eligible` | Explicit inclusion/exclusion flag. |
| `pnl_usdc` | Raw paper PnL source. |
| `executable_pnl` | PnL after excluding non-eligible dust rows. |
| `dust_ratio` | Share of excluded rows. |
| `source_window` | Date/session window for reproducibility. |

## Suggested Read-Only Source Path

- `docs/research/dynamic_executable_expectancy_audit.md`
- `docs/research/minimum_executable_reality_audit.md`
- `docs/research/executable_reality_monitor.md`
- Future read-only source inspection only: `runtime/quant_data/trade_journal/*.jsonl`
- Future read-only source inspection only: `runtime/quant_data/execution_log/*.jsonl`

## Acceptance Criteria

| Criterion | Required result |
|---|---|
| Runtime mutation | None. |
| Replay execution | None. |
| Dust exclusion | Required. |
| Signal/executable separation | Required. |
| Minimum-share threshold stated | Required. |
| `executable_eligible` count | Required. |
| `executable_pnl` value | Required only if eligible count is greater than zero; otherwise `N/A` with blocker reason. |
| Operator review | Required before contradiction resolution. |

## Operator Action

Request a future read-only executable overlay report only after confirming the source window and MOS assumptions. Until then, keep `executable_pnl = N/A` and preserve `SESSION_EDGE_CANDIDATE`, not confirmed edge.
