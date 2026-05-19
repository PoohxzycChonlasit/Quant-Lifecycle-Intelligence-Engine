# Contradiction Observability Flow

Generated: 2026-05-19
Phase: 20B observability only
Authority: passive detection design, no resolution authority

## Purpose

This document defines the passive flow for contradiction observability in Hermes and the Quant Cognition OS.

The flow records contradiction candidates and queues review without deciding truth.

## Flow Summary

```text
detection
  -> queued observation
  -> operator review candidate
  -> unresolved persistence
  -> later operator resolution or archive
```

Phase 20B stops at design. No detector, queue, JSONL store, or integration code is created.

## Stage 1: Detection

Detection means a passive process or operator notices a possible inconsistency.

Allowed signals:

- duplicate claims
- conflicting replay summaries
- stale promoted facts
- timestamp mismatch
- confidence mismatch
- replay-vs-memory disagreement
- governance inconsistency
- source identity mismatch
- conflicting AI-generated interpretation

Allowed output:

- contradiction candidate object
- visible signal type
- source references

Forbidden output:

- truth decision
- automatic resolution
- automatic deletion
- automatic fact promotion
- runtime instructions

## Stage 2: Queued Observation

A queued observation is a candidate that should remain visible but is not yet a reviewed contradiction.

Required fields:

- contradiction id
- signal type
- contradiction type
- provisional severity
- source A
- source B
- conflict summary
- review status
- next operator action

Queue behavior:

- append or update candidate visibility
- preserve source references
- keep uncertainty explicit

## Stage 3: Operator Review Candidate

A candidate becomes operator-reviewable when it may affect:

- fact promotion
- replay interpretation
- research state
- governance policy
- runtime-sensitive claims

Operator review should answer:

- Is this a real contradiction?
- Is it a duplicate?
- Is it stale policy?
- Is it incomplete evidence lineage?
- Is it a false alarm?
- What validation is needed?

Hermes may recommend, but not decide.

## Stage 4: Unresolved Persistence

Unresolved candidates persist until operator review resolves them.

While unresolved:

- impacted fact promotion remains blocked
- confidence remains lowered or frozen
- research state may display active contradiction pressure
- summaries must avoid treating the impacted claim as settled

No automatic expiry should hide unresolved contradictions.

## Stage 5: Later Resolution Or Archive

Resolution is outside Phase 20B.

Future allowed operator outcomes:

- confirmed contradiction
- false alarm
- duplicate hypothesis
- stale claim superseded
- evidence repaired
- unresolved pending more evidence
- archived as historical

Only operator-approved workflows may mark resolution.

## Passive Signal Model

### duplicate_claims

Inputs:

- two claim texts
- entity or weak-signal id
- maturity states

Observation:

- likely duplicate or overlap

Safety:

- no note deletion
- no automatic merge

### conflicting_replay_summaries

Inputs:

- replay summary A
- replay summary B
- support direction labels

Observation:

- support direction conflict

Safety:

- no replay execution
- no conclusion selection

### stale_promoted_facts

Inputs:

- promoted fact or high-confidence claim
- newer contradictory evidence or governance state

Observation:

- possible stale truth propagation risk

Safety:

- no automatic FACTS.md edit

### timestamp_mismatch

Inputs:

- source timestamps
- report timestamps
- observed timestamps

Observation:

- lineage order may be invalid or unclear

Safety:

- no automatic newest-wins rule

### confidence_mismatch

Inputs:

- same claim with conflicting confidence labels

Observation:

- confidence state conflict

Safety:

- no automatic promotion/demotion

### replay_memory_disagreement

Inputs:

- research-memory claim
- replay classification or report summary

Observation:

- memory says one thing, replay lineage says another

Safety:

- no replay execution
- no runtime mutation

### governance_inconsistency

Inputs:

- governance document A
- governance document B
- policy timestamp or architecture phase

Observation:

- policy drift or outdated instruction

Safety:

- no automatic rewrite

### source_identity_mismatch

Inputs:

- report path
- run id
- artifact id
- session id

Observation:

- sources may not be identical or may be mis-cited

Safety:

- no evidence promotion until lineage is repaired

## Storage Architecture Concepts

### JSONL Candidate Log

Purpose:

- durable append-only candidate observations

Future concept:

```text
hermes_research_worker/outputs/contradictions/contradiction_candidates.jsonl
```

Write rule:

- future explicit approval required

### Governance Queue

Purpose:

- operator-readable review queue

Future concept:

```text
obsidian_quant_research_os/12_CONTRADICTIONS/CONTRADICTION_REVIEW_QUEUE.md
```

Write rule:

- future explicit approval required

### Obsidian Linkage

Purpose:

- connect contradiction ids to impacted notes and evidence

Allowed future behavior:

- add links in approved contradiction notes

Forbidden behavior:

- broad vault rewrite

### Research-State Linkage

Purpose:

- summarize unresolved contradiction pressure

Allowed future behavior:

- count and highest severity in compact state or dashboard after approval

Forbidden behavior:

- changing fact status automatically

## Integration Boundaries

### Research State Engine

May later consume:

- count of active candidates
- highest severity
- blocked promotion count
- next operator action

May not:

- resolve candidate
- promote fact

### Evidence Promotion Layer

May later consume:

- contradiction candidate status
- promotion block field
- lineage completeness

May not:

- override unresolved contradiction
- auto-promote

### Obsidian Memory

May later store:

- candidate queue
- review notes
- archived resolution notes

May not:

- delete or rewrite notes automatically
- broad scan vault

### Replay Reports

May later be referenced by:

- path
- timestamp
- run id
- conclusion summary

May not:

- be executed by contradiction observability
- mutate replay logic

### Governance Summaries

May later show:

- stale truth warnings
- active unresolved count
- review status

May not:

- turn unresolved candidates into conclusions

## Implementation Constraints

Future implementation must be:

- passive first
- deterministic first
- bounded to explicit file lists
- dry-run capable
- operator-reviewable
- exact-write-target only

Future implementation must not:

- run runtime
- run replay
- call live services
- expose secrets
- suppress contradictions
- delete records
- auto-resolve candidates
- auto-promote facts
- hide scoring logic
- mutate runtime repo

## Operator Review Display Concept

Candidate queue row:

```text
CR-YYYYMMDD-0001 | MEDIUM | confidence_mismatch | WS-000 | queued_observation | Review source A/B confidence states before promotion.
```

Candidate detail:

- claim under review
- source A
- source B
- conflict summary
- confidence impact
- promotion block
- next validation step

## Phase 20B Stop Condition

Stop after schema and observability flow documents.

No implementation work.
No JSONL file creation.
No Obsidian queue creation.
No Hermes code changes.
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
