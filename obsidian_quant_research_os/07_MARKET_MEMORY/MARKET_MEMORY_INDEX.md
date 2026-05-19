# Market Memory Index

## Purpose

Track research on regime-aware market behavior, Markov transition signals,
probability model calibration, and recurring market conditions for the
Polymarket 5M BTC/ETH system.

## Evidence / Source

- `02_HYPOTHESES/HYPOTHESES.md`
- `11_EVIDENCE_PROMOTION/weak_signals.md`
- `CURRENT_PROJECT_STATUS.md` (Polymarket engine)
- `QUANT_REGIME_PROBABILITY_ENGINE.md` (Polymarket engine)

## Confidence

Low. All items below are WEAK_SIGNAL or HYPOTHESIS without replay validation.

## Uncertainty

- Markov analysis exists as a module but outputs have not been integrated into
  replay evidence with current JSONL schema.
- Regime classification fields are observable in paper sessions but untested against
  edge/profitability hypotheses.
- No OOS validation of any regime or probability model claims.

## Related Links

- [[HYPOTHESES]]
- [[LIFECYCLE_INTELLIGENCE]]
- [[MARKET_MICROSTRUCTURE_INDEX]]
- [[FACTS]]
- [[NON_EDGE]]
- [[QUANT_OS_COMPACT_STATE]]

---

## Active Hypotheses

### Markov Signals (WEAK_SIGNAL)

- WEAK_SIGNAL: Markov research may provide useful market memory signals.
  Source: `02_HYPOTHESES/HYPOTHESES.md`.
  Evidence needed: `research/markov_analysis.py`, `research/markov_backtest.py` outputs
  linked to replay results.
  Current stage: `NEEDS_REPLAY_EVIDENCE`.

- WEAK_SIGNAL: Markov transition research — hypothesis, NEEDS_EVIDENCE.
  Source: `90_MASTER_INDEX/MODELS.md`.

### Probability Model (WEAK_SIGNAL)

- WEAK_SIGNAL: Probability model calibration — hypothesis, NEEDS_EVIDENCE.
  Source: `90_MASTER_INDEX/MODELS.md`.

- WEAK_SIGNAL: Regime diagnostics utility — hypothesis, NEEDS_EVIDENCE.
  Source: `90_MASTER_INDEX/MODELS.md`.

---

## Known Regime Infrastructure

From `CURRENT_PROJECT_STATUS.md`:

| Component | Status |
|---|---|
| Regime classification module | Exists in runtime |
| Probability scoring module | Exists in runtime |
| `market_regime` field in JSONL | Partially visible (PROXY/WEAK confidence) |
| Markov analysis module | `research/markov_analysis.py` exists |
| Markov backtest module | `research/markov_backtest.py` exists |
| Regime × spread matrix | Not yet built |
| Regime-specific reload/unload evidence | Not yet collected |

---

## Replay Evidence for Regime (from latest_research_state.md)

- `avg_ev_lifecycle_visibility_score=0.0` — EV fields not observable in replay.
- `dominant_ev_trace_break_phase=NO_EV_VISIBLE`.
- Market regime at candidate is NOT currently extractable from replay because EV/probability
  fields are absent in 892/961 candidates.
- Regime-specific research requires DIRECT or STRONG identity candidates first.

---

## Research Roadmap (Advisory Only)

**Phase 1 (current):**
- Collect regime + probability field observations from safe paper sessions.
- Do not treat paper observations as edge confirmation.

**Phase 2 (after Phase 1 evidence):**
- Inventory replay research: MFE/MAE, reload/unload opportunity, regime-specific tradeability.
- Keep all outputs offline-only.

**Phase 3 (requires Phase 2 evidence):**
- Bounded multi-price inventory design with max inventory cap, max risk cap, stop loss,
  forced exit, no martingale, no unlimited averaging down.

**Phase 4 (requires Phase 3 evidence):**
- Future continuous probabilistic inventory trading only after paper evidence supports it.

---

## Current Blockers for Regime Research

- EV/probability/fair-value fields not serialized to JSONL in observable way.
- `candidate_trace_id` missing — cannot link regime observation to execution outcomes.
- Market memory requires more paper session data before pattern extraction.

---

## Timestamp

Added: 2026-05-19 (Phase 25A knowledge consolidation)
