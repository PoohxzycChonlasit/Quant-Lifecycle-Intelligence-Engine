# Phase 64I Intake Blockers

Target contradiction: `CM-20260525-CA5703`

## Blocking Items

| Blocker | Severity | Status | Required operator action |
|---|---|---|---|
| `executable_pnl` blocked | CRITICAL | BLOCKED | Define MOS/executable realism scope, source window, and acceptance criteria before any probe. |
| Runtime truth unavailable | HIGH | BLOCKED | Approve runtime-truth source inspection if a future intake requires `RUNTIME_TRUTH`. |
| `regime` runtime truth `UNKNOWN` | HIGH | PARTIAL/BLOCKED | Preserve `UNKNOWN`; do not replace it with audit-derived labels. |
| `loss_cluster` derived only | MEDIUM | PARTIAL | Approve derived method or inspect named runtime/path-truth source window later. |
| Signal-only PnL | HIGH | PARTIAL | Keep signal PnL separate from executable PnL. |
| Dust ratio `100%` | HIGH | PARTIAL | Use as warning; do not claim executable edge. |

## Non-Blocking Items

| Item | Status | Note |
|---|---|---|
| Required schema fields present | PASS | Dry-run record is structurally complete. |
| Contradiction safety flags | PASS | No ingest, no resolution, no truth promotion. |
| Advisory evidence quality labels | PASS | Record labels audit-derived/advisory/partial/blocked. |

## Current Allowed Use

Allowed:

- Operator review context.
- Evidence gap tracking.
- Dashboard advisory preview.

Not allowed:

- Intake into contradiction memory.
- Runtime truth promotion.
- Contradiction resolution.
- Executable edge claim.
- Replay, bot, or runtime mutation.

## Final Blocker Summary

The dry-run intake is `BLOCKED` for real intake and `PARTIAL` for advisory use. The primary blocker is `executable_pnl`; the secondary blocker is missing runtime-truth confirmation for `loss_cluster` and `regime`.
