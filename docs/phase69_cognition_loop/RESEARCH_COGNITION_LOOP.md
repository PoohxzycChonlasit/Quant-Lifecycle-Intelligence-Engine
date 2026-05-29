# Research Cognition Loop

Phase: PH69A
Status: READ_ONLY_DESIGN
Research state: PLANNING

## Purpose

This loop defines Hermes as a research cognition system for memory, contradictions, governance, evidence, runtime mapping, notifications, and operator review. It is not a trader, runtime mutator, truth promoter, execution engine, replay runner, or bot.

## Loop

```text
INGEST
-> CLASSIFY
-> MEMORY
-> CONTRADICTION
-> REVIEW
-> PROPOSAL
-> NOTIFICATION
-> OPERATOR
-> ARCHIVE
```

## Stage Model

| Stage | Purpose | Inputs | Outputs | Blocked States | Operator Requirement | Governance Rule |
|---|---|---|---|---|---|---|
| INGEST | accept research artifacts into cognition scope | docs, evidence summaries, mappings, operator notes | scoped research candidate | forbidden runtime source, missing provenance | operator scope required for sensitive sources | no runtime mutation |
| CLASSIFY | classify evidence, claims, blockers, and review type | ingested candidate | taxonomy label and review lane | unknown authority, blocked evidence class | operator required for ambiguous class | no truth promotion |
| MEMORY | persist advisory research context | classified item | memory note, index reference, lineage marker | duplicate, missing source, active archive exclusion | operator review for disputed memory | preserve raw context |
| CONTRADICTION | detect or update conflicting claims | memory and evidence claims | contradiction status or link | unresolved contradiction, invalid source pair | operator decides state transitions | no auto-resolution |
| REVIEW | evaluate evidence, blockers, and governance pressure | contradictions, evidence, mappings | review status and recommendation | approval blocked, executable truth locked | operator review required | advisory only |
| PROPOSAL | draft next research action | review recommendation | proposal draft | insufficient evidence, blocked authority | operator must accept or reject | no automatic implementation |
| NOTIFICATION | surface concise operator alerts | proposal, review status, pressure | alert or suppressed alert | duplicate alert, cooldown, low-priority state | operator receives only actionable summary | anti-spam applies |
| OPERATOR | capture human decision | notification, proposal, review packet | accepted, deferred, rejected, or scoped action | missing reason, forbidden action | operator decision required | operator remains final authority |
| ARCHIVE | preserve completed or superseded cognition | operator decision, old review artifacts | archived reference plan or future archive candidate | active review, high link risk | operator archive approval required | no moves in planning phases |

## Outputs

- `stage_count`: `9`
- `blocked_stage_count`: `0`
- `top_blocker`: `PATH_JOIN_0_77`
- `research_state`: `PLANNING`
- `expected_next_phase`: `PH69B notifications / watchlists`

## Safety

Docs only. No runtime reads. No replay. No bot. No executable approval. No truth promotion.
