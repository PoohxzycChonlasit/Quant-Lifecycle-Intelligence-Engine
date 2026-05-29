# Cognition Loop Stages

Phase: PH69A
Status: STAGE_MODEL
Research state: PLANNING

## Stages

| Order | Stage | Purpose | Inputs | Outputs | Blocked States |
|---|---|---|---|---|---|
| 1 | INGEST | bring research into governed scope | research docs, evidence maps, operator notes | scoped candidate | forbidden runtime access, missing provenance |
| 2 | CLASSIFY | assign cognitive lane and authority class | scoped candidate | class label, priority, governance lane | unknown class, blocked authority |
| 3 | MEMORY | persist advisory context and lineage | classified item | memory reference and source lineage | duplicate pressure, missing source |
| 4 | CONTRADICTION | capture conflicting claims | memory references, claims, evidence | contradiction link or state | unresolved contradiction, insufficient source pairing |
| 5 | REVIEW | evaluate evidence and blockers | contradiction, memory, governance, evidence | review status | active blocker, locked truth state |
| 6 | PROPOSAL | draft next research action | review status and operator constraints | proposal packet | insufficient evidence, forbidden action |
| 7 | NOTIFICATION | create operator-facing alert | proposal and review pressure | alert, digest, or suppression | cooldown, duplicate, low actionability |
| 8 | OPERATOR | capture human decision | alert, proposal, review packet | accepted, deferred, rejected, or scoped decision | missing reason, unsafe request |
| 9 | ARCHIVE | preserve completed or superseded cognition | operator decision and inactive artifacts | archive candidate or retained active note | active review, high link risk |

## Operator Requirements

| Stage | Operator Requirement |
|---|---|
| INGEST | approve sensitive source scope |
| CLASSIFY | resolve ambiguous authority class |
| MEMORY | review disputed or high-impact memory |
| CONTRADICTION | decide state changes |
| REVIEW | approve review conclusions |
| PROPOSAL | accept, reject, or defer |
| NOTIFICATION | receive concise actionable summary |
| OPERATOR | provide explicit decision and reason when required |
| ARCHIVE | approve any future archive action |

## Outputs

- stage_count: `9`
- blocked_stage_count: `0`
- top_blocker: `PATH_JOIN_0_77`
- research_state: `PLANNING`
- expected_next_phase: `PH69B notifications / watchlists`
