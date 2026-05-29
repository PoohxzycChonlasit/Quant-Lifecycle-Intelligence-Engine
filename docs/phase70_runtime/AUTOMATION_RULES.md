# Automation Rules

Phase: PH70D
Status: RULE_MODEL
Runtime state: PLANNING

## Rules

| Rule | Requirement |
|---|---|
| Boundary-only | PH70D defines approval boundaries but creates no automation |
| Research OS only | only research cognition planning actions may be considered |
| No runtime reads | runtime report and JSONL reads require future policy/scope |
| No runtime mutation | runtime changes remain blocked |
| No execution | no replay, bot, live, trading, or executable tasks |
| No delivery execution | Telegram send remains blocked |
| No git mutation | git actions remain blocked unless explicitly approved outside this phase |
| Operator-final | operator review is final for proposed, reviewed, or blocked actions |

## Cooldown Rules

| Action | Cooldown |
|---|---|
| watchlists | 5m planning window |
| digests | 24h daily, 7d weekly |
| archive planning | weekly or checkpoint |
| memory maintenance | weekly |
| stale scan | 6h |
| notifications | on change, daily, weekly |
| external research ingestion | manual or weekly review |
| runtime report reading | manual only after future approval |
| runtime jsonl reading | none, blocked |
| obsidian edits | manual only after approval |
| telegram send | none, blocked |
| git actions | none, blocked |
| runtime changes | none, blocked |

## Blocked Actions

- runtime jsonl reading
- telegram send
- git actions
- runtime changes

## Top Boundary Gap

`top_boundary_gap`: `runtime_jsonl_read_policy`

PH70E should define runtime JSONL policy before any JSONL access can be considered. PH70D does not grant access.

## Outputs

- `action_count`: `13`
- `approval_levels`: `4`
- `blocked_actions`: `4`
- `top_boundary_gap`: `runtime_jsonl_read_policy`
- `runtime_state`: `PLANNING`
- `expected_next_phase`: `PH70E runtime JSONL policy`

## Safety

Docs only. No runtime reads. No runtime mutation. No execution. No bot. No executable approval. No truth promotion.
