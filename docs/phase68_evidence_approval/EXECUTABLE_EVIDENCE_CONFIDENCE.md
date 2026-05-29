# Executable Evidence Confidence

Phase: PH68B
Status: CONFIDENCE_TAXONOMY

## Confidence Levels

| Level | Meaning | Truth Use |
|---|---|---|
| ADVISORY | useful for operator review, not executable truth | non-promotional context only |
| PARTIAL | some required fields exist, but authority or lineage is incomplete | gap tracking only |
| BLOCKED | required authority is absent or explicitly blocked | no approval readiness |
| REVIEW_READY | operator can review source authority, but no automatic promotion occurs | operator review only |
| APPROVED_FOR_REVIEW | operator has accepted evidence for review workflow only | still not executable approval |

## Current Class Confidence

| Class | Confidence | Blocked State | Upgrade Criteria | Approval Dependency | Operator Requirement |
|---|---|---|---|---|---|
| SIGNAL | ADVISORY | none for advisory use | source-linked research lineage and contradiction context | none for signal review | preserve as advisory only |
| PATH | BLOCKED | `PATH_JOIN_0_77` | canonical path join and lineage evidence | PATH approval gate | operator source approval required |
| RUNTIME | BLOCKED | `RUNTIME_TRUTH_UNKNOWN` | runtime source authority and path lineage | PATH approved for review | operator runtime authority review required |
| EXECUTABLE | BLOCKED | `EXECUTABLE_PNL_BLOCKED` | executable PnL source plus path, runtime, and MOS authority | PATH, RUNTIME, MOS dependencies | operator executable evidence review required |

## Confidence Constraints

- SIGNAL cannot become EXECUTABLE by confidence upgrade alone.
- PATH confidence cannot upgrade while `PATH_JOIN_0_77` remains unresolved.
- RUNTIME confidence cannot upgrade while runtime truth authority remains unknown.
- EXECUTABLE confidence cannot upgrade while executable PnL remains blocked.
- Approval readiness remains `BLOCKED` until the root path blocker is cleared by operator review.

## Outputs

- class_count: `4`
- blocked_classes: `3`
- top_class_blocker: `PATH_JOIN_0_77`
- truth_state: `LOCKED`
- approval_readiness: `BLOCKED`
