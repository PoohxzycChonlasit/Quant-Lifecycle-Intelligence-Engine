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

