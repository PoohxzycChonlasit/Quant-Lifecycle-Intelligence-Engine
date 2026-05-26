# Regime Probe Plan

Field: `regime`

Plan status: design only.

## Expected Runtime Source

Expected source is split between audit-derived regime shape and runtime decision diagnostics. The probe must preserve that distinction.

## Candidate Paths

| Candidate path | Role |
|---|---|
| `docs/research/full_day_regime_audit_2026_05_23.md` | Audit-derived hourly market shape. |
| `docs/research/session_pressure_comparison_audit.md` | Session pressure and quote context. |
| `docs/research/session_09h10h_structural_edge.md` | Target session structural context. |
| `runtime/quant_data/decision_log/*.jsonl` | Future read-only serialized diagnostics source. |

## Required Fields

| Field | Required |
|---|---|
| `session_window` | Yes |
| `hour_utc` | Yes |
| `regime_label` | Yes |
| `regime_source` | Yes |
| `dominant_skip_reason` | Preferred |
| `market_shape` | Required for audit-derived rows |
| `quote_stale_ms` | Preferred |
| `asset_mix` | Preferred |
| `lifecycle_mix` | Preferred |
| `sample_count` | Yes |
| `evidence_quality` | Yes |
| `source_path` | Yes |

## Probe Method

1. Classify every regime value as `AUDIT_DERIVED`, `DECISION_LOG`, `SIGNAL_DIAGNOSTIC`, or `UNKNOWN`.
2. Preserve `UNKNOWN` rather than replacing it with an audit-derived label.
3. Map 09h/10h regime context separately from 02h and other controls.
4. Include sample count and source path with every regime label.
5. Keep regime advisory and block truth promotion.

## Acceptance Criteria

| Criterion | Required result |
|---|---|
| Runtime mutation | None |
| Replay execution | None |
| Audit/runtime source distinction | Required |
| `UNKNOWN` preserved | Required |
| Sample count retained | Required |
| Source path retained | Required |
| No truth promotion | Required |

## Confidence

Confidence: MEDIUM. Audit-derived regime shape exists, but canonical runtime regime evidence may be missing or UNKNOWN.

## Blocker

Regime labels may be descriptive rather than serialized runtime truth.

## Operator Action

Decide whether audit-derived regime is sufficient for advisory dashboard context. Do not use it as proof of runtime model regime without a later read-only source probe.
