# Phase 23B Daily Research Operating Cycle

Date: 2026-05-19
Mode: Operational workflow design only
Workspace: `C:\quant\Quant-Lifecycle-Intelligence-Engine`
Runtime authority: None

## Purpose

Define the first practical day-to-day operating cycle for Hermes, Obsidian, operators, and AI research sessions in the Quant Cognition OS.

This is a workflow design only. It does not implement automation, mutate the vault, inspect runtime trading code, execute replay, promote facts, resolve contradictions, or create autonomous research loops.

## Operating Principle

Start compact. Choose one task. Retrieve narrowly. Work in an operator-visible session. Append with lineage only when authorized. Carry unresolved items forward. Stop before runtime authority or truth mutation.

## Canonical Operating Paths

Canonical cognition root:

```text
C:\quant\Quant-Lifecycle-Intelligence-Engine
```

Protected runtime repo:

```text
C:\quant\Polymarket-Adaptive-Quant-Engine-v.1
```

Daily work should begin in the canonical cognition root. Runtime remains a protected sibling repo and is not part of normal research-cycle operation.

## Daily Startup Cycle

The daily cycle begins with a startup packet. The packet is not source evidence; it is a bounded session initializer.

### Step 1: Confirm Scope And Boundaries

Confirm:

- cognition root is `C:\quant\Quant-Lifecycle-Intelligence-Engine`
- runtime repo is out of scope
- replay execution is out of scope
- broad vault scan is out of scope
- allowed write targets, if any, are explicit
- one task-relevant skill will be selected

Stop if the operator request requires runtime mutation, replay execution, secrets, broad scanning, or autonomous note rewriting.

### Step 2: Load Mandatory Startup Context

Read only:

```text
shared_ai_bootstrap\START_HERE_FOR_ALL_AGENTS.md
shared_ai_bootstrap\SKILL.md
obsidian_quant_research_os\90_MASTER_INDEX\QUANT_OS_COMPACT_STATE.md
obsidian_quant_research_os\90_MASTER_INDEX\MASTER_QUANT_OS_INDEX.md
one task-relevant skill
```

Startup output:

```yaml
startup_packet:
  canonical_root_confirmed: true
  runtime_boundary_confirmed: true
  compact_state_read: true
  master_index_read: true
  selected_skill: "path"
  broad_scan_used: false
  replay_executed: false
```

### Step 3: Load Continuity Snapshot Or Handoff Pointer

If available and directly in scope, load the latest approved continuity snapshot or handoff pointer.

Rules:

- Use only approved or explicitly requested handoff material.
- Treat snapshot or handoff state as derived, not truth.
- Check stale state before relying on it.
- Do not use handoff content to bypass compact-state startup.

### Step 4: Load Active Research Frontier

Derive the active frontier from compact state, selected skill, and any approved handoff pointer.

Frontier fields:

```yaml
active_frontier:
  phase: "short phase"
  active_theme: "short theme"
  confidence_state: "NEEDS_EVIDENCE|WEAK_SIGNAL|INCONCLUSIVE|REVIEW_REQUIRED|OPERATOR_REVIEWED"
  blockers: []
  unresolved_contradictions: []
  stale_items: []
  next_safe_action: "operator-reviewable action"
```

### Step 5: Choose One Daily Work Mode

Allowed daily work modes:

- hypothesis work
- replay research review
- evidence linkage
- contradiction observation
- governance update planning
- session handoff
- continuity update candidate

Only one work mode should be primary in a session. If multiple modes are needed, split them into separate bounded sessions.

## Practical Research-Session Workflow

### 1. Session Intent

Define:

```yaml
session_intent:
  work_mode: "hypothesis|replay_review|evidence_linking|contradiction_observation|handoff|governance"
  selected_skill: "path"
  expected_outputs:
    - "draft summary"
    - "append proposal"
    - "handoff packet"
  allowed_write_targets: []
```

### 2. Scoped Retrieval

Before reading beyond startup:

- list exact files to read
- state why each is needed
- cap the document count
- exclude runtime code and secrets

Default cap:

```text
startup files + one skill + up to five task-specific documents
```

If more is needed, stop and ask for operator approval.

### 3. Research Work

Allowed:

- summarize known state
- compare claims as unresolved
- identify missing evidence
- link approved evidence references
- prepare append-only note updates
- prepare contradiction review packets
- prepare handoff drafts

Forbidden:

- automatic truth mutation
- runtime instruction generation
- replay execution
- broad scans
- autonomous note rewriting
- hidden memory ranking

### 4. Evidence And Lineage

Every meaningful claim should carry:

- source path
- source type
- confidence state
- stale state if known
- contradiction state if known
- operator review status if known

If lineage is missing, mark `REVIEW_REQUIRED`.

### 5. Note Append Discipline

Use append-first updates only when authorized.

Append block:

```markdown
## Daily Research Update - YYYY-MM-DD

Session mode:
- ...

Sources:
- path:
  reason:

Observation:
- confidence_state:
- summary:

Lineage:
- evidence_ref:
- contradiction_ref:
- handoff_ref:

Unresolved:
- ...

Operator action:
- review | approve | defer | request_evidence
```

## Practical Replay-Research Workflow

Replay research is evidence-centered and operator-controlled. It must not execute replay jobs in the daily operating cycle.

### Replay Review Inputs

Allowed inputs:

- compact-state replay summaries
- approved replay result intake summaries
- operator-provided replay artifacts
- existing replay plan review notes
- evidence promotion summaries

Forbidden inputs:

- runtime source-code inspection
- unapproved raw runtime artifacts
- replay command execution
- replay logic modification

### Replay Review Cycle

1. Confirm replay task is review-only.
2. Identify exact replay summary or plan under review.
3. Record evidence lineage.
4. Classify the review posture:
   - supports
   - contradicts
   - inconclusive
   - needs review
   - missing lineage
5. Link any impacted weak signal, hypothesis, or blocker.
6. Prepare append-only research note or handoff draft.
7. Stop before replay execution or FACT promotion.

### Replay Research Output

```yaml
replay_research_review:
  source_ref: "exact path or operator-provided ref"
  review_mode: "summary_only"
  replay_executed: false
  runtime_code_inspected: false
  classification: "supports|contradicts|inconclusive|needs_review"
  impacted_claims: []
  confidence_state: "WEAK_SIGNAL|INCONCLUSIVE|REVIEW_REQUIRED"
  next_safe_action: "operator review or evidence request"
```

## Practical Contradiction-Review Cadence

Contradiction review is a daily visibility practice, not an automatic truth engine.

### Daily Contradiction Pass

At the beginning or end of a research day:

1. Check compact state for contradiction or blocker posture.
2. Check the selected task's known contradiction references.
3. Carry unresolved items forward.
4. Mark stale contradiction references for review.
5. Escalate only as an operator review recommendation.

### Severity Cadence

Suggested review windows:

- critical: same day
- high: within 3 days
- medium: within 7 days
- low: within 14 days

These are review prompts only. They do not resolve contradictions.

### Contradiction Review Output

```yaml
contradiction_review:
  contradiction_ref: "path or id"
  status: "unresolved|under_review|stale|operator_resolved"
  severity: "critical|high|medium|low|unknown"
  impacted_claims: []
  blocked_outputs:
    - "FACT promotion"
    - "settled summary"
  next_review_action: "operator-reviewable action"
  auto_resolved: false
```

## Session-End / Handoff Cycle

Every session should close with a handoff packet.

### Session-End Checklist

Record:

- session scope
- selected skill
- files read
- files created or modified
- claims touched
- evidence lineage
- unresolved frontier
- contradiction carry-forward
- stale notes
- next retrieval hints
- safety confirmation

### Continuity Update Candidate

A session may recommend a compact-state or continuity update only when there is material operator-facing change:

- new governance baseline
- operator-reviewed contradiction state
- active blocker changed
- major evidence intake summary
- new next safe action

The session must not update compact state automatically.

### Handoff Packet

```yaml
handoff_packet:
  session_scope: "short scope"
  selected_skill: "path"
  files_read: []
  files_created_or_modified: []
  active_frontier: []
  unresolved_items: []
  contradiction_carry_forward: []
  stale_items: []
  next_retrieval:
    - path: "exact path"
      reason: "why"
  continuity_update_candidate: false
  safety:
    runtime_behavior_changed: false
    replay_executed: false
    fact_auto_promoted: false
    contradictions_auto_resolved: false
```

## Operator Discipline Model

The operator-facing daily discipline is:

1. Start from compact state, not memory.
2. Pick one primary work mode.
3. Retrieve exact files only.
4. Prefer indexes and handoffs before source notes.
5. Append visibly; do not rewrite silently.
6. Preserve uncertainty.
7. Carry contradictions forward.
8. Promote nothing automatically.
9. Close with a handoff.
10. Stop when scope would touch runtime, replay execution, secrets, or broad scans.

## Daily Cycle Summary

```text
startup
  -> compact state
  -> master index
  -> one skill
  -> approved continuity/handoff pointer
  -> active frontier
  -> one work mode
  -> scoped retrieval
  -> research/review/draft
  -> append proposal or report
  -> contradiction/stale carry-forward
  -> handoff packet
  -> stop
```

## Future Roadmap

### Phase A: Daily Operational Cycle

Create a dry-run daily startup and handoff checklist using the cycle in this document.

Authority:

- operator-visible workflow only

### Phase B: Continuity-Assisted Workflows

Use approved continuity snapshots and handoffs to resume scoped work without broad scans.

Authority:

- derived continuity only

### Phase C: Replay/Evidence Operational Linking

Link approved replay and evidence summaries to hypotheses, weak signals, and blockers.

Authority:

- evidence lineage only; no replay execution

### Phase D: Contradiction-Aware Research Workflows

Surface unresolved contradiction state before claim reuse and before promotion proposals.

Authority:

- review prompts only; no auto-resolution

### Phase E: Governed Long-Lived Research Operations

Support multi-day research threads with lineage, stale-state review, operator checkpoints, and safe handoff continuity.

Authority:

- advisory cognition support only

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

