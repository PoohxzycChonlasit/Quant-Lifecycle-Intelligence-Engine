# Executable Observatory

Created: 2026-05-26

Status: canonical Hermes observatory concept

Runtime source repo: `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1`

Memory scope: cognition only. No runtime data is stored here.

Related: [[EXECUTABLE_BLOCKER_TAXONOMY]], [[EXECUTABLE_INGEST_MAPPING]], [[EXECUTABLE_COGNITION_NOTIFICATIONS]], [[EXECUTABLE_TRUTH_FRONTIER]], [[HERMES_EXECUTABLE_INGEST_RULES]], [[EXECUTABLE_UNLOCK_CONDITIONS]], [[Path Truth]], [[Replay]], [[Lifecycle]], [[Hermes cognition]], [[Research frontier]]

## Purpose

The executable observatory is a future visibility layer for executable truth blockers.

It should count blockers, expose unlock progress, and prevent Hermes or the operator from mistaking paper signal evidence for executable evidence.

It must not approve executable PnL.

Passive ingestion mapping: [[EXECUTABLE_INGEST_MAPPING]]

Notification design: [[EXECUTABLE_COGNITION_NOTIFICATIONS]]

Current state:

```text
SIGNAL_MODE / EVIDENCE_FARMING
EXECUTABLE_TRUTH_NOT_REACHED
EXECUTABLE_PNL = BLOCKED / N_A
```

## Metrics

Core counts:

| Metric | Meaning |
|---|---|
| `rows_total` | total paper trades or ledger candidates |
| `rows_signal_only` | rows with paper signal evidence only |
| `rows_dust_zone` | rows below practical executable threshold |
| `rows_minimum_size_fail_mos1` | rows failing MOS1 |
| `rows_minimum_size_fail_mos3` | rows failing MOS3 |
| `rows_minimum_size_fail_mos5` | rows failing MOS5 |
| `rows_path_join_direct` | rows with canonical path truth linkage |
| `rows_path_join_proxy` | rows with path truth proxy linkage only |
| `rows_missing_fill_truth` | rows lacking executable fill truth |
| `rows_missing_cancel_truth` | rows lacking cancel realism |
| `rows_missing_partial_fill_truth` | rows lacking partial-fill realism |
| `rows_executable_candidate` | rows surviving first-order blockers |
| `rows_executable_pnl_approved` | rows fully approved for executable PnL |

Health ratios:

| Ratio | Formula |
|---|---|
| `dust_zone_rate` | `rows_dust_zone / rows_total` |
| `mos_clear_rate` | `rows_executable_minimum_met / rows_total` |
| `path_direct_join_rate` | `rows_path_join_direct / rows_total` |
| `fill_truth_coverage_rate` | `rows_fill_truth_present / rows_total` |
| `cancel_truth_coverage_rate` | `rows_cancel_truth_present / rows_total` |
| `partial_fill_truth_coverage_rate` | `rows_partial_fill_truth_present / rows_total` |
| `executable_candidate_rate` | `rows_executable_candidate / rows_total` |
| `executable_pnl_approval_rate` | `rows_executable_pnl_approved / rows_total` |

Recommended dimensions:

- date
- run_id
- session_hour_utc
- asset
- side
- lifecycle_phase
- price_bucket
- TP / SL / EXPIRY
- path coverage class
- join confidence
- MOS scenario

## Future JSONL

Future event candidate:

```text
executable_truth_blocker_snapshot
```

Candidate destinations:

| Destination | Status |
|---|---|
| `runtime/reports/executable_truth_blocker_observatory_*.json` | safest first report path |
| `runtime/quant_data/research_log/YYYY-MM-DD.jsonl` | future research-only JSONL candidate |
| `runtime/quant_data/trade_journal/YYYY-MM-DD.jsonl` | later additive close-row candidate |
| `docs/research/*.md` | current human-readable design/report path |

Required future payload concepts:

- `run_id`
- `paper_trade_replay_key`
- `candidate_id`
- `decision_id`
- `asset`
- `side`
- `session_hour_utc`
- `lifecycle_phase`
- `entry_price`
- `shares`
- `notional`
- `signal_pnl`
- `mos_assumption`
- `mos_source`
- `dynamic_min_cost`
- `minimum_size_fail`
- `mos_fail`
- `dust_zone`
- `path_join_status`
- `fill_truth_status`
- `cancel_truth_status`
- `partial_fill_truth_status`
- `executable_blocker_primary`
- `executable_blockers_all`
- `executable_pnl`
- `executable_pnl_status`
- `hermes_ingest_status`

Future JSONL rules:

- additive only
- fail-soft on missing fields
- paper simulated fill stays labeled
- proxy joins stay proxy
- `executable_pnl` remains null unless approved
- no strategy, risk, execution, or live behavior authority

## Future UI

Future runtime UI should display blocker observability as status, not approval.

Header candidate:

```text
EXEC n/a | DUST 77/77 | MOS1 0 | PATH direct 0% | FILL missing
```

Panel candidate:

```text
Executable Truth Blockers
Mode: SIGNAL_MODE / EVIDENCE_FARMING
Minimum Size: MOS1 clear / MOS3 clear / MOS5 clear / dust rate
Joins: trade direct / path direct / path proxy / blocked
Fill Truth: fill / cancel / partial / quote age
Candidate Pressure: executable candidates / approved executable PnL
```

UI red lines:

- do not display paper PnL as executable PnL
- do not imply Growth Mode readiness
- do not use blocker fields to approve trades
- do not hide `N/A` or blocked states behind positive styling
- do not merge paper simulated fill with live observed fill

## Future Telegram

Future Telegram alerts should be sparse and blocker-oriented.

Allowed alert examples:

```text
EXECUTABLE BLOCKER: all sampled rows remain dust under MOS1/MOS3/MOS5.
EXECUTABLE UNLOCK WATCH: first row cleared MOS1, fill/cancel truth still missing.
PATH TRUTH BLOCKER: path joins remain proxy-only.
```

Blocked alert examples:

```text
EXECUTABLE PNL PROFITABLE
GROWTH READY
LIVE READY
```

Telegram should only notify on state transitions:

- first row clears MOS1
- path direct join rate becomes nonzero
- fill truth coverage becomes nonzero
- cancel truth coverage becomes nonzero
- partial-fill truth coverage becomes nonzero
- executable PnL remains blocked despite apparent paper profit

## Future Hermes Alerts

Hermes alerts should update cognition, not runtime.

Allowed Hermes alert labels:

- `BLOCKER_EVIDENCE`
- `UNLOCK_EVIDENCE`
- `DUST_ZONE`
- `PATH_TRUTH_BLOCKER`
- `EXECUTION_REALITY_BLOCKER`
- `FINAL_DERISK_BLOCKER`
- `FILL_REALISM_BLOCKER`

Blocked Hermes alert labels:

- `EXECUTABLE_PNL_APPROVED`
- `GROWTH_READY`
- `LIVE_PROFITABLE`
- `LIVE_READY`

Every Hermes observatory alert must include:

```text
truth_level = SIGNAL_MODE / PAPER_SIMULATED
executable_pnl_status = BLOCKED_N_A unless explicitly approved
growth_readiness = BLOCKED
```

## Observatory Memory Rule

The observatory exists to keep the frontier honest.

It should show when blockers persist, when unlock evidence appears, and when evidence is still not executable.

It should never convert signal evidence into growth evidence.
