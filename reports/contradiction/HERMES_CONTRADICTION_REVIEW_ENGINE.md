# Hermes Contradiction Review Engine

Generated: 2026-05-19
Phase: 20A design and governance only
Authority: research/governance only, no runtime authority

## Purpose

The Hermes Contradiction Review Engine is a future passive governance layer for detecting and documenting conflicting claims in the Quant Cognition OS.

It may:

- detect potentially conflicting claims
- classify contradiction type and severity
- preserve evidence lineage
- queue operator review
- lower or freeze confidence while review is pending
- prevent stale truth propagation

It must not:

- decide truth automatically
- promote facts automatically
- reject claims automatically
- run replay jobs
- mutate runtime code
- create autonomous execution loops

## Core Principle

A contradiction is not a verdict.

It is an operator-reviewable signal that two or more claims, evidence records, interpretations, or governance states cannot all be treated as simultaneously reliable without additional review.

## Contradiction Taxonomy

### REPLAY_CONTRADICTION

A replay-derived summary conflicts with another replay-derived summary, expected replay outcome, or replay evidence classification.

Example:

- One replay report says a pattern supports a weak signal.
- Another replay report says the same pattern is inconclusive or contradicts it.

Governance response:

- queue operator review
- preserve both report references
- block fact promotion until reviewed

### STALE_PROMOTED_FACT

A previously promoted fact or high-confidence statement becomes questionable because newer evidence, governance policy, or research state conflicts with it.

Governance response:

- mark confidence as stale
- require operator review before reuse
- prevent propagation into new summaries as settled truth

### CONFLICTING_REPLAY_CONCLUSION

Two human-readable conclusions derived from replay or replay-adjacent evidence disagree, even if the raw evidence files are not directly compared.

Governance response:

- preserve each conclusion and source report
- require lineage review
- do not choose a winner automatically

### EVIDENCE_MISMATCH

A claim references evidence that does not support the stated conclusion, has missing source linkage, or has inconsistent metadata.

Governance response:

- flag source linkage issue
- require evidence repair or downgrade
- prevent promotion until lineage is complete

### DUPLICATE_HYPOTHESIS

Two hypotheses describe the same or overlapping research idea with different wording, maturity, or evidence state.

Governance response:

- recommend consolidation or cross-linking
- do not delete either note automatically
- preserve uncertainty and source history

### RUNTIME_RESEARCH_MISMATCH

Research memory claims something about runtime behavior that is not supported by runtime reports, source references, or approved evidence.

Governance response:

- flag as runtime-sensitive
- require evidence citation
- block any runtime implication
- no runtime inspection beyond approved evidence paths

### OUTDATED_GOVERNANCE_TRUTH

An AI workflow rule, governance document, or operator policy conflicts with newer approved repository architecture or safety constraints.

Governance response:

- flag policy drift
- queue governance review
- prefer newest operator-approved architecture pending review, without rewriting old records

### CONFLICTING_AI_INTERPRETATION

Two AI-generated summaries interpret the same evidence differently or present different confidence states.

Governance response:

- mark as interpretation conflict
- require source evidence comparison
- prevent either interpretation from being promoted without operator review

### FACT_CANDIDATE_CONFLICT

A fact candidate has unresolved contradiction pressure from weak signals, replay review, OOS needs, or contrary operator notes.

Governance response:

- freeze promotion
- add contradiction lineage
- queue operator review

### SOURCE_IDENTITY_CONFLICT

Two records appear to cite the same source but disagree on path, timestamp, run id, hash, session id, or originating command.

Governance response:

- mark lineage as inconsistent
- require source identity repair
- avoid downstream reuse as validated evidence

## Severity Model

### LOW

Definition:

- wording conflict, duplicate hypothesis, minor metadata mismatch, or uncertainty phrasing drift
- no immediate impact on fact promotion, runtime safety, or replay conclusions

Default action:

- queue for low-priority review
- add cross-link recommendation
- do not block unrelated work

### MEDIUM

Definition:

- conflicting research interpretation, evidence mismatch, or stale confidence state that could affect research prioritization

Default action:

- queue operator review
- lower confidence on impacted claim
- block promotion of directly impacted claim

### HIGH

Definition:

- conflict affects replay interpretation, evidence promotion, operator queue priority, or a governance-critical policy

Default action:

- freeze fact promotion for impacted claims
- mark review as required before reuse
- summarize contradiction in research state

### CRITICAL

Definition:

- conflict could imply unsafe runtime action, live-readiness confusion, wallet/risk/strategy/execution impact, or false operator approval

Default action:

- escalate immediately to operator queue
- block automatic propagation
- assert no runtime authority
- require explicit operator resolution

## Lifecycle

```text
detected -> queued -> under_review -> unresolved
                         |              |
                         v              v
                 operator_resolved -> archived
```

### detected

Hermes or an operator identifies a potential contradiction.

Allowed behavior:

- record candidate metadata
- label as unverified contradiction candidate

Forbidden behavior:

- deciding the truth
- modifying facts

### queued

The contradiction is placed in an operator-reviewable queue.

Allowed behavior:

- assign severity
- identify impacted claims
- identify missing evidence

### under_review

An operator or authorized reviewer is examining the contradiction.

Allowed behavior:

- attach additional evidence references
- adjust severity
- request validation

### unresolved

The contradiction remains open after review or lacks enough evidence.

Allowed behavior:

- keep impacted claims confidence-limited
- keep promotion blocked

### operator_resolved

The operator records a resolution, such as superseded, confirmed contradiction, false alarm, duplicate, or evidence repaired.

Allowed behavior:

- update contradiction status
- recommend downstream note updates

Forbidden behavior:

- automatic FACTS.md promotion

### archived

The contradiction is retained for audit/history after resolution or supersession.

Allowed behavior:

- preserve lineage and resolution note
- keep archived record searchable by explicit index

## Evidence Lineage Model

Each contradiction record should preserve:

- contradiction id
- contradiction type
- severity
- lifecycle status
- impacted claim id or text
- source file path
- source claim excerpt or claim summary
- originating report path
- originating command, if known and safe
- report timestamp
- observation timestamp
- run id, session id, or artifact id, if available
- confidence state before contradiction
- confidence state after contradiction
- evidence references
- promotion state
- impacted maturity stage
- operator review owner/status
- resolution record, if any

## Proposed Schema

```yaml
contradiction_id: CR-YYYYMMDD-001
status: detected
severity: MEDIUM
type: EVIDENCE_MISMATCH
impacted_claim:
  claim_id: WS-000
  claim_text: "Claim under review"
  maturity_stage: WEAK_SIGNAL
lineage:
  source_file: "obsidian_quant_research_os/..."
  source_claim: "Claim summary or excerpt"
  originating_report: "runtime/reports/..."
  report_timestamp: "YYYY-MM-DDTHH:MM:SSZ"
  observed_at: "YYYY-MM-DDTHH:MM:SSZ"
  run_id: null
confidence:
  before: LOW
  after: LOWERED_PENDING_REVIEW
promotion:
  current_state: BLOCKED_BY_CONTRADICTION
  fact_auto_promoted: false
evidence:
  supports:
    - "path or note reference"
  contradicts:
    - "path or note reference"
  inconclusive:
    - "path or note reference"
operator_review:
  required: true
  owner: operator
  next_action: "Review lineage and decide whether to repair, downgrade, or archive."
safety:
  runtime_authority: false
  replay_execution_authority: false
```

## Operator Review Queue Design

Queue fields:

- queue id
- contradiction id
- severity
- type
- impacted claim
- impacted note/report
- why queued
- evidence needed
- next operator action
- blocked promotion target
- date detected
- last reviewed
- review status

Queue ordering should prefer:

1. CRITICAL runtime-safety contradictions
2. HIGH replay/evidence-promotion contradictions
3. MEDIUM research-state contradictions
4. LOW duplicate or wording conflicts

## Governance Boundaries

Hermes contradiction review has no authority to:

- run trading runtime
- run replay jobs
- change strategy
- change wallet, risk, or execution code
- modify replay logic
- promote FACTS.md automatically
- delete notes
- auto-resolve contradictions
- treat AI interpretation as ground truth

Hermes contradiction review may:

- create reviewable contradiction records in approved future write targets
- update advisory queues after operator approval
- lower confidence or block promotion in governance metadata
- cite evidence lineage
- recommend next validation steps

## Future Roadmap

### Phase A: Schema and Design

Deliverables:

- contradiction taxonomy
- severity model
- lifecycle model
- lineage schema
- governance policy

Authority:

- design only

### Phase B: Passive Contradiction Detection

Deliverables:

- deterministic scanner over bounded approved files
- no broad vault scan
- no model call required
- candidate contradiction list

Authority:

- read-only detection
- no resolution

### Phase C: Operator Review Queue

Deliverables:

- `12_CONTRADICTIONS` queue notes
- operator dashboard summary
- review status transitions

Authority:

- queue management only

### Phase D: Research-Memory Integration

Deliverables:

- research state can reference unresolved contradiction counts
- evidence promotion can block fact candidates with active contradictions
- Obsidian notes can link to contradiction ids

Authority:

- research memory only

### Phase E: Replay/Evidence Lineage Intelligence

Deliverables:

- replay report lineage index
- source identity validation
- evidence mismatch detection
- stale conclusion detection

Authority:

- no replay execution
- no runtime mutation

## Safe Future Integration Points

### Research State Engine

May consume:

- unresolved contradiction count
- highest severity
- impacted weak signals
- next operator review action

Must not:

- resolve contradiction
- promote facts

### Evidence Promotion Layer

May consume:

- contradiction status for a claim
- promotion block state
- lineage completeness

Must not:

- bypass operator review
- auto-promote while contradiction is unresolved

### Obsidian Memory

May store:

- contradiction records
- review queue
- archived resolutions
- cross-links to impacted notes

Must not:

- bulk rewrite vault
- delete notes

### Replay Reports

May reference:

- report path
- run id
- timestamp
- conclusion summary

Must not:

- run replay
- mutate replay logic

### Governance Summaries

May include:

- active contradiction summary
- severity distribution
- stale-truth warnings
- operator next action

Must not:

- convert unresolved contradiction into a decision

## Future Implementation Constraints

- bounded file set only
- deterministic first, model-assisted only after operator approval
- no broad vault scan
- no runtime repo mutation
- explicit allowed write targets per phase
- exact-path staging only if committed later
- every contradiction must cite at least two sources or one direct conflict with a claim under review
- unresolved contradictions must block FACT promotion for impacted claims

## Phase 20A Output Status

This document is design only.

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
