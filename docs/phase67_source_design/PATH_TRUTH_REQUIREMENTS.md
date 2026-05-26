# Path Truth Requirements

## Purpose

Define minimum fields, joins, and authority rules for path truth progression.

## Required Fields by Level

| level | minimum_fields | required_join | accepted_confidence | authority |
|---|---|---|---|---|
| PROXY | `condition_id`, `asset`, `side`, `source_doc` | `condition_id, asset, side` | PROXY | Advisory planning only |
| PARTIAL | PROXY fields, `session_window`, `lifecycle_phase`, `evidence_id` | Proxy join plus source lineage | PARTIAL | Supports blocker review |
| CANONICAL | PARTIAL fields, `run_id`, `paper_trade_replay_key`, stable source lineage | `run_id, paper_trade_replay_key` | DIRECT or STRONG | Path truth authority |
| EXECUTABLE | CANONICAL fields, executable PnL source, runtime truth source | Canonical path join plus executable evidence join | DIRECT | Operator review input only |

## Canonical Join Path

1. Establish source lineage with `source_doc` or `evidence_id`.
2. Bind market identity with `condition_id, asset, side`.
3. Bind executable-realistic identity with `run_id`.
4. Bind replay-realism identity with `paper_trade_replay_key`.
5. Require operator review before changing blocker state.

## Proxy Truth Limitations

- Proxy truth cannot resolve `PATH_JOIN_0_77`.
- Proxy truth cannot approve execution.
- Proxy truth cannot replace executable PnL.
- Proxy truth cannot promote signal evidence into runtime truth.

## Current State

- `PATH_JOIN_0_77`: `BLOCKED`
- Canonical path truth: `NOT_REACHED`
- Executable path truth: `NOT_REACHED`
