# CM-20260525-CA5703 Collection Plan

## Status

- contradiction_id: `CM-20260525-CA5703`
- state: `REVIEWING`
- class: `PARTIALLY_INVALIDATED_EDGE_CLAIM`
- current adverse evidence: `09h10h`, `3 trades`, `0 TP`, `3 SL`, `PnL -0.035710`
- failed requirement: `09h10h positive PnL asymmetry`
- recommendation: `CONTINUE_REVIEW_AND_COLLECT_MORE`
- no_truth_promotion: `true`
- no_runtime_mutation: `true`

## Missing Evidence

| evidence | class | why_missing | operator_action |
|---|---|---|---|
| Larger 09h10h sample | REQUIRED | Current fresh slice is only 3 trades. | Continue review until minimum sample target is met. |
| Outside-session comparison | REQUIRED | Need matched outside-session baseline for same completed-date horizon. | Compare 09h10h to non-09h10h rows. |
| Additional completed dates | REQUIRED | Current gate is 3 completed dates; degradation may be small-sample. | Add more completed-date reviews before resolution. |
| BTC vs ETH split | REQUIRED | Asset split is not resolved by current slice. | Track each asset separately. |
| OPENING vs ACTIVE split | REQUIRED | Lifecycle split was central to original edge claim. | Track lifecycle separately. |
| Price bucket split | REQUIRED | Original edge depended on mid-price behavior. | Require price bucket tagging. |
| Regime split | REQUIRED | Current review lacks regime tags. | Require regime-tagged evidence. |
| Loss clustering persistence | REQUIRED | 0 TP / 3 SL may be cluster or durable degradation. | Track consecutive SL and drawdown across dates. |
| Path truth continuity | REQUIRED | Evidence must remain path-truth backed. | Preserve source lineage and path truth status. |
| Executable PnL authority | BLOCKED | Executable PnL remains blocked. | Do not use for resolution until authority exists. |
| Runtime truth authority | BLOCKED | Runtime truth remains unavailable for this review. | Keep blocked. |
| MOS authority | BLOCKED | Minimum executable size authority is unknown. | Keep blocked. |

## Collection Targets

| target | class | minimum_target | review_use |
|---|---|---|---|
| 09h10h total sample | REQUIRED | At least 20 09h10h matched/path-truth-backed trades | Resolve whether current degradation persists. |
| Completed dates | REQUIRED | At least 7 completed dates | Separate date artifact from durable session behavior. |
| Outside-session matched sample | REQUIRED | At least 20 outside-session comparable trades | Test session contrast. |
| BTC inside 09h10h | REQUIRED | At least 8 BTC 09h10h trades | Check whether prior BTC survival persists. |
| ETH inside 09h10h | REQUIRED | At least 8 ETH 09h10h trades | Check whether ETH remains mixed or degrades. |
| ACTIVE inside 09h10h | REQUIRED | At least 10 ACTIVE 09h10h trades | Test original lifecycle exception claim. |
| ACTIVE outside 09h10h | REQUIRED | At least 10 ACTIVE outside-session trades | Test outside-session structural weakness. |
| OPENING inside 09h10h | OPTIONAL | At least 10 OPENING 09h10h trades | Useful for split quality, not sufficient alone. |
| Price bucket 0.50-0.70 | REQUIRED | At least 15 09h10h trades in bucket | Test original mid-price edge context. |
| Regime labels | REQUIRED | Regime tag on all reviewed rows | Required before resolution. |

## Collection Metrics

| metric | class | required_observation |
|---|---|---|
| 09h10h sample count | REQUIRED | Count by completed date. |
| outside-session sample count | REQUIRED | Comparable count by completed date. |
| signal PnL | REQUIRED | PnL by session, asset, lifecycle, price bucket, and regime. |
| executable PnL | BLOCKED | Remains unavailable until executable authority exists. |
| dust-zone ratio | OPTIONAL | Track if available; not enough to resolve alone. |
| loss cluster count | REQUIRED | Consecutive SL count and drawdown concentration. |
| BTC/ETH split | REQUIRED | Separate TP/SL and PnL by asset. |
| lifecycle phase split | REQUIRED | Separate OPENING and ACTIVE behavior. |
| price bucket split | REQUIRED | Especially 0.50-0.70. |
| regime split | REQUIRED | Require regime tag before resolution. |

## Review Triggers

| trigger | action |
|---|---|
| 09h10h reaches 20 matched/path-truth-backed trades | Re-run requirement review. |
| 7 completed dates available | Re-run contradiction review. |
| 09h10h returns to positive PnL with durable TP/SL advantage | Continue review; do not promote without operator decision. |
| 09h10h remains negative across additional completed dates | Consider invalidation review. |
| ACTIVE inside 09h10h stops outperforming ACTIVE outside | Consider invalidation review for lifecycle exception claim. |
| executable/runtime/MOS authority becomes available | Open separate authority review; no auto-resolution. |

## Invalidation Triggers

| trigger | class | implication |
|---|---|---|
| 09h10h remains net negative after 20 matched trades | REQUIRED | Strong invalidation candidate for positive edge claim. |
| 09h10h shows no TP advantage versus outside-session sample | REQUIRED | Weakens SESSION_EDGE structure. |
| ACTIVE inside 09h10h is not better than ACTIVE outside | REQUIRED | Invalidates lifecycle-exception component. |
| BTC and ETH both degrade inside 09h10h | REQUIRED | Weakens cross-asset support. |
| Price bucket 0.50-0.70 fails inside 09h10h | REQUIRED | Weakens original structural bucket claim. |
| Regime split shows edge isolated to one stale/obsolete regime | REQUIRED | Treat as regime artifact, not durable edge. |

## Promotion Blockers

- `EXECUTABLE_PNL_BLOCKED`
- `PATH_JOIN_0_77`
- `MOS_UNKNOWN`
- `RUNTIME_TRUTH_UNKNOWN`
- current `09h10h positive PnL asymmetry` failure
- small sample: `3 trades`
- no current executable authority
- no truth promotion authorized

## Expected Checkpoints

| checkpoint | condition | expected_decision |
|---|---|---|
| checkpoint_1 | Next completed date with 09h10h rows | Update review note only. |
| checkpoint_2 | 09h10h reaches 10 fresh path-truth-backed trades | Reassess partial invalidation. |
| checkpoint_3 | 09h10h reaches 20 matched trades | Decide whether invalidation review is warranted. |
| checkpoint_4 | 7 completed dates available | Review contradiction state. |
| checkpoint_5 | Executable/runtime/MOS authority changes | Separate authority review, no auto-promotion. |

## Review Path

Continue review. Collect more path-truth-backed completed-date evidence. If adverse 09h10h behavior persists at minimum targets, move to operator invalidation review. If 09h10h recovers, keep the contradiction reviewing until outside-session, lifecycle, asset, price-bucket, regime, and authority blockers are addressed.

## Evidence Links

- Progress tracker: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/CM-20260525-CA5703_PROGRESS_TRACKER.md`
- Requirement review: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/CM-20260525-CA5703_REQUIREMENT_REVIEW.md`
- Early gate review: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/CM-20260525-CA5703_EARLY_RESEARCH_GATE_REVIEW.md`
- Contradiction memory: `obsidian_quant_research_os/76_CONTRADICTION_MEMORY/REVIEWING/CM-20260525-CA5703.md`
- New evidence: `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1\docs\research\early_research_gate_review.md`
- New evidence: `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1\docs\research\new_day_runtime_gate_audit.md`

## Safety

No runtime mutation, code change, replay, live trading, truth promotion, implementation, or automatic resolution is authorized.

Progress tracking update: `CM-20260525-CA5703_PROGRESS_TRACKER.md` records current progress as `3 / 7` completed dates, `3 / 20` 09h10h trades, tracker state `COLLECTING`, and review readiness `NOT_READY`.
