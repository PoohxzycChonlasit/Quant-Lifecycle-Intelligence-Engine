# Executable PnL Probe Plan

Field: `executable_pnl`

Plan status: design only.

## Expected Runtime Source

Expected source is a read-only join between trade journal close/open evidence and execution fill evidence, using existing runtime JSONL files only if a later task authorizes source inspection.

## Candidate Paths

| Candidate path | Role |
|---|---|
| `runtime/quant_data/trade_journal/*.jsonl` | PnL, trade result, asset, entry price, session grouping. |
| `runtime/quant_data/execution_log/*.jsonl` | Fill size, quote age, lifecycle at fill, replay key. |
| `docs/research/dynamic_executable_expectancy_audit.md` | Existing executable overlay audit. |
| `docs/research/minimum_executable_reality_audit.md` | Minimum executable reality baseline. |
| `docs/research/executable_reality_monitor.md` | Current signal/dust state monitor. |

## Required Fields

| Field | Required |
|---|---|
| `run_id` | Yes |
| `paper_trade_replay_key` | Yes |
| `session_window` | Yes |
| `asset` | Yes |
| `lifecycle_phase` | Yes |
| `entry_price` | Yes |
| `shares` | Yes |
| `mos_threshold` | Yes |
| `executable_eligible` | Yes |
| `pnl_usdc` | Yes |
| `dust_ratio` | Yes |
| `source_window` | Yes |

## Probe Method

1. Confirm candidate files exist by path inventory only.
2. Confirm required field names are present in existing read-only source docs or, if later authorized, runtime source rows.
3. Identify join key availability: `run_id` and `paper_trade_replay_key`.
4. Classify rows as dust or executable using an operator-approved MOS threshold.
5. Report eligible count and keep executable PnL `N/A` if eligible count is zero.

## Acceptance Criteria

| Criterion | Required result |
|---|---|
| Runtime mutation | None |
| Replay execution | None |
| Join keys identified | Required |
| MOS threshold stated | Required |
| Dust rows excluded | Required |
| Signal PnL separated from executable PnL | Required |
| Eligible count reported | Required |

## Confidence

Source availability confidence: MEDIUM.

Executable PnL existence confidence: LOW, because Phase64A evidence shows all compared rows are dust-zone.

## Blocker

No currently mapped non-dust eligible trade sample exists.

## Operator Action

Approve source window and MOS assumptions before any future read-only probe. Do not use this field to resolve `CM-20260525-CA5703` until executable eligibility is proven.
