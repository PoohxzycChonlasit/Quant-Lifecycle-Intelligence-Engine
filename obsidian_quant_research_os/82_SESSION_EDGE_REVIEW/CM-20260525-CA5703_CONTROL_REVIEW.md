# CM-20260525-CA5703 Control Review

## Status

- contradiction_id: `CM-20260525-CA5703`
- conflict_type: `SESSION_EDGE`
- review_date: `2026-05-27`
- current_state: `REVIEWING`
- prior_classification: `PARTIALLY_INVALIDATED_EDGE_CLAIM`
- control_review_classification: `PARTIALLY_INVALIDATED`
- recommendation: `NO_PROMOTION_CONTINUE_REVIEW`
- no_truth_promotion: `true`
- no_runtime_mutation: `true`
- no_replay: `true`

## Review Question

Does the current `09h10h` target slice still outperform outside controls?

Answer: `NO`.

The current target slice does not outperform the outside controls. The target is `0 TP / 3 SL`, `0.0% WR`, with PnL `-0.035710`. The outside controls are `20` trades, `9 TP / 11 SL`, `45.0% WR`, with PnL `+0.026830`.

## Target vs Controls

| slice | trades | TP | SL | WR | PnL | mean PnL/trade | read |
|---|---:|---:|---:|---:|---:|---:|---|
| `09h10h` target | 3 | 0 | 3 | 0.0% | -0.035710 | -0.011903 | Failed current edge claim. |
| Outside controls | 20 | 9 | 11 | 45.0% | +0.026830 | +0.001342 | Controls outperform current target. |

## Comparison

| comparison | result |
|---|---|
| WR delta, target minus controls | `-45.0pp` |
| Total PnL delta, target minus controls | `-0.062540` |
| Mean PnL/trade delta, target minus controls | `-0.013245` |
| Directional conclusion | Current `09h10h` target underperforms outside controls. |

## Control Reads

### BTC

Prior evidence said BTC was the cleanest 09h10h asset split, with `3 TP / 0 SL` inside `09h10h` and `0 TP / 4 SL` outside. The current control-review packet does not provide a refreshed BTC split for the 3 target trades or the 20 outside controls.

Read: BTC support is not refreshed. Prior BTC strength does not rescue the current 0/3 target slice. Keep BTC as `REQUIRES_REFRESHED_SPLIT`.

### NO Side

Prior Phase64 evidence flagged NO-side weakness as session-dependent and path-truth evidence as sparse. The current target/control comparison shows the target losing while outside controls are net positive, but it does not isolate YES/NO side counts.

Read: NO-side weakness remains `UNRESOLVED_FOR_THIS_REVIEW`. Do not promote or invalidate a side-specific rule from this packet alone.

### 02h

Prior evidence identifies `02h` as the clearest hostile negative control, including `0 TP / 13 SL` in the `0.50-0.70` control bucket and `8 / 8 SL` in the 2026-05-23 full-day regime audit.

Read: `02h` remains a hostile-session candidate, but the new outside-control aggregate is positive. Therefore `02h` should remain a specific negative control, not the whole outside-control baseline.

### Outside Controls

The outside-control aggregate is now sufficient to compare against the current target packet at the control-count level: `20` trades, `9 TP / 11 SL`, `45.0% WR`, PnL `+0.026830`.

Read: outside controls currently outperform the target on both WR and PnL.

## Verdict

Classification: `PARTIALLY_INVALIDATED`.

The current `09h10h` target slice fails versus outside controls. This partially invalidates the active 09h10h outperform-control claim because the target is negative while controls are positive.

This is not a full `INVALIDATED` verdict because the target slice is still only `3` trades, below the collection-plan minimum of `20` matched/path-truth-backed 09h10h trades and `7` completed dates. It also lacks refreshed BTC, side, lifecycle, price-bucket, regime, and executable-authority splits.

## Recommendation

Keep `CM-20260525-CA5703` in `REVIEWING`.

Recommended status: `NO_PROMOTION_CONTINUE_REVIEW`.

Do not promote `09h10h` as an edge. Treat the current target/control comparison as adverse evidence against the current edge claim. Continue collection until the required control-review gates are met:

- at least `20` matched/path-truth-backed `09h10h` trades
- at least `20` matched outside-control trades with source lineage retained
- at least `7` completed dates
- refreshed BTC/ETH split
- refreshed YES/NO or NO-side split
- refreshed lifecycle split
- refreshed price-bucket and regime split
- executable PnL authority remains blocked unless separately approved

## Promotion Status

| item | status |
|---|---|
| Edge promotion | `BLOCKED` |
| Truth promotion | `BLOCKED` |
| Runtime promotion | `BLOCKED` |
| Contradiction resolution | `BLOCKED` |
| Operator review required | `true` |

Promotion blockers:

- current target underperforms controls
- target sample is only `3` trades
- refreshed BTC/NO/lifecycle/regime splits are missing
- executable PnL remains blocked
- runtime truth and MOS authority remain unavailable
- operator review is required before any terminal contradiction decision

## Contradiction Update

Update read: `CM-20260525-CA5703` remains `REVIEWING`, with the active edge claim moved from merely `WEAKENED` to `PARTIALLY_INVALIDATED` under the current control comparison.

The contradiction should not be resolved. The latest comparison says:

- `09h10h` does not currently outperform controls.
- Outside controls outperform the target on WR and PnL.
- The broader session-edge hypothesis is not fully invalidated because the target sample is still below minimum review thresholds.
- No promotion, runtime mutation, replay, implementation, live trading, or automatic resolution is authorized.

## Evidence Links

- Contradiction memory: `obsidian_quant_research_os/76_CONTRADICTION_MEMORY/REVIEWING/CM-20260525-CA5703.md`
- Early gate review: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/CM-20260525-CA5703_EARLY_RESEARCH_GATE_REVIEW.md`
- Requirement review: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/CM-20260525-CA5703_REQUIREMENT_REVIEW.md`
- Collection plan: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/CM-20260525-CA5703_COLLECTION_PLAN.md`
- Progress tracker: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/CM-20260525-CA5703_PROGRESS_TRACKER.md`
- Prior 09h10h persistence evidence: `obsidian_quant_research_os/06_MICROSTRUCTURE/session_regime_09h10h_persistence.md`
- Prior regime audit: `obsidian_quant_research_os/06_MICROSTRUCTURE/full_day_regime_audit_2026_05_23.md`
- Phase64 mapping: `docs/phase64_runtime_mapping/PHASE64A_RUNTIME_MAPPING.md`
- Audit-derived evidence policy: `docs/phase64_runtime_mapping/AUDIT_DERIVED_EVIDENCE_POLICY.md`

## Safety

Docs-only review. No code change, replay, runtime read, runtime mutation, bot run, trading change, truth promotion, contradiction resolution, or implementation authority.
