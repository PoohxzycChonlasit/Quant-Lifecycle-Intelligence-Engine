# Contradiction Review Workflow

Generated: 2026-05-19
Phase: 20C governance workflow design only
Authority: operator-governed review, no autonomous execution

## Purpose

This workflow defines how human operators review contradiction candidates from future Hermes observability systems.

It preserves operator authority over truth transitions and keeps runtime/replay systems isolated.

## Workflow Overview

```text
candidate observed
  -> queued
  -> pending_review
  -> acknowledged
  -> unresolved or operator_resolved
  -> archived or stale
```

No step grants runtime authority.

## Step 1: Candidate Observed

Input:

- passive contradiction candidate
- source references
- conflict summary
- provisional severity

Operator expectation:

- candidate is a signal, not a fact

Allowed transition:

- `queued`

Forbidden:

- automatic resolution
- fact promotion
- source deletion

## Step 2: Queue Triage

Operator reviews queue metadata:

- contradiction type
- severity
- impacted claim
- source A and source B
- confidence state
- promotion block

Possible actions:

- acknowledge
- request evidence
- defer review
- escalate severity
- downgrade severity

Output statuses:

- `pending_review`
- `acknowledged`
- `unresolved`
- `stale`

## Step 3: Evidence Review

Operator inspects cited evidence references.

Review questions:

- Do the sources actually conflict?
- Is one source stale?
- Is the conflict only wording?
- Is there a duplicate hypothesis?
- Is source lineage incomplete?
- Does this affect replay interpretation?
- Does this affect runtime safety?

Possible actions:

- link supporting evidence
- link contradicting evidence
- request more evidence
- mark unresolved
- reject candidate

Forbidden:

- running replay automatically
- mutating runtime
- promoting facts automatically

## Step 4: Severity Review

Operator may adjust severity.

Escalate to HIGH when:

- replay interpretation is impacted
- evidence promotion is blocked
- governance policy may be stale

Escalate to CRITICAL when:

- runtime action could be implied
- live readiness is confused
- wallet, risk, strategy, execution, or replay safety is implicated
- operator approval state is ambiguous

Downgrade when:

- conflict is wording-only
- duplicate candidate is harmless
- source identity mismatch is resolved

Every severity change requires a review note.

## Step 5: Resolution Decision

Operator may choose:

- confirmed contradiction
- false alarm
- duplicate hypothesis
- stale claim superseded
- evidence repaired
- unresolved pending more evidence
- accepted known uncertainty

Resolution does not automatically modify:

- FACTS.md
- runtime files
- replay logic
- evidence promotion records
- source notes

Any downstream update requires a separate approved phase or explicit write target.

## Step 6: Archive Or Persist

Archive when:

- resolved and retained for audit
- superseded but historically useful
- rejected with explanation

Persist unresolved when:

- evidence remains missing
- lineage remains incomplete
- contradiction affects active claims

Stale when:

- evidence references age out
- source paths change
- governance context changes
- newer replay summary supersedes the context

## Review Lineage Model

Every review action should append an event:

```yaml
event_id: "OREV-YYYYMMDD-0001"
contradiction_id: "CR-YYYYMMDD-0001"
operator_id: "OPERATOR_PLACEHOLDER"
event_ts: "YYYY-MM-DDTHH:MM:SSZ"
action: "link_supporting_evidence"
status_before: "pending_review"
status_after: "pending_review"
severity_before: "MEDIUM"
severity_after: "MEDIUM"
note: "Added source reference; conflict remains unresolved."
evidence_refs:
  - "obsidian_quant_research_os/..."
promotion_blocked: true
runtime_authority: false
```

Lineage must be append-only in concept. Corrections should be new review events, not silent rewrites.

## Operator Authority Boundaries

Operators may:

- resolve contradiction status
- request evidence
- link evidence
- adjust severity
- archive/reject with notes
- authorize a later phase to update research memory

Operators may not use this workflow to:

- bypass runtime safety rules
- run replay without separate approval
- mutate runtime code
- expose secrets
- turn unresolved candidates into facts

## AI Assistant Boundaries

AI agents may:

- summarize queue status
- propose next operator action
- format review records
- preserve lineage

AI agents must not:

- mark operator resolution without explicit instruction
- suppress contradiction candidates
- delete conflicting records
- auto-promote FACT
- run replay
- modify runtime repo
- hide severity or priority logic

## Aging And Staleness Workflow

### Aging Review

If unresolved longer than suggested windows:

- CRITICAL: same day
- HIGH: 3 days
- MEDIUM: 7 days
- LOW: 14 days

Operator action:

- refresh evidence
- defer with reason
- escalate if safety risk increases
- archive only with rationale

### Staleness Review

Mark stale when:

- source evidence is superseded
- claim id no longer maps cleanly
- referenced report is obsolete
- replay context has changed
- governance context has changed

Stale does not mean resolved.

## Future UI / Workflow Concepts

### Review Dashboard

Panels:

- critical open contradictions
- high-priority replay/evidence contradictions
- stale unresolved contradictions
- fact candidates blocked by contradiction
- next operator action

### Review Table

Row example:

```text
ORQ-20260519-001 | CR-20260519-001 | HIGH | REPLAY_CONTRADICTION | pending_review | WS-009 | Review replay lineage
```

### Lineage Timeline

Timeline events:

- detected
- queued
- acknowledged
- evidence linked
- severity changed
- marked unresolved
- operator resolved
- archived

### Unresolved Registry

Tracks:

- active contradiction id
- impacted claim
- blocked promotion target
- evidence needed
- age
- next review action

## Future Integration Boundaries

### Research State

May display:

- unresolved count
- highest severity
- blocked promotion count

Must not:

- resolve contradictions
- mutate facts

### Evidence Promotion

May require:

- no unresolved contradiction before promotion

Must not:

- override operator review

### Replay Evidence

May be cited:

- by report path
- by conclusion summary
- by classification state

Must not:

- be executed by review workflow

### Runtime Repository

Must remain untouched.

No contradiction review action can authorize runtime mutation.

## Workflow Safety Constraints

- no automatic truth mutation
- no runtime mutation
- no replay execution
- no automatic suppression
- no hidden scoring authority
- no broad vault scan
- no secret exposure
- no automatic fact promotion

## Phase 20C Stop Condition

Stop after workflow design documents.

No implementation.
No queue creation.
No Git staging, commit, or push.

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
