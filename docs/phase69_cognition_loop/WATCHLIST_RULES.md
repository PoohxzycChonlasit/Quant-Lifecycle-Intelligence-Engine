# Watchlist Rules

Phase: PH69B
Status: RULE_MODEL
Research state: PLANNING

## Governance Rules

| Rule | Requirement |
|---|---|
| Research-only | watchlists track cognition and review pressure only |
| Operator-required | state changes, approval readiness, archive decisions, and contradiction decisions require operator review |
| No runtime access | watchlists must not read or mutate runtime sources unless a future explicit read-only scope is approved |
| No execution | no replay, bot, live, trading, or runtime mutation |
| No truth promotion | notifications and watchlists cannot convert evidence into truth |
| Preserve lineage | watch targets must retain source, contradiction, evidence, and decision links |
| Cooldown-first | repeat notifications must obey cooldown and aggregation |
| Archive-safe | active review and high-link-risk items cannot be archived automatically |

## Priority Rules

| Priority | Applies To | Handling |
|---|---|---|
| CRITICAL | executable blockers and locked truth dependencies | immediate change alert, daily digest otherwise |
| HIGH | active contradictions, SESSION_EDGE review, runtime mapping gaps | daily digest or change alert |
| MEDIUM | frontiers, external research, watchlist progress | weekly or aggregated digest unless pressure rises |
| LOW | stale memory and low-pressure archive candidates | weekly digest only |

## Watchlist Blocking Conditions

| Watchlist | Blocking Conditions |
|---|---|
| SESSION_EDGE | insufficient sample size, path truth gaps, active contradiction review |
| EXECUTABLE | `PATH_JOIN_0_77`, `RUNTIME_TRUTH_UNKNOWN`, `MOS_UNKNOWN`, `EXECUTABLE_PNL_BLOCKED` |
| CONTRADICTIONS | OPEN/REVIEWING state, missing operator reason, unresolved evidence conflict |
| FRONTIERS | insufficient evidence, governance pressure, unresolved contradiction links |
| EXTERNAL_RESEARCH | duplicate pressure, source confidence gap, memory debt risk |
| RUNTIME_MAPPING | blocked executable PnL, runtime truth unknown, read-only scope not approved |

## Outputs

- `watchlist_count`: `6`
- `notification_count`: `7`
- `research_state`: `PLANNING`
- `expected_next_phase`: `PH69C daily digests`

## Safety

Docs only. No runtime reads. No replay. No execution. No bot. No executable approval. No truth promotion.
