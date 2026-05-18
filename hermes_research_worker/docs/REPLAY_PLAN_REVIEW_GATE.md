# Replay Plan Review Gate

## Purpose

Define the Phase 13 Hermes Replay Plan Review + Operator Approval Gate v1.

The gate classifies replay command plans by risk so an operator can decide which plans are safe to run later.

## Scope

- Research approval planning only.
- No replay execution.
- No automatic approval.
- No runtime behavior changes.
- No source-project edits.
- No model calls.
- No broad drive scan.

## Inputs

- `obsidian_quant_research_os/04_REPLAY/REPLAY_COMMAND_PLAN.md`
- `obsidian_quant_research_os/09_OPERATOR/REPLAY_PLAN_REVIEW_QUEUE.md`
- `obsidian_quant_research_os/09_OPERATOR/NEXT_REPLAY_ACTION.md`

## Outputs

- `obsidian_quant_research_os/09_OPERATOR/REPLAY_APPROVAL_DASHBOARD.md`
- `obsidian_quant_research_os/09_OPERATOR/APPROVED_REPLAY_PLANS.md`
- `obsidian_quant_research_os/09_OPERATOR/REJECTED_REPLAY_PLANS.md`
- `obsidian_quant_research_os/09_OPERATOR/REPLAY_PLAN_RISK_REVIEW.md`
- `obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md`

## Classifications

- `SAFE_TO_REVIEW`
- `NEEDS_MORE_CONTEXT`
- `BLOCKED`
- `REJECT_CANDIDATE`

Hermes never emits `APPROVED` as a classification.

## Approval Rule

Approval requires an explicit operator marker:

```text
APPROVED_BY_OPERATOR: YES
```

Without this marker, `approval_status` remains `NOT_APPROVED`.

## Risk Checks

- live trading command: block
- wallet/secret touching: block
- strategy mutation: block
- runtime write: block
- replay logic modification: block
- heavy job risk: needs review
- source-project write: block
- read-only evidence command: safe to review

## CLI

```powershell
python hermes_worker.py --review-replay-plans
python hermes_worker.py --replay-approval-dashboard
```

Both commands write review outputs only. They do not execute commands or approve plans automatically.

## Failure Modes

| Failure | Result | Mitigation |
|---|---|---|
| Safe-to-review treated as approved | Replay job may run before operator approval | Keep approval status separate from classification |
| Prohibited runtime command passes review | Boundary violation | Block live, wallet, strategy, runtime write, replay edit, and source write patterns |
| Operator marker is ambiguous | False approval | Require exact `APPROVED_BY_OPERATOR: YES` marker |
| Heavy command treated as safe | Expensive or risky job | Classify heavy job risk as `NEEDS_MORE_CONTEXT` |

## Related Links

- [[REPLAY_APPROVAL_DASHBOARD]]
- [[APPROVED_REPLAY_PLANS]]
- [[REJECTED_REPLAY_PLANS]]
- [[REPLAY_PLAN_RISK_REVIEW]]
- [[RUNTIME_BOUNDARIES]]

## Next Action

Run `hermes_worker.py --review-replay-plans` and review `09_OPERATOR/REPLAY_APPROVAL_DASHBOARD.md`.
