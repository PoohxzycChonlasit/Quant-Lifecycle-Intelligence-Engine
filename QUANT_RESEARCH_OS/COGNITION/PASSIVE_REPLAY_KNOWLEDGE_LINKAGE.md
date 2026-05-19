# Passive Replay Knowledge Linkage Architecture

Phase: 22A
Status: Design only
Authority: Research intelligence only
Runtime authority: None

## Purpose

This document defines the first passive replay-knowledge linkage architecture for Hermes and the Quant Cognition OS.

The goal is to let future cognition systems link replay evidence, replay summaries, lifecycle context, and contradiction references without interpreting markets autonomously, mutating runtime behavior, or changing replay logic.

This layer is an observability and continuity layer only. It records where replay knowledge came from, what it appears to relate to, and what review state it carries. It does not decide truth.

## Core Principle

Replay knowledge must be referenced before it is reasoned over.

Hermes may preserve lineage references, lifecycle tags, evidence pointers, and unresolved review states. Hermes must not convert passive replay linkage into trading decisions, strategy changes, replay conclusions, promoted facts, or runtime configuration.

## Replay Linkage Concepts

### Replay Lineage Reference

A replay lineage reference identifies the source path, source artifact, originating research task, and evidence relationship for a replay-related observation.

Required lineage concepts:

- Source file or note reference
- Replay artifact reference, when available
- Originating research summary or governance report
- Timestamp or snapshot reference
- Evidence promotion state
- Contradiction reference, when applicable
- Operator review state

The lineage reference should be stable enough for future AI sessions to retrieve the same supporting context without scanning the full workspace.

### Lifecycle Event Linkage

Replay evidence may be associated with a lifecycle event or market-state research phase.

Supported lifecycle linkage concepts:

- Preload lifecycle linkage
- Regime linkage
- Inventory linkage
- Replay-phase continuity
- Evidence lineage continuity
- Governance-review linkage

Lifecycle linkage must remain descriptive. It must not imply strategy activation or runtime authority.

### Replay Evidence Continuity

Replay evidence continuity preserves the relationship between an observation, its supporting replay artifact, and the later research state that references it.

Continuity fields should answer:

- What replay evidence is being referenced?
- Which research theme or lifecycle phase does it support?
- Was the evidence contradicted, stale, unresolved, or operator-reviewed?
- Which later summaries depend on it?
- What should a future AI session retrieve first?

### Replay Summary Linkage

Replay summaries may be linked to source replay artifacts, but summaries are not equivalent to evidence.

The linkage model should distinguish:

- Raw replay artifact reference
- Derived replay summary
- AI-generated interpretation
- Operator-reviewed conclusion
- Promoted fact, if separately approved by governance
- Contradiction candidate

### Contradiction-Aware Replay References

Replay references must be able to point to known or suspected contradictions.

Contradiction-aware replay linkage should support:

- Replay summary disagreement
- Replay artifact vs memory disagreement
- Replay artifact vs governance note disagreement
- Replay artifact vs promoted FACT disagreement
- Stale replay context
- Conflicting AI interpretation

Hermes may mark these as contradiction candidates only. Hermes must not resolve them automatically.

## Future Replay Indexing Concepts

A future passive replay index may use a schema like this:

```yaml
replay_id: string
source_path: string
source_artifact_type: replay_report | replay_summary | governance_note | research_note | evidence_reference
lifecycle_phase: preload | live_window | regime_shift | inventory_review | post_event | unknown
evidence_reference:
  evidence_id: string
  source_file: string
  source_claim: string
  evidence_type: replay_artifact | replay_summary | operator_note | governance_reference
contradiction_reference:
  contradiction_id: string
  status: none | candidate | queued | unresolved | operator_resolved | archived
confidence_state: unknown | low | medium | high | operator_reviewed
replay_context_summary: string
lineage_reference:
  originating_report: string
  timestamp_reference: string
  related_memory_id: string
  related_snapshot_id: string
stale_state: current | aging | stale | superseded | review_required
operator_review_status: not_reviewed | requested | reviewed | blocked
created_ts: string
last_reviewed_ts: string
```

This schema is a design target only. It does not create an implementation, queue processor, or autonomous replay-analysis workflow.

## Lifecycle Linkage Concepts

### Preload Lifecycle Linkage

Associates replay evidence with market preparation, early evidence gathering, or pre-event research context.

Allowed use:

- Preserve source lineage
- Support later retrieval
- Mark missing evidence
- Queue operator review

Prohibited use:

- Trigger live market behavior
- Mutate strategy
- Promote preload conclusions automatically

### Regime Linkage

Associates replay evidence with a market regime or research-defined condition.

Regime linkage must remain descriptive unless an operator explicitly promotes the relationship through governance.

### Inventory Linkage

Associates replay evidence with inventory, exposure, or position-context research notes without touching wallet, risk, strategy, or execution logic.

Inventory linkage is research memory only and must not be used as runtime state.

### Replay-Phase Continuity

Preserves how a replay observation moved through research phases:

- Observed
- Summarized
- Linked
- Reviewed
- Contradicted
- Superseded
- Archived

This continuity trail helps future sessions understand context without rereading every replay artifact.

### Evidence Lineage Continuity

Every replay-linked claim must be traceable to a source path or explicit operator note.

If the lineage is incomplete, the item must be marked `review_required`.

## Governance-Safe Replay Boundaries

This architecture explicitly preserves the following boundaries:

- No runtime authority
- No replay execution authority
- No autonomous replay conclusions
- No automatic strategy mutation
- No wallet, risk, strategy, or execution modification
- No hidden ranking authority
- No automatic contradiction resolution
- No automatic FACT promotion
- No broad replay scanning
- No mutation of runtime repository contents

Hermes may preserve and link replay knowledge. Hermes may not decide what the replay means for live trading.

## Future Integration Points

Safe future integration may include:

- Research continuity snapshots
- Passive research-memory index
- Contradiction candidate registry
- Evidence promotion governance
- Operator review queue
- Obsidian governance references
- Compact-state retrieval summaries

Unsafe integration includes:

- Runtime strategy mutation
- Replay job execution
- Autonomous market interpretation
- Automatic evidence promotion
- Hidden priority scoring
- Direct runtime repo writes

## Future Roadmap

### Phase A: Passive Replay Linkage

Create passive references between replay-related notes, evidence summaries, contradiction candidates, and continuity snapshots.

### Phase B: Scoped Replay Retrieval

Allow future AI sessions to retrieve replay knowledge by compact-state pointer, topic, lifecycle phase, or lineage reference without broad scanning.

### Phase C: Contradiction-Aware Replay Continuity

Link replay references to contradiction candidates and unresolved review states while preserving operator authority.

### Phase D: Replay Lineage Intelligence

Improve lineage reconstruction across replay reports, summaries, evidence notes, and governance decisions without deciding truth autonomously.

### Phase E: Governed Replay Cognition Support

Support long-lived replay research continuity under explicit governance boundaries and operator-controlled truth transitions.

## Implementation Constraints

Any future implementation must:

- Be passive by default
- Store references before interpretation
- Preserve source paths
- Mark incomplete lineage as review required
- Keep contradiction states unresolved until operator review
- Avoid broad scans
- Avoid runtime repository mutation
- Avoid replay execution
- Avoid hidden ranking or suppression

## Safety Confirmation

- Runtime behavior changed: No
- Live behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Runtime repo modified: No
- Contradictions auto-resolved: No
- FACT auto-promoted: No
- Merge performed: No
- Secrets exposed: No
- Replay/trading runtime executed: No
