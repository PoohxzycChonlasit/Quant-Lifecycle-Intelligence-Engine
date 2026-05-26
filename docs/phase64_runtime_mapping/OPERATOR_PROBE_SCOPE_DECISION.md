# Phase 64E Operator Probe Scope Decision

Decision date: 2026-05-26

Target contradiction: `CM-20260525-CA5703`

Scope: operator decision for Phase64 SESSION_EDGE evidence probes.

## Decision Table

| Probe | Decision | Reason | Allowed source paths | Output location |
|---|---|---|---|---|
| `loss_cluster` | APPROVED_READ_ONLY | Diagnostic/context field; can improve review quality without truth promotion. | Existing audit docs and approved read-only runtime candidate paths from `APPROVED_PROBE_SCOPE.md`. | `docs/phase64_runtime_mapping/` |
| `regime` | APPROVED_READ_ONLY | Diagnostic/context field; can clarify audit-derived vs runtime-source regime context. | Existing audit docs and approved read-only runtime candidate paths from `APPROVED_PROBE_SCOPE.md`. | `docs/phase64_runtime_mapping/` |
| `executable_pnl` | BLOCKED | MOS/executable realism scope is not explicitly defined. | None beyond existing Hermes planning docs. | `docs/phase64_runtime_mapping/` |

## Scope Rules

- Approved probes are read-only only.
- Approved probes may not run replay.
- Approved probes may not run the bot.
- Approved probes may not mutate runtime files or logs.
- Approved probes may not resolve contradictions.
- Approved probes may not promote evidence to truth.
- Approved probes must write any future output only under `docs/phase64_runtime_mapping/`.

## Operator Rationale

`loss_cluster` and `regime` are diagnostic/context fields. They can be inspected read-only to improve SESSION_EDGE review context.

`executable_pnl` remains blocked until the operator explicitly defines MOS assumptions, executable-realism scope, source window, and acceptance criteria.

## Current Gate State

`loss_cluster` and `regime` are authorized for future read-only probes within the approved scope. `executable_pnl` remains blocked.
