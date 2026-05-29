# Archive Eligibility

Phase: PH69E
Status: ELIGIBILITY_MODEL
Research state: PLANNING

## Eligibility States

| State | Meaning | Allowed Action |
|---|---|---|
| ACTIVE | item remains in current cognition, review, watchlist, or decision flow | keep active, do not archive |
| REVIEW | item requires operator inspection before any freeze decision | request operator review |
| STALE | item has low recent activity but may still hold links | check lineage and link risk |
| FROZEN | item has preserved final state and no active dependency | mark future archive candidate |
| ARCHIVED | item would be moved only in a future approved archive phase | preserve archive trail |

## Eligibility Criteria

| Archive Class | Eligible When | Ineligible When | Review Requirement |
|---|---|---|---|
| CHECKPOINT | checkpoint superseded by handoff and later phase | phase is still being validated | operator confirms checkpoint closure |
| HANDOFF | transition is superseded by later phase | handoff is current active context | operator confirms transition closure |
| DIGEST | digest period is closed and actions are captured | unresolved action remains hidden in digest | operator reviews action list |
| REVIEW | review has decision, deferral, or replacement | active contradiction/watchlist depends on it | operator confirms inactive state |
| FRONTIER | frontier is stale or superseded with lineage preserved | active proposal or contradiction link exists | operator reviews frontier linkage |
| WATCHLIST | watch target is resolved or inactive | target is active, blocked, or escalating | operator reviews final watch state |
| EXTERNAL_RESEARCH | source is superseded, deduped, or low-confidence with provenance captured | source supports active memory, evidence, or contradiction | operator reviews source links |

## Blockers

- ACTIVE review state.
- HIGH link risk.
- Missing source provenance.
- Missing operator decision.
- Open contradiction dependency.
- Executable truth or approval blocker dependency.

## Outputs

- `archive_class_count`: `7`
- `archive_states`: `5`
- `research_state`: `PLANNING`
- `expected_next_phase`: `PH69F checkpoint`
