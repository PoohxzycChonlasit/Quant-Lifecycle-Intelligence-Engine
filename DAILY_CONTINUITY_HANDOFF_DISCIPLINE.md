# Daily Continuity Handoff Discipline

Phase: 23B
Status: Continuity handoff workflow only
Authority: Research continuity and operator workflow only
Runtime authority: None

## Purpose

Define a deterministic daily continuity handoff discipline for Hermes, Obsidian, Codex, and future AI sessions.

This discipline lets future sessions resume safely, inherit active frontier, inherit unresolved contradictions, inherit replay continuity, and preserve governance continuity without rereading the entire vault.

This is workflow design only. It does not create autonomous execution, runtime integration, replay execution, truth promotion, or contradiction resolution.

## Core Rule

Every major session must leave a bounded, append-only continuity trail.

The handoff should answer:

- What changed?
- What frontier remains active?
- What is unresolved?
- What replay or evidence lineage matters?
- What is stale or aging?
- What should the next session retrieve first?
- What remains prohibited?

## Deterministic Handoff Workflow

### 1. Phase-Complete Handoff

At the end of each major phase, create or append to the daily note:

- `C:\quant\obsidian_quant_research_os\00_DAILY\YYYY-MM-DD.md`

The daily note should summarize only continuity-relevant state, not raw logs.

Required phase-complete handoff fields:

- Phase name
- Scope
- Files created or modified
- Evidence basis
- Current frontier
- Unresolved items
- Next safest tasks
- Safety confirmation

### 2. Unresolved Frontier Carry-Forward

Every handoff must carry unresolved frontier items forward until they are explicitly reviewed or superseded.

Examples:

- Weak signals still needing replay evidence
- Missing lineage
- Stale research summaries
- Unreviewed contradiction candidates
- Governance reference updates still pending

Unresolved items must remain visible. They must not be silently dropped because they are old.

### 3. Contradiction Carry-Forward

Contradictions must be preserved as unresolved unless an operator explicitly resolves them.

Carry-forward fields:

- Contradiction or review id, if available
- Conflicting claim summary
- Source lineage
- Current status
- Stale state
- Next operator action

Allowed status values:

- `candidate`
- `queued`
- `unresolved`
- `under_review`
- `operator_resolved`
- `archived`
- `stale`

No AI session may auto-resolve contradiction state.

### 4. Replay Continuity Carry-Forward

Replay continuity should be carried forward through references, not broad artifact rereads.

Carry-forward fields:

- Replay or evidence reference
- Related weak signal or research topic
- Support state
- Contradiction state
- Confidence state
- Source path or report pointer
- Next review step

Replay continuity is advisory research memory only. It must not become runtime instruction or strategy mutation.

### 5. Governance Continuity Carry-Forward

Governance decisions should be summarized by pointer and effect.

Examples:

- Runtime repo remains protected
- Startup remains compact-state-first
- FACT promotion remains manual
- Contradiction resolution remains operator-controlled
- Daily notes remain concise and append-only

Governance summaries must not replace source governance documents.

## Continuity Append Rules

### Append-Only Continuity

Use dated append sections for new handoff entries. Do not silently rewrite old handoff entries.

Acceptable:

- Add a new timestamped entry
- Mark prior item as superseded with a pointer
- Add `STALE` or `REVIEW_REQUIRED`
- Add a contradiction reference

Forbidden:

- Delete unresolved state
- Rewrite a hypothesis as fact
- Remove contradiction context
- Replace old evidence without lineage
- Hide stale state

### Timestamp Rules

Every handoff entry should include:

- Date
- Session or phase name
- Source phase or task
- Operator or agent context if available

Timestamp precision may be date-only unless finer ordering is needed.

### Lineage Reference Rules

Every material claim should point to at least one of:

- Daily note
- Compact state
- Governance document
- Research report
- Replay/evidence report
- Operator review note
- Continuity snapshot

If lineage is missing, mark the claim `REVIEW_REQUIRED`.

### Contradiction Reference Rules

If a claim is linked to disagreement, stale state, replay mismatch, or unresolved interpretation, the handoff must include a contradiction or unresolved marker.

Do not summarize conflicting claims as settled.

### Stale-State Awareness Rules

Mark continuity items stale when:

- Evidence has aged without review
- Replay context is outdated
- Governance location changed
- A newer document supersedes an older one
- A hypothesis remains unvalidated across sessions
- Contradiction state is unresolved for multiple handoffs

Staleness lowers confidence. It does not authorize deletion.

## Practical Handoff Sections

Each daily handoff should use these sections:

1. What changed
2. Active frontier
3. Active hypotheses
4. Contradictions and unresolved items
5. Important governance decisions
6. Replay and research findings
7. Stale or aging items
8. Next safest tasks
9. Safety confirmation

The existing daily pipeline may keep its seven-section format; section 7 can include stale items inside contradictions/unresolved items when brevity matters.

## Continuity Aging Rules

### Stale Unresolved Items

An unresolved item becomes aging when it appears in repeated handoffs without review or changed evidence.

Required action:

- Preserve it
- Mark age or repeated carry-forward
- Recommend operator review or defer explicitly

### Expired Hypotheses

A hypothesis should be marked stale when it persists without evidence collection, replay validation, OOS validation, or operator review.

It must not be promoted by age or repetition.

### Outdated Replay Conclusions

Replay conclusions become stale when:

- The source replay context is superseded
- Evidence lineage is incomplete
- Contradictory replay intake exists
- The replay summary was AI-generated without operator review

Stale replay conclusions must remain research-only.

### Aging Governance References

Governance references should be reviewed when:

- Files were moved
- Indexes changed
- Startup docs changed
- Repo boundaries changed
- New daily workflow rules supersede old workflow rules

Do not rewrite governance silently. Add a pointer to the newer document or mark `REFERENCE_REVIEW_REQUIRED`.

## Bounded Resume Workflow

Future AI sessions should resume in this order:

1. Read mandatory startup files.
2. Read exactly one task-relevant skill.
3. Read the latest daily note only.
4. Identify active frontier from the daily note and compact state.
5. Retrieve only documents directly referenced by the active frontier.
6. Stop before broad vault scan, runtime inspection, replay execution, or truth transition.

The latest daily note is a pointer map, not a complete evidence source.

## Resume Decision Rules

If the latest daily note is sufficient:

- Continue from the listed next safest task.

If the latest daily note references missing lineage:

- Retrieve only the named source path or ask the operator.

If contradiction state is active:

- Surface contradiction state before summarizing claims.

If runtime or replay execution would be needed:

- Stop and request explicit operator approval.

## Hermes Role

Hermes may support:

- Daily continuity summaries
- Compact-state continuity
- Unresolved item carry-forward
- Contradiction awareness
- Replay/evidence linkage
- Session handoff continuity

Hermes must not:

- Execute replay jobs
- Modify runtime
- Resolve contradictions
- Promote FACT
- Rewrite memory silently
- Create autonomous execution loops

## Implementation Constraints

Any future implementation must:

- Be append-only by default
- Preserve old handoff entries
- Preserve timestamps and lineage
- Mark stale or unresolved state explicitly
- Keep daily notes concise
- Avoid raw log dumping
- Avoid full vault scan
- Avoid runtime repository mutation

## Safety Confirmation

- Runtime behavior changed: No
- Live behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Runtime repo modified: No
- Merge performed: No
- Secrets exposed: No
- Replay/trading runtime executed: No
