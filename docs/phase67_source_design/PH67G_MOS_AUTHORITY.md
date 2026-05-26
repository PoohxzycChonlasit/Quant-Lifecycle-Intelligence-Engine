# PH67G MOS Authority

## Role

- Primary: `08_RESEARCH_QUANT_AGENT`
- Supporting: `21_EXECUTION_MICROSTRUCTURE_AGENT`, `01_PROJECT_MANAGER_AGENT`

## Goal

Define MOS authority, upgrade criteria, source lineage, evidence hierarchy, and unlock requirements for minimum executable size and executable threshold authority.

## Current Status

- Runtime authority: `NOT_REACHED`
- `RUNTIME_TRUTH`: `UNKNOWN`
- `PATH_JOIN_0_77`: `BLOCKED`
- `EXECUTABLE_PNL`: `BLOCKED`
- MOS authority: `NOT_REACHED`
- MOS state: `UNKNOWN`

## Required Outputs

- `signal_requirements`: `signal_id, condition_id, asset, side, source_doc`
- `path_requirements`: `canonical path truth, paper_trade_replay_key, lineage`
- `mos_requirements`: `executable minimum size authority, executable threshold authority, fill-size authority, partial-fill authority, executable cost authority`
- `blocked_requirements`: `MOS_UNKNOWN, EXECUTABLE_PNL_BLOCKED, PATH_JOIN_0_77, RUNTIME_TRUTH_UNKNOWN`
- `top_mos_gap`: `MOS_UNKNOWN`
- `mos_authority`: `NOT_REACHED`
- `MOS state`: `UNKNOWN`

## Operator Action

Proceed only to source-design planning for MOS lineage and thresholds. Do not read runtime logs, run replay, inspect runtime data, touch runtime code, modify Hermes worker, modify bot repo, create probes, approve execution, promote truth, or infer executable size from assumptions.

## Safety

- Docs only: `YES`
- Runtime reads: `NO`
- Replay execution: `NO`
- Runtime code changes: `NO`
- Hermes worker changes: `NO`
- Bot repo changes: `NO`
- Probe creation: `NO`
- Executable approval: `NO`
- Truth promotion: `NO`
- Push: `NO`
