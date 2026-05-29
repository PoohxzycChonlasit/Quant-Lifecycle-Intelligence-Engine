# Operator Escalation Rules

Phase: PH69D
Status: RULE_MODEL
Research state: PLANNING

## Escalation Rules

| Rule | Applies To | Requirement |
|---|---|---|
| blocker-first | BLOCKER_ESCALATION | executable and governance blockers escalate before ordinary watchlist progress |
| contradiction-state-change | CONTRADICTION_ESCALATION | new or changed HIGH/CRITICAL contradictions require operator review |
| frontier-aggregation | FRONTIER_HOTSPOT | related frontier signals are aggregated before alerting |
| watchlist-materiality | WATCHLIST_ALERT | alert only when priority, readiness, or blocker state changes materially |
| digest-cadence | DIGEST_READY | scheduled digests do not bypass cooldown rules |
| stale-memory-safety | STALE_MEMORY | stale memory is never archived from notification alone |
| explicit-review | REVIEW_REQUIRED | decisions requiring reasons remain open until operator action |

## Cooldown Rules

| Escalation Level | Cooldown |
|---|---|
| LOW | 7 days unless included in scheduled digest |
| MEDIUM | 24 to 72 hours depending on watchlist movement |
| HIGH | immediate on change, then 24 hours |
| CRITICAL | immediate on change, then 24 hours with daily digest follow-up |

## Archive Rules

- Notifications may identify archive candidates but cannot archive, move, delete, rename, or relink files.
- Active review items must not be archived.
- High-link-risk items require operator-approved link review before any future archive phase.
- Resolved contradictions require preserved audit trail before archive candidacy.

## Review Requirements

- Operator review is required for blocker scope changes.
- Operator review is required for contradiction state transitions.
- Operator review is required before proposal movement.
- Operator review is required before any archive action.
- Operator review is required before any evidence approval readiness movement.

## Outputs

- `notification_count`: `7`
- `escalation_levels`: `4`
- `research_state`: `PLANNING`
- `expected_next_phase`: `PH69E archive loop planning`

## Safety

Docs only. No runtime reads. No replay. No execution. No bot. No executable approval. No truth promotion.
