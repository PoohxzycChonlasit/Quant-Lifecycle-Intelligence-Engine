# Approved Probe Scope

Scope status: no runtime source probe is approved yet.

This document defines the maximum scope available after explicit operator approval.

## Scope Table

| Probe | Current decision | Allowed source paths | Max read scope | Output location | Acceptance criteria |
|---|---|---|---|---|---|
| `executable_pnl` | BLOCKED UNTIL OPERATOR | Hermes docs now; runtime `trade_journal` and `execution_log` only after operator names source window and MOS | Path inventory, field-presence check, join-key availability, eligible-count classification | `docs/phase64_runtime_mapping/` | Signal/executable separation, dust exclusion, MOS stated, eligible count reported. |
| `loss_cluster` | NEEDS OPERATOR | Hermes docs now; runtime `path_truth` and `trade_journal` only after cluster method approval | Target/control session field-presence check; no replay-derived reconstruction | `docs/phase64_runtime_mapping/` | Cluster method documented, denominator visible, path-truth coverage visible, derived status retained. |
| `regime` | NEEDS OPERATOR | Hermes docs now; runtime `decision_log` only after operator accepts advisory regime scope | Source classification only; no replacement of UNKNOWN values | `docs/phase64_runtime_mapping/` | Audit/runtime distinction preserved, sample count retained, no truth promotion. |

## Approved Now

Approved now:

- Reading existing Hermes Phase64 planning documents.
- Writing approval/planning documents under `docs/phase64_runtime_mapping/`.
- Running `git status` in both repositories for validation.

## Not Approved Now

Not approved now:

- Opening runtime JSONL files.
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
