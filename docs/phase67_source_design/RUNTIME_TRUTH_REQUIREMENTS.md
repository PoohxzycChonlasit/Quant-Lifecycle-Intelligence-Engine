# Runtime Truth Requirements

## Minimum Requirements by Level

| level | minimum_fields | required_authority | required_lineage | can_support_unlock |
|---|---|---|---|---|
| SIGNAL_TRUTH | `signal_id`, `condition_id`, `asset`, `side`, `source_doc` | Signal authority only | Source doc | NO |
| PAPER_TRUTH | SIGNAL fields, `paper_trade_replay_key`, `paper_outcome`, `sample_count` | Paper authority only | Paper source lineage | NO |
| PATH_TRUTH | PAPER fields, `run_id`, canonical path source lineage | Path truth authority | Canonical path lineage | NO |
| RUNTIME_TRUTH | PATH fields, quote/fill/cancel/partial-fill truth | Runtime review authority | Runtime source lineage | NO auto-unlock |
| EXECUTABLE_TRUTH | RUNTIME fields, executable PnL authority, MOS authority, minimum size | Executable review authority | Runtime plus executable PnL lineage | NO auto-unlock |

## Runtime Truth Components

| component | current_status | required_before_review |
|---|---|---|
| runtime source authority | UNKNOWN | Approved read-only runtime source design |
| quote truth | UNKNOWN | Source-backed quote timestamp, bid/ask or market state, and lineage |
| fill truth | UNKNOWN | Source-backed fill size, fill price, timestamp, and lineage |
| cancel truth | UNKNOWN | Source-backed cancel state, timestamp, reason if available, and lineage |
| partial-fill truth | UNKNOWN | Source-backed partial size, remaining size, fill price, and lineage |
| path dependency | NOT_REACHED | Canonical path truth |
| MOS dependency | UNKNOWN | MOS source authority and threshold |

## Blocking Reasons

- Runtime truth cannot be asserted without approved source authority.
- Quote truth alone cannot prove executable truth.
- Fill truth requires cancel and partial-fill context.
- Runtime truth requires canonical path truth first.
- Executable truth requires executable PnL and MOS authority after runtime truth.

## Current State

- `RUNTIME_TRUTH`: `UNKNOWN`
- Runtime authority: `NOT_REACHED`
