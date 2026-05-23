# Decision Memory Foundation

audit_timestamp: 2026-05-23T08:25:43+07:00
phase: 57A
mode: design_only
decision_memory_implemented: false
57_decision_memory_created: false

## Purpose

Decision Memory should preserve durable operator and research decisions that are
currently implied across synthesis, frontier, quant learning, and quant reasoning
notes but not stored as first-class decision records.

The goal is to make durable decisions searchable and linkable without promoting
unverified research into facts, changing runtime behavior, or executing replay.

Reviewed folders only:

- `52_NOVEL_SYNTHESIS`
- `53_EMERGENT_FRONTIERS`
- `55_QUANT_LEARNING_OS`
- `56_QUANT_REASONING_LAYER`

No `57_DECISION_MEMORY` folder or subfolder was created in this audit.

## Future Folder Structure

Proposed future structure:

```text
57_DECISION_MEMORY
├── ACCEPTED
├── REJECTED
├── ARCHIVED
├── INVALIDATED
└── OPERATOR_DECISIONS
```

Folder intent:

- `ACCEPTED`: durable accepted research decisions, such as replay insight accepted.
- `REJECTED`: rejected proposals, syntheses, frontier directions, or reasoning chains.
- `ARCHIVED`: frontiers or reasoning paths intentionally retired without being false.
- `INVALIDATED`: reasoning chains, assumptions, or frontier claims contradicted by evidence.
- `OPERATOR_DECISIONS`: explicit human operator decisions that govern future research behavior.

## Where Durable Decisions Should Exist

### Novel Synthesis

Source area:

- `52_NOVEL_SYNTHESIS`

Durable decisions needed:

- synthesis accepted for follow-up
- synthesis rejected as low-quality convergence
- synthesis invalidated by contradiction or replay evidence
- synthesis promoted only to an active frontier, not truth

Decision examples:

- `proposal_rejected`: a novel synthesis is too vague or duplicates an existing frontier.
- `contradiction_escalated`: a synthesis conflicts with another chain and needs arbitration.

### Emergent Frontiers

Source area:

- `53_EMERGENT_FRONTIERS`

Durable decisions needed:

- frontier accepted into active review
- frontier archived due to staleness
- frontier invalidated by later evidence
- frontier escalated due to pressure or contradiction density

Decision examples:

- `frontier_archived`: an emergent frontier is no longer actionable or has been superseded.
- `contradiction_escalated`: a frontier collides with replay evidence or another frontier.

### Quant Learning OS

Source area:

- `55_QUANT_LEARNING_OS`

Durable decisions needed:

- concept accepted as curriculum anchor
- duplicate topic canonicalized
- formula retired from active research
- concept needs replay validation before use

Decision examples:

- `replay_insight_accepted`: replay intelligence note becomes a durable educational anchor.
- `reasoning_invalidated`: a formula-to-concept interpretation is judged misleading.

### Quant Reasoning Layer

Source area:

- `56_QUANT_REASONING_LAYER`

Durable decisions needed:

- reasoning chain accepted for operator review
- reasoning chain rejected as unsupported
- reasoning chain invalidated by replay evidence
- frontier link changed after review

Decision examples:

- `reasoning_invalidated`: Avellaneda Stoikov -> Inventory Skew -> Replay Starvation is deemed unsupported.
- `replay_insight_accepted`: Microprice -> Fill Quality is accepted as an educational replay lens.

## Decision Types

Recommended decision types:

- `proposal_accepted`
- `proposal_rejected`
- `frontier_accepted`
- `frontier_archived`
- `frontier_invalidated`
- `reasoning_accepted`
- `reasoning_rejected`
- `reasoning_invalidated`
- `contradiction_escalated`
- `replay_insight_accepted`
- `operator_override`
- `duplicate_canonicalized`

## Metadata Schema

Recommended frontmatter or key-value schema:

```yaml
decision_id: DECISION-YYYYMMDD-SLUG
decision_type: reasoning_invalidated
decision_status: active
truth_status: unverified
confidence: operator_reviewed
operator_review: required
operator: unknown
decided_at: YYYY-MM-DDTHH:MM:SSZ
source_note:
source_folder:
linked_formula:
linked_concept:
linked_replay:
linked_lifecycle:
linked_frontier:
linked_synthesis:
evidence_basis:
reason:
supersedes:
superseded_by:
advisory_only: true
no_trading: true
no_replay_execution: true
```

Required minimum fields:

- `decision_id`
- `decision_type`
- `decision_status`
- `source_note`
- `reason`
- `truth_status`
- `operator_review`
- `advisory_only`
- `no_trading`
- `no_replay_execution`

## Link Targets

Decision records should link back to existing research objects, not copy them.

Allowed link target classes:

- Novel synthesis notes in `52_NOVEL_SYNTHESIS`
- Emergent frontier notes in `53_EMERGENT_FRONTIERS`
- Quant learning notes in `55_QUANT_LEARNING_OS`
- Quant reasoning notes in `56_QUANT_REASONING_LAYER`
- Replay evidence indexes in `04_REPLAY` when already present
- Lifecycle intelligence notes in `05_LIFECYCLE` when already present
- Operator review notes when explicitly created by the operator

Do not link to protected runtime repo paths.
Do not link to secrets, local env files, or raw replay outputs.

## Governance Model

Decision Memory is governance metadata, not runtime instruction.

Rules:

- Decision records are advisory unless explicitly operator-approved.
- Decision records do not promote truth status.
- Decision records do not authorize trading.
- Decision records do not authorize replay execution.
- Decision records may mark a research path as accepted, rejected, archived, or invalidated.
- Operator decisions should be append-only where possible.
- Supersession should create a new decision record instead of deleting old context.
- Invalidated reasoning should remain readable for auditability.

Recommended lifecycle:

```text
candidate decision
-> operator review
-> accepted/rejected/archived/invalidated
-> linked from source note
-> surfaced in future graph/memory reports
```

## Non-Implementation Boundary

This Phase 57A audit did not:

- create `57_DECISION_MEMORY`
- create `ACCEPTED`, `REJECTED`, `ARCHIVED`, `INVALIDATED`, or `OPERATOR_DECISIONS`
- add runtime code
- add CLI flags
- add tests
- execute replay
- change trading behavior
- scan or modify the protected runtime repo

## Safety Confirmation

Runtime behavior changed: No
Trading runtime modified: No
Replay logic modified: No
Runtime repo modified: No
Protected runtime repo scanned: No
Protected runtime repo modified: No
Replay/trading runtime executed: No
Decision Memory implemented: No
57_DECISION_MEMORY created: No
Commit performed: No
Push performed: No
