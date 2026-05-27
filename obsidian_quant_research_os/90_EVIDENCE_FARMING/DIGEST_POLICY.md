# Digest Policy

## Status

- scope: `SYSTEM_EVIDENCE_FARMING_DIGEST_DESIGN`
- design_only: `true`
- no_implementation: `true`
- no_runtime_mutation: `true`
- no_live: `true`
- no_truth_promotion: `true`
- operator_review_required: `true`

## Purpose

Define future daily and weekly digest outputs for the evidence farming orchestrator.

Digests summarize review attention. They do not run evidence collection, mutate trackers, resolve contradictions, clear blockers, approve executable truth, or promote claims.

## Daily Digest

Daily digest purpose:

- surface checkpoint alerts
- show active review queue deltas
- list stale reviews
- summarize blocker changes
- show terminal-review candidates

Daily digest sections:

| section | content |
|---|---|
| `checkpoint_alerts` | Gates crossed since last digest. |
| `active_reviews` | Top review queue rows by priority. |
| `stale_reviews` | Items newly marked `STALE`, `BLOCKED_STALE`, or `TERMINAL_READY_STALE`. |
| `promotion_blockers` | Blockers that remain active or changed state. |
| `operator_actions` | Review-only actions suggested for the operator. |
| `safety_footer` | No implementation, no runtime mutation, no replay, no live action, no truth promotion. |

## Weekly Digest

Weekly digest purpose:

- summarize category health
- review aging/stale trends
- list terminal-review candidates
- show blocker pressure by category
- preserve unresolved governance risks

Weekly digest sections:

| section | content |
|---|---|
| `category_summary` | SESSION_EDGE, EXECUTABLE_TRUTH, PATH_TRUTH, CONTRADICTIONS status. |
| `review_progress` | Completed dates, readiness states, target counts, queue movement. |
| `stale_review_summary` | Items aging or stale by category. |
| `blocker_summary` | Active blockers and whether any have source-design movement. |
| `terminal_candidates` | Items ready for operator terminal review. |
| `next_week_focus` | Highest-priority review-only evidence actions. |
| `safety_footer` | Governance boundaries repeated. |

## Checkpoint Alerts

| alert | source category | trigger | digest handling |
|---|---|---|---|
| `SESSION_EDGE_DATES_4_7` | `SESSION_EDGE` | Completed dates reach `4 / 7`. | Daily alert, weekly progress note. |
| `SESSION_EDGE_TARGET_10` | `SESSION_EDGE` | Target trades reach `10`. | Daily alert, queue priority bump. |
| `SESSION_EDGE_TARGET_20` | `SESSION_EDGE` | Target trades reach `20`. | Daily alert, terminal-target review candidate. |
| `SESSION_EDGE_TERMINAL_READY` | `SESSION_EDGE` | Dates, target, controls, and split gates are ready. | Daily `P0`, weekly terminal candidate. |
| `EXECUTABLE_READY_FOR_REVIEW` | `EXECUTABLE_TRUTH` | Farming target reaches `READY_FOR_REVIEW`. | Daily alert, blocker review requested. |
| `PATH_TRUTH_SOURCE_READY` | `PATH_TRUTH` | Path source lineage reaches review threshold. | Daily alert, path-truth review requested. |
| `CONTRADICTION_STALE` | `CONTRADICTIONS` | REVIEWING contradiction exceeds stale threshold. | Daily stale review alert. |

## Digest Row Model

| field | meaning |
|---|---|
| `digest_date` | Date digest would cover. |
| `category` | Review category. |
| `review_id` | Review, contradiction, or target id. |
| `event_type` | Checkpoint, stale, blocker, terminal-ready, or queue-change. |
| `priority` | `P0` through `P3`. |
| `summary` | One-line operator-readable summary. |
| `next_action` | Review-only operator action. |
| `source_links` | Notes supporting the digest row. |
| `safety` | Explicit no-runtime/no-promotion caveat. |

## Notification Rules

Notifications should be:

- deduplicated by checkpoint key
- advisory only
- linked to source notes
- explicit about blockers
- explicit about operator review
- quiet when nothing changed

Notifications should not:

- announce truth promotion
- imply automatic resolution
- imply executable approval
- trigger runtime or replay
- mutate live systems

## Example Daily Digest Shape

```text
daily_evidence_farming_digest:
  date: 2026-05-27
  checkpoint_alerts:
    - CM-20260525-CA5703: next SESSION_EDGE gate is 4 / 7 completed dates.
  active_reviews:
    - RFQ-SESSION-CA5703: REVIEWING / PARTIALLY_INVALIDATED / NOT_READY.
  stale_reviews:
    - none
  promotion_blockers:
    - EXECUTABLE_PNL_BLOCKED
    - PATH_JOIN_0_77
    - MOS_UNKNOWN
    - RUNTIME_TRUTH_UNKNOWN
  operator_actions:
    - Continue docs-only evidence review. No promotion.
```

This example is a design shape only. It is not generated output and should not be treated as runtime state.

## Cross-Links

- Orchestrator: `EVIDENCE_FARMING_ORCHESTRATOR.md`
- Review farm queue: `REVIEW_FARM_QUEUE.md`
- Stale review policy: `STALE_REVIEW_POLICY.md`
- SESSION_EDGE auto tracker design: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/CM-20260525-CA5703_AUTO_TRACKER_DESIGN.md`
- Executable farming dashboard: `obsidian_quant_research_os/95_EXECUTABLE_FARMING_DASHBOARD/`
- PH66 checkpoint: `PHASE_66_EVIDENCE_FARMING_CHECKPOINT.md`

## Safety

Digest design only. No implementation, runtime mutation, replay, bot run, live action, executable approval, auto-unlock, contradiction resolution, truth promotion, or trading authority.
