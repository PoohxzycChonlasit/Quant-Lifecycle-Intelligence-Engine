# PH68B Executable Evidence Classification

Status: COMPLETE
Mode: READ_ONLY_DOCS_ONLY
Truth state: LOCKED
Approval readiness: BLOCKED

## Context

PH68A defined executable evidence approval planning. PH68B adds a classification taxonomy for the evidence classes that may enter future operator review. This phase does not approve evidence, inspect runtime, run replay, operate a bot, or promote truth.

## Classification Summary

| Class | Authority | Confidence | Blocked State | Reviewability | Approval Dependency |
|---|---|---|---|---|---|
| SIGNAL | research and paper signal authority | ADVISORY | none for advisory use | reviewable as context | none |
| PATH | canonical path truth authority | BLOCKED | `PATH_JOIN_0_77` | blocked | root approval dependency |
| RUNTIME | runtime truth authority | BLOCKED | `RUNTIME_TRUTH_UNKNOWN` | blocked | PATH |
| EXECUTABLE | executable PnL authority | BLOCKED | `EXECUTABLE_PNL_BLOCKED` | blocked | PATH, RUNTIME, MOS |

## Upgrade Criteria

| Class | Upgrade Criteria | Operator Requirement |
|---|---|---|
| SIGNAL | maintain source lineage and contradiction context | operator may keep as advisory evidence |
| PATH | establish canonical path join and lineage | operator approval of path source authority |
| RUNTIME | establish runtime quote/fill/cancel/partial-fill truth | operator approval of runtime authority |
| EXECUTABLE | establish executable PnL source with MOS, path, and runtime dependencies | operator review required; no executable approval implied |

## Outputs

- `class_count`: `4`
- `blocked_classes`: `3`
- `top_class_blocker`: `PATH_JOIN_0_77`
- `truth_state`: `LOCKED`
- `approval_readiness`: `BLOCKED`

## Safety

- Docs only.
- No runtime reads.
- No replay.
- No bot.
- No executable approval.
- No truth promotion.
- No push.
