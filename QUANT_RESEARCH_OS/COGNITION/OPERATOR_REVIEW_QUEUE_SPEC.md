# Operator Review Queue Specification

Generated: 2026-05-19
Phase: 20C governance workflow design only
Authority: human operator review, no autonomous resolution

## Purpose

The Operator Review Queue defines how human operators review contradiction candidates produced by future Hermes observability systems.

The queue exists to:

- keep contradiction candidates visible
- preserve evidence lineage
- require human review before truth transitions
- prevent stale or conflicting claims from silently propagating
- document operator decisions

It does not:

- decide truth automatically
- mutate runtime
- run replay jobs
- promote facts automatically
- suppress contradictions automatically

## Queue Record Model

```yaml
queue_id: "ORQ-YYYYMMDD-0001"
contradiction_id: "CR-YYYYMMDD-0001"
created_ts: "YYYY-MM-DDTHH:MM:SSZ"
updated_ts: "YYYY-MM-DDTHH:MM:SSZ"
status: "queued"
severity: "MEDIUM"
contradiction_type: "EVIDENCE_MISMATCH"
signal_type: "confidence_mismatch"

claim_under_review:
  claim_id: "WS-000"
  claim_text: "Claim summary"
  maturity_stage: "WEAK_SIGNAL"
  promotion_blocked: true

sources:
  source_a:
    path: "obsidian_quant_research_os/..."
    claim_summary: "Source A claim"
    confidence_state: "LOW"
    timestamp: "YYYY-MM-DDTHH:MM:SSZ"
  source_b:
    path: "obsidian_quant_research_os/..."
    claim_summary: "Source B claim"
    confidence_state: "INCONCLUSIVE"
    timestamp: "YYYY-MM-DDTHH:MM:SSZ"

operator_review:
  operator_id: "OPERATOR_PLACEHOLDER"
  review_started_ts: null
  review_completed_ts: null
  review_notes: []
  requested_evidence: []
  linked_evidence: []
  prior_review_history: []

resolution:
  outcome: null
  resolution_notes: null
  fact_transition_authorized: false
  archive_authorized: false

safety:
  runtime_authority: false
  replay_execution_authority: false
  auto_resolution: false
  fact_auto_promotion: false
```

## Queue Statuses

### queued

Candidate has entered the operator queue but has not yet been triaged.

Allowed actions:

- acknowledge
- request evidence
- defer review

### pending_review

Candidate needs operator attention and has enough source context to inspect.

Allowed actions:

- start review
- request evidence
- escalate or downgrade severity
- mark unresolved

### acknowledged

Operator has seen the candidate but has not completed review.

Allowed actions:

- add notes
- link evidence
- defer review
- move to pending review

### unresolved

Operator reviewed or partially reviewed the candidate, but no resolution is available.

Allowed actions:

- keep promotion blocked
- request evidence
- mark stale if aging
- revisit later

### operator_resolved

Operator has recorded a decision.

Allowed outcomes:

- confirmed contradiction
- false alarm
- duplicate hypothesis
- stale claim superseded
- evidence repaired
- unresolved but accepted as known risk

Policy:

- resolution does not automatically promote a fact
- downstream changes require explicit authorization

### archived

Candidate is retained for historical lineage after review or supersession.

Policy:

- archive preserves record
- archive does not delete evidence or impacted notes

### rejected

Operator rejects the candidate as not a contradiction.

Policy:

- rejection requires a note
- rejected candidates remain auditable

### stale

Candidate has aged enough that source context, evidence references, or review priority may be outdated.

Policy:

- stale is not resolved
- stale requires refresh or operator closure

## Review Actions

### mark_unresolved

Use when evidence is insufficient or conflict remains open.

Effect:

- status becomes `unresolved`
- fact promotion remains blocked for impacted claim

### request_evidence

Use when the operator needs more source lineage, replay summary references, or governance context.

Effect:

- status remains pending or unresolved
- requested evidence is appended to review record

### link_supporting_evidence

Use when an operator adds a reference that supports one side.

Effect:

- evidence reference is added
- no automatic resolution

### link_contradicting_evidence

Use when an operator adds a reference that contradicts a claim.

Effect:

- evidence reference is added
- severity may be adjusted manually

### downgrade_severity

Use when the candidate is lower risk than initially classified.

Required:

- operator note explaining why

### escalate_severity

Use when runtime safety, replay interpretation, evidence promotion, or governance policy risk is higher than initially classified.

Required:

- operator note explaining why

### archive_contradiction

Use after resolution, supersession, or accepted historical retention.

Required:

- resolution or archive rationale

### defer_review

Use when review is intentionally delayed.

Required:

- reason
- optional revisit date

### reject_candidate

Use when candidate is not a contradiction.

Required:

- rejection reason
- evidence or reasoning reference

## Lineage Tracking

Each review event should preserve:

- operator id placeholder
- review timestamp
- action type
- review note
- evidence references added
- severity before and after
- status before and after
- impacted claim id
- promotion block state

Example event:

```yaml
review_event:
  event_id: "OREV-YYYYMMDD-0001"
  operator_id: "OPERATOR_PLACEHOLDER"
  reviewed_ts: "YYYY-MM-DDTHH:MM:SSZ"
  action: "request_evidence"
  note: "Need the originating replay classification before deciding."
  evidence_refs_added: []
  severity_before: "MEDIUM"
  severity_after: "MEDIUM"
  status_before: "pending_review"
  status_after: "unresolved"
```

## Aging And Staleness

### unresolved_aging

A candidate remains unresolved beyond its expected review window.

Suggested review windows:

- CRITICAL: same day
- HIGH: 3 days
- MEDIUM: 7 days
- LOW: 14 days

These are governance reminders only, not autonomous deadlines.

### stale_contradiction

A contradiction candidate becomes stale when:

- source evidence has been superseded
- claim ids changed
- referenced report moved
- governance policy changed
- review context is older than the active research state

### expired_evidence_reference

An evidence reference becomes expired when:

- path no longer exists
- report identity is ambiguous
- timestamp lineage is broken
- originating run/session is unknown

### obsolete_replay_context

Replay context is obsolete when newer replay classification exists or the original replay evidence is no longer enough to support the claim.

Policy:

- obsolete context does not mean false
- it means operator review needs updated lineage

## Queue Sorting Guidance

Sort by:

1. CRITICAL severity
2. runtime safety implication
3. evidence promotion block
4. replay interpretation impact
5. age
6. operator-deferred revisit date

No hidden scoring authority is allowed. Any priority score must be visible and explainable.

## Governance Boundaries

The queue must not:

- mutate runtime
- execute replay
- auto-resolve contradictions
- auto-promote FACT
- suppress contradictions
- delete notes
- hide scoring logic

The queue may:

- preserve observations
- expose review actions
- show lineage
- keep unresolved items visible
- block promotion pending operator review

## Future UI Concepts

### Governance Dashboard

Displays:

- active contradiction count
- highest severity
- oldest unresolved candidate
- blocked fact candidates
- next operator action

### Contradiction Review Table

Columns:

- queue id
- contradiction id
- severity
- type
- impacted claim
- status
- age
- next action

### Lineage Timeline

Displays:

- candidate creation
- evidence references
- review actions
- severity/status transitions
- resolution/archive record

### Unresolved Contradiction Registry

Displays:

- unresolved candidates
- impacted maturity stage
- promotion block state
- required evidence

## Phase 20C Status

This specification is design only.

No queue file was created.
No Hermes code was modified.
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
