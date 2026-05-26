# Phase 64D Probe Approval Gate

Scope: approval gate for future read-only SESSION_EDGE evidence probes.

Target contradiction: `CM-20260525-CA5703`

Safety: approval docs only. No runtime repo mutation, no replay execution, no bot, no log mutation, no contradiction resolution, no truth promotion, no push.

## Gate Decisions

| Probe | Decision | Reason | Allowed source paths | Forbidden actions | Max read scope | Output location | Acceptance criteria |
|---|---|---|---|---|---|---|---|
| `executable_pnl` | BLOCKED UNTIL OPERATOR | Requires source window and MOS threshold approval before runtime source inspection. | Existing Hermes docs only until approval: `docs/phase64_runtime_mapping/*`; runtime candidates after approval only: `runtime/quant_data/trade_journal/*.jsonl`, `runtime/quant_data/execution_log/*.jsonl` | Replay, bot, runtime writes, log mutation, risk/live changes, executable-edge claim | After approval: field-presence and join-key inventory only for named date/window | Hermes docs only: `docs/phase64_runtime_mapping/` | MOS stated; join keys identified; dust excluded; executable PnL remains `N/A` unless eligible rows exist. |
| `loss_cluster` | NEEDS OPERATOR | Derived method must be approved before probe can classify clusters. | Existing docs: `docs/research/no_side_weakness_audit.md`, `docs/research/full_day_regime_audit_2026_05_23.md`, `docs/research/positive_expectancy_zone_deep_dive.md`, `docs/research/session_pressure_comparison_audit.md`; runtime candidates after approval only: `runtime/quant_data/path_truth/*.jsonl`, `runtime/quant_data/trade_journal/*.jsonl` | Replay, bot, source mutation, log mutation, contradiction resolution, raw-to-truth promotion | Method validation plus field-presence inventory for target/control sessions | Hermes docs only: `docs/phase64_runtime_mapping/` | Cluster method documented; denominator retained; path-truth coverage visible; derived label preserved. |
| `regime` | NEEDS OPERATOR | Probe can proceed only if operator accepts audit-derived regime as advisory context. | Existing docs: `docs/research/full_day_regime_audit_2026_05_23.md`, `docs/research/session_pressure_comparison_audit.md`, `docs/research/session_09h10h_structural_edge.md`; runtime candidate after approval only: `runtime/quant_data/decision_log/*.jsonl` | Replay, bot, runtime writes, replacing UNKNOWN, truth promotion, runtime model claim | Source classification only; audit-derived vs runtime labels must remain separate | Hermes docs only: `docs/phase64_runtime_mapping/` | `UNKNOWN` preserved; source type retained; sample count retained; no regime truth promotion. |

## Approval Requirements

1. Operator must name the probe.
2. Operator must name the date/window or source paths.
3. Operator must confirm read-only source inspection.
4. Operator must confirm output remains in Hermes `docs/phase64_runtime_mapping/`.
5. Operator must confirm no replay, no bot, no runtime writes, no contradiction resolution.

## Default State

No probe is approved for runtime source inspection by this document alone. This gate only defines what may be approved later.
