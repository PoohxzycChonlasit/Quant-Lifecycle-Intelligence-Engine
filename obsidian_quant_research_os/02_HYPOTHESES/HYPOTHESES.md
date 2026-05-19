# Hypotheses

## Purpose

Track candidate explanations and research questions without treating them as facts.

## Evidence / Source

- `PROJECT_DISCOVERY_REPORT.md`

## Confidence

Low. Items here are hypotheses unless explicitly promoted through evidence.

## Uncertainty

- Every item in this starter note remains unvalidated.
- Hypotheses must not be used as runtime instructions.

## Related Links

- [[MASTER_QUANT_OS_INDEX]]
- [[QUANT_OS_COMPACT_STATE]]
- [[FACTS]]
- [[NON_EDGE]]
- [[PLAYBOOK]]
- [[MODELS]]
- [[OPERATOR_DASHBOARD]]

## Candidate Hypotheses

- HYPOTHESIS: Observability-first paper data may be sufficient to identify bottlenecks before strategy changes. Evidence needed from replay and session reports.
- HYPOTHESIS: No-entry analysis may reveal repeated admission or liquidity blockers. Evidence needed from `tools/no_entry_analyzer.py` outputs.
- HYPOTHESIS: Lifecycle coordination may improve research clarity. Evidence needed from lifecycle reports and reviewed documentation.
- HYPOTHESIS: Markov research may provide useful market memory signals. Evidence needed from `research/markov_analysis.py`, `research/markov_backtest.py`, and replay results.
- HYPOTHESIS: Hermes can help preserve research state without affecting runtime. Evidence needed after Hermes scaffold and dry runs exist.
  - **Update 2026-05-19**: Confirmed operational. Hermes Phase 4–25A shows research state preservation, governed dashboard, Telegram notification, and vault knowledge consolidation — all without any runtime modification. Promote to FACT_CANDIDATE pending operator approval. See [[HERMES_EVOLUTION_MAP]].

## Next Action

Convert a hypothesis to a dedicated note only when there is evidence to link and a clear validation method.
