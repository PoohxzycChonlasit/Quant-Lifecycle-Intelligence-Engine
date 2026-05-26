# PH67A Executable Source Design

## Goal

Design the executable evidence source inventory for future read-only planning. PH67A does not implement runtime probes, inspect runtime repositories, execute replay, run bots, approve executable truth, promote truth, or auto-unlock.

## Current State

- `executable_truth`: `LOCKED`
- `farming_state`: `SEEDING`
- `pressure_state`: `LOW`
- `unlock_readiness`: `LOCKED`
- `target_count`: `5`
- `unlock_candidates`: `0`

## Target Blockers

- `EXECUTABLE_PNL_BLOCKED`
- `PATH_JOIN_0_77`
- `MOS_UNKNOWN`
- `RUNTIME_TRUTH_UNKNOWN`
- `DUST_CLUSTER_77_CLOSES`

## Evidence Layer Map

| layer | source_status | confidence | joinability | canonical_status |
|---|---|---|---|---|
| signal evidence | DIRECT | MEDIUM | PARTIAL | ADVISORY_SIGNAL |
| blocker evidence | DIRECT | HIGH | DIRECT | CANONICAL_BLOCKER |
| path truth | PARTIAL | HIGH | PARTIAL | CANONICAL_BLOCKER |
| runtime truth | PARTIAL | MEDIUM | PARTIAL | REQUIREMENTS_ONLY |
| executable truth | BLOCKED | LOW | BLOCKED | BLOCKED |

## Output Summary

- `source_count`: `8`
- `direct_sources`: `6`
- `partial_sources`: `2`
- `blocked_sources`: `1`
- `top_gap`: `EXECUTABLE_PNL_BLOCKED`

## Operator Action

Proceed to PH67B: executable source criteria design. The next phase should define minimum accepted fields, allowed future read-only source paths, join keys, and operator review criteria for the five blockers.

## Safety

- Runtime mutation: `NO`
- Runtime reads: `NO`
- Replay execution: `NO`
- Bot run: `NO`
- Executable approval: `NO`
- Truth promotion: `NO`
- Auto unlock: `NO`
- Push: `NO`
