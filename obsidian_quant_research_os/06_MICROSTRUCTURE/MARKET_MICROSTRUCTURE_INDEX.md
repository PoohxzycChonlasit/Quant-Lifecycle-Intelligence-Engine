# Market Microstructure Index

## Purpose

Track research findings on spread behavior, liquidity readiness, orderbook recovery,
admission timing, and fill feasibility for the Polymarket 5M BTC/ETH system.

## Evidence / Source

- `MARKET_MICROSTRUCTURE_RESEARCH_PLAN.md` (Polymarket engine)
- `CURRENT_PROJECT_STATUS.md` (updated 2026-05-15)
- `runtime/research_state/latest_research_state.md`
- `04_REPLAY/REPLAY_EVIDENCE_CLASSIFICATION.md`

## Confidence

Low-medium. Observability findings are real. Performance/edge claims require further evidence.

## Uncertainty

- Spread, liquidity, and orderbook metrics are from paper sessions only.
- No live execution evidence.
- Microstructure thresholds have not been evaluated for optimality.

## Related Links

- [[LIFECYCLE_INTELLIGENCE]]
- [[REPLAY_EVIDENCE_CLASSIFICATION]]
- [[HYPOTHESES]]
- [[NON_EDGE]]
- [[MARKET_MEMORY_INDEX]]
- [[QUANT_OS_COMPACT_STATE]]

---

## Microstructure Research Areas

From `MARKET_MICROSTRUCTURE_RESEARCH_PLAN.md`:

| Area | Status |
|---|---|
| Spread normalization timing | Research planned |
| Spread compression velocity | Research planned |
| Empty-book / transient orderbook recovery | Partially observable in replay |
| Liquidity readiness by regime | Research planned |
| Candidate timing before cutoff | WEAK_SIGNAL from no-entry evidence |
| Adverse selection risk | Research planned |
| Fill feasibility (micro bankroll) | Research planned |
| SIDEWAY vs TREND spread behavior | Research planned |
| NORMAL_VOL vs EXTREME_VOL spread behavior | Research planned |

---

## Known Findings (WEAK_SIGNAL)

### Orderbook Availability

- WEAK_SIGNAL: Orderbook was healthy in scoped run `20260515T143223Z` (unavailable/stale=0).
- Orderbook is now readable in paper mode (`BID`, `ASK`, `SPREAD` visible in terminal).
- Orderbook reads retry temporary empty responses and reject stale books >3 seconds old.
- `no_orderbook` blocker was fixed on 2026-05-07. Monitor for regression.

### No-Entry — Microstructure Share

- Pre-risk block cause from replay (2026-05-11 dataset):
  - `ORDERBOOK_NOT_READY=175/892` blocked candidates (19.6% microstructure share)
  - `SPREAD_NOT_EXECUTABLE=1/892` (0.1%)
  - `CUTOFF_OR_TIME_BLOCK=43/892` (4.8%)
- Microstructure is a secondary contributor to no-entry; EV/identity gaps dominate.

### Candidate Timing Compression

- Primary no-entry blocker (2026-05-15 scoped run): `cutoff` / `time_unsafe`.
- This suggests timing compression is a significant gating factor at current risk thresholds.
- Does NOT authorize cutoff loosening without further evidence.

### Liquidity State

- From JSONL observability: `liquidity_state` field is missing from 582/961 decision_log events.
- Liquidity state is present in market_snapshots producer for the recent dataset.

---

## Admitted Research Gaps

- No spread compression velocity measurement in current evidence.
- No regime × spread matrix constructed.
- No fill feasibility analysis for micro bankroll sizing.
- No adverse selection estimates.

---

## Forbidden Actions

Per `MARKET_MICROSTRUCTURE_RESEARCH_PLAN.md`:

- Do NOT loosen spread filters.
- Do NOT loosen cutoff.
- Do NOT change EV or confidence thresholds.
- Do NOT change risk sizing.
- Do NOT change execution behavior.
- Do NOT add adaptive runtime policy without separate approved phase.

---

## Next Safe Research Actions

1. Collect spread compression velocity from paper session JSONL (`market_snapshots` producer).
2. Build regime × spread matrix from existing replay evidence.
3. Analyze candidate timing relative to cutoff across multiple sessions.
4. Do not propose threshold changes before evidence review.

---

## Timestamp

Added: 2026-05-19 (Phase 25A knowledge consolidation)
