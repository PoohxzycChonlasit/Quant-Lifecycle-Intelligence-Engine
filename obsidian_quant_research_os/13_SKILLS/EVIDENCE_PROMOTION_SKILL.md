# Evidence Promotion Skill

## Purpose

Guide conservative claim maturity scoring from idea to fact candidate without premature fact promotion.

## Activation Trigger

Use for weak signals, promotion candidates, evidence maturity summaries, OOS-needed lists, and fact candidate review.

## Read-First Files

1. `11_EVIDENCE_PROMOTION/evidence_maturity_summary.md`
2. `11_EVIDENCE_PROMOTION/weak_signals.md`
3. `11_EVIDENCE_PROMOTION/promotion_candidates.md`
4. `04_REPLAY/REPLAY_RESULT_INDEX.md`

## Inputs

- Claims
- Evidence counts
- Replay support
- OOS support
- Contradictions
- Operator review status

## Workflow

1. Identify each claim and entity.
2. Check replay support.
3. Check OOS support.
4. Check contradictions.
5. Assign the most conservative maturity stage.
6. Prefer `FACT_CANDIDATE` over `FACT` unless strict gates and operator approval exist.

## Evidence Requirements

FACT requires replay support, OOS support, low contradiction, high confidence, and documented operator review.

## Output Format

Report claim, entity, evidence count, replay support, OOS support, contradiction count, maturity stage, promotion score, uncertainty, and next validation step.

## Failure Modes

- Single-source evidence promoted too far.
- Missing OOS evidence ignored.
- Contradictions hidden.
- FACTS.md updated without explicit approval.

## Do-Not-Touch Boundaries

Do not modify runtime, replay, strategy, wallet, risk, execution, or FACTS.md automatically.

## Safety Rules

No fact promotion without validation. Hypotheses are not truth. Missing evidence remains uncertainty.

## Next Action

Identify the highest-value missing evidence needed to move weak signals toward replay or OOS validation.
