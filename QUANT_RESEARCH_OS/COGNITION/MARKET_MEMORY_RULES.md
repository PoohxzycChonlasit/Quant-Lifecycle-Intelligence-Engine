# MARKET_MEMORY_RULES — Market Memory and Recurring Condition Rules

**Layer:** Phase 3 Governance / Cognition
**Created:** 2026-05-18
**Authority Level:** Research governance only. No runtime authority.

---

## Purpose

Define the rules for recording, maintaining, and using market memory — the accumulated record of recurring market conditions, regime patterns, and observed market microstructure behaviors. Market memory is a long-term research asset; it must be evidence-grounded, conservatively stated, and never directly fed back into runtime trading logic.

## Scope

The Obsidian vault folder `07_MARKET_MEMORY/` and any market condition notes within the research layer. This covers Polymarket prediction market conditions, not general financial markets.

## Rules

### What Belongs in Market Memory

1. **Recurring market conditions with replay evidence.** A condition observed in a single session is a HYPOTHESIS. A condition observed across multiple independent sessions is a candidate for market memory.
2. **Regime patterns with supporting evidence.** Regime classifications (VOLATILE, TRENDING, etc.) derived from `polymarket/regime_diagnostics.py` outputs, validated by replay logs.
3. **Late-window behaviors.** Patterns observed near market close or event resolution time, with session-dated evidence.
4. **Orderbook degradation patterns.** Evidence from `06_MICROSTRUCTURE/` that shows recurring orderbook thinning, spread widening, or liquidity withdrawal patterns.
5. **No-entry pattern clusters.** Recurring conditions that cause no-entry outcomes, derived from `tools/no_entry_analyzer.py` outputs.

### What Does NOT Belong in Market Memory

6. **Single-session observations.** One session is not a pattern.
7. **Fabricated or inferred market dynamics.** All market memory must cite primary or secondary evidence from replay logs or backtest results.
8. **Live signal states.** Current real-time market state is not market memory — it is live observation. Market memory is historical and replay-grounded.
9. **Strategy recommendations.** Market memory describes what markets do, not what the trading system should do in response.

### Evidence Requirements for Market Memory

10. **Minimum evidence threshold: 3 independent sessions or 2 backtest windows showing the same pattern.**
    - This threshold is `NEEDS_EVIDENCE` for formal validation — it is a conservative starting point.
    - Label as SUPPORTED_HYPOTHESIS until the threshold is met and operator-reviewed.
11. **Each market memory note must cite its evidence sessions.** Format: `Evidence: session-YYYY-MM-DD, session-YYYY-MM-DD; backtest window YYYY-MM-DD to YYYY-MM-DD`.
12. **Contradicted market memory must be updated via [[CONTRADICTION_RULES]].** If new evidence contradicts a market memory claim, file a contradiction record before revising.

### Market Memory and Runtime Separation

13. **Market memory must not be used as direct input to runtime strategy.** Research findings must be reviewed by the operator and translated into explicit strategy changes — they are not automatically consumed by the trading system.
14. **No feedback loop from market memory to runtime.** Market memory lives in the Obsidian vault and in this governance layer; the runtime does not read from these paths.
15. **A market memory insight that suggests a strategy change must be escalated via [[OPERATOR_WORKFLOW]].** The operator approves strategy changes; agents do not implement them autonomously.

### Market Memory Freshness

16. **Market memory notes older than 60 days should be reviewed for currency.** Prediction market microstructure can change. Flag notes as `REVIEW_NEEDED` after 60 days.
17. **Major platform changes (e.g., Polymarket liquidity provider changes, fee structure changes) may invalidate existing market memory.** Mark affected notes as `NEEDS_REVALIDATION` when such changes are observed.
18. **Market memory is not guaranteed stable.** Always qualify market memory claims with the time window of evidence.

### Market Memory Note Format

Each market memory note should follow this structure:

```markdown
# MARKET_MEMORY: <condition name>

**Created:** YYYY-MM-DD
**Last Reviewed:** YYYY-MM-DD
**Status:** HYPOTHESIS | SUPPORTED_HYPOTHESIS | VALIDATED
**Evidence Sessions:** <list>

## Condition Description
<Conservative description of the observed pattern>

## Evidence
<Citations from replay sessions or backtest windows>

## Regime Context
<Which regime(s) this condition appears in, if known>

## Uncertainty
<What is not yet known; what would strengthen or weaken this memory>

## Related Links
[[...]]
```

## Inputs

- Replay analysis outputs from `tools/replay_analyzer.py`, `tools/no_entry_analyzer.py`, `tools/session_runtime_evaluator.py`
- Regime classification outputs from `regime_diagnostics.py` (via replay, not live runtime)
- Backtest results from `backtest_results/polymarket_5m/`
- Research session notes from `04_REPLAY/` and `06_MICROSTRUCTURE/`

## Outputs

- Market memory notes in `07_MARKET_MEMORY/` in the Obsidian vault
- Evidence-grounded pattern library for operator-reviewed strategy consideration
- Freshness flags (`REVIEW_NEEDED`, `NEEDS_REVALIDATION`) for aging notes

## Failure Modes

| Failure | Consequence | Mitigation |
|---------|-------------|------------|
| Single-session observation filed as market memory | False pattern belief; over-fitting to noise | Enforce minimum 3-session threshold |
| Market memory directly fed into runtime | Unreviewed pattern changes trading behavior | Enforce no-feedback-loop rule; operator gate required |
| Stale market memory used as current | Outdated patterns drive wrong research | Flag notes >60 days; require re-validation |
| Market memory contradicts validated fact without record | Conflicting beliefs coexist | File contradiction record per [[CONTRADICTION_RULES]] |
| Strategy recommendation embedded in market memory | Blurs evidence vs. recommendation boundary | Market memory describes patterns only, not actions |

## Related Links

- [[KNOWLEDGE_BASE_RULES]]
- [[EVIDENCE_PROMOTION_RULES]]
- [[CONTRADICTION_RULES]]
- [[RESEARCH_STATE_RULES]]
- [[RESEARCH_DOCTRINE]]
- [[MASTER_QUANT_OS_INDEX]]

## Next Action

Review [[AGENT_EXECUTION_RULES]] to understand how agents should start up, shut down, and scope their work when conducting market memory research tasks.
