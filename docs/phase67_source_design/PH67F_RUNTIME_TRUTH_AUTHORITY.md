# PH67F Runtime Truth Authority

## Goal

Define runtime truth authority requirements for future read-only source design.

## Current State

- `RUNTIME_TRUTH_UNKNOWN`: `ACTIVE`
- Canonical path truth: `NOT_REACHED`
- Executable authority: `NOT_REACHED`
- Runtime authority: `NOT_REACHED`
- Executable truth: `LOCKED`

## Output

- `signal_truth_requirements`: `signal_id, condition_id, asset, side, source_doc`
- `path_truth_requirements`: `run_id, paper_trade_replay_key, canonical path source lineage`
- `runtime_truth_requirements`: `quote truth, fill truth, cancel truth, partial-fill truth, runtime source lineage`
- `blocked_requirements`: `RUNTIME_TRUTH_UNKNOWN, PATH_JOIN_0_77, EXECUTABLE_PNL_BLOCKED, MOS_UNKNOWN`
- `top_runtime_gap`: `RUNTIME_TRUTH_UNKNOWN`
- `expected_unlock_path`: signal truth -> paper truth -> path truth -> runtime truth -> executable truth review input, with operator review required at each transition.

## Operator Action

Proceed to PH67G MOS authority criteria design. Do not inspect runtime, run replay, run bots, approve execution, promote truth, or auto-unlock.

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
