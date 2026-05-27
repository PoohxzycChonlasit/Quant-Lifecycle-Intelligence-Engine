# Evidence Farming Orchestrator

## Status

- phase: `PH66_SYSTEM_LEVEL_ORCHESTRATOR_DESIGN`
- scope: `DESIGN_ONLY`
- review_layer: `SYSTEM_EVIDENCE_FARMING`
- no_implementation: `true`
- no_runtime_mutation: `true`
- no_replay: `true`
- no_live: `true`
- no_truth_promotion: `true`
- operator_review_required: `true`

## Purpose

Design a system-level evidence farming orchestrator that tracks active review work across review categories and produces operator-facing review surfaces.

The orchestrator is a governance and attention layer. It does not collect runtime evidence, run replay, resolve contradictions, approve executable truth, or promote claims.

## Categories

| category | purpose | primary linked areas |
|---|---|---|
| `SESSION_EDGE` | Track session-window edge reviews, date/sample gates, tracker readiness, and terminal-review readiness. | `82_SESSION_EDGE_REVIEW`, `83_SESSION_EDGE_EVIDENCE_COLLECTOR`, `84_SESSION_EDGE_INTAKE`, `85_SESSION_EDGE_DASHBOARD` |
| `EXECUTABLE_TRUTH` | Track executable evidence farming, executable PnL blockers, MOS gaps, runtime truth gaps, and unlock pressure. | `92_EXECUTABLE_EVIDENCE_FARMING`, `93_EXECUTABLE_FARMING_REGISTRY`, `94_EXECUTABLE_FARMING_PROGRESS`, `95_EXECUTABLE_FARMING_DASHBOARD`, `96_EXECUTABLE_UNLOCK_PRESSURE` |
| `PATH_TRUTH` | Track canonical/path-truth blockers, source lineage gaps, join readiness, and path-review dependencies. | `docs/phase67_source_design`, `88_EXECUTABLE_BLOCKERS`, `94_EXECUTABLE_FARMING_PROGRESS` |
| `CONTRADICTIONS` | Track contradiction state, review queue, stale contradictions, operator decisions, and promotion blockers. | `76_CONTRADICTION_MEMORY`, `78_CONTRADICTION_REVIEW_QUEUE`, `79_CONTRADICTION_RESOLUTION`, `80_CONTRADICTION_DASHBOARD` |

## Tracked Fields

| field | meaning |
|---|---|
| `review_id` | Stable review or contradiction identifier. |
| `category` | One of `SESSION_EDGE`, `EXECUTABLE_TRUTH`, `PATH_TRUTH`, `CONTRADICTIONS`. |
| `state` | Current review state such as `REVIEWING`, `SEEDING`, `COLLECTING`, `READY_FOR_REVIEW`, `STALE`, or `BLOCKED`. |
| `active_review` | Whether the item should appear in the active review queue. |
| `completed_dates` | Completed-date count where applicable, especially `SESSION_EDGE`. |
| `tracker_readiness` | Readiness from the local tracker or dashboard. |
| `contradiction_state` | Open/reviewing/resolved state where applicable. |
| `promotion_blockers` | Active blockers preventing truth, runtime, executable, or edge promotion. |
| `next_gate` | Next meaningful checkpoint or operator-review gate. |
| `staleness_state` | Fresh, aging, stale, blocked-stale, or terminal-ready. |
| `last_reviewed` | Last documented operator/review note date. |
| `source_links` | Canonical notes supporting the row. |

## Outputs

| output | cadence | purpose | linked policy |
|---|---|---|---|
| daily digest | daily | Summarize newly ready gates, stale items, blocker changes, and review queue priority. | `DIGEST_POLICY.md` |
| weekly digest | weekly | Summarize category health, aging reviews, terminal-review candidates, and unresolved blockers. | `DIGEST_POLICY.md` |
| review queue | continuous docs surface | Rank active reviews by readiness, staleness, severity, and blocker pressure. | `REVIEW_FARM_QUEUE.md` |
| stale reviews | daily/weekly review | Identify review items that need operator attention or closure. | `STALE_REVIEW_POLICY.md` |
| checkpoint alerts | event-triggered | Notify when key gates are crossed, without auto-resolution. | `DIGEST_POLICY.md` |

## Orchestration Model

1. Read governed review surfaces only.
2. Normalize each item into category, state, readiness, blockers, and next gate.
3. Add items to the review farm queue when they are active, stale, checkpoint-ready, or terminal-review-ready.
4. Generate daily and weekly digest summaries.
5. Raise checkpoint alerts for operator attention.
6. Preserve all source links and safety caveats.

## Category Rules

### SESSION_EDGE

Track:

- active SESSION_EDGE reviews
- completed dates
- target/control counts
- tracker readiness
- terminal-review readiness
- contradiction state
- promotion blockers

Primary current review:

- `CM-20260525-CA5703`
- current state: `REVIEWING`
- current class: `PARTIALLY_INVALIDATED`
- tracker: `CM-20260525-CA5703_PROGRESS_TRACKER.md`
- auto-tracker design: `CM-20260525-CA5703_AUTO_TRACKER_DESIGN.md`
- terminal criteria: `CM-20260525-CA5703_INVALIDATION_RULES.md`

### EXECUTABLE_TRUTH

Track:

- farming targets
- target lifecycle state
- executable PnL readiness
- MOS readiness
- runtime truth readiness
- unlock pressure
- executable truth lock state

Current PH66 frozen state:

- `farming_state`: `SEEDING`
- `unlock_readiness`: `LOCKED`
- `unlock_candidates`: `0`
- active blockers: `EXECUTABLE_PNL_BLOCKED`, `DUST_CLUSTER_77_CLOSES`, `PATH_JOIN_0_77`, `MOS_UNKNOWN`, `RUNTIME_TRUTH_UNKNOWN`

### PATH_TRUTH

Track:

- path join blockers
- source lineage completeness
- canonical path truth criteria
- runtime truth dependency
- MOS dependency

Path truth can mark a review as ready for operator attention, but it cannot unlock executable truth by itself.

### CONTRADICTIONS

Track:

- contradiction state
- review age
- unresolved blocker count
- operator-required status
- stale-review status
- contradiction-to-evidence links

Contradiction rows may become stale, terminal-review-ready, or blocked. They cannot be auto-resolved by the orchestrator.

## Checkpoint Alerts

| alert | trigger | action |
|---|---|---|
| `SESSION_EDGE_DATES_4_7` | SESSION_EDGE completed dates reach `4 / 7`. | Add to daily digest and review queue. |
| `SESSION_EDGE_TARGET_10` | SESSION_EDGE target trades reach `10`. | Add checkpoint-ready review row. |
| `SESSION_EDGE_TARGET_20` | SESSION_EDGE target trades reach `20`. | Add terminal-target review candidate. |
| `SESSION_EDGE_TERMINAL_READY` | Dates, target, controls, and split gates are ready. | Require operator terminal review. |
| `EXECUTABLE_TARGET_READY` | Farming target reaches `READY_FOR_REVIEW`. | Require operator blocker review. |
| `PATH_TRUTH_READY` | Path-truth source lineage reaches review threshold. | Require path-truth operator review. |
| `CONTRADICTION_STALE` | Contradiction exceeds stale policy without progress. | Add stale-review queue item. |

## Promotion Blockers

The orchestrator must preserve promotion blockers as first-class fields.

Common blockers:

- `EXECUTABLE_PNL_BLOCKED`
- `PATH_JOIN_0_77`
- `MOS_UNKNOWN`
- `RUNTIME_TRUTH_UNKNOWN`
- insufficient completed dates
- insufficient target/control samples
- unresolved contradiction state
- missing source lineage
- operator review not complete

The orchestrator may summarize blockers. It may not clear them.

## Cross-Links

- Review farm queue: `REVIEW_FARM_QUEUE.md`
- Stale review policy: `STALE_REVIEW_POLICY.md`
- Digest policy: `DIGEST_POLICY.md`
- SESSION_EDGE review: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/`
- SESSION_EDGE dashboard: `obsidian_quant_research_os/85_SESSION_EDGE_DASHBOARD/`
- Executable evidence farming: `obsidian_quant_research_os/92_EXECUTABLE_EVIDENCE_FARMING/`
- Executable farming registry: `obsidian_quant_research_os/93_EXECUTABLE_FARMING_REGISTRY/`
- Executable farming progress: `obsidian_quant_research_os/94_EXECUTABLE_FARMING_PROGRESS/`
- Executable farming dashboard: `obsidian_quant_research_os/95_EXECUTABLE_FARMING_DASHBOARD/`
- Executable unlock pressure: `obsidian_quant_research_os/96_EXECUTABLE_UNLOCK_PRESSURE/`
- Contradiction memory: `obsidian_quant_research_os/76_CONTRADICTION_MEMORY/`
- Contradiction review queue: `obsidian_quant_research_os/78_CONTRADICTION_REVIEW_QUEUE/`
- PH66 handoff: `PHASE_66_EVIDENCE_FARMING_HANDOFF.md`
- PH66 checkpoint: `PHASE_66_EVIDENCE_FARMING_CHECKPOINT.md`

## Safety

Design only. No implementation, runtime mutation, replay, bot run, live action, executable approval, auto-unlock, contradiction resolution, truth promotion, or trading authority.
