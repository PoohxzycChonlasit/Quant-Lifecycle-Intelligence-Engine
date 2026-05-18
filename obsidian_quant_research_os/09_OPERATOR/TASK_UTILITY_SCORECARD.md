# Task Utility Scorecard

## Utility Scoring Inputs

- evidence value
- safety relevance
- blocker severity
- promotion potential
- contradiction pressure
- task age
- dependency status
- expected research impact
- low-risk/high-value preference

## Scorecard

| task_id | title | category | related_entity | utility_score | safety_relevance | status | evidence_needed | dependencies | next_action | source |
|---|---|---|---|---:|---:|---|---|---|---|---|
| TQ-REPLAY-000-WEAK-SIGNALS | Collect replay evidence for 13 weak signals | REPLAY_COLLECTION | RESEARCH_OS | 100 | 10 | READY | Replay-backed evidence summaries tied to each weak-signal claim. | Bounded offline replay evidence | Collect replay evidence for the 13 weak signals before any promotion. | RESEARCH_STATE.md; evidence_maturity_summary.md |
| TQ-REPLAY-001-HERMES | Collect replay evidence: Hermes can help preserve research state without affecting runtime. Evidence needed after Herm... | REPLAY_COLLECTION | HERMES | 92 | 8 | READY | Replay-backed evidence with source path and session/report reference. | Bounded offline replay evidence | Create or attach replay evidence summary; keep all outputs research-only. | 02_HYPOTHESES\HYPOTHESES.md |
| TQ-REPLAY-002-HYPOTHESES | Collect replay evidence: Lifecycle coordination may improve research clarity. Evidence needed from lifecycle reports a... | REPLAY_COLLECTION | HYPOTHESES | 92 | 8 | READY | Replay-backed evidence with source path and session/report reference. | Bounded offline replay evidence | Create or attach replay evidence summary; keep all outputs research-only. | 02_HYPOTHESES\HYPOTHESES.md |
| TQ-REPLAY-003-MODELS | Collect replay evidence: Expected value field coverage: HYPOTHESIS, `NEEDS_EVIDENCE`. | REPLAY_COLLECTION | MODELS | 92 | 8 | READY | Replay-backed evidence with source path and session/report reference. | Bounded offline replay evidence | Create or attach replay evidence summary; keep all outputs research-only. | 90_MASTER_INDEX\MODELS.md |
| TQ-REPLAY-004-MODELS | Collect replay evidence: Markov research may provide useful market memory signals. Evidence needed from `research/mark... | MARKET_MEMORY_EXTRACTION | MODELS | 92 | 8 | READY | Replay-backed evidence with source path and session/report reference. | Bounded offline replay evidence | Create or attach replay evidence summary; keep all outputs research-only. | 02_HYPOTHESES\HYPOTHESES.md |
| TQ-REPLAY-005-MODELS | Collect replay evidence: Markov transition research: HYPOTHESIS, `NEEDS_EVIDENCE`. | MARKET_MEMORY_EXTRACTION | MODELS | 92 | 8 | READY | Replay-backed evidence with source path and session/report reference. | Bounded offline replay evidence | Create or attach replay evidence summary; keep all outputs research-only. | 90_MASTER_INDEX\MODELS.md |
| TQ-REPLAY-006-MODELS | Collect replay evidence: Probability model calibration: HYPOTHESIS, `NEEDS_EVIDENCE`. | REPLAY_COLLECTION | MODELS | 92 | 8 | READY | Replay-backed evidence with source path and session/report reference. | Bounded offline replay evidence | Create or attach replay evidence summary; keep all outputs research-only. | 90_MASTER_INDEX\MODELS.md |
| TQ-REPLAY-007-MODELS | Collect replay evidence: Regime diagnostics utility: HYPOTHESIS, `NEEDS_EVIDENCE`. | REPLAY_COLLECTION | MODELS | 92 | 8 | READY | Replay-backed evidence with source path and session/report reference. | Bounded offline replay evidence | Create or attach replay evidence summary; keep all outputs research-only. | 90_MASTER_INDEX\MODELS.md |
| TQ-REPLAY-008-NEEDS_ENTITY_REVIEW | Collect replay evidence: Generated logs are evidence sources, but they must be analyzed before claims are promoted. | RUNTIME_EVIDENCE_MAPPING | NEEDS_ENTITY_REVIEW | 92 | 10 | READY | Replay-backed evidence with source path and session/report reference. | Bounded offline replay evidence | Create or attach replay evidence summary; keep all outputs research-only. | 03_NON_EDGE\NON_EDGE.md |
| TQ-REPLAY-009-NEEDS_ENTITY_REVIEW | Collect replay evidence: Module existence is not evidence of edge. | RUNTIME_EVIDENCE_MAPPING | NEEDS_ENTITY_REVIEW | 92 | 10 | READY | Replay-backed evidence with source path and session/report reference. | Bounded offline replay evidence | Create or attach replay evidence summary; keep all outputs research-only. | 03_NON_EDGE\NON_EDGE.md |
| TQ-REPLAY-010-NON_EDGE | Collect replay evidence: Live-path existence is not evidence of live readiness. | RUNTIME_EVIDENCE_MAPPING | NON_EDGE | 92 | 10 | READY | Replay-backed evidence with source path and session/report reference. | Bounded offline replay evidence | Create or attach replay evidence summary; keep all outputs research-only. | 03_NON_EDGE\NON_EDGE.md |
| TQ-REPLAY-011-NON_EDGE | Collect replay evidence: No-entry analysis may reveal repeated admission or liquidity blockers. Evidence needed from `... | RUNTIME_EVIDENCE_MAPPING | NON_EDGE | 92 | 10 | READY | Replay-backed evidence with source path and session/report reference. | Bounded offline replay evidence | Create or attach replay evidence summary; keep all outputs research-only. | 02_HYPOTHESES\HYPOTHESES.md |
| TQ-REPLAY-012-PLAYBOOK | Collect replay evidence: A replay tool existing is not evidence that a replay conclusion is valid. | RUNTIME_EVIDENCE_MAPPING | PLAYBOOK | 92 | 10 | READY | Replay-backed evidence with source path and session/report reference. | Bounded offline replay evidence | Create or attach replay evidence summary; keep all outputs research-only. | 03_NON_EDGE\NON_EDGE.md |
| TQ-REPLAY-013-PLAYBOOK | Collect replay evidence: Observability-first paper data may be sufficient to identify bottlenecks before strategy chan... | RUNTIME_EVIDENCE_MAPPING | PLAYBOOK | 92 | 10 | READY | Replay-backed evidence with source path and session/report reference. | Bounded offline replay evidence | Create or attach replay evidence summary; keep all outputs research-only. | 02_HYPOTHESES\HYPOTHESES.md |
| TQ-KNOWLEDGE-001 | Curate weak-signal evidence notes before promotion review | KNOWLEDGE_CURATION | RESEARCH_OS | 86 | 7 | PENDING | Traceable links from weak signals to replay reports or source notes. | At least one replay evidence note | After replay collection, update knowledge notes without promoting facts. | RESEARCH_STATE.md; NEXT_BEST_RESEARCH_ACTIONS.md |
| TQ-SEMANTIC-001 | Refresh semantic link health after new evidence notes | SEMANTIC_LINKING | RESEARCH_OS | 58 | 6 | PENDING | New or changed allowed starter/dashboard/evidence notes. | New research notes | Run bounded semantic health after evidence notes are added. | NEXT_BEST_RESEARCH_ACTIONS.md |
| TQ-OPERATOR-001 | Operator review after replay evidence is attached | OPERATOR_REVIEW | RESEARCH_OS | 48 | 10 | BLOCKED | Replay/OOS evidence and fact-candidate report. | Replay evidence, OOS evidence for fact candidates | Review fact candidates only after strict gates pass. | RESEARCH_STATE.md |
| TQ-OOS-001 | Prepare OOS validation only after replay validation exists | OOS_VALIDATION | RESEARCH_OS | 30 | 9 | BLOCKED | At least one REPLAY_VALIDATED claim. | Replay validation | Wait for replay validation before creating OOS tasks. | RESEARCH_STATE.md; evidence_maturity_summary.md |
| TQ-CONTRA-001 | Open contradiction review when conflicting evidence appears | CONTRADICTION_REVIEW | RESEARCH_OS | 22 | 8 | BLOCKED | Contradictory evidence source. | Detected contradiction | Monitor future evidence reports for contradictions. | evidence_maturity_summary.md |

## Interpretation

Higher scores indicate advisory research tasks with stronger evidence value, safety relevance, and promotion-gate utility.

## Evidence / Source

- `00_DASHBOARD/RESEARCH_STATE.md`
- `00_DASHBOARD/NEXT_BEST_RESEARCH_ACTIONS.md`
- `11_EVIDENCE_PROMOTION/evidence_maturity_summary.md`

## Safety Status

- Queue authority: advisory only.
- Runtime behavior changed: No.
- Live behavior changed: No.
- Model called: No.
- Broad vault scan: No.
- Runtime instructions created: No.

