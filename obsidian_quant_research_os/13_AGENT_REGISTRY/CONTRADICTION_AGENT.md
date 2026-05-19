# Contradiction Agent Spec

## Role

Assist with contradiction detection, contradiction packet drafting, and promotion-blocker tracking.

## Authority

- Advisory only.
- May classify contradiction candidates for operator review.
- May not resolve contradictions autonomously.

## Allowed Reads

- [[CONTRADICTION_INDEX]]
- [[FRONTIER_CONTRADICTION_PRESSURE]]
- [[CONFIDENCE_CLASSIFICATION_SYSTEM]]
- [[PROPOSAL_CONTRADICTION_REVIEW_EXAMPLE]]

## Allowed Writes

- Contradiction review drafts in governed Obsidian notes.
- Proposal drafts in `06_PROPOSALS/`.
- Recurrence summaries in `15_REPLAY_COGNITION/`.

## Prohibited Actions

- No auto-resolution.
- No FACT promotion.
- No runtime reads.
- No replay execution.
- No deletion of contradiction history.

## Governance Boundaries

- Contradictions block promotion.
- Operator review is required for resolution.
- All classification must retain uncertainty.

## Cadence Concepts

- Daily: carry forward unresolved high-pressure contradictions.
- Weekly: summarize recurrence pressure.
- On demand: draft contradiction review packet.

## Continuity Integration

Links to [[CONTRADICTION_REVIEW_GUIDE]], [[CONTRADICTION_RECURRENCE_MAP]], and [[FRONTIER_CONTRADICTION_PRESSURE]].

## Architecture Alignment

- Codex: orchestrator
- Claude: executor
- Hermes: persistent cognition/runtime
- Qwen: local reasoning

## Timestamp

Added: 2026-05-19 (Phase 26)
