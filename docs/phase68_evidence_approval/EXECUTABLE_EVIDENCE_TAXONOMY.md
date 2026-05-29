# Executable Evidence Taxonomy

Phase: PH68B
Status: READ_ONLY_DESIGN
Truth state: LOCKED
Approval readiness: BLOCKED

## Purpose

This taxonomy classifies executable evidence into advisory review classes before any executable approval can be considered. It does not approve evidence, promote truth, read runtime outputs, run replay, or mutate runtime state.

## Evidence Classes

| Class | Authority | Confidence | Blocked State | Reviewability | Upgrade Criteria | Approval Dependency | Operator Requirement |
|---|---|---|---|---|---|---|---|
| SIGNAL | research and paper signal evidence only | ADVISORY | not sufficient for executable truth | reviewable as signal context | linked source, claim lineage, contradiction status | none for advisory review | operator may retain as non-executable evidence |
| PATH | canonical path truth evidence | BLOCKED | `PATH_JOIN_0_77` | not approval-ready | canonical join over `run_id`, `paper_trade_replay_key`, and source lineage | PATH gate approval | operator must approve path evidence source |
| RUNTIME | runtime truth evidence | BLOCKED | `RUNTIME_TRUTH_UNKNOWN` | not approval-ready | quote, fill, cancel, partial-fill, and runtime lineage authority | PATH evidence approved first | operator must approve runtime authority |
| EXECUTABLE | executable PnL and executable realism evidence | BLOCKED | `EXECUTABLE_PNL_BLOCKED` | not approval-ready | executable PnL source backed by path truth, runtime truth, and MOS authority | PATH, RUNTIME, and MOS approvals | operator must approve executable evidence review only |

## Classification Rules

- SIGNAL evidence can inform review but cannot approve runtime, executable, or truth status.
- PATH evidence is the root approval dependency and remains blocked by `PATH_JOIN_0_77`.
- RUNTIME evidence cannot upgrade while runtime truth authority remains unknown.
- EXECUTABLE evidence cannot upgrade while executable PnL, runtime truth, path truth, or MOS authority are blocked.
- No class may auto-upgrade, auto-resolve, or truth-promote.

## Outputs

- `class_count`: `4`
- `blocked_classes`: `3`
- `top_class_blocker`: `PATH_JOIN_0_77`
- `truth_state`: `LOCKED`
- `approval_readiness`: `BLOCKED`

## Safety

Docs only. No runtime reads. No replay. No bot. No executable approval. No truth promotion.
