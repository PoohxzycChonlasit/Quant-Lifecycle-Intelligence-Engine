# CM-20260525-CA5703 EARLY_RESEARCH_GATE Review

## Status

- contradiction_id: `CM-20260525-CA5703`
- conflict_type: `SESSION_EDGE`
- prior_state: `REVIEWING`
- current_state: `REVIEWING`
- review_classification: `PARTIALLY_INVALIDATED_EDGE_CLAIM`
- recommendation: keep in `REVIEWING`
- operator_required: `true`
- no_truth_promotion: `true`
- auto_resolution: `false`

## Contradiction Summary

Claim A says the `09h10h` session shows positive asymmetry. Claim B says outside-session behavior is structurally weak. Earlier evidence supported 09h10h as a session-edge candidate, while new EARLY_RESEARCH_GATE evidence weakens the current edge claim.

The contradiction should not be resolved yet. The new evidence damages the positive edge claim, but it does not fully invalidate the broader hypothesis because the new 09h10h completed-gate sample is only 3 trades.

## Old Evidence

| evidence | read |
|---|---|
| `session_regime_09h10h_persistence.md` | 09h10h showed 12 trades, 8 TP, 4 SL, 66.7% TP rate, and positive mean PnL versus weaker other-hour behavior. |
| `session_09h10h_structural_edge.md` | 09h10h was described as a session-conditioned lifecycle exception where ACTIVE survived better inside 09h10h. |

## New Evidence

| evidence | read |
|---|---|
| `early_research_gate_review.md` | 09h10h completed-gate slice: 3 trades, 0 TP, 3 SL, 0.0% win rate, PnL -0.035710, classification `WEAKENED`. |
| `new_day_runtime_gate_audit.md` | 09h10h is not supported by the 2026-05-24 to 2026-05-26 slice; confidence reduced, candidate remains insufficient. |

## Review Determination

| option | decision | reason |
|---|---|---|
| still reviewing | YES | More completed-date evidence is needed before resolution. |
| partially invalidated | YES | The current positive edge claim is weakened by 0 TP / 3 SL in the early gate slice. |
| invalidated | NO | The sample is too small to kill the broader session-edge hypothesis outright. |

## Contradiction Links

- Contradiction memory: `obsidian_quant_research_os/76_CONTRADICTION_MEMORY/REVIEWING/CM-20260525-CA5703.md`
- Requirement review: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/CM-20260525-CA5703_REQUIREMENT_REVIEW.md`
- Session edge review policy: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/SESSION_EDGE_REVIEW_POLICY.md`
- Resolution criteria: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/RESOLUTION_CRITERIA.md`
- Session edge dashboard flow: `obsidian_quant_research_os/85_SESSION_EDGE_DASHBOARD/REVIEW_FLOW.md`

## Evidence Links

- Old evidence: `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1\docs\research\session_regime_09h10h_persistence.md`
- Old evidence: `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1\docs\research\session_09h10h_structural_edge.md`
- New evidence: `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1\docs\research\early_research_gate_review.md`
- New evidence: `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1\docs\research\new_day_runtime_gate_audit.md`

## Recommendation

Keep `CM-20260525-CA5703` in `REVIEWING`. Downgrade the 09h10h positive edge claim to review-only and weakened. Do not mark the contradiction resolved or invalidated until more completed-date evidence confirms whether degradation persists.

Requirement review update: `CM-20260525-CA5703_REQUIREMENT_REVIEW.md` classifies the current evidence as `CONTINUE_REVIEW_AND_COLLECT_MORE`, with the current positive PnL asymmetry requirement failed, executable/runtime-linked requirements blocked, and most structural splits partial.

## Operator Action

Review next completed-date evidence for:

- 09h10h sample size growth
- TP/SL recovery or continued degradation
- BTC vs ETH split
- OPENING vs ACTIVE split
- path truth continuity
- executable PnL authority status

No implementation, runtime mutation, replay, live trading, truth promotion, or automatic contradiction resolution is authorized.
