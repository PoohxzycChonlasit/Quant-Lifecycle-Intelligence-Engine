# Audit-Derived Evidence Policy

Scope: policy for using Phase64 audit-derived SESSION_EDGE evidence.

## Policy

Audit-derived evidence may support operator review context, dashboard summaries, and evidence gap tracking. It may not resolve contradictions, promote truth, or authorize runtime/replay/trading changes.

## Allowed Uses

| Use | Allowed? | Condition |
|---|---|---|
| Operator review context | YES | Source path and quality label retained. |
| Dashboard advisory field | YES | Mark `evidence_quality = AUDIT_DERIVED` or `ADVISORY`. |
| Evidence gap tracking | YES | Remaining gaps stated. |
| Runtime truth claim | NO | Requires direct runtime truth review. |
| Contradiction resolution | NO | Operator decision required separately. |
| Truth promotion | NO | Forbidden. |

## Required Metadata

Every audit-derived intake row must include:

- `source_path`
- `source_window`
- `evidence_quality`
- `source_type`
- `derived_method`
- `remaining_gap`
- `operator_review_required`

## Field Policy

| Field | Policy |
|---|---|
| `loss_cluster` | Must be labeled `AUDIT_DERIVED`; never present derived cluster labels as raw runtime fields. |
| `regime` | Must include `regime_source`; audit-derived regime cannot replace runtime `UNKNOWN`. |
| `executable_pnl` | Not allowed under this policy; remains blocked until executable realism is scoped. |

## Safety Rules

- No replay execution.
- No bot run.
- No runtime mutation.
- No log mutation.
- No contradiction resolution.
- No truth promotion.
- No executable PnL inference from dust/signal evidence.

## Operator Requirement

Operator must approve any derived method before the field is used for review decisions beyond dashboard context.
