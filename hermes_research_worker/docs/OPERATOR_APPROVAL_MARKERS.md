# Operator Approval Markers

## Purpose

Define the Phase 14 Hermes Operator Approval Marker Parser v1.

The parser detects explicit human approval markers in Obsidian replay approval notes without executing commands.

## Scope

- Approval-state parsing only.
- No command execution.
- No replay jobs.
- No automatic approval.
- No runtime behavior changes.
- No source-project edits.
- No model calls.

## Inputs

- `obsidian_quant_research_os/09_OPERATOR/REPLAY_APPROVAL_DASHBOARD.md`
- `obsidian_quant_research_os/09_OPERATOR/REPLAY_PLAN_RISK_REVIEW.md`
- `obsidian_quant_research_os/09_OPERATOR/APPROVED_REPLAY_PLANS.md`

## Outputs

- `obsidian_quant_research_os/09_OPERATOR/OPERATOR_APPROVAL_STATUS.md`
- `obsidian_quant_research_os/09_OPERATOR/APPROVAL_MARKER_GUIDE.md`
- `obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md`

## Marker Format

```text
APPROVED_BY_OPERATOR: YES
APPROVED_BY: POOHXYZ
APPROVAL_DATE: YYYY-MM-DD
APPROVAL_SCOPE: replay-plan-only
APPROVAL_NOTES: text
```

The marker block must appear near the relevant `plan_id`.

## Rules

- Approval marker must be exact.
- `APPROVAL_SCOPE` must be `replay-plan-only`.
- Missing approval date means `NEEDS_REVIEW`.
- Missing approved_by means `NEEDS_REVIEW`.
- Any risky command remains `BLOCKED` even if a marker exists.
- Approval does not execute the command.
- Approval only changes status to `OPERATOR_APPROVED_FOR_REVIEWED_REPLAY_PLAN`.

## CLI

```powershell
python hermes_worker.py --approval-status
python hermes_worker.py --check-approvals
```

Both commands parse marker status only. They do not execute or approve automatically.

## Failure Modes

| Failure | Result | Mitigation |
|---|---|---|
| Guide text parsed as approval | False approval | Require exact standalone marker lines near a plan id |
| Missing operator/date accepted | Weak audit trail | Mark as `NEEDS_REVIEW` |
| Wrong approval scope accepted | Scope creep | Require `replay-plan-only` |
| Risky command approved | Boundary violation | Risky plans remain blocked even with marker |

## Related Links

- [[OPERATOR_APPROVAL_STATUS]]
- [[APPROVAL_MARKER_GUIDE]]
- [[REPLAY_APPROVAL_DASHBOARD]]
- [[REPLAY_PLAN_RISK_REVIEW]]
- [[APPROVED_REPLAY_PLANS]]

## Next Action

Run `hermes_worker.py --approval-status` and review `09_OPERATOR/OPERATOR_APPROVAL_STATUS.md`.
