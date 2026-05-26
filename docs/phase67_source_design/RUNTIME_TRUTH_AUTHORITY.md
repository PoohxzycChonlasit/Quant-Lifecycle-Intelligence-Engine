# Runtime Truth Authority

## Scope

PH67F defines runtime truth authority requirements as read-only design. It does not inspect runtime repositories, run replay, run bots, approve executable truth, promote truth, or unlock blockers.

## Truth Authority Levels

| level | required_fields | authority | confidence | truth_lineage | source_requirements | blocking_reason | upgrade_path | operator_action |
|---|---|---|---|---|---|---|---|---|
| SIGNAL_TRUTH | `signal_id`, `condition_id`, `asset`, `side`, `source_doc` | Advisory signal truth only | PARTIAL | Source document lineage | Research or signal-mode source | No runtime source authority | Add paper truth and source lineage | Use as context only |
| PAPER_TRUTH | SIGNAL fields plus `paper_trade_replay_key`, `paper_outcome`, `sample_count` | Paper truth only | PARTIAL | Paper source lineage | Paper source with reproducible identity | No runtime quote/fill/cancel authority | Add path truth joins | Keep advisory |
| PATH_TRUTH | PAPER fields plus `run_id`, canonical path source lineage | Path truth authority only | STRONG if canonical path truth is reached | Canonical path lineage | Accepted path truth source design | Canonical path truth is `NOT_REACHED` | Reach canonical path truth first | Keep `PATH_JOIN_0_77` blocked |
| RUNTIME_TRUTH | PATH fields plus quote, fill, cancel, partial-fill runtime lineage | Runtime review input only | DIRECT required | Runtime source lineage | Approved read-only runtime source authority | `RUNTIME_TRUTH_UNKNOWN`; no approved runtime source | Define source authority, allowed paths, and accepted fields | Keep unknown |
| EXECUTABLE_TRUTH | RUNTIME fields plus executable PnL authority, MOS authority, minimum size | Potential executable review input only | DIRECT required | Runtime and executable PnL lineage | Approved runtime and executable source authorities | Executable PnL and MOS authority are not reached | Operator review after future evidence collection | No executable approval in PH67F |

## Special Focus

- `RUNTIME_TRUTH_UNKNOWN` remains active.
- Runtime source authority is not reached.
- Quote truth, fill truth, cancel truth, and partial-fill truth must each have source-backed lineage.
- Path dependency remains unmet because canonical path truth is `NOT_REACHED`.
- MOS dependency remains unmet because `MOS_UNKNOWN` is active.

## Output

- `signal_truth_requirements`: `signal_id, condition_id, asset, side, source_doc`
- `path_truth_requirements`: `run_id, paper_trade_replay_key, canonical path source lineage`
- `runtime_truth_requirements`: `quote truth, fill truth, cancel truth, partial-fill truth, runtime source lineage`
- `blocked_requirements`: `RUNTIME_TRUTH_UNKNOWN, PATH_JOIN_0_77, EXECUTABLE_PNL_BLOCKED, MOS_UNKNOWN`
- `top_runtime_gap`: `RUNTIME_TRUTH_UNKNOWN`
- `expected_unlock_path`: signal truth -> paper truth -> path truth -> runtime truth -> executable truth review input, with operator approval at every transition.
