# Approval Marker Guide

## Approval Marker Format

Place the marker block near the relevant `plan_id` after human review.

```text
APPROVED_BY_OPERATOR: YES
APPROVED_BY: POOHXYZ
APPROVAL_DATE: YYYY-MM-DD
APPROVAL_SCOPE: replay-plan-only
APPROVAL_NOTES: text
```

## Rules

- Approval marker must be exact.
- `APPROVAL_SCOPE` must be `replay-plan-only`.
- Missing approval date means `NEEDS_REVIEW`.
- Missing approved_by means `NEEDS_REVIEW`.
- Risky commands remain blocked even if a marker exists.
- Approval does not execute a command.
- Valid approval only changes status to `OPERATOR_APPROVED_FOR_REVIEWED_REPLAY_PLAN`.

## Evidence / Source

- `09_OPERATOR/REPLAY_APPROVAL_DASHBOARD.md`
- `09_OPERATOR/REPLAY_PLAN_RISK_REVIEW.md`
- `09_OPERATOR/APPROVED_REPLAY_PLANS.md`

## Safety Status

- Commands executed: No.
- Replay jobs executed: No.
- Commands approved automatically: No.
- Source project modified: No.
- Runtime behavior changed: No.
- Replay logic changed: No.
- Model called: No.

