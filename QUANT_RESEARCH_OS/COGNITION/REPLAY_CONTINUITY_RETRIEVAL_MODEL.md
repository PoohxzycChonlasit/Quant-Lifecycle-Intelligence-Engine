# Replay Continuity Retrieval Model

Phase: 22A
Status: Design only
Authority: Research continuity and scoped retrieval only
Runtime authority: None

## Purpose

This document defines a passive retrieval model for replay continuity intelligence.

The model helps future Hermes and AI sessions retrieve replay-related research context safely by starting from compact state, lineage references, and explicit governance pointers rather than broad scans or autonomous interpretation.

## Retrieval Principle

Replay retrieval must be scoped, lineage-safe, and review-aware.

Future AI sessions should retrieve only the minimum replay context needed for the operator-approved task. Retrieval must preserve uncertainty, contradiction state, and evidence lineage. Retrieval must not execute replay jobs or mutate runtime behavior.

## Compact-State-First Retrieval

Future sessions should begin from the compact state and governance indexes before opening replay-related artifacts.

Recommended retrieval order:

1. Compact state pointer
2. Master governance index
3. Research continuity snapshot
4. Passive research-memory index reference
5. Contradiction or operator-review reference, if present
6. Specific replay evidence source path

This order prevents context explosion and reduces the risk of stale replay interpretation.

## Scoped Replay Retrieval Only

Replay retrieval should be limited by explicit scope.

Valid scopes:

- `replay_id`
- `lifecycle_phase`
- `evidence_reference`
- `contradiction_reference`
- `research_topic`
- `continuity_snapshot`
- `operator_review_item`
- `governance_report`

Invalid retrieval behavior:

- Broad replay directory scans
- Runtime repository inspection without explicit approval
- Replay execution
- Opening wallet, risk, strategy, or execution files
- Searching secrets or environment files
- Autonomous ranking of replay truth

## Replay Continuity Retrieval Record

A future retrieval record may use this design shape:

```yaml
retrieval_id: string
requested_by: operator | ai_session | governance_review
retrieval_scope: replay_id | lifecycle_phase | evidence_reference | contradiction_reference | research_topic
scope_value: string
compact_state_reference: string
continuity_snapshot_reference: string
replay_references:
  - replay_id: string
    source_path: string
    source_type: replay_report | replay_summary | evidence_note | governance_note
    lifecycle_phase: string
    confidence_state: string
    stale_state: string
    contradiction_reference: string
retrieval_result_state: found | partial | missing | stale | review_required
operator_action_needed: none | review | evidence_request | contradiction_review | archive
created_ts: string
```

This is a conceptual schema only. It does not authorize implementation, automation, replay execution, or memory mutation.

## Retrieval Discipline Rules

Future AI agents must:

- Start with compact state and governance indexes
- Prefer direct lineage references over directory searches
- Retrieve only task-relevant replay artifacts
- Preserve uncertainty and stale markers
- Report missing lineage instead of inferring it
- Keep summaries separate from source evidence
- Keep AI interpretation separate from operator-reviewed conclusions
- Stop when runtime inspection would be required

Future AI agents must not:

- Run replay jobs
- Modify replay logic
- Modify runtime code
- Promote replay conclusions to FACT automatically
- Resolve contradictions automatically
- Use hidden scoring or ranking
- Treat replay summaries as ground truth
- Search broadly through the vault or runtime repository

## Lineage-Safe Replay References

A replay reference is lineage-safe only when it includes enough information for a future reviewer to locate and evaluate the supporting context.

Minimum lineage-safe reference:

- Source path
- Source artifact type
- Source claim or summary
- Related research topic
- Confidence state
- Stale state
- Review state

If any minimum field is missing, retrieval output should mark the item `review_required`.

## Contradiction-Aware Retrieval

Replay retrieval must surface contradiction state before summarizing conclusions.

If a replay reference has a contradiction candidate, unresolved review item, or stale evidence marker, the retrieval output must include that status.

Contradiction-aware retrieval may say:

- This replay reference conflicts with another summary
- This replay context may be stale
- This claim lacks source evidence
- This evidence was superseded
- This item requires operator review

Contradiction-aware retrieval must not say:

- Which claim is true without operator review
- Which strategy should change
- Which runtime behavior should update
- Which replay result should be suppressed

## Lifecycle Retrieval Concepts

### Preload Lifecycle Retrieval

Retrieves replay context tied to pre-event or preparation-stage research. It may support continuity but must not create live-trading implications.

### Regime Retrieval

Retrieves replay references associated with a research-defined regime. Regime labels remain research descriptors unless operator-approved elsewhere.

### Inventory Retrieval

Retrieves replay-linked inventory research context without reading or mutating wallet, risk, strategy, or execution systems.

### Replay-Phase Retrieval

Retrieves observations by replay phase, review state, or evidence continuity state.

### Evidence Lineage Retrieval

Retrieves the source chain behind a replay-linked claim, including source artifact, derived summary, review status, contradiction state, and stale markers.

## Review-Aware Output Model

Replay retrieval output should classify each item as:

- `current`
- `partial`
- `stale`
- `contradicted`
- `unreviewed`
- `operator_reviewed`
- `review_required`

The output should recommend the next operator action only when needed:

- Review source evidence
- Request missing artifact
- Link contradiction candidate
- Mark stale
- Archive obsolete reference
- Defer review

Recommendations remain governance workflow suggestions, not autonomous actions.

## Governance-Safe Boundaries

This retrieval model preserves:

- No runtime authority
- No replay execution authority
- No autonomous replay interpretation
- No automatic strategy mutation
- No hidden ranking authority
- No automatic contradiction resolution
- No automatic FACT promotion
- No broad replay scanning
- No runtime repository mutation

Any future implementation must fail closed when retrieval scope is unclear.

## Future Roadmap

### Phase A: Passive Replay Linkage

Persist replay references, lifecycle tags, evidence pointers, contradiction pointers, and review states without autonomous interpretation.

### Phase B: Scoped Replay Retrieval

Enable retrieval by explicit lineage pointer, compact-state reference, lifecycle phase, or operator review item.

### Phase C: Contradiction-Aware Replay Continuity

Surface contradiction and stale states in replay retrieval before presenting derived conclusions.

### Phase D: Replay Lineage Intelligence

Improve the ability to trace how replay evidence moved through summaries, governance notes, research memory, and review queues.

### Phase E: Governed Replay Cognition Support

Support long-lived replay research continuity while preserving operator authority and runtime isolation.

## Non-Goals

This model does not:

- Execute replay jobs
- Modify replay code
- Inspect trading runtime logic
- Interpret markets autonomously
- Promote facts
- Resolve contradictions
- Generate live-trading instructions
- Mutate runtime configuration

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
