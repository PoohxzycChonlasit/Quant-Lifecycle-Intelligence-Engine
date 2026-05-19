# Phase 23A Hermes Obsidian Operational Workflow

Date: 2026-05-19
Mode: Research workflow design only
Workspace: `C:\quant\Quant-Lifecycle-Intelligence-Engine`
Runtime authority: None

## Purpose

Define the first practical Hermes-Obsidian workflow layer for scoped research memory, continuity resume, safe note lifecycle, governed handoff, and long-lived quant research support.

This is a design document only. It does not implement Hermes automation, runtime integration, replay execution, autonomous vault mutation, note rewriting, FACT promotion, or contradiction resolution.

## Operating Principle

Start compact. Retrieve narrowly. Draft visibly. Append with lineage. Hand off explicitly. Stop before truth mutation or runtime authority.

Hermes may help the operator and AI agents resume research context. Hermes must not become a hidden source of truth, a replay interpreter, a vault rewriter, or a runtime actor.

## Canonical Paths

Canonical cognition root:

```text
C:\quant\Quant-Lifecycle-Intelligence-Engine
```

Protected runtime repo:

```text
C:\quant\Polymarket-Adaptive-Quant-Engine-v.1
```

Legacy/container root:

```text
C:\quant
```

Future Hermes and AI workflows should treat the canonical cognition root as the workspace root and the runtime repo as a protected sibling. `C:\quant` remains a legacy/container path, not the active cognition workspace.

## Operational Startup Workflow

Every Hermes-supported research session should begin with a bounded startup sequence:

1. Confirm canonical cognition root: `C:\quant\Quant-Lifecycle-Intelligence-Engine`.
2. Confirm runtime boundary: `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1` is out of scope unless the operator explicitly authorizes runtime inspection.
3. Read the mandatory startup files:
   - `shared_ai_bootstrap\START_HERE_FOR_ALL_AGENTS.md`
   - `shared_ai_bootstrap\SKILL.md`
   - `obsidian_quant_research_os\90_MASTER_INDEX\QUANT_OS_COMPACT_STATE.md`
   - `obsidian_quant_research_os\90_MASTER_INDEX\MASTER_QUANT_OS_INDEX.md`
4. Select exactly one task-relevant skill.
5. Identify the session class:
   - research continuity
   - evidence note drafting
   - replay summary intake from approved reports
   - contradiction review preparation
   - governance workflow
   - operator handoff
6. Declare retrieval scope before reading more files.
7. Declare allowed write targets before creating or updating any note.
8. Stop if the task requires broad scan, runtime code inspection, replay execution, secrets, or truth transition authority.

Startup output should include:

```text
selected_skill
session_class
files_read
retrieval_scope
write_targets
runtime_boundary_confirmed
uncertainty_state
```

## Active Research Theme Loading

After startup, Hermes should derive active research themes from compact state and selected task skill only.

Theme fields:

```yaml
theme_id: "THEME-YYYYMMDD-001"
name: "short research theme"
source_refs:
  - "obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md"
confidence_state: "NEEDS_EVIDENCE|WEAK_SIGNAL|INCONCLUSIVE|OPERATOR_REVIEWED"
unresolved_items:
  - "lineage gap, contradiction, blocker, stale note"
next_safe_action: "operator-reviewable action only"
runtime_authority: false
```

Allowed behavior:

- Summarize current theme.
- Point to next safe research retrieval.
- Preserve stale, contradiction, and evidence maturity flags.

Forbidden behavior:

- Promote a theme to FACT.
- Convert a theme into strategy or execution logic.
- Infer runtime readiness.
- Resolve contradictory claims.

## Scoped Retrieval Workflow

Hermes retrieval must be deterministic and bounded.

Default retrieval order:

1. Compact state.
2. Master index.
3. One selected skill.
4. Latest approved continuity or handoff reference, if directly in scope.
5. One governance or retrieval discipline document, if directly in scope.
6. Specific linked source notes or reports needed for lineage.

Before reading additional files, record:

```yaml
retrieval_request:
  task_type: "research_continuity|note_draft|handoff|contradiction_review|evidence_summary"
  selected_skill: "path/to/skill.md"
  compact_state_read: true
  requested_documents:
    - path: "exact path"
      reason: "why this file is needed"
  max_documents: 5
  excluded_boundaries:
    - "runtime trading code"
    - "secrets"
    - "broad vault scan"
```

Retrieval result should record:

```yaml
retrieval_result:
  documents_read:
    - path: "exact path"
      lineage_role: "compact_state|source_note|governance|handoff|contradiction"
      confidence_state: "known or unknown"
      stale_state: "fresh|stale|unknown"
  unresolved_contradictions: []
  missing_inputs: []
  safety:
    broad_scan_used: false
    runtime_repo_inspected: false
```

If the required context exceeds the bounded retrieval set, Hermes should stop and request operator approval for a deeper pass.

## Obsidian Note Lifecycle Model

Notes should move through explicit lifecycle states. State changes require visible lineage and operator-reviewable context.

### Draft Note

Purpose:

- Capture an initial idea, summary, or proposed research update.

Rules:

- Mark as `DRAFT`.
- Include source refs.
- Include missing evidence.
- Do not link as settled knowledge.

### Research Note

Purpose:

- Capture reviewed but not necessarily validated research context.

Rules:

- Mark confidence state.
- Link hypotheses, weak signals, and unresolved items.
- Preserve open questions.
- Do not promote claims to FACT.

### Evidence Note

Purpose:

- Summarize evidence from approved reports, operator-provided artifacts, or governed intake.

Rules:

- Include evidence source, timestamp, artifact type, and confidence state.
- Avoid copying raw runtime artifacts.
- Mark missing lineage as `REVIEW_REQUIRED`.

### Replay Summary Note

Purpose:

- Summarize replay result intake only when based on approved replay summaries or operator-provided outputs.

Rules:

- No replay execution.
- No runtime code inspection.
- No automatic replay conclusion.
- Link replay result refs and uncertainty state.

### Contradiction Review Note

Purpose:

- Preserve conflicting claims and review status.

Rules:

- Show both sides.
- Include impacted claims and blocked promotions.
- Mark unresolved status.
- Never auto-resolve.

### Archived Note

Purpose:

- Retain superseded or inactive context without hiding history.

Rules:

- Add archive reason.
- Add replacement pointer if one exists.
- Preserve original content.
- Do not delete or silently rewrite.

## Safe Note Update Discipline

Default update style is append-first.

Allowed update operations:

- Add a dated section.
- Add source refs.
- Add lineage refs.
- Add contradiction refs.
- Add stale or review-required markers.
- Add operator decision records.
- Add a link to a superseding note.

Forbidden update operations:

- Silent rewriting of earlier conclusions.
- Removing unresolved claims.
- Deleting contradiction context.
- Promoting hypotheses or weak signals to FACT.
- Reclassifying evidence without operator review.
- Rewriting operator notes without explicit permission.
- Creating autonomous note rewriting loops.

Safe append template:

```markdown
## Research Update - YYYY-MM-DD

Session:
- scope:
- selected_skill:
- generated_by:

Sources:
- path:
- reason:

Observation:
- confidence_state:
- summary:

Lineage:
- source_note:
- evidence_ref:
- contradiction_ref:
- continuity_snapshot:

Unresolved:
- missing_inputs:
- stale_state:
- review_required:

Operator action:
- review | approve | reject | defer | request_evidence
```

## Stale Note Handling

Stale means review required, not false.

When a note may be stale:

1. Add a dated stale marker.
2. Explain why it may be stale.
3. Link newer evidence or governance context if available.
4. Preserve the older statement.
5. Do not replace the old conclusion unless operator-approved.

Stale marker:

```markdown
> STALE / REVIEW_REQUIRED - YYYY-MM-DD
> Reason:
> Newer reference:
> Operator action needed:
```

## Research Session Handoff Concepts

Each session should leave a compact trail:

- session scope
- selected skill
- retrieval set
- files read
- files created or modified
- claims touched
- confidence state
- unresolved contradictions
- stale notes
- next recommended retrieval
- next safe operator action
- safety confirmation

Handoff should be pointer-first. It should not copy large evidence blocks, secrets, raw runtime artifacts, or runtime instructions.

## Continuity Snapshot Usage

Continuity snapshots are retrieval aids only.

They may contain:

- active themes
- unresolved items
- confidence summary
- lineage refs
- stale-state flags
- next safe research action

They must not contain:

- secrets
- runtime config
- wallet details
- strategy instructions
- hidden rankings
- fact promotion
- contradiction resolution

Hermes should treat every snapshot as advisory and review-required before memory mutation.

## Contradiction-Aware Retrieval

Before reusing a claim, Hermes should check whether the claim is affected by:

- unresolved contradiction
- stale evidence
- missing lineage
- evidence promotion blocker
- replay context ambiguity
- operator review requirement

If contradiction state is unknown, output should say `CONTRADICTION_STATE_UNKNOWN` rather than presenting the claim as settled.

Hermes may surface contradiction pressure. Hermes must not resolve it.

## Governance-Safe Operational Boundaries

Hermes and AI agents must not:

- mutate the runtime repo
- inspect runtime trading code for research workflow tasks
- run replay jobs
- enable live or paper trading
- read or expose secrets
- perform broad vault scans
- rewrite notes autonomously
- hide memory changes
- promote FACT automatically
- resolve contradictions automatically
- convert research memory into runtime action
- create autonomous research loops

Hermes and AI agents may:

- draft operator-reviewable summaries
- propose bounded retrieval sets
- append lineage-preserving updates when authorized
- flag stale or unresolved notes
- generate handoff drafts
- suggest next safe retrieval

## Future Roadmap

### Phase A: Operational Startup Workflow

Define and test a dry-run startup checklist that reads compact state, master index, and exactly one skill. Output is an operator-visible startup packet.

Authority:

- retrieval discipline only

### Phase B: Scoped Note Lifecycle

Define note state markers and append templates for draft, research, evidence, replay summary, contradiction review, and archived notes.

Authority:

- operator-reviewed note discipline only

### Phase C: Continuity-Aware Retrieval

Use handoff records and approved continuity snapshots to resume bounded research context.

Authority:

- derived continuity only

### Phase D: Contradiction-Aware Research Continuity

Surface unresolved contradiction pressure before claim reuse.

Authority:

- block confidence propagation, not resolve contradictions

### Phase E: Governed Long-Lived Research Workflows

Support durable research threads with lineage, stale-state, and operator review checkpoints.

Authority:

- advisory cognition support only

## Non-Goals

- Runtime integration.
- Replay execution.
- Autonomous vault mutation.
- Autonomous note rewriting.
- Hidden memory ranking.
- Automatic truth mutation.
- FACT auto-promotion.
- Contradiction auto-resolution.
- Autonomous research loops.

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

