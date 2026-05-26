# Path Truth Join Model

## Current State

`PATH_JOIN_0_77` remains blocked. PH67C defines the join model only and does not perform runtime reads, replay, bot execution, executable approval, truth promotion, or auto-unlock.

## Evidence Path

| stage | layer | required_join | current_status | operator_action |
|---|---|---|---|---|
| 1 | signal evidence | `condition_id, asset, side` | PROXY | Use as context only. |
| 2 | blocker evidence | `blocker_id` | DIRECT | Preserve active blocker state. |
| 3 | path truth | `run_id, paper_trade_replay_key` | BLOCKED | Define canonical path truth source criteria. |
| 4 | runtime truth | `run_id, paper_trade_replay_key` | BLOCKED | Design read-only source path before any future probe. |
| 5 | executable truth | `run_id, paper_trade_replay_key` plus executable PnL authority | BLOCKED | Keep executable truth locked. |

## Proxy Joins

Proxy joins may connect advisory sources using:

- `condition_id, asset, side`
- `session_window, lifecycle_phase`
- `source_doc, evidence_id`

Proxy joins are useful for planning but cannot resolve `PATH_JOIN_0_77`.

## Canonical Joins

Canonical path truth joins require:

- A source identity equivalent to `run_id`.
- A non-executed, read-only reference to `paper_trade_replay_key` or equivalent executable-realism key.
- A source lineage key, such as `source_doc` or `evidence_id`.
- Operator acceptance criteria.

## Upgrade Path

1. Define PH67D canonical path truth source criteria.
2. Define allowed future read-only source paths.
3. Define accepted join keys and required fields.
4. Require operator approval before any future probe.
5. Preserve `PATH_JOIN_0_77` until evidence is reviewed.
