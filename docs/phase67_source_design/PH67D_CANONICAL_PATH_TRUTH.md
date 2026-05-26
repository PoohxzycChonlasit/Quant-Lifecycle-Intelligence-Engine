# PH67D Canonical Path Truth

## Goal

Define canonical path truth requirements for executable evidence path planning.

## Current State

- `direct_join_count`: `1`
- `proxy_join_count`: `3`
- `blocked_join_count`: `4`
- `top_join_gap`: `PATH_JOIN_0_77`
- `PATH_JOIN_0_77`: `BLOCKED`
- Canonical path truth: `NOT_REACHED`
- Executable path truth: `NOT_REACHED`

## Output

- `proxy_requirements`: `condition_id, asset, side, source_doc`
- `canonical_requirements`: `run_id, paper_trade_replay_key, stable source lineage, accepted source path, operator acceptance`
- `blocked_requirements`: `executable PnL authority, runtime truth authority, MOS source authority`
- `top_upgrade_gap`: `PATH_JOIN_0_77`
- `expected_unlock_path`: proxy -> partial -> canonical -> executable review input, with operator review required at each transition.

## Operator Action

Proceed to PH67E source criteria approval design. Keep all blockers active and do not perform runtime reads, replay, bot execution, executable approval, truth promotion, or auto-unlock.

## Safety

- Docs only: `YES`
- Code changes: `NO`
- Runtime reads: `NO`
- Runtime mutation: `NO`
- Replay execution: `NO`
- Bot run: `NO`
- Executable approval: `NO`
- Truth promotion: `NO`
- Auto unlock: `NO`
- Push: `NO`
