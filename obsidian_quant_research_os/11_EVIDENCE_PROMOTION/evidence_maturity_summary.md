# Evidence Maturity Summary

## Purpose

Deterministic evidence maturity report for research-memory claims.

## Evidence / Source

- Fixed Hermes evidence-promotion candidate sources only.
- No model call, no broad vault scan, no runtime access.

## Safety

- `FACTS.md` was not modified automatically.
- FACT requires replay, OOS, low contradiction, high confidence, and documented operator review.

## Claim Table

| claim | entity | stage | score | replay | oos | contradictions | confidence | next_validation_step | uncertainty | source_notes |
|---|---|---|---:|---|---|---:|---|---|---|---|
| Hermes can help preserve research state without affecting runtime. Evidence needed after Hermes scaffold and dry runs exist. | HERMES | WEAK_SIGNAL | 10 | False | False | 0 | low | Collect replay evidence before considering replay validation. | NEEDS_REPLAY_EVIDENCE | 02_HYPOTHESES\HYPOTHESES.md |
| Lifecycle coordination may improve research clarity. Evidence needed from lifecycle reports and reviewed documentation. | HYPOTHESES | WEAK_SIGNAL | 10 | False | False | 0 | low | Collect replay evidence before considering replay validation. | NEEDS_REPLAY_EVIDENCE | 02_HYPOTHESES\HYPOTHESES.md |
| Expected value field coverage: HYPOTHESIS, `NEEDS_EVIDENCE`. | MODELS | WEAK_SIGNAL | 10 | False | False | 0 | low | Collect replay evidence before considering replay validation. | NEEDS_REPLAY_EVIDENCE | 90_MASTER_INDEX\MODELS.md |
| Markov research may provide useful market memory signals. Evidence needed from `research/markov_analysis.py`, `research/markov_backtest.py`, and replay results. | MODELS | WEAK_SIGNAL | 10 | False | False | 0 | low | Collect replay evidence before considering replay validation. | NEEDS_REPLAY_EVIDENCE | 02_HYPOTHESES\HYPOTHESES.md |
| Markov transition research: HYPOTHESIS, `NEEDS_EVIDENCE`. | MODELS | WEAK_SIGNAL | 10 | False | False | 0 | low | Collect replay evidence before considering replay validation. | NEEDS_REPLAY_EVIDENCE | 90_MASTER_INDEX\MODELS.md |
| Probability model calibration: HYPOTHESIS, `NEEDS_EVIDENCE`. | MODELS | WEAK_SIGNAL | 10 | False | False | 0 | low | Collect replay evidence before considering replay validation. | NEEDS_REPLAY_EVIDENCE | 90_MASTER_INDEX\MODELS.md |
| Regime diagnostics utility: HYPOTHESIS, `NEEDS_EVIDENCE`. | MODELS | WEAK_SIGNAL | 10 | False | False | 0 | low | Collect replay evidence before considering replay validation. | NEEDS_REPLAY_EVIDENCE | 90_MASTER_INDEX\MODELS.md |
| Generated logs are evidence sources, but they must be analyzed before claims are promoted. | NEEDS_ENTITY_REVIEW | WEAK_SIGNAL | 10 | False | False | 0 | low | Collect replay evidence before considering replay validation. | NEEDS_REPLAY_EVIDENCE | 03_NON_EDGE\NON_EDGE.md |
| Module existence is not evidence of edge. | NEEDS_ENTITY_REVIEW | WEAK_SIGNAL | 10 | False | False | 0 | low | Collect replay evidence before considering replay validation. | NEEDS_REPLAY_EVIDENCE | 03_NON_EDGE\NON_EDGE.md |
| Live-path existence is not evidence of live readiness. | NON_EDGE | WEAK_SIGNAL | 10 | False | False | 0 | low | Collect replay evidence before considering replay validation. | NEEDS_REPLAY_EVIDENCE | 03_NON_EDGE\NON_EDGE.md |
| No-entry analysis may reveal repeated admission or liquidity blockers. Evidence needed from `tools/no_entry_analyzer.py` outputs. | NON_EDGE | WEAK_SIGNAL | 10 | False | False | 0 | low | Collect replay evidence before considering replay validation. | NEEDS_REPLAY_EVIDENCE | 02_HYPOTHESES\HYPOTHESES.md |
| A replay tool existing is not evidence that a replay conclusion is valid. | PLAYBOOK | WEAK_SIGNAL | 10 | False | False | 0 | low | Collect replay evidence before considering replay validation. | NEEDS_REPLAY_EVIDENCE | 03_NON_EDGE\NON_EDGE.md |
| Observability-first paper data may be sufficient to identify bottlenecks before strategy changes. Evidence needed from replay and session reports. | PLAYBOOK | WEAK_SIGNAL | 10 | False | False | 0 | low | Collect replay evidence before considering replay validation. | NEEDS_REPLAY_EVIDENCE | 02_HYPOTHESES\HYPOTHESES.md |

## Next Action

Review the table using evidence-promotion rules before any manual promotion.
