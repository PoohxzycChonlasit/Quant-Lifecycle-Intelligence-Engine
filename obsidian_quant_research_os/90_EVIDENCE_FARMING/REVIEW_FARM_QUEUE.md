# Review Farm Queue

## Status

- scope: `SYSTEM_EVIDENCE_FARMING_QUEUE_DESIGN`
- design_only: `true`
- no_implementation: `true`
- no_runtime_mutation: `true`
- no_live: `true`
- operator_review_required: `true`

## Purpose

Define a future review queue for evidence farming across `SESSION_EDGE`, `EXECUTABLE_TRUTH`, `PATH_TRUTH`, and `CONTRADICTIONS`.

The queue is an operator attention surface. It ranks review items by readiness, staleness, blocker pressure, and contradiction severity. It does not execute collection, mutate trackers, resolve contradictions, or promote truth.

## Queue Categories

| category | included items |
|---|---|
| `SESSION_EDGE` | Session-edge contradiction reviews, tracker gates, completed-date gates, terminal-review candidates. |
| `EXECUTABLE_TRUTH` | Executable farming targets, executable PnL discovery, MOS discovery, runtime truth discovery, unlock-pressure items. |
| `PATH_TRUTH` | Source lineage, canonical join readiness, path-join blockers, runtime truth dependency gates. |
| `CONTRADICTIONS` | REVIEWING contradictions, stale contradictions, contradiction dashboard alerts, operator-review-required items. |

## Queue Row Model

| field | required | description |
|---|---|---|
| `queue_id` | YES | Stable queue row id. |
| `review_id` | YES | Contradiction id, farming target id, or blocker id. |
| `category` | YES | Queue category. |
| `state` | YES | Current source state. |
| `readiness` | YES | `NOT_READY`, `CHECKPOINT_READY`, `READY_FOR_REVIEW`, `TERMINAL_REVIEW_READY`, or `BLOCKED`. |
| `priority` | YES | `P0`, `P1`, `P2`, `P3`. |
| `next_gate` | YES | Next review gate. |
| `promotion_blockers` | YES | Active blockers. |
| `staleness_state` | YES | Fresh, aging, stale, blocked-stale, or terminal-ready. |
| `last_reviewed` | YES | Latest review note date. |
| `source_links` | YES | Notes supporting the row. |
| `operator_action` | YES | Recommended operator action. |

## Priority Model

| priority | meaning | examples |
|---|---|---|
| `P0` | Operator action needed now. | Terminal review ready; contradiction stale with high blocker pressure. |
| `P1` | Checkpoint ready. | `10` target trades, `20` target trades, target ready for blocker review. |
| `P2` | Active collection/review continuing. | Review not stale, next gate known, no immediate decision. |
| `P3` | Seeded or blocked without near-term operator action. | PH66 target in `SEEDING`, blocker unchanged. |

## Queue Sorting

Sort order:

1. `P0` terminal or stale operator-review items.
2. `P1` checkpoint alerts.
3. High-severity contradictions.
4. Items with more promotion blockers.
5. Items closest to next gate by progress percentage.
6. Oldest `last_reviewed`.

## Population Status

- populated_date: `2026-05-27`
- population_scope: `DOCS_ONLY_READ_ONLY_INVENTORY`
- source_set: `SESSION_EDGE review notes`, `PH66 evidence farming notes`, `PH67 path truth design notes`, `contradiction memory`
- no_runtime_mutation: `true`
- no_implementation: `true`
- no_truth_promotion: `true`

## Review Counts

| category | total_rows | active | reviewing | collecting | blocked | stale | checkpoint_ready |
|---|---:|---:|---:|---:|---:|---:|---:|
| `SESSION_EDGE` | 1 | 1 | 1 | 1 | 0 | 0 | 0 |
| `EXECUTABLE_TRUTH` | 5 | 1 | 0 | 0 | 4 | 0 | 0 |
| `PATH_TRUTH` | 4 | 1 | 0 | 0 | 3 | 0 | 0 |
| `CONTRADICTIONS` | 1 | 1 | 1 | 0 | 0 | 0 | 0 |
| `TOTAL` | 11 | 4 | 2 | 1 | 7 | 0 | 0 |

## Active Queue

| queue_id | review_id | category | state | progress | next_gate | blockers | last_evidence | promotion_state |
|---|---|---|---|---|---|---|---|---|
| `RFQ-SESSION-CA5703` | `CM-20260525-CA5703` | `SESSION_EDGE` | `ACTIVE / REVIEWING / COLLECTING / PARTIALLY_INVALIDATED` | completed dates `3 / 7`; target `3 / 20`; controls `0 / 20`; asset/lifecycle/regime readiness `0.0%`; path join lineage `100% direct` | `4 / 7` completed dates or `10` fresh path-truth-backed `09h10h` trades | insufficient sample; controls not ready in tracker; `EXECUTABLE_PNL_BLOCKED`; `MOS_UNKNOWN`; `RUNTIME_TRUTH_UNKNOWN`; current positive asymmetry failed | `CM-20260525-CA5703_PROGRESS_TRACKER.md`; `CM-20260525-CA5703_CONTROL_REVIEW.md`; `CM-20260525-CA5703_INVALIDATION_RULES.md` | `NO_PROMOTION / REVIEW_ONLY` |
| `RFQ-CONTRA-CA5703` | `CM-20260525-CA5703` | `CONTRADICTIONS` | `ACTIVE / REVIEWING` | contradiction state `REVIEWING`; severity `MEDIUM`; operator review required | SESSION_EDGE terminal readiness or operator review checkpoint | no automatic resolution; no truth promotion; terminal gates unmet | `76_CONTRADICTION_MEMORY/REVIEWING/CM-20260525-CA5703.md`; SESSION_EDGE review stack | `NO_PROMOTION / NO_AUTO_RESOLUTION` |
| `RFQ-EXEC-PATH-PROGRESS` | `PATH_JOIN_PROGRESS` | `EXECUTABLE_TRUTH` | `RESOLVED / LINEAGE_IMPROVED` | path join validation `100% direct join rate`; executable truth lineage improved | runtime truth source authority review | `RUNTIME_TRUTH_UNKNOWN`; downstream `MOS_UNKNOWN`; downstream `EXECUTABLE_PNL_BLOCKED` | `BLOCKER_OBSERVATORY.md`; `docs/phase67_source_design/EXECUTABLE_BLOCKER_DEPENDENCY_GRAPH.md` | `LOCKED / NO_PROMOTION` |
| `RFQ-PATH-JOIN` | `PATH_JOIN_0_77` | `PATH_TRUTH` | `RESOLVED / DOWNGRADED` | direct join rate `100%`; canonical path lineage no longer active blocker | preserve lineage evidence and continue runtime truth review | `NONE_FOR_PATH_JOIN`; active downstream blockers remain `RUNTIME_TRUTH_UNKNOWN`, `MOS_UNKNOWN`, `EXECUTABLE_PNL_BLOCKED` | `BLOCKER_OBSERVATORY.md`; `docs/phase67_source_design/EXECUTABLE_BLOCKER_DEPENDENCY_GRAPH.md` | `NO_PATH_TRUTH_PROMOTION / LINEAGE_ONLY` |

## Blocked Queue

| queue_id | review_id | category | state | progress | next_gate | blockers | last_evidence | promotion_state |
|---|---|---|---|---|---|---|---|---|
| `RFQ-EXEC-PNL` | `EXECUTABLE_PNL_DISCOVERY` | `EXECUTABLE_TRUTH` | `BLOCKED / SEEDING` | farming state `SEEDING`; ready count `0`; unlock candidates `0` | executable source authority review | `EXECUTABLE_PNL_BLOCKED`; depends on MOS/runtime/path truth authority | `PHASE_66_EVIDENCE_FARMING_HANDOFF.md`; `92_EXECUTABLE_EVIDENCE_FARMING/FARMING_PROGRESS_MODEL.md`; `93_EXECUTABLE_FARMING_REGISTRY/UNLOCK_RELATIONSHIP.md` | `LOCKED / NO_EXECUTABLE_TRUTH_PROMOTION` |
| `RFQ-EXEC-MOS` | `MOS_DISCOVERY` | `EXECUTABLE_TRUTH` | `BLOCKED / SEEDING` | farming target seeded; no accepted evidence ready | MOS source criteria after runtime truth authority | `MOS_UNKNOWN`; depends on `RUNTIME_TRUTH_UNKNOWN` | `PHASE_66_EVIDENCE_FARMING_HANDOFF.md`; `docs/phase67_source_design/EXECUTABLE_BLOCKER_DEPENDENCY_GRAPH.md` | `LOCKED / NO_PROMOTION` |
| `RFQ-EXEC-RUNTIME` | `RUNTIME_TRUTH_DISCOVERY` | `EXECUTABLE_TRUTH` | `BLOCKED / SEEDING` | farming target seeded; runtime truth authority unavailable; path join lineage improved | runtime truth source authority review | `RUNTIME_TRUTH_UNKNOWN`; upstream `PATH_JOIN_0_77` resolved at `100%` direct join rate | `PHASE_66_EVIDENCE_FARMING_HANDOFF.md`; `docs/phase67_source_design/EXECUTABLE_BLOCKER_DEPENDENCY_GRAPH.md` | `LOCKED / NO_RUNTIME_TRUTH_PROMOTION` |
| `RFQ-EXEC-DUST` | `DUST_REDUCTION` | `EXECUTABLE_TRUTH` | `BLOCKED / SEEDING` | farming target seeded; dust blocker unchanged | non-mutating dust evidence source plan | `DUST_CLUSTER_77_CLOSES` | `PHASE_66_EVIDENCE_FARMING_HANDOFF.md`; `93_EXECUTABLE_FARMING_REGISTRY/UNLOCK_RELATIONSHIP.md` | `LOCKED / NO_PROMOTION` |
| `RFQ-PATH-RUNTIME` | `RUNTIME_TRUTH_UNKNOWN` | `PATH_TRUTH` | `BLOCKED / UNKNOWN` | path join resolved; runtime truth source authority still unavailable | runtime truth source authority review | `RUNTIME_TRUTH_UNKNOWN`; `PATH_JOIN_0_77` no longer active blocker | `docs/phase67_source_design/EXECUTABLE_BLOCKER_DEPENDENCY_GRAPH.md`; `docs/phase67_source_design/EXECUTABLE_SOURCE_INVENTORY.md` | `BLOCKED / NO_RUNTIME_TRUTH_PROMOTION` |
| `RFQ-PATH-MOS` | `MOS_UNKNOWN` | `PATH_TRUTH` | `BLOCKED / UNKNOWN` | blocked behind runtime truth | MOS source criteria after runtime truth | `RUNTIME_TRUTH_UNKNOWN`; MOS authority unavailable | `docs/phase67_source_design/EXECUTABLE_BLOCKER_DEPENDENCY_GRAPH.md`; `docs/phase67_source_design/EXECUTABLE_SOURCE_INVENTORY.md` | `BLOCKED / NO_MOS_PROMOTION` |
| `RFQ-PATH-EXEC-PNL` | `EXECUTABLE_PNL_BLOCKED` | `PATH_TRUTH` | `BLOCKED` | terminal executable blocker; executable truth locked | executable PnL authority after MOS | `MOS_UNKNOWN`; `RUNTIME_TRUTH_UNKNOWN`; executable PnL source authority unavailable | `docs/phase67_source_design/EXECUTABLE_BLOCKER_DEPENDENCY_GRAPH.md`; `docs/phase67_source_design/EXECUTABLE_SOURCE_INVENTORY.md` | `LOCKED / NO_EXECUTABLE_TRUTH_PROMOTION` |

## Checkpoint-Ready Queue

| queue_id | review_id | category | checkpoint | status | next_action |
|---|---|---|---|---|---|
| `NONE` | `NONE` | `ALL` | `NONE` | No checkpoint-ready row found in current docs inventory. | Continue collecting/reviewing until a documented gate is crossed. |

## Stale Queue

| queue_id | review_id | category | stale_state | reason | next_action |
|---|---|---|---|---|---|
| `NONE` | `NONE` | `ALL` | `FRESH_OR_BLOCKED_NOT_STALE` | Current reviewed evidence is dated `2026-05-27` for SESSION_EDGE; PH66/PH67 blockers are frozen/design-blocked rather than stale under this docs-only inventory. | Reassess with stale policy after elapsed review window or operator deferral changes. |

## Blocker Summary

| blocker | category | affects | current_queue_state |
|---|---|---|---|
| `EXECUTABLE_PNL_BLOCKED` | `EXECUTABLE_TRUTH / PATH_TRUTH / SESSION_EDGE` | executable promotion, SESSION_EDGE authority | blocked |
| `PATH_JOIN_0_77` | `PATH_TRUTH / EXECUTABLE_TRUTH` | executable truth lineage continuity | resolved / lineage evidence |
| `MOS_UNKNOWN` | `EXECUTABLE_TRUTH / PATH_TRUTH` | executable sizing and PnL authority | blocked |
| `RUNTIME_TRUTH_UNKNOWN` | `EXECUTABLE_TRUTH / PATH_TRUTH` | runtime truth authority and MOS dependency | blocked |
| `DUST_CLUSTER_77_CLOSES` | `EXECUTABLE_TRUTH` | executable realism / dust reduction | blocked |
| insufficient `09h10h` sample | `SESSION_EDGE` | terminal review readiness | collecting |
| insufficient completed dates | `SESSION_EDGE` | terminal review readiness | collecting |
| insufficient controls in tracker | `SESSION_EDGE` | target/control comparison readiness | not ready |

## Operator Actions

Allowed actions:

- continue review
- request evidence-source design
- mark checkpoint reviewed
- mark item stale
- open terminal review
- defer due to blocker
- create a narrower follow-up hypothesis

Forbidden actions:

- auto-resolve contradiction
- auto-clear blocker
- auto-promote evidence
- run replay
- mutate runtime
- approve executable truth
- trigger live/trading change

## Cross-Links

- Orchestrator: `EVIDENCE_FARMING_ORCHESTRATOR.md`
- Stale review policy: `STALE_REVIEW_POLICY.md`
- Digest policy: `DIGEST_POLICY.md`
- SESSION_EDGE progress tracker: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/CM-20260525-CA5703_PROGRESS_TRACKER.md`
- SESSION_EDGE auto tracker design: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/CM-20260525-CA5703_AUTO_TRACKER_DESIGN.md`
- Executable farming progress: `obsidian_quant_research_os/94_EXECUTABLE_FARMING_PROGRESS/`
- Contradiction memory: `obsidian_quant_research_os/76_CONTRADICTION_MEMORY/`

## Safety

Queue design only. No implementation, runtime mutation, replay, live action, truth promotion, contradiction resolution, or executable approval.
