# Action Policy

## Status: ACTIVE — Phase 59H

## Principle

Governance alerts are advisory. Actions are operator-initiated. No system action is automatic.

The Operator Action Center maps each governance channel state to a concrete, human-executable runbook step. It tells the operator **what to do**, not just what is wrong.

## Action Generation

Actions are generated when any governance channel enters a non-NORMAL state:

| State    | Action Generated? | Cadence          |
|----------|-------------------|------------------|
| CRITICAL | Yes               | Each governance check |
| HIGH     | Yes               | Each governance check |
| WARNING  | Yes               | State-change only |
| NORMAL   | No                | Suppressed        |
| UNKNOWN  | No                | Suppressed        |

## Priority Tiers

| Priority | Meaning                          | Expected Response |
|----------|----------------------------------|-------------------|
| CRITICAL | Immediate action required        | < 30 min          |
| HIGH     | Action required within hours     | < 4 hr            |
| WARNING  | Monitor; schedule action         | < 24 hr           |

## Advisory-Only Constraint

- No action is executed automatically
- No vault mutation, no archive, no note creation or deletion
- No runtime mutation, no trading changes, no replay execution
- All actions are human-readable runbook references only

## Outputs

- `outputs/operator_actions/operator_actions.json` — all current actions by channel
- `outputs/operator_actions/action_queue.json` — prioritized action queue
- `outputs/operator_actions/escalation_actions.json` — CRITICAL actions only

## CLI

```
python hermes_worker.py --operator-actions         # Compute + notify Telegram
python hermes_worker.py --operator-action-status   # Read-only status
```

## Safety

No runtime authority. No vault mutation. All outputs advisory.
