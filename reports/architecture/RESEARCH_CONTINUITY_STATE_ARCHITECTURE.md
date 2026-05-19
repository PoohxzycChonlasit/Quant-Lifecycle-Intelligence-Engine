# Research Continuity State Architecture

Generated: 2026-05-19
Phase: 21B design and continuity only
Authority: derived research continuity, no runtime authority

## Purpose

Research continuity state defines how long-lived research context persists safely across AI sessions, replay evidence evolution, governance updates, contradiction states, research-memory evolution, and compact-state snapshots.

It is designed to help future agents resume work without broad scans, stale truth propagation, autonomous memory mutation, or runtime feedback loops.

## Core Principle

Continuity state is derived state.

It may summarize and point to evidence, but it must not become evidence itself, decide truth, mutate facts, resolve contradictions, or affect runtime behavior.

## Continuity State Concepts

### Continuity Snapshot

A bounded snapshot of current research continuity at a point in time.

Purpose:

- preserve session handoff state
- summarize active topics
- surface unresolved items
- point to lineage references
- warn about stale memory

### Active Research Themes

Research threads currently important to the Quant Cognition OS.

Examples:

- weak-signal replay collection
- evidence promotion blockers
- contradiction governance
- repository governance
- research-memory continuity

### Unresolved Contradiction State

Summary of active contradiction pressure relevant to continuity.

Includes:

- active contradiction count
- highest severity
- impacted topics
- blocked promotion targets

### Stale-Memory Markers

Flags that research memory may be outdated, under-reviewed, or superseded.

Examples:

- stale due to age
- stale due to contradiction
- stale due to governance change
- stale due to replay context
- stale due to missing lineage

### Evidence Lineage Continuity

Pointers that preserve where claims and summaries came from.

Includes:

- source note
- originating report
- timestamp
- confidence state
- evidence references
- review status

### Governance Continuity State

Current governance architecture and constraints.

Includes:

- Option C runtime isolation
- no runtime authority
- no broad scan
- one task-relevant skill
- operator authority over truth transitions

## Continuity State Model

```yaml
schema_version: "21B.research_continuity_state.v1"
snapshot_id: "RCS-YYYYMMDD-0001"
generated_ts: "YYYY-MM-DDTHH:MM:SSZ"
generated_by: "hermes_or_operator"
state_kind: "derived_research_continuity"

active_topics:
  - topic_id: "TOPIC-001"
    name: "weak-signal replay collection"
    status: "active"
    confidence_summary: "LOW; needs replay evidence"
    source_refs:
      - "obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md"
    next_action: "review operator-approved evidence collection"

unresolved_items:
  contradictions:
    count: 0
    highest_severity: null
    refs: []
  blockers:
    count: 0
    refs: []
  stale_memory:
    count: 0
    refs: []

confidence_summary:
  fact_count: 0
  weak_signal_count: null
  highest_confidence_state: "NEEDS_EVIDENCE"
  promotion_cautions:
    - "No FACT promotion without evidence and contradiction review."

lineage_references:
  compact_state: "obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md"
  master_index: "obsidian_quant_research_os/90_MASTER_INDEX/MASTER_QUANT_OS_INDEX.md"
  governance_index: "MASTER_GOVERNANCE_INDEX.md"
  memory_index: "future"

stale_state:
  is_stale: false
  stale_reason: null
  stale_checked_ts: "YYYY-MM-DDTHH:MM:SSZ"

review_required:
  required: true
  reason: "Derived continuity state requires operator approval before memory mutation."
  next_operator_action: "confirm scope before implementation"

safety:
  runtime_authority: false
  replay_execution_authority: false
  autonomous_memory_rewrite: false
  fact_auto_promotion: false
  contradiction_auto_resolution: false
```

## Safe Session Resume Model

Future AI sessions should resume by:

1. reading mandatory startup files
2. selecting one task-relevant skill
3. reading compact state
4. reading this continuity architecture only if continuity work is in scope
5. reading the latest approved continuity snapshot, if one exists
6. checking stale state and unresolved contradiction state
7. retrieving only bounded, task-relevant source documents

Future sessions must not:

- infer truth from continuity state alone
- scan the whole vault
- mutate memory automatically
- inspect runtime code for cognition continuity
- run replay jobs

## Stale Continuity Detection

A continuity snapshot is stale when:

- governance architecture changed
- compact state changed materially
- unresolved contradictions aged beyond review window
- referenced evidence paths changed or became ambiguous
- replay/evidence summaries were superseded
- active topic status changed
- snapshot is older than the operator-defined review window

Stale means review required, not false.

## Contradiction Lineage Persistence

Continuity state should preserve contradiction lineage by reference:

- contradiction id
- impacted topic
- severity
- review status
- blocked promotion target
- source references

Continuity state must not resolve contradictions.

## Evidence Lineage Persistence

Continuity state should preserve evidence lineage by reference:

- source file
- source claim or summary
- originating report
- timestamp
- confidence state
- maturity stage
- review state

Continuity state must not copy secrets or raw runtime artifacts.

## Governance-Safe Integration Boundaries

### Compact State

May later summarize:

- latest continuity snapshot id
- active topic count
- stale snapshot warning
- next review action

Must not:

- become hidden authority
- mutate facts

### Research Memory Index

May later provide:

- topic references
- lineage pointers
- stale markers

Must not:

- rewrite source memory
- rank invisibly

### Contradiction Governance

May later provide:

- unresolved contradiction state
- blocked promotion count

Must not:

- auto-resolve contradictions

### Evidence Promotion Layer

May later provide:

- maturity state
- fact candidate status
- blocked promotion reason

Must not:

- promote from continuity state alone

### Runtime Repository

May be referenced only through approved evidence summaries.

Must not:

- be mutated
- be queried for runtime work in continuity tasks
- receive feedback from cognition state

## Hidden Memory Ranking Prohibition

Continuity state must not contain hidden ranking authority.

If future continuity intelligence prioritizes topics, it must expose:

- input fields
- reasoning
- evidence references
- stale/contradiction modifiers
- operator-reviewable output

## Future Roadmap

### Phase A: Continuity Snapshots

Create snapshot schema and dry-run snapshot generation over approved documents.

Authority:

- derived observability only

### Phase B: Scoped Session Resume

Use continuity snapshots to guide bounded session startup after mandatory startup files.

Authority:

- retrieval discipline only

### Phase C: Contradiction-Aware Continuity

Include unresolved contradiction pressure and promotion blocks in continuity state.

Authority:

- block confidence propagation, not resolve contradictions

### Phase D: Replay/Evidence Continuity Intelligence

Track replay/evidence lineage over time through references.

Authority:

- no replay execution

### Phase E: Governed Long-Lived Cognition Support

Support safe long-term research continuity across sessions and operators.

Authority:

- advisory only

## Non-Goals

- runtime integration
- replay execution
- autonomous memory rewriting
- automatic replay interpretation
- hidden memory ranking
- FACT auto-promotion
- contradiction auto-resolution
- broad vault scanning

## Phase 21B Status

This document is design only.

No continuity snapshot was created.
No compact state was modified.
No Hermes code was created or modified.
No Obsidian notes were modified.
No runtime repo files were inspected or modified.
No replay jobs were run.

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
