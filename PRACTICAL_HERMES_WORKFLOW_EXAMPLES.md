# Phase 23B Practical Hermes Workflow Examples

Date: 2026-05-19
Mode: Operational workflow examples only
Workspace: `C:\quant\Quant-Lifecycle-Intelligence-Engine`
Runtime authority: None

## Purpose

Provide practical examples for daily Hermes and Obsidian research operations. These examples are operator-visible workflow patterns only. They do not authorize autonomous vault mutation, replay execution, runtime integration, FACT promotion, contradiction resolution, broad scans, or note rewriting.

## Example 1: Daily Startup Packet

Use when beginning a normal research day.

```yaml
daily_startup_packet:
  workspace:
    canonical_cognition_root: "C:\\quant\\Quant-Lifecycle-Intelligence-Engine"
    protected_runtime_repo: "C:\\quant\\Polymarket-Adaptive-Quant-Engine-v.1"
    runtime_repo_in_scope: false
  startup_files:
    - "shared_ai_bootstrap\\START_HERE_FOR_ALL_AGENTS.md"
    - "shared_ai_bootstrap\\SKILL.md"
    - "obsidian_quant_research_os\\90_MASTER_INDEX\\QUANT_OS_COMPACT_STATE.md"
    - "obsidian_quant_research_os\\90_MASTER_INDEX\\MASTER_QUANT_OS_INDEX.md"
  selected_skill: "obsidian_quant_research_os\\13_SKILLS\\RESEARCH_STATE_SKILL.md"
  compact_state_loaded: true
  broad_scan_used: false
  replay_executed: false
  next_step: "derive active research frontier"
```

Operator-readable output:

```text
Startup complete for research workflow.
Runtime is out of scope.
Compact state says current frontier is weak-signal replay evidence collection.
No FACT promotion authority.
No contradiction resolution authority.
```

## Example 2: Active Frontier Review

Use after startup to decide the day’s primary work mode.

```yaml
active_frontier_review:
  source_refs:
    - "obsidian_quant_research_os\\90_MASTER_INDEX\\QUANT_OS_COMPACT_STATE.md"
  active_theme: "weak-signal replay collection"
  confidence_state: "WEAK_SIGNAL"
  known_blockers:
    - "missing replay evidence"
    - "operator approval required for replay execution"
  allowed_daily_modes:
    - "replay summary review"
    - "evidence lineage review"
    - "handoff preparation"
  forbidden_modes:
    - "run replay"
    - "modify runtime code"
    - "promote FACT"
  recommended_mode: "replay summary review"
```

## Example 3: Hypothesis Research Session

Use when working on a hypothesis without promoting it.

```yaml
hypothesis_session:
  session_mode: "hypothesis_work"
  selected_skill: "RESEARCH_STATE_SKILL.md"
  retrieval_scope:
    max_documents: 5
    documents:
      - path: "obsidian_quant_research_os\\90_MASTER_INDEX\\QUANT_OS_COMPACT_STATE.md"
        reason: "current confidence and active frontier"
      - path: "obsidian_quant_research_os\\02_HYPOTHESES\\HYPOTHESES.md"
        reason: "hypothesis source if explicitly selected"
  output:
    type: "draft observation"
    confidence_state: "NEEDS_EVIDENCE"
    fact_auto_promoted: false
  stop_conditions:
    - "needs replay execution"
    - "needs runtime code inspection"
    - "needs broad vault scan"
```

Safe wording:

```text
This remains a hypothesis. Current evidence is insufficient for FACT promotion. Next safe action is operator review of the linked evidence need.
```

## Example 4: Replay Review Without Replay Execution

Use when reviewing approved replay summaries or operator-provided replay results.

```yaml
replay_review:
  session_mode: "replay_review"
  replay_execution_allowed: false
  runtime_code_inspection_allowed: false
  input_type: "approved replay summary or operator-provided artifact"
  review_fields:
    source_ref: "exact path or operator ref"
    run_id: "if available"
    evidence_classification: "supports|contradicts|inconclusive|needs_review"
    impacted_claims: []
    missing_lineage: []
  output:
    append_proposal: true
    fact_promotion: false
    next_safe_action: "operator review"
```

Safe append proposal:

```markdown
## Replay Review - YYYY-MM-DD

Source:
- path:
- run_id:

Review classification:
- INCONCLUSIVE | SUPPORTS | CONTRADICTS | NEEDS_REVIEW

Impacted claims:
- ...

Lineage gaps:
- ...

Operator action:
- review classification before evidence promotion
```

## Example 5: Evidence Linking Session

Use when connecting an evidence summary to a hypothesis, weak signal, or blocker.

```yaml
evidence_linking:
  session_mode: "evidence_linking"
  source_refs:
    - path: "approved evidence summary"
      evidence_type: "replay_summary|operator_review|governance_report"
  target_refs:
    - path: "hypothesis or weak-signal note"
      target_type: "HYPOTHESIS|WEAK_SIGNAL|BLOCKER"
  linkage_result:
    confidence_state: "WEAK_SIGNAL|INCONCLUSIVE|REVIEW_REQUIRED"
    lineage_complete: false
    operator_review_required: true
```

Rules:

- Link evidence by reference.
- Do not copy raw runtime artifacts.
- Do not promote target note automatically.
- If lineage is incomplete, mark `REVIEW_REQUIRED`.

## Example 6: Contradiction Observation

Use when a session notices conflicting claims.

```yaml
contradiction_observation:
  session_mode: "contradiction_observation"
  claims:
    - claim_ref: "path or id"
      claim_summary: "short summary"
    - claim_ref: "path or id"
      claim_summary: "conflicting summary"
  status: "unresolved"
  severity: "unknown"
  blocked_outputs:
    - "FACT promotion"
    - "settled claim summary"
  next_safe_action: "prepare operator review packet"
  auto_resolved: false
```

Safe wording:

```text
These claims conflict or may conflict. This session does not resolve them. Carry forward as unresolved until operator review.
```

## Example 7: Daily Contradiction Cadence

Use at start or end of day.

```yaml
daily_contradiction_cadence:
  check_sources:
    - "compact state contradiction posture"
    - "selected task contradiction refs"
    - "handoff carry-forward refs"
  actions:
    - "surface unresolved items"
    - "mark stale contradiction refs"
    - "recommend review priority"
  prohibited_actions:
    - "auto-resolve"
    - "delete contradiction context"
    - "promote impacted claims"
```

Review windows:

```text
critical: same day
high: 3 days
medium: 7 days
low: 14 days
```

These windows are prompts for operator attention, not automatic severity changes.

## Example 8: Note Append Proposal

Use when an authorized workflow needs a visible update.

```markdown
## Daily Research Update - YYYY-MM-DD

Session mode:
- replay_review

Sources:
- path:
  reason:

Observation:
- confidence_state: INCONCLUSIVE
- summary:

Lineage:
- evidence_ref:
- contradiction_ref:
- handoff_ref:

Unresolved:
- missing_inputs:
- stale_state:

Operator action:
- review
```

Allowed:

- append dated update
- preserve older content
- mark stale/review-required
- link source refs

Forbidden:

- rewrite prior conclusion silently
- delete conflict context
- promote FACT
- resolve contradiction

## Example 9: Session-End Handoff

Use at the end of every practical research session.

```yaml
session_end_handoff:
  status: "DRAFT"
  session_scope: "replay summary review for weak-signal evidence"
  selected_skill: "RESEARCH_STATE_SKILL.md"
  files_read:
    - path: "..."
      reason: "..."
  files_created_or_modified:
    - path: "..."
      change_type: "created|appended|none"
  active_frontier:
    - "weak-signal replay evidence"
  unresolved_items:
    - "lineage gap"
    - "operator review required"
  contradiction_carry_forward: []
  next_retrieval:
    - path: "exact path"
      reason: "review lineage"
  safety:
    runtime_behavior_changed: false
    replay_executed: false
    fact_auto_promoted: false
    contradictions_auto_resolved: false
```

## Example 10: Continuity Update Candidate

Use when a session may justify a compact-state update, but does not perform it automatically.

```yaml
continuity_update_candidate:
  candidate: true
  reason: "active blocker changed | governance baseline changed | operator-reviewed contradiction changed"
  source_refs: []
  proposed_compact_state_delta:
    phase: "if changed"
    next_safe_action: "if changed"
    unresolved_count: "if changed"
  requires_operator_approval: true
  automatic_update_performed: false
```

Operator-facing wording:

```text
This session recommends a compact-state update candidate. No compact-state file was modified. Operator approval is required before any update.
```

## Example 11: Stop Conditions

Hermes or an AI agent should stop and ask for approval when:

```yaml
stop_conditions:
  broad_scan_required: true
  runtime_code_needed: true
  replay_execution_needed: true
  secret_like_value_detected: true
  contradiction_resolution_needed: true
  fact_promotion_requested: true
  note_rewrite_requested: true
  unclear_write_target: true
```

Default response:

```text
Stop: this requires operator approval because it crosses the current workflow boundary.
```

## Example 12: Daily Operator Rhythm

Morning:

```text
startup -> compact state -> active frontier -> choose one work mode
```

During session:

```text
scoped retrieval -> research/review -> append proposal or report -> preserve uncertainty
```

End of session:

```text
handoff -> contradiction carry-forward -> next retrieval hint -> safety confirmation
```

End of day:

```text
review unresolved frontier -> identify compact-state candidate -> stop for operator approval
```

## Future Roadmap

### Phase A: Daily Operational Cycle

Turn the examples into an operator checklist and dry-run packet.

### Phase B: Continuity-Assisted Workflows

Use reviewed handoffs and continuity snapshots to resume work without broad scans.

### Phase C: Replay/Evidence Operational Linking

Connect approved evidence summaries to weak signals, blockers, hypotheses, and review queues.

### Phase D: Contradiction-Aware Research Workflows

Carry contradiction state through startup, session work, and handoff.

### Phase E: Governed Long-Lived Research Operations

Support durable multi-day research themes with lineage, stale-state checks, and operator review gates.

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

