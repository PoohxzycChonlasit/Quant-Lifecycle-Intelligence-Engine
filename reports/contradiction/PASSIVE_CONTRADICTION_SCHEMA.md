# Passive Contradiction Detection Schema

Generated: 2026-05-19
Phase: 20B observability only
Authority: passive research observability, no runtime authority

## Purpose

This schema defines how Hermes may record contradiction candidates without deciding truth.

It is designed for passive observation:

- record candidate contradictions
- classify signal type
- preserve lineage references
- expose review status
- keep unresolved observations visible

It must not:

- resolve contradictions
- suppress contradictions
- promote facts
- delete claims
- mutate runtime
- execute replay

## Core Object

A contradiction candidate is an observation that two or more claims, evidence records, timestamps, confidence states, or governance statements may be inconsistent.

Candidate status is not proof.

## Candidate Schema

```yaml
schema_version: "20B.passive_contradiction_candidate.v1"
contradiction_id: "CR-YYYYMMDD-0001"
created_ts: "YYYY-MM-DDTHH:MM:SSZ"
updated_ts: "YYYY-MM-DDTHH:MM:SSZ"
created_by: "hermes_passive_detector"

contradiction_type: "EVIDENCE_MISMATCH"
signal_type: "confidence_mismatch"
severity: "MEDIUM"
review_status: "queued_observation"

source_a:
  source_id: "SRC-A"
  source_type: "obsidian_note"
  source_file: "obsidian_quant_research_os/..."
  source_claim_id: "WS-000"
  source_claim_text: "Claim summary"
  source_timestamp: "YYYY-MM-DDTHH:MM:SSZ"
  confidence_state: "LOW"
  promotion_state: "WEAK_SIGNAL"
  evidence_refs:
    - "path-or-note-reference"

source_b:
  source_id: "SRC-B"
  source_type: "replay_summary"
  source_file: "obsidian_quant_research_os/..."
  source_claim_id: null
  source_claim_text: "Conflicting claim summary"
  source_timestamp: "YYYY-MM-DDTHH:MM:SSZ"
  confidence_state: "INCONCLUSIVE"
  promotion_state: "NEEDS_REVIEW"
  evidence_refs:
    - "path-or-note-reference"

conflicting_claims:
  claim_a: "Claim A normalized summary"
  claim_b: "Claim B normalized summary"
  conflict_summary: "Why these claims appear inconsistent"
  normalized_entity: "optional entity or weak-signal id"

lineage_reference:
  originating_report: "path-or-null"
  originating_command: "help/usage only, if known and safe"
  run_id: null
  session_id: null
  artifact_id: null
  observed_from_index: "optional index or dashboard"

confidence_state:
  candidate_confidence: "LOW"
  impacted_claim_confidence_before: "LOW"
  impacted_claim_confidence_after: "LOWERED_PENDING_REVIEW"
  confidence_reason: "Evidence conflict requires operator review"

impact:
  impacted_maturity_stage: "WEAK_SIGNAL"
  fact_promotion_blocked: true
  runtime_safety_implicated: false
  replay_safety_implicated: false
  governance_policy_implicated: false

operator_review:
  required: true
  queue_target: "future: obsidian_quant_research_os/12_CONTRADICTIONS"
  next_action: "Review sources and decide whether this is a real contradiction, duplicate, stale claim, or false alarm."
  assigned_to: "operator"

safety:
  runtime_authority: false
  replay_execution_authority: false
  auto_resolution: false
  fact_auto_promotion: false
  deletion_authority: false
```

## Required Fields

Minimum required fields:

- `schema_version`
- `contradiction_id`
- `created_ts`
- `contradiction_type`
- `signal_type`
- `severity`
- `review_status`
- `source_a.source_file`
- `source_b.source_file`
- `conflicting_claims.conflict_summary`
- `operator_review.required`
- `safety.runtime_authority`
- `safety.auto_resolution`
- `safety.fact_auto_promotion`

## Allowed Review Status Values

- `detected`
- `queued_observation`
- `operator_review_candidate`
- `unresolved_persistent`
- `false_alarm_pending_operator`
- `operator_resolved`
- `archived`

Only an operator-approved workflow may move a candidate to `operator_resolved` or `archived`.

## Contradiction Types

- `REPLAY_CONTRADICTION`
- `STALE_PROMOTED_FACT`
- `CONFLICTING_REPLAY_CONCLUSION`
- `EVIDENCE_MISMATCH`
- `DUPLICATE_HYPOTHESIS`
- `RUNTIME_RESEARCH_MISMATCH`
- `OUTDATED_GOVERNANCE_TRUTH`
- `CONFLICTING_AI_INTERPRETATION`
- `FACT_CANDIDATE_CONFLICT`
- `SOURCE_IDENTITY_CONFLICT`

## Passive Signal Taxonomy

### duplicate_claims

Two claims appear semantically equivalent or overlapping but have different ids, maturity states, or evidence references.

Observation only:

- recommend review or cross-link
- do not merge notes automatically

### conflicting_replay_summaries

Two replay summaries or replay-adjacent notes disagree on support direction.

Observation only:

- preserve both summaries
- block promotion of impacted claim
- do not execute replay

### stale_promoted_facts

A fact or high-confidence statement appears older than a newer contradictory evidence state or policy.

Observation only:

- mark candidate stale
- queue review
- do not edit FACTS.md automatically

### timestamp_mismatch

Evidence order is ambiguous or timestamps conflict.

Observation only:

- preserve timestamp lineage
- require operator review before choosing newest/authoritative source

### confidence_mismatch

The same claim appears with conflicting confidence states, such as `FACT`, `WEAK_SIGNAL`, and `NEEDS_EVIDENCE`.

Observation only:

- lower downstream confidence pending review
- do not promote or demote automatically

### replay_memory_disagreement

Research memory claims replay support while replay classification says inconclusive, contradicts, missing, or needs review.

Observation only:

- flag as replay-sensitive
- no replay execution authority

### governance_inconsistency

An AI workflow or governance statement conflicts with newer approved architecture, policy, or safety state.

Observation only:

- queue governance review
- do not rewrite old policy automatically

### source_identity_mismatch

Two records appear to refer to the same report or run but differ in path, run id, session id, or artifact id.

Observation only:

- mark lineage incomplete
- prevent promotion until identity is repaired

### conflicting_ai_interpretation

Two AI summaries interpret the same evidence differently.

Observation only:

- treat the conflict as interpretation-level
- require source evidence comparison

## Severity Model

```yaml
LOW:
  description: "Duplicate, wording drift, or low-impact metadata mismatch."
  default_review_status: "queued_observation"
  promotion_block: "only direct impacted claim"

MEDIUM:
  description: "Evidence, confidence, or interpretation mismatch affecting research priority."
  default_review_status: "operator_review_candidate"
  promotion_block: "direct impacted claim"

HIGH:
  description: "Replay conclusion, evidence promotion, or governance-critical contradiction."
  default_review_status: "operator_review_candidate"
  promotion_block: "impacted claim family"

CRITICAL:
  description: "Runtime safety, live readiness, wallet/risk/strategy/execution, or false approval implication."
  default_review_status: "operator_review_candidate"
  promotion_block: "all impacted runtime-sensitive claims"
```

## Storage Concepts

### Local JSONL

Future path concept:

```text
hermes_research_worker/outputs/contradictions/contradiction_candidates.jsonl
```

Rules:

- append-only preferred
- one JSON object per contradiction candidate
- no secrets
- no runtime artifacts copied inline
- paths and ids only

Phase 20B status:

- design only; no JSONL file created

### Governance Queue

Future path concept:

```text
obsidian_quant_research_os/12_CONTRADICTIONS/CONTRADICTION_REVIEW_QUEUE.md
```

Rules:

- operator-readable summary
- one row per candidate
- severity and next action visible
- no automatic resolution

### Obsidian Reference Linkage

Future links may point to:

- impacted claim note
- evidence promotion summary
- replay classification note
- governance policy
- contradiction id

Rules:

- use references, not bulk-copying
- avoid broad vault rewrite

### Research-State Linkage

Future research state may summarize:

- active contradiction count
- highest active severity
- blocked promotion count
- next operator review action

Rules:

- summary only
- no truth mutation

## Implementation Safety Constraints

Future implementation must prohibit:

- runtime mutations
- replay execution
- automatic suppression
- automatic deletion
- automatic promotion
- hidden contradiction scoring
- broad vault scans
- model-only truth decisions
- writing outside approved targets
- copying secrets or raw runtime artifacts into contradiction records

Any score or severity must be explainable with visible fields and reviewable source references.

## Phase 20B Status

This document is schema design only.

No Hermes code was created or modified.
No JSONL store was created.
No Obsidian queue was created.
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
