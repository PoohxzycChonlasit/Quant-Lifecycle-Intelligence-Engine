# Hermes Research Memory Index Layer

Generated: 2026-05-19
Phase: 21A design and observability only
Authority: passive research continuity, no runtime authority

## Purpose

The Hermes Research Memory Index Layer is a future passive indexing layer for research continuity.

It is designed to help Hermes and AI agents find the right research memory without broad scans, context explosion, stale-memory propagation, or runtime feedback loops.

It may:

- index research summary references
- index replay evidence references
- index lifecycle topic references
- index governance references
- index contradiction references
- support compact-state-first retrieval

It must not:

- mutate runtime behavior
- run replay jobs
- rewrite memory autonomously
- promote facts automatically
- resolve contradictions automatically
- create hidden ranking authority

## Core Principle

The memory index is a map, not a judge.

It points to research memory and lineage. It does not decide truth, create trading authority, or convert observations into strategy.

## Passive Indexing Concepts

### Research Summary References

Purpose:

- preserve high-level summaries and their source documents
- avoid rereading broad folders

Example contents:

- summary id
- topic
- source note
- related entities
- confidence state
- last reviewed timestamp

### Replay Evidence References

Purpose:

- preserve pointers to replay evidence summaries and classifications
- support review without running replay

Example contents:

- replay evidence id
- replay classification note
- source report path
- run id if available
- conclusion summary
- contradiction links

### Lifecycle Topic References

Purpose:

- retain continuity across lifecycle/research themes such as candidate path, no-entry analysis, market readiness, or evidence maturity

Example contents:

- lifecycle topic id
- related weak signals
- supporting notes
- unresolved blockers
- next review action

### Governance References

Purpose:

- map governance rules and policies to their canonical documents

Example contents:

- governance topic
- policy document
- authority layer
- precedence note
- last reviewed timestamp

### Contradiction References

Purpose:

- ensure retrieval sees unresolved contradiction pressure before using a claim

Example contents:

- contradiction id
- impacted claim id
- severity
- review status
- linked evidence
- promotion block state

## Future Memory Record Schema

```yaml
schema_version: "21A.research_memory_index.v1"
memory_id: "MEM-YYYYMMDD-0001"
created_ts: "YYYY-MM-DDTHH:MM:SSZ"
updated_ts: "YYYY-MM-DDTHH:MM:SSZ"

topic:
  primary_topic: "replay_evidence"
  secondary_topics:
    - "weak_signal"
    - "evidence_promotion"
  entities:
    - "WS-000"

memory_type: "research_summary_reference"
source:
  source_file: "obsidian_quant_research_os/..."
  source_section: "optional heading"
  source_claim_id: "optional"
  source_timestamp: "YYYY-MM-DDTHH:MM:SSZ"

lineage_reference:
  originating_report: "path-or-null"
  originating_command: "safe command summary or null"
  run_id: null
  session_id: null
  artifact_id: null

evidence_reference:
  evidence_type: "replay_summary"
  support_direction: "supports|contradicts|inconclusive|needs_review|unknown"
  evidence_strength: "LOW|MEDIUM|HIGH|UNKNOWN"
  evidence_paths:
    - "path-or-note-reference"

confidence_state:
  current_confidence: "LOW"
  maturity_stage: "WEAK_SIGNAL"
  promotion_state: "BLOCKED|ELIGIBLE|NOT_APPLICABLE"
  confidence_reason: "summary"

review_state:
  last_reviewed_ts: null
  reviewer: "operator-or-null"
  next_review_action: "operator review needed"

stale_state:
  is_stale: false
  stale_reason: null
  stale_checked_ts: null

contradictions:
  active_contradiction_ids: []
  highest_contradiction_severity: null
  promotion_blocked_by_contradiction: false

safety:
  runtime_authority: false
  replay_execution_authority: false
  autonomous_memory_mutation: false
  fact_auto_promotion: false
```

## Memory Types

- `research_summary_reference`
- `replay_evidence_reference`
- `lifecycle_topic_reference`
- `governance_reference`
- `contradiction_reference`
- `operator_queue_reference`
- `compact_state_reference`
- `evidence_promotion_reference`

## Confidence States

Allowed confidence states:

- `FACT`
- `HIGH_CONFIDENCE`
- `MEDIUM_CONFIDENCE`
- `LOW_CONFIDENCE`
- `WEAK_SIGNAL`
- `HYPOTHESIS`
- `NEEDS_EVIDENCE`
- `CONTRADICTED`
- `UNRESOLVED`
- `STALE`

Policy:

- index records may mirror confidence state
- index records must not change confidence state autonomously

## Stale State Concepts

### stale_due_to_age

Memory has not been reviewed within its expected window.

### stale_due_to_contradiction

Memory has active unresolved contradiction links.

### stale_due_to_lineage_gap

Memory lacks required source path, timestamp, report id, or evidence references.

### stale_due_to_governance_change

Memory references policy or architecture superseded by newer governance.

### stale_due_to_replay_context

Memory cites replay context that has newer contradictory or superseding review state.

## Compact-State Linkage

The memory index should support compact-state cognition by summarizing:

- active research phase
- highest utility next action
- unresolved contradiction count
- evidence promotion blockers
- stale memory count
- highest severity governance warning
- bounded retrieval pointers

Compact state should remain the first research memory entry point after startup.

## Future Storage Concepts

### Local JSONL Index

Future path concept:

```text
hermes_research_worker/outputs/memory/research_memory_index.jsonl
```

Rules:

- append-only or deterministic regenerate after approval
- no secrets
- no raw runtime artifact copy
- references only
- no broad scan inputs unless operator-approved

Phase 21A status:

- design only; no file created

### Obsidian Index Summary

Future path concept:

```text
obsidian_quant_research_os/90_MASTER_INDEX/RESEARCH_MEMORY_INDEX.md
```

Rules:

- operator-readable
- compact pointers only
- no bulk note rewrites

### Compact-State Summary

Future path concept:

```text
obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md
```

Rules:

- update only in a future approved phase
- summary only
- no hidden authority

## Governance-Safe Integration Boundaries

### Research State Engine

May later consume:

- memory index summary
- stale memory count
- next review action

Must not:

- rewrite facts
- resolve contradictions

### Evidence Promotion Layer

May later consume:

- evidence references
- confidence state mirror
- contradiction block state

Must not:

- promote facts from index alone

### Contradiction Governance

May later consume:

- contradiction references
- stale due to contradiction markers

Must not:

- auto-resolve contradictions

### Obsidian Memory

May later store:

- bounded index summaries
- references to canonical notes

Must not:

- broad scan or bulk rewrite vault without approval

### Runtime Repository

May be referenced only through approved evidence paths and summaries.

Must not:

- be mutated
- be scanned broadly
- be used for live runtime authority

## Hidden Authority Prohibition

The index must not contain hidden ranking authority.

Any future priority, relevance, or retrieval score must include:

- visible input fields
- explainable weighting
- source references
- operator-reviewable output

## Roadmap

### Phase A: Passive Indexing

Design and create schema-backed passive index candidates over explicitly approved documents.

Authority:

- observability only

### Phase B: Scoped Retrieval

Use compact-state and index pointers to retrieve only task-relevant documents.

Authority:

- bounded retrieval only

### Phase C: Replay/Evidence Linkage

Connect research memory to replay/evidence summaries through references.

Authority:

- no replay execution

### Phase D: Contradiction-Aware Retrieval

Surface active contradictions before claims are reused.

Authority:

- block confidence propagation, not truth resolution

### Phase E: Research Continuity Intelligence

Summarize stale memory, next review actions, and topic continuity.

Authority:

- advisory only

## Phase 21A Status

This document is design only.

No Hermes code was created or modified.
No JSONL index was created.
No compact state was modified.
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
