# Executable Approval Gates

Phase: PH68E
Status: READ_ONLY_DESIGN
Truth state: LOCKED
Approval readiness: BLOCKED

## Purpose

This document defines advisory approval gates for executable evidence review. Gates do not approve executable trading, promote truth, read runtime data, run replay, or operate a bot.

## Gate Model

| Gate | Entry Requirement | Exit Requirement | Blocked State | Authority Requirement | Review Stage | Dependency | Operator Action | Unlock Criteria |
|---|---|---|---|---|---|---|---|---|
| PATH_GATE | path evidence candidate and source lineage identified | canonical path join evidence approved for review | `PATH_JOIN_0_77` | path truth authority | BLOCKED | none | review path evidence source scope | canonical join over `run_id`, `paper_trade_replay_key`, and lineage |
| RUNTIME_GATE | PATH_GATE exit requirement satisfied | runtime truth source authority approved for review | `RUNTIME_TRUTH_UNKNOWN` | runtime truth authority | BLOCKED | PATH_GATE | review runtime evidence source scope | quote, fill, cancel, partial-fill, and runtime lineage authority |
| MOS_GATE | RUNTIME_GATE exit requirement satisfied | MOS authority approved for review | `MOS_UNKNOWN` | MOS authority | BLOCKED | RUNTIME_GATE | review minimum executable size evidence scope | executable threshold, fill-size, partial-fill, and cost authority |
| EXECUTABLE_GATE | MOS_GATE exit requirement satisfied | executable PnL evidence approved for review readiness | `EXECUTABLE_PNL_BLOCKED` | executable PnL authority | BLOCKED | MOS_GATE | review executable PnL evidence scope only | executable PnL backed by path, runtime, and MOS authority |

## Current Gate State

All gates remain blocked. The root gate blocker is `PATH_JOIN_0_77`; downstream gates cannot exit while PATH_GATE is blocked.

## Outputs

- `gate_count`: `4`
- `blocked_gate_count`: `4`
- `top_gate_blocker`: `PATH_JOIN_0_77`
- `truth_state`: `LOCKED`
- `approval_readiness`: `BLOCKED`

## Safety

Docs only. No runtime reads. No replay. No bot. No executable approval. No truth promotion.
