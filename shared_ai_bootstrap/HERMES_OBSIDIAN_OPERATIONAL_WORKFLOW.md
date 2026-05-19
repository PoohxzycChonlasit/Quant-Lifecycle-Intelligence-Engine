# Hermes Obsidian Operational Workflow

Phase: 22B
Status: Operational workflow design only
Authority: Research continuity and operator workflow only
Runtime authority: None

## Purpose

This document defines the first practical day-to-day Hermes and Obsidian research workflow for the Quant Cognition OS.

The workflow explains how Hermes and AI agents should start sessions, retrieve bounded memory, append research evidence, update notes safely, maintain compact-state continuity, and hand off research across sessions without broad scans or uncontrolled memory mutation.

This is a design document only. It does not implement automation, runtime integration, replay execution, autonomous note rewriting, or truth promotion.

## Operating Principle

Start compact. Retrieve narrowly. Append with lineage. Hand off explicitly.

Hermes and AI agents may support operator research continuity. They must not become hidden authorities over truth, memory ranking, replay interpretation, or runtime behavior.

## Practical Session-Start Workflow

Every research session should start with the required bounded startup sequence:

1. Confirm workspace root is `C:\quant`.
2. Read `shared_ai_bootstrap\START_HERE_FOR_ALL_AGENTS.md`.
3. Read `shared_ai_bootstrap\SKILL.md`.
4. Read `shared_ai_bootstrap\AGENT_STARTUP_PROTOCOL.md`.
5. Read `obsidian_quant_research_os\90_MASTER_INDEX\QUANT_OS_COMPACT_STATE.md`.
6. Read `obsidian_quant_research_os\90_MASTER_INDEX\MASTER_QUANT_OS_INDEX.md`.
7. Select exactly one task-relevant skill.
8. Confirm allowed write targets.
9. Confirm protected boundaries before edits.

After startup, the agent should classify the task:

- Governance workflow
- Research continuity
- Replay evidence linkage
- Contradiction review
- Evidence promotion
- Operator handoff
- Repository governance

If the task is unclear, the agent should stop or use the designated queue/governance skill rather than reading broadly.

## Active Frontier Detection

The active research frontier should be detected from compact state, master index, and the selected skill.

The agent should identify:

- Current phase
- Active research topic
- Known blockers
- Unresolved contradiction state
- Evidence maturity state
- Replay evidence posture
- Next operator-controlled action

The active frontier is advisory. It must not become runtime instruction.

## Contradiction Awareness

Before reusing a claim, the agent should check whether the claim is:

- `NEEDS_EVIDENCE`
- `HYPOTHESIS`
- `WEAK_SIGNAL`
- `UNRESOLVED`
- `STALE`
- `CONTRADICTED`
- operator-reviewed

If contradiction state is unknown, the agent should preserve uncertainty and avoid presenting the claim as settled.

## Practical Bounded Retrieval Workflow

### Retrieval Scope

Retrieval must be scoped before opening additional files.

A bounded retrieval request should define:

- Task type
- Selected skill
- Exact document family
- Maximum document count
- Reason each document is needed
- Excluded boundaries

Default maximum for a normal operational workflow task:

- Startup and selected skill files
- One compact or governance index
- Up to three directly relevant design or workflow documents
- No broad vault scan
- No runtime code inspection

The operator may explicitly approve a deeper retrieval phase. Without that approval, the agent should stop when additional context would require broad scanning.

### Note Selection Discipline

Prefer this retrieval order:

1. Compact state
2. Master index
3. Selected skill
4. Master governance or continuity index
5. Specific task document
6. Specific source note or evidence reference

Do not open entire folders to discover context unless the operator has approved a deeper research pass.

### Stale-State Detection

Before relying on a note, check:

- Last reviewed timestamp, if available
- Confidence state
- Evidence lineage
- Contradiction status
- Promotion state
- Whether newer governance docs supersede it

If stale state cannot be determined, mark the output as `review_required`.

### Contradiction-Aware Retrieval

When a retrieved note is linked to a contradiction candidate or unresolved review item, the agent should surface that state before summarizing the claim.

Allowed:

- "This claim is unresolved."
- "This reference needs evidence."
- "This summary may be stale."
- "Operator review is required."

Forbidden:

- Automatically choosing the true claim
- Suppressing conflicting evidence
- Promoting the claim to FACT
- Mutating source notes silently

## Practical Note Update Workflow

Note updates must be explicit, bounded, and lineage-preserving.

Allowed note update style:

- Append a new dated section
- Add a lineage reference
- Add an evidence reference
- Add a contradiction reference
- Add a review-required marker
- Link to a new governance document

Forbidden note update style:

- Silent rewriting of prior conclusions
- Removing unresolved claims
- Reclassifying hypotheses as facts
- Deleting stale evidence
- Hiding contradiction state
- Rewriting operator notes without approval

### Append-Only Evidence Block

A safe evidence append should use a structure like:

```markdown
## Evidence Update - YYYY-MM-DD

Source:
- path: ...
- artifact type: ...

Claim or observation:
- ...

Lineage:
- related replay_id: ...
- related contradiction_id: ...
- related continuity_snapshot: ...

Confidence state:
- NEEDS_EVIDENCE | WEAK_SIGNAL | INCONCLUSIVE | OPERATOR_REVIEWED

Operator action:
- review | request evidence | defer | archive | none
```

This preserves history while making uncertainty visible.

## Practical Hermes to Obsidian Flow

Hermes should act as a research continuity assistant, not a runtime authority.

Recommended flow:

1. Hermes reads compact state and task queue summary.
2. Hermes identifies the bounded research task.
3. Hermes retrieves only linked notes or approved source references.
4. Hermes writes a draft evidence or continuity update only when authorized.
5. Hermes preserves lineage, confidence, and contradiction state.
6. Hermes updates handoff notes only through explicit append-style sections.
7. Hermes stops before any truth transition or runtime implication.

## Practical AI Agent to Obsidian Flow

AI agents should:

- Follow the startup sequence
- Select exactly one primary skill
- Declare the write targets before editing
- Use exact file paths
- Prefer append-only updates
- Preserve uncertainty
- Link supporting and conflicting evidence
- Stop when runtime, replay execution, secrets, or broad scanning would be required

## Governance-Safe Operational Boundaries

This workflow preserves:

- No broad scans
- No hidden memory ranking
- No autonomous cognition mutation
- No automatic note rewriting
- No runtime authority
- No replay execution authority
- No contradiction auto-resolution
- No FACT auto-promotion
- No runtime repository mutation
- No secret handling

## Future Operational Boundaries

Future workflow tooling may assist with:

- Generating draft handoff sections
- Detecting missing lineage
- Identifying stale notes
- Listing unresolved contradiction references
- Suggesting bounded retrieval sets

Future workflow tooling must not:

- Rewrite notes without operator approval
- Delete or suppress contradictory evidence
- Choose truth automatically
- Execute replay jobs
- Inspect or mutate runtime code
- Convert memory into strategy or execution instructions

## Implementation Constraints

Any future implementation must:

- Fail closed when retrieval scope is unclear
- Require explicit write targets
- Preserve source paths
- Preserve prior note history
- Keep AI interpretation separate from operator-reviewed conclusions
- Mark incomplete lineage as `review_required`
- Avoid broad scans by default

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
