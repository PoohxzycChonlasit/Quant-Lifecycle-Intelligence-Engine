# Models

## Purpose

Track model-related concepts, probability components, and research model candidates without treating them as validated edge.

## Evidence / Source

- `PROJECT_DISCOVERY_REPORT.md` references probability, expected value, regime diagnostics, Markov analysis, and Markov backtest modules.

## Confidence

Low to medium. Module existence is supported by discovery; model performance and edge are `NEEDS_EVIDENCE`.

## Uncertainty

- No model claim is validated in this note.
- No performance conclusion should be inferred from module names alone.
- Any edge claim requires replay evidence and operator review.

## Related Links

- [[MASTER_QUANT_OS_INDEX]]
- [[QUANT_OS_COMPACT_STATE]]
- [[FACTS]]
- [[HYPOTHESES]]
- [[NON_EDGE]]
- [[PLAYBOOK]]

## Supported Structural Observations

- Discovery found `polymarket/probability_model.py`.
- Discovery found `polymarket/expected_value.py`.
- Discovery found `polymarket/regime_diagnostics.py`.
- Discovery found `research/markov_analysis.py`.
- Discovery found `research/markov_backtest.py`.

## Candidate Research Areas

- Probability model calibration: HYPOTHESIS, `NEEDS_EVIDENCE`.
- Expected value field coverage: HYPOTHESIS, `NEEDS_EVIDENCE`.
- Regime diagnostics utility: HYPOTHESIS, `NEEDS_EVIDENCE`.
- Markov transition research: HYPOTHESIS, `NEEDS_EVIDENCE`.

## Next Action

Create individual model notes only after replay reports or reviewed docs provide evidence.
