# PH67E Executable PnL Authority

## Goal

Define executable PnL authority requirements for future read-only source design.

## Current State

- `EXECUTABLE_PNL_BLOCKED`: `ACTIVE`
- Canonical path truth: `NOT_REACHED`
- Executable authority: `NOT_REACHED`
- Executable truth: `LOCKED`

## Output

- `signal_requirements`: `signal_id, condition_id, asset, side, signal_pnl, source_doc`
- `path_requirements`: `run_id, paper_trade_replay_key, canonical path truth, source lineage`
- `executable_requirements`: `fill authority, cancel authority, partial-fill authority, minimum executable size, MOS authority, runtime truth authority`
- `blocked_requirements`: `EXECUTABLE_PNL_BLOCKED, PATH_JOIN_0_77, MOS_UNKNOWN, RUNTIME_TRUTH_UNKNOWN`
- `top_authority_gap`: `EXECUTABLE_PNL_BLOCKED`
- `expected_unlock_path`: signal PnL -> paper PnL -> path PnL -> executable PnL review input, with operator review required at each transition.

## Operator Action

Proceed to PH67F source approval gate design. Do not inspect runtime, run replay, run bots, approve execution, promote truth, or auto-unlock.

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
