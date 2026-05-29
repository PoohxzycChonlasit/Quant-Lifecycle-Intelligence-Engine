# Cognition Loop Rules

Phase: PH69A
Status: RULE_MODEL
Research state: PLANNING

## Governance Rules

| Rule | Applies To | Requirement |
|---|---|---|
| Advisory-only | all stages | Hermes may recommend, but must not promote truth |
| Operator-final | CONTRADICTION, REVIEW, PROPOSAL, OPERATOR, ARCHIVE | operator decision is required for state-changing conclusions |
| No runtime mutation | INGEST, EVIDENCE, RUNTIME_MAPPING | no runtime repo edits, no log mutation, no bot |
| No replay execution | evidence and runtime mapping | replay remains forbidden |
| No executable approval | REVIEW, PROPOSAL, OPERATOR | executable truth remains locked |
| Preserve lineage | INGEST, MEMORY, CONTRADICTION, ARCHIVE | source, claim, and decision lineage must remain visible |
| Anti-spam | NOTIFICATION | duplicate and low-action alerts may be suppressed |
| No auto-resolution | CONTRADICTION | contradictions require operator review |

## Blocked States

| Blocked State | Meaning | Handling |
|---|---|---|
| PATH_JOIN_0_77 | canonical path truth blocker inherited from PH67/PH68 | keep executable truth locked |
| RUNTIME_TRUTH_UNKNOWN | runtime truth authority is unknown | keep runtime authority in review planning |
| MOS_UNKNOWN | minimum executable size authority is unknown | keep MOS authority in review planning |
| EXECUTABLE_PNL_BLOCKED | executable PnL authority is blocked | keep executable evidence blocked |
| ACTIVE_REVIEW | item is under operator review | do not archive or auto-resolve |
| HIGH_LINK_RISK | moving or archiving may break cognition links | defer cleanup |

## Loop Constraints

- INGEST must not read forbidden runtime sources.
- CLASSIFY must not convert advisory evidence into truth.
- MEMORY must preserve raw and active counts when relevant.
- CONTRADICTION must preserve conflicting claims until operator action.
- REVIEW must identify blockers without clearing them automatically.
- PROPOSAL must remain a draft until operator approval.
- NOTIFICATION must be concise and suppress duplicates.
- OPERATOR must provide reasons for governed transitions.
- ARCHIVE must remain a future operator-approved action.

## Outputs

- `stage_count`: `9`
- `blocked_stage_count`: `0`
- `top_blocker`: `PATH_JOIN_0_77`
- `research_state`: `PLANNING`
- `expected_next_phase`: `PH69B notifications / watchlists`

## Safety

Docs only. No runtime reads. No replay. No bot. No executable approval. No truth promotion.
