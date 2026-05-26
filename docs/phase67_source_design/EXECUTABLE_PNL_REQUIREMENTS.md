# Executable PnL Requirements

## Minimum Requirements by Level

| level | minimum_fields | required_authority | required_join | can_support_unlock |
|---|---|---|---|---|
| SIGNAL_PNL | `signal_id`, `condition_id`, `asset`, `side`, `signal_pnl`, `source_doc` | Signal authority only | `condition_id, asset, side` | NO |
| PAPER_PNL | SIGNAL fields, `paper_trade_replay_key`, `paper_pnl`, `sample_count` | Paper authority only | `paper_trade_replay_key` | NO |
| PATH_PNL | PAPER fields, `run_id`, canonical source lineage | Canonical path truth authority | `run_id, paper_trade_replay_key` | NO |
| EXECUTABLE_PNL | PATH fields, fill/cancel/partial-fill authority, size, MOS, runtime truth | Executable review authority | Canonical path plus executable evidence joins | NO auto-unlock |

## Executable Authority Dependencies

| dependency | current_status | required_before_review |
|---|---|---|
| canonical path truth | NOT_REACHED | Accepted canonical path truth source criteria |
| MOS authority | UNKNOWN | MOS source fields, confidence rule, acceptance threshold |
| minimum executable size | UNKNOWN | Operator-defined minimum size threshold |
| runtime truth authority | UNKNOWN | Approved read-only runtime truth source design |
| fill authority | UNKNOWN | Source-backed fill field and lineage |
| cancel authority | UNKNOWN | Source-backed cancel field and lineage |
| partial-fill authority | UNKNOWN | Source-backed partial-fill field and lineage |

## Blocking Reasons

- Executable PnL cannot be approved while executable source authority is undefined.
- Signal or paper PnL cannot substitute for fill/cancel authority.
- Path truth is required but not sufficient.
- MOS and runtime truth are required before executable review.
- Operator approval is required before any blocker can change state.

## Current State

- `EXECUTABLE_PNL`: `BLOCKED`
- Executable authority: `NOT_REACHED`
