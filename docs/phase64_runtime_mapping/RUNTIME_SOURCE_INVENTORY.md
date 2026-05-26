# Phase 64A Runtime Source Inventory

Scope: read-only mapping of existing Polymarket runtime evidence into the Hermes SESSION_EDGE intake schema for contradiction `CM-20260525-CA5703`.

Runtime repo: `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1`

Target repo: `C:\quant\Quant-Lifecycle-Intelligence-Engine`

Safety: no runtime files were modified, no replay was run, no bot was run, no logs were mutated, no risk/live settings were changed.

## Primary Evidence Sources

| Source | Runtime path | Evidence type | Relevant fields | Quality | Notes |
|---|---|---|---|---|---|
| Dynamic executable expectancy audit | `docs/research/dynamic_executable_expectancy_audit.md` | Joined audit over trade journal + execution log | session, asset, lifecycle, signal PnL, executable overlay, dust ratio, price bucket, sample count | HIGH for mapping, MEDIUM for claims | Best global source for schema mapping; explicitly separates signal from executable evidence. |
| 09h10h structural edge audit | `docs/research/session_09h10h_structural_edge.md` | Session-specific research audit | 09h10h bucket, asset split, lifecycle split, signal PnL, price bucket, quote age, sample count | HIGH for 09h10h signal mapping | Strongest source for target contradiction context. |
| Session pressure comparison audit | `docs/research/session_pressure_comparison_audit.md` | Session comparison audit | 02h/09h10h/16h/01h, lifecycle, asset, signal PnL, dust, executable PnL | HIGH for comparative session mapping | Confirms 09h10h remains candidate, not resolved edge. |
| Positive expectancy zone deep dive | `docs/research/positive_expectancy_zone_deep_dive.md` | Bucket deep dive | 09h10h + 0.50-0.70, asset, side, lifecycle, quote staleness | HIGH for bucket lineage | Useful for recommendation and negative-control mapping. |
| Minimum executable reality audit | `docs/research/minimum_executable_reality_audit.md` | Executability audit | executable PnL absence, dust/simulation-only classification | HIGH for executable gap | Supports `executable_pnl = N/A` and `dust_ratio = 100%`. |
| Executable reality monitor | `docs/research/executable_reality_monitor.md` | Latest-run executable overlay monitor | signal mode, dust zone, executable count, paper size | HIGH for current safety classification | Confirms current paper evidence is not executable proof. |
| Full-day regime audit | `docs/research/full_day_regime_audit_2026_05_23.md` | Hourly regime audit | hour/session, market shape, lifecycle, PnL, quote age | MEDIUM-HIGH | Directly identifies 09h as trend/continuation-friendly and 02h adverse/chop. |
| NO side weakness audit | `docs/research/no_side_weakness_audit.md` | Side/session/lifecycle weakness audit | outside-session weakness, loss clusters, path-truth coverage | MEDIUM-HIGH | Useful for contradiction claim B: outside-session behavior structurally weak. |

## Direct Runtime Data Files

| Source family | Runtime path | Evidence type | Quality | Mapping note |
|---|---|---|---|---|
| Trade journal JSONL | `runtime/quant_data/trade_journal/*.jsonl` | trade open/close, result, PnL, asset, entry, lifecycle at open | HIGH raw, requires joins | Existing audits use 2026-05-19 through 2026-05-25 windows. |
| Execution log JSONL | `runtime/quant_data/execution_log/*.jsonl` | paper fill, quote age, lifecycle at fill, fill size | HIGH raw, requires joins | Supports dust/executable overlay and quote-age context. |
| Decision log JSONL | `runtime/quant_data/decision_log/*.jsonl` | candidate blocks, skip reasons, regime-like diagnostics | MEDIUM raw | Useful for regime/gate context, not a final truth source. |
| Path truth JSONL | `runtime/quant_data/path_truth/*.jsonl` | path-truth-backed subset | MEDIUM, sparse | Useful for loss-cluster and outside-session weakness validation. |
| Runtime research state | `runtime/research_state/latest_research_state.md` | compact state summary | LOW for latest SESSION_EDGE | Stale 2026-05-11 compact state, useful only as safety context. |

## Inventory Conclusion

The repo contains enough existing read-only evidence to populate a SESSION_EDGE mapping matrix with partial-to-high quality fields. The strongest direct claim supported is: `09h10h + 0.50-0.70` has positive signal-mode evidence, while executable-realistic evidence remains absent and all relevant buckets remain dust/simulation-only.
