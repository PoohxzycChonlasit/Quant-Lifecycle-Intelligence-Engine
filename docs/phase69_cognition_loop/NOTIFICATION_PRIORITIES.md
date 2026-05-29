# Notification Priorities

Phase: PH69D
Status: PRIORITY_MODEL
Research state: PLANNING

## Escalation Levels

| Level | Meaning | Notification Handling | Operator Expectation |
|---|---|---|---|
| LOW | informational or stale cognition pressure | weekly digest or low-priority digest item | review when convenient |
| MEDIUM | material research movement without immediate blocker pressure | daily digest or aggregated alert | review next action and priority |
| HIGH | active review, contradiction pressure, or operator decision required | alert on change and include in daily digest | operator decision expected |
| CRITICAL | executable blocker, governance blocker, or locked truth dependency changed | immediate blocker escalation and daily digest follow-up | operator must decide keep blocked or approve research scope |

## Notification Priority Map

| Notification | Escalation Level | Default Handling |
|---|---|---|
| BLOCKER_ESCALATION | CRITICAL | immediate on change, otherwise daily blocker summary |
| CONTRADICTION_ESCALATION | HIGH | immediate for HIGH/CRITICAL, otherwise daily summary |
| FRONTIER_HOTSPOT | MEDIUM | aggregated frontier alert or weekly trend |
| WATCHLIST_ALERT | MEDIUM | daily if material movement occurred |
| DIGEST_READY | LOW | scheduled daily or weekly digest availability |
| STALE_MEMORY | LOW | weekly stale-memory summary |
| REVIEW_REQUIRED | HIGH | daily until operator decision or deferral |

## Priority Constraints

- CRITICAL does not mean executable approval; it means operator attention is required.
- HIGH does not mean truth promotion; it means review pressure is elevated.
- MEDIUM remains aggregated unless movement changes risk.
- LOW remains digest-only unless stale pressure becomes operationally confusing.

## Outputs

- `notification_count`: `7`
- `escalation_levels`: `4`
- `research_state`: `PLANNING`
- `expected_next_phase`: `PH69E archive loop planning`
