# Regime Requirements

Field: `regime`

Contradiction: `CM-20260525-CA5703`

## Current Evidence Status

Status: PARTIAL.

Phase 64A found descriptive regime evidence: 09h is described as trend/continuation-friendly in one audit, while 02h is adverse/choppy. This is useful for review but is not canonical runtime regime truth.

## Missing Source

Missing source: a stable regime-source mapping that distinguishes descriptive audit labels from serialized runtime regime diagnostics and preserves `UNKNOWN` where runtime data does not prove a regime.

## Minimum Required Fields

| Required field | Purpose |
|---|---|
| `session_window` | Connects regime to SESSION_EDGE window. |
| `hour_utc` | Hourly regime alignment. |
| `regime_label` | Descriptive label or runtime value. |
| `regime_source` | `AUDIT_DERIVED`, `DECISION_LOG`, `SIGNAL_DIAGNOSTIC`, or `UNKNOWN`. |
| `dominant_skip_reason` | Context for no-trade/adverse windows. |
| `market_shape` | Human-readable audit shape, if audit-derived. |
| `quote_stale_ms` | Microstructure context. |
| `asset_mix` | BTC/ETH regime concentration. |
| `lifecycle_mix` | OPENING/ACTIVE context. |
| `sample_count` | Evidence denominator. |
| `evidence_quality` | Conservative quality tier. |
| `source_path` | Audit/source lineage. |

## Suggested Read-Only Source Path

- `docs/research/full_day_regime_audit_2026_05_23.md`
- `docs/research/session_pressure_comparison_audit.md`
- `docs/research/session_09h10h_structural_edge.md`
- Future read-only source inspection only: `runtime/quant_data/decision_log/*.jsonl`

## Acceptance Criteria

| Criterion | Required result |
|---|---|
| Audit-derived labels separated from runtime labels | Required. |
| `UNKNOWN` preserved when present | Required. |
| Session and hour retained | Required. |
| Sample count retained | Required. |
| Dominant skip reason included when available | Required. |
| Regime not used for truth promotion | Required. |
| Runtime mutation | None. |
| Replay execution | None. |

## Operator Action

Use regime only as advisory context in the SESSION_EDGE dashboard. Do not treat descriptive labels as model truth unless a future read-only intake record proves the runtime source and quality tier.
