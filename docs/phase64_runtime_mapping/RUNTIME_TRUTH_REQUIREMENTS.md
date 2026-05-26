# Runtime Truth Requirements

Scope: minimum requirements before any SESSION_EDGE field can be classified as `RUNTIME_TRUTH`.

## Runtime Truth Definition

`RUNTIME_TRUTH` requires direct source evidence from approved runtime files, inspected within an operator-approved window, with no replay execution and no runtime mutation.

## General Requirements

| Requirement | Required |
|---|---|
| Operator-approved probe | Yes |
| Named source paths | Yes |
| Named source window | Yes |
| Read-only inspection | Yes |
| Source path retained | Yes |
| Field presence verified | Yes |
| No runtime writes | Yes |
| No replay or bot | Yes |
| No truth promotion beyond field classification | Yes |

## Field-Specific Requirements

| Field | Runtime truth requirements | Current status |
|---|---|---|
| `loss_cluster` | Direct runtime/path-truth source rows inspected; cluster method reproducible; denominator and coverage retained; derived status either removed by raw field or explicitly preserved | Not runtime truth; currently `AUDIT_DERIVED / ADVISORY` |
| `regime` | Runtime decision/signal source inspected; actual serialized regime field identified; `UNKNOWN` preserved; audit labels kept separate | Runtime truth still `UNKNOWN`; currently `AUDIT_DERIVED / PARTIAL` |
| `executable_pnl` | MOS/executable realism scope approved; eligible non-dust rows identified; executable PnL computed only from eligible rows; signal PnL separated | `BLOCKED` |

## Runtime Truth Blockers

| Field | Blocker |
|---|---|
| `loss_cluster` | No canonical raw `loss_cluster` field established. |
| `regime` | Runtime source not inspected in Phase64F; audit-derived regime labels are not model truth. |
| `executable_pnl` | MOS/executable realism scope undefined and probe blocked. |

## Acceptance Rule

No field may be upgraded to `RUNTIME_TRUTH` unless an operator-approved read-only probe produces source-path, source-window, field-presence, and quality evidence. Until then, use `AUDIT_DERIVED`, `ADVISORY`, `PARTIAL`, or `BLOCKED`.
