# Continuity Snapshot Model

Generated: 2026-05-19
Phase: 21B design and continuity only
Authority: snapshot schema design, no autonomous memory mutation

## Purpose

The Continuity Snapshot Model defines the future structure for durable, reviewable research continuity snapshots.

A snapshot is a bounded handoff object for AI sessions and operators. It summarizes continuity state and points to source memory. It is not a source of truth by itself.

## Snapshot Principles

- derived from approved research memory
- compact enough for safe session resume
- lineage-first
- contradiction-aware
- stale-state aware
- operator-reviewable
- no runtime authority
- no hidden ranking
- no autonomous rewriting

## Snapshot Structure

```yaml
snapshot_id: "RCS-YYYYMMDD-0001"
schema_version: "21B.continuity_snapshot.v1"
generated_ts: "YYYY-MM-DDTHH:MM:SSZ"
generated_by: "hermes_or_operator"
generation_mode: "dry_run|approved_write"

scope:
  workspace_root: "C:/quant"
  cognition_repo: "C:/quant"
  runtime_repo: "C:/quant/Polymarket-Adaptive-Quant-Engine-v.1"
  runtime_repo_in_scope: false
  broad_scan_used: false

active_topics:
  - topic_id: "TOPIC-001"
    topic: "weak-signal replay collection"
    category: "replay_evidence"
    status: "active"
    confidence_state: "WEAK_SIGNAL"
    source_refs:
      - "obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md"
    next_safe_action: "operator review of evidence collection plan"

unresolved_items:
  - item_id: "UNRES-001"
    item_type: "contradiction|blocker|stale_memory|missing_evidence"
    severity: "MEDIUM"
    status: "unresolved"
    source_refs:
      - "path-or-note-reference"
    next_review_action: "review source lineage"

confidence_summary:
  fact_count: 0
  fact_count_source: "evidence promotion summary path"
  weak_signal_count: null
  hypotheses_count: null
  promotion_blocked_count: null
  summary_note: "No claim promoted by snapshot."

lineage_references:
  - lineage_id: "LIN-001"
    lineage_type: "compact_state"
    source_ref: "obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md"
    confidence_state: "derived"
    last_reviewed_ts: null

stale_state:
  snapshot_is_stale: false
  stale_reasons: []
  oldest_unresolved_age_days: null
  expired_evidence_refs: []
  outdated_replay_context_refs: []

review_required:
  required: true
  reason: "Snapshot is advisory and must be reviewed before memory mutation."
  operator_action: "confirm scope and write targets for next phase"

safety:
  runtime_behavior_changed: false
  live_behavior_changed: false
  trading_runtime_modified: false
  replay_logic_modified: false
  runtime_repo_modified: false
  contradictions_auto_resolved: false
  fact_auto_promoted: false
  replay_or_trading_runtime_executed: false
```

## Required Snapshot Fields

Minimum required:

- `snapshot_id`
- `schema_version`
- `generated_ts`
- `generation_mode`
- `scope.workspace_root`
- `scope.runtime_repo_in_scope`
- `scope.broad_scan_used`
- `active_topics`
- `unresolved_items`
- `confidence_summary`
- `lineage_references`
- `stale_state`
- `review_required`
- `safety`

## Active Topic Model

Active topics represent research threads, not runtime instructions.

Fields:

- topic id
- topic name
- category
- status
- confidence state
- source references
- related contradictions
- related evidence
- next safe action

Allowed statuses:

- `active`
- `blocked`
- `needs_evidence`
- `under_review`
- `stale`
- `archived`

## Unresolved Item Model

Unresolved items preserve unfinished research continuity.

Types:

- `contradiction`
- `blocker`
- `stale_memory`
- `missing_evidence`
- `lineage_gap`
- `governance_review`

Rule:

- unresolved items must remain visible until operator review.

## Confidence Summary Model

The snapshot may mirror confidence state from source summaries.

It must not:

- inflate fact count
- promote claims
- downgrade claims silently
- hide uncertainty

Any fact count must cite its source.

## Lineage References

Each lineage reference should include:

- lineage id
- lineage type
- source reference
- confidence state
- last reviewed timestamp
- related topic
- related unresolved item

Lineage types:

- `compact_state`
- `governance_policy`
- `contradiction`
- `evidence_promotion`
- `replay_summary`
- `operator_queue`
- `research_memory`

## Continuity Aging Model

### stale_snapshot

Snapshot is stale when:

- older than review window
- compact state changed materially
- governance policy changed
- high-severity unresolved item is older than its review window

### outdated_replay_context

Replay context is outdated when:

- newer replay classification supersedes it
- replay evidence was reclassified
- run/session identity is ambiguous

### unresolved_contradiction_aging

Unresolved contradictions age according to severity:

- CRITICAL: same day
- HIGH: 3 days
- MEDIUM: 7 days
- LOW: 14 days

These windows are review prompts only.

### expired_evidence_lineage

Evidence lineage expires when:

- source path no longer resolves
- report timestamp is missing
- run id/session id is ambiguous
- source evidence no longer supports referenced claim

## Safe Session Resume

Future session resume should:

1. read mandatory startup files
2. select one skill
3. inspect latest approved continuity snapshot
4. check stale state
5. check unresolved items
6. retrieve only bounded source refs required for the task
7. preserve uncertainty in output

Future session resume must not:

- treat snapshot as truth
- mutate memory automatically
- run replay
- inspect runtime source code
- use hidden ranking

## Storage Concept

Future path concept:

```text
hermes_research_worker/outputs/continuity/research_continuity_snapshots.jsonl
```

Rules:

- future approval required
- append-only or deterministic snapshot id
- no secrets
- no raw runtime artifact copy
- no runtime repo mutation

Phase 21B status:

- design only; no storage file created

## Integration Boundaries

### Compact State

May later reference latest snapshot id and stale warning.

### Research Memory Index

May later provide active topic and lineage references.

### Contradiction Governance

May later provide unresolved contradiction summaries.

### Evidence Promotion

May later provide confidence and promotion block state.

### Runtime Repo

Out of scope for continuity snapshot generation unless separately approved.

## Prohibited Behaviors

- autonomous memory rewriting
- hidden memory ranking
- runtime authority
- automatic replay interpretation
- broad vault scan
- FACT auto-promotion
- contradiction auto-resolution
- secret exposure
- raw runtime artifact copying

## Phase 21B Status

This document is schema design only.

No snapshot was generated.
No index was created.
No compact state was modified.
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
