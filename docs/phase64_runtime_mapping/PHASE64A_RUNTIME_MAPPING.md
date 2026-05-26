# Phase 64A Runtime Evidence Mapping

Task: map existing Polymarket runtime evidence into the Hermes SESSION_EDGE intake schema.

Contradiction: `CM-20260525-CA5703`

Contradiction state: `REVIEWING`

Safety status: read-only audit; no runtime repo mutation; no replay; no bot; no trading; no risk/live changes; no push.

## Summary

Existing Polymarket evidence can be mapped into all twelve Hermes SESSION_EDGE intake fields, but only as advisory research evidence. The strongest mapped bucket is `09h10h + 0.50-0.70`, which shows positive signal-mode PnL. The decisive blocker is executable realism: all compared evidence remains `DUST_ZONE / SIMULATION_ONLY`, with executable PnL unavailable.

## Field-Level Mapping Result

| Field | Source exists? | Quality | Primary path | Mapping result |
|---|---|---|---|---|
| `session_window` | YES | HIGH | `docs/research/dynamic_executable_expectancy_audit.md` | `09h10h`, plus controls `02h`, `16h`, `other`. |
| `asset` | YES | HIGH | `docs/research/session_09h10h_structural_edge.md` | BTC cleaner but small; ETH larger sample and mixed count. |
| `lifecycle_phase` | YES | HIGH | `docs/research/session_09h10h_structural_edge.md` | OPENING and ACTIVE both positive inside target bucket. |
| `signal_pnl` | YES | HIGH | `docs/research/dynamic_executable_expectancy_audit.md` | Positive in 09h10h signal mode. |
| `executable_pnl` | PARTIAL | HIGH for absence | `docs/research/minimum_executable_reality_audit.md` | `N/A`; executable edge not established. |
| `dust_ratio` | YES | HIGH | `docs/research/dynamic_executable_expectancy_audit.md` | `100%` under MOS overlays. |
| `loss_cluster` | PARTIAL | MEDIUM | `docs/research/no_side_weakness_audit.md` | Derived from fast SL/session loss clusters. |
| `regime` | PARTIAL | MEDIUM | `docs/research/full_day_regime_audit_2026_05_23.md` | 09h trend/continuation-friendly; 02h adverse/chop. |
| `price_bucket` | YES | HIGH | `docs/research/positive_expectancy_zone_deep_dive.md` | Target bucket `0.50-0.70`. |
| `sample_count` | YES | HIGH | `docs/research/session_pressure_comparison_audit.md` | Counts vary by audit window; preserve lineage. |
| `source_type` | YES | HIGH | mapped audit docs + JSONL inventories | `READ_ONLY_AUDIT`, `SIGNAL_MODE`, `EXECUTABLE_OVERLAY`. |
| `evidence_quality` | YES | MEDIUM-HIGH | mapped audit docs | Good mapping quality, insufficient for promotion. |

## Core Evidence

| Evidence | Value | Source |
|---|---|---|
| Target structural bucket | `09h10h + 0.50-0.70` | `docs/research/session_09h10h_structural_edge.md` |
| Target bucket sample | `27` trades, `15 TP / 12 SL` | `docs/research/session_09h10h_structural_edge.md` |
| Target bucket signal PnL | `+$0.069378` | `docs/research/session_09h10h_structural_edge.md` |
| Three-day 09h10h pressure | `16` trades, `8 TP / 8 SL`, signal PnL `+$0.02647529` | `docs/research/session_pressure_comparison_audit.md` |
| Negative control | `02h + 0.50-0.70`: `0 TP / 13 SL`, signal PnL `-$0.099767` | `docs/research/positive_expectancy_zone_deep_dive.md` |
| Executable blocker | `0/178` eligible at MOS 1/3/5, executable PnL `N/A` | `docs/research/dynamic_executable_expectancy_audit.md` |

## Operator Read

`CM-20260525-CA5703` should remain REVIEWING. The evidence supports a `SESSION_EDGE_CANDIDATE` framing: 09h10h shows positive signal asymmetry, while outside-session and 02h behavior remain structurally weak. The contradiction is not ready for resolution because executable-realistic evidence is absent and all current positive signal buckets are dust-zone.

## Files Created

- `docs/phase64_runtime_mapping/RUNTIME_SOURCE_INVENTORY.md`
- `docs/phase64_runtime_mapping/FIELD_MAPPING_MATRIX.md`
- `docs/phase64_runtime_mapping/EVIDENCE_GAP_ANALYSIS.md`
- `docs/phase64_runtime_mapping/PHASE64A_RUNTIME_MAPPING.md`
