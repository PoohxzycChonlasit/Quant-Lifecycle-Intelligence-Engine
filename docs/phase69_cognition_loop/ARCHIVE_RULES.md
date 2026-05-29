# Archive Rules

Phase: PH69E
Status: RULE_MODEL
Research state: PLANNING

## Governance Rules

| Rule | Requirement |
|---|---|
| Planning-only | PH69E identifies archive logic but performs no archive action |
| Operator-required | every future archive movement requires explicit operator approval |
| Link-risk-first | high-link-risk items must remain active or under review |
| No active review archive | ACTIVE and REVIEW states cannot be archived |
| Preserve lineage | source, contradiction, decision, and evidence links must be preserved |
| Freeze before archive | item must reach FROZEN before any future archive path is considered |
| No truth promotion | archive state cannot imply a claim is true |
| No runtime | archive planning must not read or mutate runtime repositories |

## State Transition Rules

| From | To | Requirement |
|---|---|---|
| ACTIVE | REVIEW | archive question raised or stale signal detected |
| REVIEW | STALE | operator confirms low activity but unresolved link risk remains |
| REVIEW | FROZEN | operator confirms no active dependency and final state preserved |
| STALE | REVIEW | new link, action, or dependency appears |
| STALE | FROZEN | lineage and link risk are resolved |
| FROZEN | ARCHIVED | only in a future approved archive phase |

## Forbidden Transitions

| From | To | Reason |
|---|---|---|
| ACTIVE | ARCHIVED | bypasses review and freeze |
| REVIEW | ARCHIVED | unresolved operator review |
| STALE | ARCHIVED | link risk may remain |
| DIGEST | truth promotion | digest is advisory only |
| Any state | runtime action | archive loop is research-only |

## Outputs

- `archive_class_count`: `7`
- `archive_states`: `5`
- `research_state`: `PLANNING`
- `expected_next_phase`: `PH69F checkpoint`

## Safety

Docs only. No runtime reads. No replay. No execution. No archive action. No file moves. No executable approval. No truth promotion.
