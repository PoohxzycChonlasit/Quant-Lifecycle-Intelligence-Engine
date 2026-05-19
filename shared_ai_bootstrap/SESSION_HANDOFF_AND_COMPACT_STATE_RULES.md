# Session Handoff and Compact State Rules

Phase: 22B
Status: Operational workflow design only
Authority: Session continuity and compact-state maintenance only
Runtime authority: None

## Purpose

This document defines practical rules for session handoff and compact-state maintenance across Hermes, Obsidian, and AI research sessions.

The goal is to preserve research continuity without uncontrolled memory mutation, broad vault scans, automatic truth transitions, or runtime authority.

## Handoff Principle

Every session should leave the next session with a small, explicit, review-aware trail.

The handoff should preserve:

- What was read
- What was created or modified
- What evidence was used
- What remains unresolved
- What is stale or review-required
- What the next safe operator action is

## Practical Session Handoff Workflow

At the end of a research session, the agent should produce a handoff summary that includes:

- Session scope
- Selected skill
- Files read
- Files created or modified
- Evidence basis
- Open uncertainties
- Contradiction references
- Active hypotheses
- Next research frontier
- Safety confirmation

The handoff should be concise enough to fit future compact-state workflows.

## Session Handoff Template

```markdown
## Session Handoff - YYYY-MM-DD

Task:
- ...

Selected skill:
- ...

Files read:
- ...

Files created or modified:
- ...

Evidence basis:
- ...

Unresolved items:
- ...

Contradiction references:
- ...

Active hypotheses:
- ...

Stale or review-required items:
- ...

Next safe operator action:
- ...

Safety:
- Runtime behavior changed: No
- Replay/trading runtime executed: No
```

This template is a design convention only. It does not authorize automated note writing.

## Continuity Snapshot Concepts

A continuity snapshot should summarize current research state without replacing source notes.

Suggested fields:

```yaml
snapshot_id: string
generated_ts: string
session_scope: string
selected_skill: string
active_topics:
  - topic: string
    confidence_state: string
    stale_state: string
unresolved_items:
  - item_id: string
    reason: string
contradiction_references:
  - contradiction_id: string
    status: string
evidence_references:
  - source_path: string
    evidence_type: string
lineage_references:
  - source_path: string
    related_doc: string
next_research_frontier: string
operator_action_needed: string
runtime_authority: false
```

Snapshots are retrieval aids. They are not source evidence, promoted facts, or runtime instructions.

## Compact-State Maintenance Rules

Compact state should be updated only when there is a meaningful operator-facing state change.

Appropriate compact-state update triggers:

- Governance phase completed
- New committed governance baseline
- New contradiction workflow baseline
- New research continuity baseline
- Operator-resolved contradiction
- Major evidence intake summary
- Material stale-state change
- New next-best research action

Compact state should not be updated for:

- Raw logs
- Runtime artifacts
- Secret-like values
- Temporary drafts
- Unsupported hypotheses
- Full replay outputs
- Detailed source evidence
- Every minor note edit
- AI speculation

## Compact-State Content Rules

Compact state may contain:

- Current research phase
- High-level maturity state
- Active blockers
- Known unresolved contradictions
- Safe next operator action
- Pointers to governance or continuity docs
- Safety status
- Last relevant summary timestamp

Compact state must not contain:

- Secrets
- Wallet details
- Runtime configuration
- Strategy instructions
- Execution instructions
- Hidden rankings
- Unreviewed truth transitions
- Raw replay artifacts
- Large copied evidence blocks

## Stale-State Handling

When compact-state content may be stale:

1. Mark it `STALE` or `REVIEW_REQUIRED`.
2. Preserve the old statement until explicitly superseded.
3. Add a pointer to the newer review or contradiction reference.
4. Do not delete the old context silently.
5. Do not promote the replacement claim automatically.

Staleness should reduce confidence, not erase history.

## Practical Compact-State Update Style

A safe compact-state update should be small and pointer-based:

```markdown
## Research Continuity Update

- Timestamp: YYYY-MM-DD
- Phase: ...
- Source: ...
- Confidence: ...
- Unresolved items: ...
- Next safe action: ...
- Runtime authority: No
```

Detailed evidence belongs in specific notes, reports, or lineage records, not compact state.

## Bounded Handoff Retrieval for Future Sessions

Future sessions should resume with:

1. Required startup files
2. Compact state
3. Master index
4. One selected task skill
5. Most recent relevant handoff or continuity snapshot
6. Specific linked evidence or contradiction note, if required

If this is insufficient, the agent should ask for operator approval before expanding retrieval.

## Active Hypothesis Handling

Active hypotheses may appear in handoff summaries only when clearly labeled.

Allowed labels:

- `HYPOTHESIS`
- `WEAK_SIGNAL`
- `NEEDS_EVIDENCE`
- `INCONCLUSIVE`
- `REVIEW_REQUIRED`
- `OPERATOR_REVIEWED`

Forbidden handling:

- Promoting a hypothesis into FACT
- Removing contradictory context
- Rewriting history to make the hypothesis appear stronger
- Encoding the hypothesis as runtime action

## Unresolved Item Handling

Unresolved items should remain visible until operator review changes their state.

Examples:

- Missing evidence lineage
- Contradiction candidate
- Stale replay reference
- Unreviewed research claim
- Missing operator approval
- Incomplete source path

The next session should be able to see why an item remains unresolved.

## Governance-Safe Operational Boundaries

Session handoff and compact-state maintenance preserve:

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

## Future Workflow Concepts

Future tools may support:

- Handoff template generation
- Compact-state update drafts
- Stale marker detection
- Missing lineage warnings
- Contradiction pointer suggestions
- Operator review queues

Future tools must keep operator approval over:

- Truth transitions
- Fact promotion
- Contradiction resolution
- Source note rewriting
- Compact-state replacement
- Runtime or replay scope changes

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
