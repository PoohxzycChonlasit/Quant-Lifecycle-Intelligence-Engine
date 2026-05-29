# Approval Levels

Phase: PH70D
Status: APPROVAL_MODEL
Runtime state: PLANNING

## Levels

| Level | Definition | Allowed Scope | Forbidden Scope |
|---|---|---|---|
| AUTO_ALLOWED | may be automated in a future approved Research OS scheduler | summaries, scans, and digest planning over approved research sources | runtime reads, mutation, sending, git actions |
| AUTO_PROPOSE | may generate proposed action packets only | archive candidate plans, memory maintenance proposals, notification proposals | executing the proposal |
| OPERATOR_REVIEW | requires explicit operator decision before action | new source ingestion, runtime report read scope, Obsidian edits | automatic execution |
| BLOCKED | cannot proceed under current policy | runtime JSONL reading, Telegram send, git actions, runtime changes | all action until future policy/approval |

## Action Classification

| Action | Approval Level | Reason |
|---|---|---|
| watchlists | AUTO_ALLOWED | research-only deltas may be summarized after automation approval boundary is cleared |
| digests | AUTO_ALLOWED | digest plans summarize already-governed research state |
| archive planning | AUTO_PROPOSE | archive action requires later operator approval |
| memory maintenance | AUTO_PROPOSE | maintenance can be recommended but not applied |
| stale scan | AUTO_ALLOWED | stale candidates may be identified without mutation |
| notifications | AUTO_PROPOSE | delivery is not approved, but notification packets may be proposed |
| external research ingestion | OPERATOR_REVIEW | new source expansion affects cognition load and dedup |
| runtime report reading | OPERATOR_REVIEW | runtime-adjacent read requires explicit scope |
| runtime jsonl reading | BLOCKED | top gap policy missing |
| obsidian edits | OPERATOR_REVIEW | write action requires explicit edit scope |
| telegram send | BLOCKED | sending is delivery execution |
| git actions | BLOCKED | staging, committing, pushing, branching are mutations |
| runtime changes | BLOCKED | outside Hermes Research OS role |

## Outputs

- `action_count`: `13`
- `approval_levels`: `4`
- `blocked_actions`: `4`
- `top_boundary_gap`: `runtime_jsonl_read_policy`
- `runtime_state`: `PLANNING`
- `expected_next_phase`: `PH70E runtime JSONL policy`

## Safety

Docs only. No execution. No runtime mutation. No push.
