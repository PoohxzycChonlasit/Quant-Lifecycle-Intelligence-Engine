# PH70A Research Runtime Planning

Status: COMPLETE
Mode: READ_ONLY_DOCS_ONLY
Runtime state: PLANNING
Expected next phase: PH70B scheduler planning

## Context

PH67, PH68, and PH69 are complete and frozen. The PH69 cognition audit set runtime readiness to `PLANNING_ONLY`. PH70A designs the Hermes research runtime as a Research OS planning layer only.

## Components

| Component | Purpose | Cadence | Operator Requirement | Blocked States |
|---|---|---|---|---|
| SCHEDULER | coordinate research-only loop timing | daily, weekly, manual | approve future automation scope | runtime or execution requested |
| WATCH_LOOP | evaluate watchlist state changes | daily or manual | review material changes | active blocker, high-link risk |
| DIGEST_LOOP | prepare daily and weekly digest packets | daily and weekly | review digest actions | duplicate or unresolved critical blocker |
| MEMORY_MAINTENANCE | plan memory hygiene | weekly | approve cleanup scope | active review, missing provenance |
| STALE_SCAN | identify stale cognition | weekly | decide retain, refresh, or future archive | high-link risk, active contradiction |
| REVIEW_QUEUE | prioritize operator decisions | daily or escalation | decide state or scope | missing reason, active blocker |
| NOTIFICATION_LOOP | plan operator prompts | on change, daily, weekly | review advisory prompt | cooldown, duplicate, low actionability |
| ARCHIVE_MAINTENANCE | plan archive eligibility | weekly or checkpoint | approve future archive phase | active review, high-link risk |

## Outputs

- `component_count`: `8`
- `runtime_state`: `PLANNING`
- `top_runtime_gap`: `read-only runtime source contract`
- `expected_next_phase`: `PH70B scheduler planning`

## Safety

- Docs only.
- No runtime reads.
- No runtime mutation.
- No replay.
- No execution.
- No bot.
- No executable approval.
- No truth promotion.
- No push.
