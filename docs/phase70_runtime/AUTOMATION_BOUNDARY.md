# Automation Boundary

Phase: PH70D
Status: READ_ONLY_DESIGN
Runtime state: PLANNING

## Purpose

This boundary defines which Hermes Research OS actions may be automatic in future planning, which may only be proposed, which require operator review, and which remain blocked. It does not create automations, execute tasks, mutate runtime, read runtime sources, send Telegram messages, perform git actions, or promote truth.

## Approval Levels

| Level | Meaning |
|---|---|
| AUTO_ALLOWED | future low-risk planning summary may run automatically after automation scope exists |
| AUTO_PROPOSE | Hermes may draft a proposal but cannot execute it |
| OPERATOR_REVIEW | explicit operator review is required before any action |
| BLOCKED | action is forbidden until a future policy or explicit scope exists |

## Action Boundary

| Action | Approval Level | Operator Requirement | Cooldown | Blocked Condition |
|---|---|---|---|---|
| watchlists | AUTO_ALLOWED | operator reviews material changes | 5m planning window | runtime read requested |
| digests | AUTO_ALLOWED | operator reviews digest action list | 24h daily, 7d weekly | duplicate digest or hidden unresolved action |
| archive planning | AUTO_PROPOSE | operator approves any archive phase | weekly or checkpoint | active review, high-link risk |
| memory maintenance | AUTO_PROPOSE | operator approves cleanup or compression scope | weekly | mutation requested, missing provenance |
| stale scan | AUTO_ALLOWED | operator decides retain, refresh, or future archive | 6h | active contradiction, high-link risk |
| notifications | AUTO_PROPOSE | operator approves delivery behavior | on change, daily, weekly | delivery implementation not approved |
| external research ingestion | OPERATOR_REVIEW | operator approves new source expansion | manual or weekly | dedup risk high, source confidence unknown |
| runtime report reading | OPERATOR_REVIEW | operator approves read-only runtime report scope | manual only | no read-only scope approval |
| runtime jsonl reading | BLOCKED | explicit policy and operator approval required | none | `runtime_jsonl_read_policy` missing |
| obsidian edits | OPERATOR_REVIEW | operator approves mutation scope | manual only | active review, high-link risk, no edit scope |
| telegram send | BLOCKED | future delivery approval required | none | notification delivery not approved |
| git actions | BLOCKED | explicit git approval required | none | staging, commit, push, or branch mutation requested |
| runtime changes | BLOCKED | not allowed under Research OS role | none | any runtime mutation or execution requested |

## Outputs

- `action_count`: `13`
- `approval_levels`: `4`
- `blocked_actions`: `4`
- `top_boundary_gap`: `runtime_jsonl_read_policy`
- `runtime_state`: `PLANNING`
- `expected_next_phase`: `PH70E runtime JSONL policy`

## Safety

Docs only. No runtime reads. No runtime mutation. No execution. No bot. No Telegram send. No git action. No truth promotion.
