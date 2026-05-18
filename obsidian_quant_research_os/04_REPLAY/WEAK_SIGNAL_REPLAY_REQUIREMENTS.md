# Weak Signal Replay Requirements

## Weak Signal Replay Requirements

Each weak signal remains WEAK_SIGNAL until replay-backed evidence is attached and reviewed.

## WS-009 - NEEDS_ENTITY_REVIEW

- Claim: Module existence is not evidence of edge.
- Needed evidence type: Evidence separating module presence from validated edge
- Missing evidence: Replay evidence is missing; current claim remains WEAK_SIGNAL and cannot be promoted.
- Next safe command suggestion: No command executed. Operator-approved next step: review `replay_analyzer.py` help/usage and map it to the listed report files before any replay job.

## WS-010 - NON_EDGE

- Claim: Live-path existence is not evidence of live readiness.
- Needed evidence type: Readiness/preflight evidence showing live-path limitations
- Missing evidence: Replay evidence is missing; current claim remains WEAK_SIGNAL and cannot be promoted.
- Next safe command suggestion: No command executed. Operator-approved next step: review `market_readiness_admission_probe.py` help/usage and map it to the listed report files before any replay job.

## WS-012 - PLAYBOOK

- Claim: A replay tool existing is not evidence that a replay conclusion is valid.
- Needed evidence type: Reviewed replay report evidence, not tool existence
- Missing evidence: Replay evidence is missing; current claim remains WEAK_SIGNAL and cannot be promoted.
- Next safe command suggestion: No command executed. Operator-approved next step: review `replay_analyzer.py` help/usage and map it to the listed report files before any replay job.

## WS-011 - NON_EDGE

- Claim: No-entry analysis may reveal repeated admission or liquidity blockers. Evidence needed from `tools/no_entry_analyzer.py` outputs.
- Needed evidence type: No-entry and admission blocker evidence
- Missing evidence: Replay evidence is missing; current claim remains WEAK_SIGNAL and cannot be promoted.
- Next safe command suggestion: No command executed. Operator-approved next step: review `no_entry_analyzer.py` help/usage and map it to the listed report files before any replay job.

## WS-013 - PLAYBOOK

- Claim: Observability-first paper data may be sufficient to identify bottlenecks before strategy changes. Evidence needed from replay and session reports.
- Needed evidence type: Runtime report and data-quality evidence
- Missing evidence: Replay evidence is missing; current claim remains WEAK_SIGNAL and cannot be promoted.
- Next safe command suggestion: No command executed. Operator-approved next step: review `candidate_path_observability.py` help/usage and map it to the listed report files before any replay job.

## WS-003 - MODELS

- Claim: Expected value field coverage: HYPOTHESIS, `NEEDS_EVIDENCE`.
- Needed evidence type: EV field coverage replay evidence
- Missing evidence: Replay evidence is missing; current claim remains WEAK_SIGNAL and cannot be promoted.
- Next safe command suggestion: No command executed. Operator-approved next step: review `ev_field_coverage.py` help/usage and map it to the listed report files before any replay job.

## WS-006 - MODELS

- Claim: Probability model calibration: HYPOTHESIS, `NEEDS_EVIDENCE`.
- Needed evidence type: Probability calibration replay or report evidence
- Missing evidence: Replay evidence is missing; current claim remains WEAK_SIGNAL and cannot be promoted.
- Next safe command suggestion: No command executed. Operator-approved next step: review `probability_semantics_calibration_probe.py` help/usage and map it to the listed report files before any replay job.

## WS-007 - MODELS

- Claim: Regime diagnostics utility: HYPOTHESIS, `NEEDS_EVIDENCE`.
- Needed evidence type: Regime diagnostics replay evidence
- Missing evidence: Replay evidence is missing; current claim remains WEAK_SIGNAL and cannot be promoted.
- Next safe command suggestion: No command executed. Operator-approved next step: review `commitment_regime_replay.py` help/usage and map it to the listed report files before any replay job.

## WS-004 - MODELS

- Claim: Markov research may provide useful market memory signals. Evidence needed from `research/markov_analysis.py`, `research/markov_backtest.py`, and replay results.
- Needed evidence type: Markov/replay comparison with lifecycle truth linkage
- Missing evidence: Replay evidence is missing; current claim remains WEAK_SIGNAL and cannot be promoted.
- Next safe command suggestion: No command executed. Operator-approved next step: review `cross_run_lifecycle_truth.py` help/usage and map it to the listed report files before any replay job.

## WS-005 - MODELS

- Claim: Markov transition research: HYPOTHESIS, `NEEDS_EVIDENCE`.
- Needed evidence type: Markov/replay comparison with lifecycle truth linkage
- Missing evidence: Replay evidence is missing; current claim remains WEAK_SIGNAL and cannot be promoted.
- Next safe command suggestion: No command executed. Operator-approved next step: review `cross_run_lifecycle_truth.py` help/usage and map it to the listed report files before any replay job.

## WS-001 - HERMES

- Claim: Hermes can help preserve research state without affecting runtime. Evidence needed after Hermes scaffold and dry runs exist.
- Needed evidence type: Replay-backed research evidence with source report linkage
- Missing evidence: Replay evidence is missing; current claim remains WEAK_SIGNAL and cannot be promoted.
- Next safe command suggestion: No command executed. Operator-approved next step: review `research_state_writer.py` help/usage and map it to the listed report files before any replay job.

## WS-002 - HYPOTHESES

- Claim: Lifecycle coordination may improve research clarity. Evidence needed from lifecycle reports and reviewed documentation.
- Needed evidence type: Lifecycle replay/session report evidence
- Missing evidence: Replay evidence is missing; current claim remains WEAK_SIGNAL and cannot be promoted.
- Next safe command suggestion: No command executed. Operator-approved next step: review `cross_run_lifecycle_truth.py` help/usage and map it to the listed report files before any replay job.

## WS-008 - NEEDS_ENTITY_REVIEW

- Claim: Generated logs are evidence sources, but they must be analyzed before claims are promoted.
- Needed evidence type: Runtime report and data-quality evidence
- Missing evidence: Replay evidence is missing; current claim remains WEAK_SIGNAL and cannot be promoted.
- Next safe command suggestion: No command executed. Operator-approved next step: review `candidate_path_observability.py` help/usage and map it to the listed report files before any replay job.

## Evidence / Source

- `11_EVIDENCE_PROMOTION/weak_signals.md`
- `09_OPERATOR/RESEARCH_TASK_QUEUE.md`
- `00_DASHBOARD/NEXT_BEST_RESEARCH_ACTIONS.md`
- Source-project filenames from allowed read-only folders only.

## Safety Status

- Source project modified: No.
- Runtime behavior changed: No.
- Replay logic changed: No.
- Replay jobs executed: No.
- Model called: No.
- Broad drive scan: No.
- Huge logs read fully: No.

