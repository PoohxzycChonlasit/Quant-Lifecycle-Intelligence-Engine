# Executable PnL Authority

## Scope

PH67E defines executable PnL authority requirements as read-only design. It does not inspect runtime repositories, run replay, run bots, approve executable truth, promote truth, or unlock blockers.

## PnL Authority Levels

| level | required_fields | authority | confidence | join_path | source_requirements | blocking_reason | upgrade_path | operator_action |
|---|---|---|---|---|---|---|---|---|
| SIGNAL_PNL | `signal_id`, `condition_id`, `asset`, `side`, `signal_pnl`, `source_doc` | Advisory signal only | PARTIAL | `condition_id, asset, side` | Research or signal-mode source | No executable realism, fills, cancels, or runtime truth | Add paper/executable realism identity | Use as context only |
| PAPER_PNL | SIGNAL fields plus `paper_trade_replay_key`, `paper_pnl`, `sample_count` | Paper review only | PARTIAL | `paper_trade_replay_key` plus market identity | Paper source with lineage | Replay key does not authorize replay execution or executable truth | Add path truth and MOS requirements | Keep advisory |
| PATH_PNL | PAPER fields plus `run_id`, canonical path truth, source lineage | Path truth review input | STRONG if canonical path truth exists | `run_id, paper_trade_replay_key` | Accepted path truth source design | Canonical path truth is `NOT_REACHED` | Reach canonical path truth through operator-approved source criteria | Keep `PATH_JOIN_0_77` blocked |
| EXECUTABLE_PNL | PATH fields plus executable fills, cancels, partial fills, minimum size, MOS authority, runtime truth authority | Potential executable review input only | DIRECT required | Canonical path join plus fill/cancel/runtime joins | Approved executable PnL source authority | `EXECUTABLE_PNL_BLOCKED`, MOS unknown, runtime truth unknown | Operator-approved future source design and evidence review | No executable approval in PH67E |

## Special Focus

- `EXECUTABLE_PNL_BLOCKED` remains active.
- MOS authority is required before executable PnL can become reviewable.
- Minimum executable size must be defined before any executable authority claim.
- Path truth dependency remains unmet because canonical path truth is `NOT_REACHED`.
- Runtime truth dependency remains unmet because `RUNTIME_TRUTH_UNKNOWN` is active.
- Fill, cancel, and partial-fill authority must be source-backed and operator reviewed.

## Output

- `signal_requirements`: `signal_id, condition_id, asset, side, signal_pnl, source_doc`
- `path_requirements`: `run_id, paper_trade_replay_key, canonical path truth, source lineage`
- `executable_requirements`: `fill authority, cancel authority, partial-fill authority, minimum executable size, MOS authority, runtime truth authority`
- `blocked_requirements`: `EXECUTABLE_PNL_BLOCKED, PATH_JOIN_0_77, MOS_UNKNOWN, RUNTIME_TRUTH_UNKNOWN`
- `top_authority_gap`: `EXECUTABLE_PNL_BLOCKED`
- `expected_unlock_path`: signal PnL -> paper PnL -> path PnL -> executable PnL review input, with operator approval at every transition.
