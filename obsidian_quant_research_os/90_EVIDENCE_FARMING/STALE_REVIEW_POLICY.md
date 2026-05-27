# Stale Review Policy

## Status

- scope: `SYSTEM_EVIDENCE_FARMING_STALENESS_DESIGN`
- design_only: `true`
- no_implementation: `true`
- no_runtime_mutation: `true`
- no_live: `true`
- operator_review_required: `true`

## Purpose

Define how the future evidence farming orchestrator should identify stale reviews across `SESSION_EDGE`, `EXECUTABLE_TRUTH`, `PATH_TRUTH`, and `CONTRADICTIONS`.

Staleness means an item needs operator attention, renewed evidence, or explicit deferral. It does not imply invalidation, resolution, blocker clearing, or truth promotion.

## Staleness States

| state | meaning |
|---|---|
| `FRESH` | Recently reviewed or actively progressing toward a known gate. |
| `AGING` | No recent update, but not yet stale. |
| `STALE` | Review has exceeded the category staleness threshold without progress. |
| `BLOCKED_STALE` | Item is stale because a blocker remains unchanged. |
| `TERMINAL_READY_STALE` | Terminal review is ready but operator decision is pending. |

## Category Thresholds

| category | aging threshold | stale threshold | stale condition |
|---|---:|---:|---|
| `SESSION_EDGE` | `3` days | `7` days | No tracker, completed-date, split, or contradiction update. |
| `EXECUTABLE_TRUTH` | `7` days | `14` days | Farming target remains unchanged and blocker state is unchanged. |
| `PATH_TRUTH` | `7` days | `14` days | Source lineage or join criteria remain blocked without review note. |
| `CONTRADICTIONS` | `3` days | `7` days | REVIEWING contradiction has no operator review, queue update, or evidence update. |

Thresholds are advisory defaults. Operator notes can intentionally defer a review and reset or suspend staleness.

## Stale Review Inputs

| input | use |
|---|---|
| `last_reviewed` | Age calculation. |
| `last_checkpoint` | Detect whether a gate was crossed without review. |
| `tracker_readiness` | Identify terminal-ready stale items. |
| `promotion_blockers` | Identify blocked-stale items. |
| `contradiction_state` | Ensure REVIEWING contradictions stay visible. |
| `operator_defer_until` | Prevent intentional deferrals from creating noise. |

## Stale Review Actions

| stale state | action |
|---|---|
| `AGING` | Include in weekly digest only. |
| `STALE` | Add to daily digest and review queue. |
| `BLOCKED_STALE` | Add blocker summary and recommended source-design action. |
| `TERMINAL_READY_STALE` | Add `P0` queue row and require operator terminal review. |

## Category Rules

### SESSION_EDGE

Mark stale if:

- no update after a checkpoint gate
- completed-date count does not advance for `7` days
- target/control comparison remains unresolved after control gate
- terminal-review-ready state is present but no operator action exists

Current watched item:

- `CM-20260525-CA5703`

### EXECUTABLE_TRUTH

Mark blocked-stale if:

- `EXECUTABLE_PNL_BLOCKED`
- `MOS_UNKNOWN`
- `RUNTIME_TRUTH_UNKNOWN`
- `PATH_JOIN_0_77`

remain unchanged beyond the stale threshold without a source-design update.

### PATH_TRUTH

Mark blocked-stale if canonical path truth criteria, source lineage, or join requirements are unchanged beyond threshold.

### CONTRADICTIONS

Mark stale if a contradiction remains `REVIEWING` without a review note, queue update, or operator deferral beyond threshold.

## Operator Controls

Allowed operator controls:

- mark reviewed
- defer until date
- classify stale reason
- request source design
- open terminal review
- keep blocked

Forbidden operator-side implications:

- stale means invalidated
- stale clears blocker
- stale promotes review
- stale authorizes runtime or replay

## Cross-Links

- Orchestrator: `EVIDENCE_FARMING_ORCHESTRATOR.md`
- Review farm queue: `REVIEW_FARM_QUEUE.md`
- Digest policy: `DIGEST_POLICY.md`
- SESSION_EDGE review: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/`
- Executable farming progress: `obsidian_quant_research_os/94_EXECUTABLE_FARMING_PROGRESS/`
- Contradiction memory: `obsidian_quant_research_os/76_CONTRADICTION_MEMORY/`
- PH66 handoff: `PHASE_66_EVIDENCE_FARMING_HANDOFF.md`

## Safety

Policy design only. No implementation, runtime mutation, replay, live action, contradiction resolution, blocker clearing, truth promotion, or executable approval.
