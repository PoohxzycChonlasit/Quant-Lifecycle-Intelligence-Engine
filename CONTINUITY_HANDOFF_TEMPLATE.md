# Continuity Handoff Template

Phase: 23B
Status: Practical handoff template
Authority: Research continuity only
Runtime authority: None

## Purpose

Provide a reusable handoff template for daily Hermes and Obsidian continuity notes.

Use this template for:

- Phase-complete handoff
- End-of-session daily continuity
- Unresolved frontier carry-forward
- Contradiction carry-forward
- Replay continuity carry-forward
- Governance continuity handoff

Do not use this template for runtime instructions, replay execution, FACT promotion, or contradiction resolution.

## Daily Note Target

```text
C:\quant\obsidian_quant_research_os\00_DAILY\YYYY-MM-DD.md
```

## Template

```markdown
# Daily Quant Cognition Continuity - YYYY-MM-DD

Timestamp: YYYY-MM-DD
Session: <short phase or session name>
Authority: Research continuity only
Runtime authority: None

## 1. What changed

- <Concise summary of files, docs, reports, or workflow state changed.>

Lineage references:

- `<source path or report path>`

## 2. Active frontier

- <Current frontier item>
- <Current frontier item>

Frontier confidence:

- <HIGH | MEDIUM | LOW | NEEDS_EVIDENCE | REVIEW_REQUIRED>

## 3. Active hypotheses

- HYPOTHESIS: <hypothesis text>
- WEAK_SIGNAL: <weak signal text>

Promotion state:

- FACT auto-promoted: No
- Operator review required: <Yes | No>

## 4. Contradictions and unresolved items

- UNRESOLVED: <item>
  - Lineage: `<source path>`
  - Status: <candidate | queued | unresolved | under_review | stale>
  - Next operator action: <review | request evidence | defer | archive>

No contradictions were auto-resolved.

## 5. Important governance decisions

- <Decision or boundary>

Governance lineage:

- `<source path>`

## 6. Replay and research findings

- <Replay or research continuity summary>

Replay boundary:

- Replay jobs executed: No
- Replay logic modified: No
- Runtime authority: No

## 7. Stale or aging items

- STALE: <item>
  - Reason: <why stale>
  - Lineage: `<source path>`
  - Next action: <review | defer | supersede with pointer>

## 8. Next safest tasks

- <Next safe task>
- <Next safe task>

Constraints:

- No runtime mutation
- No replay execution
- No FACT promotion
- No contradiction auto-resolution

## 9. Safety confirmation

- Runtime behavior changed: No
- Live behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Runtime repo modified: No
- Merge performed: No
- Secrets exposed: No
- Replay/trading runtime executed: No
```

## Minimal Handoff Variant

Use this shorter form only for small sessions:

```markdown
## Handoff - YYYY-MM-DD

What changed:
- ...

Active frontier:
- ...

Unresolved:
- ...

Replay/evidence lineage:
- ...

Next safest task:
- ...

Safety:
- Runtime behavior changed: No
- Replay/trading runtime executed: No
```

## Append Rules

When the daily note already exists:

- Append a new section.
- Preserve prior entries.
- Include timestamp or phase name.
- Carry unresolved items forward.
- Mark stale state explicitly.
- Add lineage references.

Do not:

- Rewrite prior truth silently
- Delete unresolved items
- Remove contradiction context
- Promote hypotheses into facts
- Dump raw logs

## Carry-Forward Markers

Use these markers consistently:

- `HYPOTHESIS`
- `WEAK_SIGNAL`
- `NEEDS_EVIDENCE`
- `UNRESOLVED`
- `REVIEW_REQUIRED`
- `STALE`
- `SUPERSEDED_WITH_POINTER`
- `OPERATOR_REVIEWED`

## Aging Markers

Use aging markers when items persist across handoffs:

- `AGING_UNRESOLVED`
- `AGING_HYPOTHESIS`
- `AGING_REPLAY_REFERENCE`
- `AGING_GOVERNANCE_REFERENCE`
- `REFERENCE_REVIEW_REQUIRED`

## Bounded Resume Checklist

Future session resume:

1. Read mandatory startup files.
2. Read one task-relevant skill.
3. Read latest daily note.
4. Identify active frontier.
5. Retrieve only referenced frontier docs.
6. Preserve contradictions and stale markers.
7. Stop before runtime, replay execution, broad scan, or truth transition.

## Safety Confirmation

- Runtime behavior changed: No
- Live behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Runtime repo modified: No
- Merge performed: No
- Secrets exposed: No
- Replay/trading runtime executed: No
