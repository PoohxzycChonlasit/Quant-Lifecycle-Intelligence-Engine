# Canonical Path Truth Criteria

## Scope

PH67D defines canonical path truth criteria as read-only design. It does not read runtime repositories, run replay, run bots, approve executable truth, promote truth, or unlock blockers.

## Path Truth Levels

| level | required_fields | join_requirements | confidence_requirement | truth_authority | upgrade_rule | blocking_reason | operator_action |
|---|---|---|---|---|---|---|---|
| PROXY path truth | `condition_id`, `asset`, `side`, `source_doc` | Advisory join through `condition_id, asset, side` | PROXY or PARTIAL | Planning context only | Add `run_id` and `paper_trade_replay_key` from approved source design. | Cannot prove executable-realistic continuity. | Use for review planning only. |
| PARTIAL path truth | PROXY fields plus `session_window`, `lifecycle_phase`, `evidence_id` | Proxy join plus source lineage | PARTIAL | Blocker support only | Add canonical source identity and replay-realism key. | Missing canonical runtime/executable identity. | Keep `PATH_JOIN_0_77` blocked. |
| CANONICAL path truth | PARTIAL fields plus `run_id`, `paper_trade_replay_key`, stable source lineage | Canonical join through `run_id, paper_trade_replay_key` and lineage | DIRECT or STRONG | Path truth authority only | Operator review verifies source path and joins. | Not reached in PH67D. | Design future read-only probe criteria. |
| EXECUTABLE path truth | CANONICAL fields plus executable PnL authority and runtime truth authority | Canonical path join plus executable evidence join | DIRECT only | Potential executable review input | Requires separate operator approval; cannot auto-unlock. | Blocked by `EXECUTABLE_PNL_BLOCKED` and runtime truth unknown. | No executable approval. |

## Special Focus

- `PATH_JOIN_0_77` remains blocked.
- `run_id` and `paper_trade_replay_key` are mandatory for canonical path truth.
- `condition_id, asset, side` is useful for proxy joins but insufficient for canonical truth.
- Proxy truth cannot become executable truth without canonical source identity, runtime truth, and operator review.

## Output

- `proxy_requirements`: `condition_id, asset, side, source_doc`
- `canonical_requirements`: `run_id, paper_trade_replay_key, source lineage, operator acceptance`
- `blocked_requirements`: `executable PnL authority, runtime truth authority`
- `top_upgrade_gap`: `PATH_JOIN_0_77`
- `expected_unlock_path`: proxy path truth -> partial path truth -> canonical path truth -> executable review input, with operator approval at every transition.
