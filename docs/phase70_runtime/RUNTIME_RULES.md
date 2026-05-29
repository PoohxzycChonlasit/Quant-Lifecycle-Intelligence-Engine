# Runtime Rules

Phase: PH70A
Status: RULE_MODEL
Runtime state: PLANNING

## Research Runtime Rules

| Rule | Requirement |
|---|---|
| Research OS only | runtime planning exists only to coordinate Hermes research cognition |
| No trader role | Hermes does not place, simulate, execute, or approve trades |
| No runtime mutation | no runtime repository edits, log writes, generated runtime outputs, or bot changes |
| No replay | replay execution remains forbidden |
| No execution | no bot, no live, no execution, no scheduling of executable actions |
| No truth promotion | runtime planning cannot convert evidence into truth |
| Operator required | future automation, cleanup, archive, review, and scope movement require operator approval |
| Planning-only readiness | runtime state remains PLANNING until future phases define and approve scope |

## Component Rules

| Component | Rule |
|---|---|
| SCHEDULER | may define cadence but not create automation |
| WATCH_LOOP | may summarize watch targets but not read runtime sources |
| DIGEST_LOOP | may assemble planned digest structure only |
| MEMORY_MAINTENANCE | may recommend maintenance but not mutate notes |
| STALE_SCAN | may identify stale candidates but not archive them |
| REVIEW_QUEUE | may prioritize decisions but not resolve them |
| NOTIFICATION_LOOP | may define message packets but not imply delivery implementation |
| ARCHIVE_MAINTENANCE | may define eligibility but not move files |

## Top Runtime Gap

`top_runtime_gap`: `read-only runtime source contract`

PH70B should define scheduler planning before any runtime-adjacent source planning is considered. Runtime source contracts must remain read-only and operator-approved in future phases.

## Outputs

- `component_count`: `8`
- `runtime_state`: `PLANNING`
- `top_runtime_gap`: `read-only runtime source contract`
- `expected_next_phase`: `PH70B scheduler planning`

## Safety

Docs only. No runtime reads. No runtime mutation. No replay. No execution. No bot. No executable approval. No truth promotion.
