# Research State

## Current Research Phase

- weak-signal replay collection

## Evidence Maturity Status

- FACT: 0
- FACT_CANDIDATE: 0
- REPLAY_VALIDATED: 0
- WEAK_SIGNAL: 13
- OOS needed: 0

## Strongest Current Claims

- WEAK_SIGNAL: Hermes can help preserve research state without affecting runtime. Evidence needed after Hermes scaffold and dry runs exist.
- WEAK_SIGNAL: Lifecycle coordination may improve research clarity. Evidence needed from lifecycle reports and reviewed documentation.
- WEAK_SIGNAL: Expected value field coverage: HYPOTHESIS, `NEEDS_EVIDENCE`.
- WEAK_SIGNAL: Markov research may provide useful market memory signals. Evidence needed from `research/markov_analysis.py`, `research/markov_backtest.py`, and replay results.
- WEAK_SIGNAL: Markov transition research: HYPOTHESIS, `NEEDS_EVIDENCE`.

## Weak Signals

- Count: 13

## Claims Needing Replay

- Hermes can help preserve research state without affecting runtime. Evidence needed after Hermes scaffold and dry runs exist.
- Lifecycle coordination may improve research clarity. Evidence needed from lifecycle reports and reviewed documentation.
- Expected value field coverage: HYPOTHESIS, `NEEDS_EVIDENCE`.
- Markov research may provide useful market memory signals. Evidence needed from `research/markov_analysis.py`, `research/markov_backtest.py`, and replay results.
- Markov transition research: HYPOTHESIS, `NEEDS_EVIDENCE`.
- Probability model calibration: HYPOTHESIS, `NEEDS_EVIDENCE`.
- Regime diagnostics utility: HYPOTHESIS, `NEEDS_EVIDENCE`.
- Generated logs are evidence sources, but they must be analyzed before claims are promoted.
- Module existence is not evidence of edge.
- Live-path existence is not evidence of live readiness.
- No-entry analysis may reveal repeated admission or liquidity blockers. Evidence needed from `tools/no_entry_analyzer.py` outputs.
- A replay tool existing is not evidence that a replay conclusion is valid.
- Observability-first paper data may be sufficient to identify bottlenecks before strategy changes. Evidence needed from replay and session reports.

## Claims Needing OOS

- Count: 0

## Active Blockers

- FACT=0: no claim can be treated as fact.
- Weak signals need replay evidence before promotion.
- No replay-validated claims available.
- No fact candidates ready for operator review.

## Dead/Non-Edge Paths

- NEEDS_VALIDATION: Module existence is not evidence of edge.
- NEEDS_VALIDATION: A replay tool existing is not evidence that a replay conclusion is valid.
- NEEDS_VALIDATION: Generated logs are evidence sources, but they must be analyzed before claims are promoted.
- NEEDS_VALIDATION: Live-path existence is not evidence of live readiness.

## Research Maturity Score

- 15/100

## Next Best Research Actions

1. Collect replay evidence for the 13 weak signals before any promotion.
2. Run bounded replay analysis on the highest-value weak signals; keep outputs research-only.
3. Do not edit FACTS.md; wait for replay/OOS evidence and operator review.
4. Review semantic coverage gaps without broad vault scans.
5. Preserve uncertainty labels in all downstream reports.

## Evidence / Source

- Evidence Promotion reports.
- Semantic entity registry and semantic health.
- Knowledge files and memory health.
- Compact state.

## Safety Status

- Runtime behavior changed: No.
- Live behavior changed: No.
- Model called: No.
- Broad vault scan: No.
- FACT=0 is stated clearly when no facts exist.

## Generated

- 2026-05-25 12:55:55
