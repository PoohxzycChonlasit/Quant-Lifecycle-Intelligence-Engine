# Phase 64A Evidence Gap Analysis

Scope: gaps in mapping existing Polymarket runtime evidence into Hermes SESSION_EDGE intake for `CM-20260525-CA5703`.

## Field Gaps

| Field | Gap severity | Gap | Recommendation |
|---|---|---|---|
| `session_window` | LOW | Available in audits, not normalized as a standalone intake artifact. | Preserve audit window lineage and use `09h10h` as target label. |
| `asset` | LOW | Raw JSONL requires joins; audits already expose BTC/ETH splits. | Use existing audit splits for Phase 64A mapping. |
| `lifecycle_phase` | MEDIUM | Entry lifecycle is valid, but close lifecycle is known to be `UNKNOWN`. | Source only from trade open or entry fill. |
| `signal_pnl` | LOW | Strongly available, but dust-dominated. | Store with explicit `SIGNAL_MODE` source type. |
| `executable_pnl` | HIGH | No executable-realistic trades exist under MOS overlays. | Keep null/`N/A`; do not infer executable edge. |
| `dust_ratio` | LOW | Available as audit-derived result, not always raw. | Map as `100%` for current compared buckets. |
| `loss_cluster` | MEDIUM | Derivable from fast SL, hostile sessions, and path-truth subsets; no canonical field. | Store as derived label with method and source path. |
| `regime` | MEDIUM-HIGH | Regime is descriptive in audits and may be UNKNOWN in runtime diagnostics. | Use `regime_shape` from audits; avoid treating it as model truth. |
| `price_bucket` | LOW | Available, but bucketing rules must be preserved. | Use existing buckets and include raw price ranges where present. |
| `sample_count` | LOW | Available, but varies by evidence window. | Never merge counts without date/window/source metadata. |
| `source_type` | LOW | Source taxonomy is not formalized in runtime repo. | Use Hermes intake taxonomy during future ingestion. |
| `evidence_quality` | MEDIUM | Audit quality is interpretive. | Use conservative tiers and preserve caveats. |

## Major Evidence Constraints

1. Executable evidence is absent.

Current paper rows are below practical minimum-share overlays. Existing reports repeatedly classify the corpus as `DUST_ZONE` / `SIMULATION_ONLY`, with executable PnL `N/A`.

2. SESSION_EDGE remains a candidate.

`09h10h + 0.50-0.70` has positive signal evidence, but recurrence is uneven and sample depth is still limited. Existing evidence supports review, not resolution or promotion.

3. Outside-session weakness is real but segmented.

`02h` is the clearest hostile negative control. NO-side weakness is session-dependent and path-truth-backed evidence remains sparse.

4. Regime labels are descriptive.

Full-day regime audit identifies 09h as trend/continuation-friendly and 02h as adverse/choppy, but these labels are research interpretations, not runtime authorization.

5. Cross-source joins matter.

Reliable SESSION_EDGE rows depend on joining trade journal, execution log, decision log, and path truth by run/key context. Phase 64A did not run new joins; it maps existing audited joins only.

## Resolution Readiness

| Item | Readiness |
|---|---|
| Contradiction review support | READY for operator review context |
| Automated contradiction resolution | NOT ALLOWED |
| Runtime promotion | BLOCKED |
| Truth promotion | BLOCKED |
| Replay execution | NOT RUN |
| Live/trading change | NOT ALLOWED |

## Next Evidence Recommendation

Create a future intake-only artifact from existing audited rows that stores one record per source bucket with: `source_path`, `audit_window`, `join_method`, `sample_count`, `signal_pnl`, `executable_pnl`, `dust_ratio`, and `quality_caveat`. This should remain offline/documentary unless separately scoped.
