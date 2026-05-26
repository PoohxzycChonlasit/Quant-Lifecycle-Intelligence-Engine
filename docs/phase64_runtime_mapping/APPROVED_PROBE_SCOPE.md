# Approved Probe Scope

Scope status: operator approved read-only `loss_cluster` and `regime` probes. `executable_pnl` remains blocked.

This document defines the maximum approved scope.

## Scope Table

| Probe | Current decision | Allowed source paths | Max read scope | Output location | Acceptance criteria |
|---|---|---|---|---|---|
| `executable_pnl` | BLOCKED | Hermes planning docs only; runtime `trade_journal` and `execution_log` remain blocked until MOS/executable realism scope is explicitly defined | No runtime source probe approved | `docs/phase64_runtime_mapping/` | MOS scope required before any executable PnL probe. |
| `loss_cluster` | APPROVED_READ_ONLY | Existing audit docs; runtime `path_truth` and `trade_journal` only for read-only field-presence/context inspection | Target/control session field-presence check; no replay-derived reconstruction | `docs/phase64_runtime_mapping/` | Cluster method documented, denominator visible, path-truth coverage visible, derived status retained. |
| `regime` | APPROVED_READ_ONLY | Existing audit docs; runtime `decision_log` only for read-only field-presence/context inspection | Source classification only; no replacement of UNKNOWN values | `docs/phase64_runtime_mapping/` | Audit/runtime distinction preserved, sample count retained, no truth promotion. |

## Approved Now

Approved now:

- Reading existing Hermes Phase64 planning documents.
- Future read-only `loss_cluster` probe within this scope.
- Future read-only `regime` probe within this scope.
- Writing approval/planning documents under `docs/phase64_runtime_mapping/`.
- Running `git status` for validation.

## Not Approved Now

Not approved now:

- Opening runtime JSONL files.
- Any `executable_pnl` runtime source probe.
- Running replay.
- Running the bot.
- Mutating runtime files or logs.
- Generating runtime outputs.
- Resolving `CM-20260525-CA5703`.
- Promoting any SESSION_EDGE field to truth.

## Future Approval Format

A future approval should specify:

```text
probe: executable_pnl | loss_cluster | regime
source_window: YYYY-MM-DD or named audit window
runtime_paths: explicit path list
output_path: docs/phase64_runtime_mapping/
read_only: yes
runtime_mutation: no
replay: no
bot: no
truth_promotion: no
```

`executable_pnl` requires a new explicit operator decision that defines MOS/executable realism scope before runtime source inspection is allowed.
