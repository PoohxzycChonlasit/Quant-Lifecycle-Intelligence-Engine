# Join Key Taxonomy

## Purpose

Define join keys needed to connect signal evidence, blocker evidence, path truth, runtime truth, and executable truth without performing runtime reads or implementation.

## Join Keys

| join_key | evidence_layers | status | canonical_use | risk |
|---|---|---|---|---|
| `blocker_id` | blocker evidence, farming targets | DIRECT | Link blockers to review/farming targets. | Does not prove executable truth. |
| `target_id` | farming targets, progress targets | DIRECT | Link evidence farming targets to progress. | Planning-only. |
| `run_id` | runtime truth, MOS, executable truth | BLOCKED | Future runtime/executable evidence identity. | No authorized source in PH67C. |
| `paper_trade_replay_key` | signal evidence, runtime truth, executable truth | BLOCKED | Future executable-realistic join key. | Replay execution is forbidden. |
| `condition_id, asset, side` | signal evidence, dust evidence, path truth | PROXY | Align market-condition evidence across advisory sources. | Proxy join cannot approve execution. |
| `session_window, lifecycle_phase` | session evidence, intake schema | PROXY | Align session-edge review fields. | Partial without executable PnL. |
| `source_doc, evidence_id` | docs, audit evidence | DIRECT | Trace advisory source lineage. | Documentation lineage only. |

## Canonical Join Requirements

Canonical executable joins require all of the following before future review:

- Approved read-only source path.
- Stable `run_id` or equivalent source identity.
- Stable `paper_trade_replay_key` where executable realism is claimed.
- Market identity fields: `condition_id`, `asset`, and `side`.
- Evidence lineage back to source document or audit artifact.
- Operator review before any blocker change.

## Prohibited Interpretations

- A proxy join is not executable truth.
- A schema join is not evidence ingestion.
- A blocker join preserves review state but cannot approve execution.
- A replay key does not authorize replay execution.
