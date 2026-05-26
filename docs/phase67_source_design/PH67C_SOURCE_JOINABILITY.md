# PH67C Source Joinability

## Goal

Design source joinability and executable evidence path for PH67 without implementation or runtime access.

## Focus

- `PATH_JOIN_0_77` remains blocked.
- `run_id` and `paper_trade_replay_key` are required future canonical keys.
- `condition_id, asset, side` can support proxy advisory joins.
- Proxy joins cannot become executable truth.
- Canonical joins require approved read-only source criteria and operator review.

## Output

- `direct_join_count`: `1`
- `proxy_join_count`: `3`
- `blocked_join_count`: `4`
- `top_join_gap`: `PATH_JOIN_0_77`
- `expected_upgrade_path`: PH67D canonical path truth source criteria, followed by operator-approved read-only probe design.

## Layer Mapping

| layer | joinability | status |
|---|---|---|
| signal evidence | PROXY | Advisory context only |
| blocker evidence | DIRECT | Canonical blocker state |
| path truth | BLOCKED | `PATH_JOIN_0_77` unresolved |
| runtime truth | BLOCKED | Source design required |
| executable truth | BLOCKED | Executable truth remains locked |

## Operator Action

Approve the next planning phase only: define canonical source criteria for path truth, runtime truth, and executable PnL. Do not execute probes, run replay, inspect runtime, approve execution, or promote truth.

## Safety

- Code changes: `NO`
- Runtime reads: `NO`
- Runtime mutation: `NO`
- Replay execution: `NO`
- Bot run: `NO`
- Executable approval: `NO`
- Truth promotion: `NO`
- Auto unlock: `NO`
- Push: `NO`
