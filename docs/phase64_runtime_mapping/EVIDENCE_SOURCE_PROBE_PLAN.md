# Phase 64C Evidence Source Probe Plan

Scope: plan-only read-only probe design for SESSION_EDGE evidence gaps.

Runtime workspace: `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1`

Hermes workspace: `C:\quant\Quant-Lifecycle-Intelligence-Engine`

Target contradiction: `CM-20260525-CA5703`

Safety: do not run replay, do not run bot, do not open runtime logs during this planning phase, do not mutate runtime, do not generate runtime outputs, do not commit, do not push.

## Probe Summary

| Field | Source exists? | Confidence | Next action |
|---|---|---|---|
| `executable_pnl` | PARTIAL | MEDIUM for source availability, LOW for eligible PnL existence | Plan a future read-only source probe of trade journal + execution log joins; keep current value `N/A`. |
| `loss_cluster` | PARTIAL | MEDIUM-HIGH | Plan a future read-only probe of existing audits and path-truth-backed rows; define derived cluster method first. |
| `regime` | PARTIAL | MEDIUM | Plan a future read-only probe that separates audit-derived regime shape from serialized runtime diagnostics. |

## Probe Guardrails

| Rule | Requirement |
|---|---|
| Runtime repo mutation | Forbidden. |
| Replay execution | Forbidden. |
| Bot run | Forbidden. |
| Runtime output generation | Forbidden. |
| Runtime log mutation | Forbidden. |
| Truth promotion | Forbidden. |
| Contradiction resolution | Forbidden. |

## Field Probe Matrix

| Field | Expected runtime source | Candidate paths | Required fields | Probe method | Acceptance criteria | Confidence | Blocker | Operator action |
|---|---|---|---|---|---|---|---|---|
| `executable_pnl` | Trade journal + execution fill evidence with executable overlay | `runtime/quant_data/trade_journal/*.jsonl`; `runtime/quant_data/execution_log/*.jsonl`; audit refs in `docs/research/*executable*` | `run_id`, `paper_trade_replay_key`, `entry_price`, `shares`, `mos_threshold`, `executable_eligible`, `pnl_usdc`, `source_window` | Future read-only inventory and field-presence check only; no replay, no output writes in runtime | Source rows and join keys identified; eligible count reported; executable PnL remains null unless non-dust rows exist | MEDIUM | Current mapped evidence shows `0` eligible trades | Operator approves source window and MOS assumption before probe. |
| `loss_cluster` | Existing loss/session/path-truth audits plus path truth candidate rows | `docs/research/no_side_weakness_audit.md`; `docs/research/full_day_regime_audit_2026_05_23.md`; `runtime/quant_data/path_truth/*.jsonl`; `runtime/quant_data/trade_journal/*.jsonl` | `session_window`, `asset`, `side`, `lifecycle_phase`, `price_bucket`, `loss_count`, `fast_loss_count`, `median_hold_seconds`, `path_truth_coverage` | Future read-only field-presence and method-validation probe; derive only after method approved | Cluster method documented; target and control sessions included; path-truth coverage visible | MEDIUM-HIGH | No canonical runtime `loss_cluster` field | Operator approves derived cluster definition. |
| `regime` | Audit-derived regime docs and decision diagnostics | `docs/research/full_day_regime_audit_2026_05_23.md`; `docs/research/session_pressure_comparison_audit.md`; `runtime/quant_data/decision_log/*.jsonl` | `session_window`, `hour_utc`, `regime_label`, `regime_source`, `dominant_skip_reason`, `market_shape`, `sample_count`, `evidence_quality` | Future read-only source classification probe; keep audit labels separate from runtime labels | Runtime UNKNOWN preserved; audit-derived labels not promoted to model truth | MEDIUM | Runtime `market_regime` may be missing or UNKNOWN | Operator chooses whether descriptive regime is enough for dashboard advisory use. |

## Orchestration Note

Claude executor should treat this as a written probe design only. No runtime source opening is authorized by this document. A later task must explicitly authorize read-only source inspection before any candidate path is opened.
