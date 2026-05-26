# Phase 64G Evidence Quality Classification

Target contradiction: `CM-20260525-CA5703`

Scope: classify SESSION_EDGE evidence quality before intake.

Safety: docs only; no runtime reads, no replay, no bot, no contradiction resolution, no truth promotion.

## Classification Levels

| Level | Meaning |
|---|---|
| `RUNTIME_TRUTH` | Direct runtime source field inspected and accepted with source path, window, and quality controls. |
| `AUDIT_DERIVED` | Derived from existing read-only audits or reports; useful but not a raw runtime field. |
| `ADVISORY` | Safe for operator context and review prioritization only. |
| `PARTIAL` | Source exists or mapping exists, but field is incomplete, derived, or unverified. |
| `BLOCKED` | Not authorized, not scoped, or not safe to inspect/use yet. |

## Field Classification

| Field | Classification | Runtime truth status | Basis | Intake rule | Operator action |
|---|---|---|---|---|---|
| `loss_cluster` | `AUDIT_DERIVED / ADVISORY` | Not runtime truth | Phase64F found high-quality audit-derived loss context but no canonical raw `loss_cluster` field | Ingest only with `evidence_quality = AUDIT_DERIVED` and `source_type = ADVISORY_CONTEXT` | Approve derived cluster method before dashboard/intake use |
| `regime` | `AUDIT_DERIVED / ADVISORY / PARTIAL` | Runtime truth still `UNKNOWN` | Phase64F found high-quality audit-derived regime context; decision-log runtime truth was not opened and may be absent/UNKNOWN | Ingest only with explicit `regime_source`; do not replace runtime `UNKNOWN` | Require `regime_source = AUDIT_DERIVED | DECISION_LOG | SIGNAL_DIAGNOSTIC | UNKNOWN` |
| `executable_pnl` | `BLOCKED` | Not available | Phase64E blocks probe until MOS/executable realism scope is explicitly defined | Do not ingest as evidence; keep null/`N/A` | Define MOS, source window, and acceptance criteria before any future probe |

## Intake Readiness

| Field | Intake readiness | Limitation |
|---|---|---|
| `loss_cluster` | READY AS ADVISORY | Derived method must be visible. |
| `regime` | READY AS ADVISORY/PARTIAL | Runtime truth must remain `UNKNOWN` unless later proven. |
| `executable_pnl` | NOT READY | Blocked; no executable realism scope. |

## Summary

SESSION_EDGE intake can accept `loss_cluster` and `regime` only as advisory audit-derived context. It cannot treat either as runtime truth. `executable_pnl` remains blocked and must not be inferred from signal-mode or dust-zone evidence.
