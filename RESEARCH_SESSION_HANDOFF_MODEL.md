# Phase 23A Research Session Handoff Model

Date: 2026-05-19
Mode: Research workflow design only
Workspace: `C:\quant\Quant-Lifecycle-Intelligence-Engine`
Runtime authority: None

## Purpose

Define a practical handoff model for Hermes, Obsidian, operators, and AI research sessions. The model preserves continuity without broad scans, hidden memory mutation, automatic truth changes, or runtime authority.

## Handoff Principle

Every research session should leave the next session a small, explicit, review-aware trail.

The handoff is derived state. It is not source evidence, not a FACT ledger, not a contradiction resolver, and not a runtime instruction.

## Handoff Creation Triggers

Create a handoff draft when:

- a research workflow session ends
- a governance or continuity phase completes
- a bounded retrieval task changes the active frontier
- an evidence summary is drafted
- a contradiction review is prepared
- stale state or missing lineage is discovered

Do not create a handoff for:

- raw logs
- temporary scratch work
- unsupported speculation
- every minor note edit
- replay output without approved intake
- runtime artifacts

## Handoff Lifecycle

### Draft Handoff

State:

```text
DRAFT
```

Purpose:

- Capture current session context for operator review.

Rules:

- Include files read and write targets.
- Mark unresolved items.
- Do not update compact state automatically.

### Reviewed Handoff

State:

```text
OPERATOR_REVIEWED
```

Purpose:

- Preserve an operator-accepted continuity trail.

Rules:

- Keep lineage references.
- Record operator decision.
- Do not convert to FACT.

### Superseded Handoff

State:

```text
SUPERSEDED
```

Purpose:

- Keep an older handoff visible while pointing to newer continuity state.

Rules:

- Add superseded marker.
- Link successor.
- Do not delete prior handoff content.

### Archived Handoff

State:

```text
ARCHIVED
```

Purpose:

- Retain obsolete but potentially useful session context.

Rules:

- Include archive reason.
- Preserve source refs.
- Exclude from active startup unless directly requested.

## Session Handoff Template

```markdown
## Session Handoff - YYYY-MM-DD HH:MM

Status:
- DRAFT | OPERATOR_REVIEWED | SUPERSEDED | ARCHIVED

Session scope:
- ...

Selected skill:
- ...

Startup files read:
- ...

Additional files read:
- path:
  reason:

Files created or modified:
- path:
  change_type: created | appended | updated | none
  operator_authorized: yes | no | not_required

Research themes touched:
- theme:
  confidence_state:
  source_refs:

Evidence basis:
- source:
  evidence_type:
  confidence_state:

Contradiction carry-forward:
- contradiction_ref:
  status:
  impacted_claim:
  next_review_action:

Stale or review-required items:
- item:
  reason:
  next_review_action:

Continuity linkage:
- prior_handoff:
- continuity_snapshot:
- successor_expected:

Next recommended retrieval:
- exact_file_or_index:
  reason:
  max_documents:

Next safe operator action:
- ...

Safety confirmation:
- Runtime behavior changed: No
- Live behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Runtime repo modified: No
- Contradictions auto-resolved: No
- FACT auto-promoted: No
- Secrets exposed: No
- Replay/trading runtime executed: No
```

## Minimal Handoff Packet

When context budget is tight, use this compact version:

```yaml
handoff_id: "RSH-YYYYMMDD-001"
status: "DRAFT"
session_scope: "short scope"
selected_skill: "path"
files_read: []
files_created_or_modified: []
active_themes: []
unresolved_items: []
contradiction_refs: []
stale_refs: []
next_retrieval:
  - path: "exact path"
    reason: "why"
next_safe_operator_action: "operator-reviewable action"
safety:
  runtime_authority: false
  replay_executed: false
  fact_auto_promoted: false
  contradictions_auto_resolved: false
```

## Continuity Linkage Model

Each handoff should point backward and forward.

Backward links:

- prior handoff id
- prior continuity snapshot id
- source compact-state timestamp
- selected skill
- source reports or notes

Forward links:

- next recommended retrieval
- next operator action
- pending contradiction review
- pending evidence lineage review
- stale-note review target

Handoff links should be exact paths or stable ids, not vague references.

## Unresolved Research Frontier

The unresolved frontier is the set of work that must remain visible across sessions.

Frontier item fields:

```yaml
frontier_item:
  id: "FRONTIER-YYYYMMDD-001"
  type: "missing_evidence|contradiction|stale_note|lineage_gap|operator_review|governance_gap"
  description: "short description"
  source_refs: []
  confidence_state: "NEEDS_EVIDENCE|WEAK_SIGNAL|INCONCLUSIVE|REVIEW_REQUIRED"
  blocked_promotion: true
  next_safe_action: "operator-reviewable action"
```

Frontier items must not be hidden simply because a new summary was written.

## Next Recommended Retrieval

Next retrieval should be deterministic and bounded.

Fields:

```yaml
next_retrieval:
  retrieval_goal: "why this is needed"
  startup_required: true
  selected_skill_hint: "optional"
  documents:
    - path: "exact path"
      reason: "lineage|contradiction|stale_check|governance"
  max_documents: 5
  excluded_boundaries:
    - "runtime trading code"
    - "secrets"
    - "broad vault scan"
```

If a future session needs more than the bounded set, it should ask for operator approval before expanding retrieval.

## Contradiction Carry-Forward

Contradictions must remain visible until operator review changes their status.

Carry-forward fields:

```yaml
contradiction_carry_forward:
  contradiction_ref: "CR-or-path"
  status: "unresolved|under_review|operator_resolved|stale"
  impacted_claim: "claim summary"
  blocked_outputs:
    - "FACT promotion"
    - "settled summary"
  next_review_action: "review source lineage"
```

Forbidden:

- Dropping contradiction context in later handoffs.
- Choosing the true side automatically.
- Rewriting source notes to remove conflict.
- Promoting a claim affected by unresolved contradiction.

## Stale-State Carry-Forward

Stale state should reduce confidence and trigger review.

Fields:

```yaml
stale_item:
  source_ref: "path"
  stale_reason: "age|new_governance|contradiction|missing_lineage|superseded_replay"
  confidence_impact: "lower confidence; review required"
  next_review_action: "exact action"
```

Stale does not mean false. It means the next session must review before relying on the content.

## Operator Review Checkpoints

Operator review is required before:

- FACT promotion
- contradiction resolution
- compact-state replacement
- source-note rewriting
- archive status changes
- deletion or move operations
- runtime scope expansion
- replay execution
- changing handoff state from DRAFT to OPERATOR_REVIEWED

Hermes may prepare review packets but must not approve them.

## Storage Concept

Future storage options, subject to approval:

```text
obsidian_quant_research_os\09_OPERATOR\SESSION_HANDOFFS.md
obsidian_quant_research_os\00_DAILY\YYYY-MM-DD.md
hermes_research_worker\outputs\continuity\research_session_handoffs.jsonl
```

Rules:

- Append-only by default.
- No secrets.
- No raw runtime artifact copies.
- No runtime repo mutation.
- No autonomous write loop.
- Operator-approved write target required.

This phase creates no storage location and writes no Obsidian note.

## Handoff To Compact State

A handoff may recommend a compact-state update only when there is a material operator-facing state change:

- new governance baseline
- new continuity baseline
- operator-reviewed contradiction state
- major evidence intake summary
- active blocker change
- new next safe action

Handoff must not update compact state automatically.

## Governance-Safe Boundaries

The handoff model prohibits:

- autonomous vault mutation
- hidden memory rewriting
- automatic truth mutation
- autonomous replay conclusions
- broad vault scan
- runtime code inspection for cognition tasks
- runtime repo mutation
- secret handling
- autonomous research loops

The handoff model allows:

- draft handoff generation
- missing lineage warnings
- stale-state warnings
- contradiction carry-forward
- bounded next retrieval suggestions
- operator review packet creation

## Roadmap Alignment

### Phase A: Operational Startup Workflow

Create a dry-run startup packet that includes selected skill, retrieval scope, active themes, and safety boundaries.

### Phase B: Scoped Note Lifecycle

Define and apply note lifecycle states for draft, research, evidence, replay summary, contradiction review, and archive notes.

### Phase C: Continuity-Aware Retrieval

Use latest reviewed handoff or continuity snapshot as a bounded retrieval pointer after startup.

### Phase D: Contradiction-Aware Research Continuity

Carry unresolved contradiction state forward until operator review.

### Phase E: Governed Long-Lived Research Workflows

Support durable research themes through lineage, stale-state review, and operator-controlled compact-state updates.

## Safety Confirmation

Runtime behavior changed: No

Live behavior changed: No

Trading runtime modified: No

Replay logic modified: No

Runtime repo modified: No

Contradictions auto-resolved: No

FACT auto-promoted: No

Merge performed: No

Secrets exposed: No

Replay/trading runtime executed: No

