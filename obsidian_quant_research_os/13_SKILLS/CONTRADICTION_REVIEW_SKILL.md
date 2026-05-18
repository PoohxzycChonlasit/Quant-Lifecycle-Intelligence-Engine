# Contradiction Review Skill

## Purpose

Guide identification and documentation of conflicting evidence without forcing premature resolution.

## Activation Trigger

Use for contradiction reports, rejected claims, conflicting replay/OOS evidence, or uncertainty review.

## Read-First Files

1. `12_CONTRADICTIONS`
2. `11_EVIDENCE_PROMOTION/evidence_maturity_summary.md`
3. `04_REPLAY/REPLAY_EVIDENCE_CLASSIFICATION.md`
4. `01_FACTS/FACTS.md`

## Inputs

- Claims
- Evidence classifications
- Fact candidates
- Replay or OOS result summaries

## Workflow

1. Identify the claim in conflict.
2. List each source and what it supports.
3. Mark contradiction severity.
4. Lower confidence when evidence conflicts.
5. Recommend the next validation step.

## Evidence Requirements

Contradictions require at least two cited sources or one source that directly conflicts with a claim under review.

## Output Format

Report claim, sources, support direction, contradiction severity, impacted maturity stage, uncertainty, and next validation step.

## Failure Modes

- Contradiction hidden to keep a clean narrative.
- Weak contradiction treated as disproof.
- Fact candidate promoted while unresolved contradiction exists.

## Do-Not-Touch Boundaries

Do not modify FACTS.md automatically, runtime, strategy, replay, wallet, risk, execution, or secrets.

## Safety Rules

Preserve uncertainty. Contradictions reduce confidence. No autonomous promotion or rejection.

## Next Action

Create or update an operator-reviewable contradiction note within the allowed write target.
