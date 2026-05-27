# CM-20260525-CA5703 Invalidation Rules

## Status

- contradiction_id: `CM-20260525-CA5703`
- conflict_type: `SESSION_EDGE`
- review_date: `2026-05-27`
- current_state: `REVIEWING`
- current_classification: `PARTIALLY_INVALIDATED`
- current_target: `09h10h`, `0 TP / 3 SL`
- current_control_read: `controls outperform`
- refreshed_splits: `BTC ADVERSE`, `YES ADVERSE`, `OPENING / ACTIVE ADVERSE`, `0.50-0.70 ADVERSE`
- recommendation: `NO_PROMOTION_CONTINUE_REVIEW`
- no_truth_promotion: `true`
- no_runtime_mutation: `true`
- no_replay: `true`

## Core Question

When does this review become `INVALIDATED`?

Answer: only after the adverse target/control pattern persists through minimum evidence gates and operator review confirms that the original `09h10h` session-edge claim no longer survives as a reviewable candidate.

Current state remains `PARTIALLY_INVALIDATED`, not terminal `INVALIDATED`, because the target slice is still only `3` trades. The refreshed splits are all adverse, but they are terminal only if they persist after the required sample, date, control, and split gates are met.

## Minimum Evidence Gates

| gate | minimum | terminal use |
|---|---:|---|
| `09h10h` target sample | `20` matched/path-truth-backed trades | Required before terminal invalidation. |
| outside controls | `20` matched comparable outside-control trades | Required before target/control failure can be terminal. |
| completed dates | `7` completed dates | Required to separate durable failure from date artifact. |
| BTC inside `09h10h` | `8` BTC-tagged target trades | Required before BTC support is terminally failed. |
| YES side inside `09h10h` | `8` YES-tagged target trades, or all available YES rows if fewer after the 20-trade gate | Required before side-specific support is terminally failed. |
| OPENING inside `09h10h` | `10` OPENING-tagged target trades | Required before OPENING support is terminally failed. |
| ACTIVE inside `09h10h` | `10` ACTIVE-tagged target trades | Required before lifecycle-exception support is terminally failed. |
| `0.50-0.70` price bucket | `15` target-bucket trades | Required before the original structural price bucket is terminally failed. |
| source lineage | all terminal-evidence rows retain source path and review window | Required for governance validity. |

## Adverse Persistence Criteria

The review becomes eligible for `INVALIDATED` only if the following adverse pattern persists after the minimum gates:

| criterion | terminal threshold |
|---|---|
| target PnL persistence | `09h10h` remains net negative after at least `20` matched target trades. |
| target WR persistence | `09h10h` WR remains below outside controls after the target and control gates are both met. |
| target/control PnL persistence | outside controls remain positive or less negative than target across the matched review window. |
| date persistence | adverse target behavior appears across at least `4` of `7` completed dates, or target remains net negative after all `7` dates. |
| loss clustering | target losses are not isolated to a single small cluster; adverse rows recur across multiple dates or splits. |

## Control Failure Persistence

Controls invalidate the `09h10h` edge claim when all are true:

| control rule | required terminal read |
|---|---|
| comparable outside-control sample exists | at least `20` matched outside-control trades. |
| controls outperform target on PnL | outside-control total PnL is greater than target total PnL for the same review window. |
| controls outperform target on WR | outside-control WR is greater than target WR for the same review window. |
| target fails positive asymmetry | target has no durable PnL or WR advantage versus controls. |
| control result is not driven only by one hostile hour | `02h` may remain a hostile negative control, but the outside-control aggregate must be assessed separately. |

Terminal read: if target remains negative or materially worse while outside controls remain better after minimum gates, the session-edge contrast is invalidated.

## Split Failure Persistence

The current refreshed split read is adverse:

- `BTC`: `ADVERSE`
- `YES`: `ADVERSE`
- `OPENING / ACTIVE`: `ADVERSE`
- `0.50-0.70`: `ADVERSE`

These become terminal invalidation support only if they persist under the minimum split gates:

| split | terminal trigger |
|---|---|
| BTC | BTC inside `09h10h` remains net negative or fails to outperform BTC outside controls after at least `8` BTC target trades. |
| YES | YES-side `09h10h` remains net negative or fails to outperform YES outside controls after a sufficient side-tagged sample. |
| OPENING | OPENING inside `09h10h` remains net negative or fails to outperform OPENING outside controls after at least `10` target trades. |
| ACTIVE | ACTIVE inside `09h10h` remains net negative or fails to outperform ACTIVE outside controls after at least `10` target trades. |
| `0.50-0.70` | Target price bucket remains net negative or fails to outperform comparable outside controls after at least `15` target-bucket trades. |

Terminal split failure does not require every split to fail, but terminal invalidation requires the original supporting structure to fail. A strong terminal invalidation packet should show at least three failed supporting splits, including either lifecycle failure or `0.50-0.70` failure.

## Review Triggers

| trigger | action |
|---|---|
| `09h10h` reaches `10` fresh matched/path-truth-backed trades | Reassess `PARTIALLY_INVALIDATED`; do not terminally invalidate yet unless governance grants an exception. |
| `09h10h` reaches `20` matched/path-truth-backed trades | Run terminal invalidation review if target remains adverse. |
| outside controls reach `20` matched comparable trades | Re-run target/control comparison. |
| completed dates reach `7` | Run terminal persistence review. |
| BTC, YES, lifecycle, or price-bucket split reaches its minimum gate | Update split failure table. |
| target recovers positive PnL and WR advantage | Keep `REVIEWING`; do not promote without separate operator decision. |
| executable/runtime/MOS authority changes | Open separate authority review; do not auto-promote or auto-resolve. |

## Terminal Triggers

`CM-20260525-CA5703` can move from `REVIEWING / PARTIALLY_INVALIDATED` to `INVALIDATED` only if operator review confirms all required terminal triggers:

| terminal trigger | required |
|---|---|
| minimum target sample met | YES |
| minimum completed dates met | YES |
| minimum outside-control sample met | YES |
| target remains net negative or lacks positive expectancy | YES |
| outside controls continue to outperform target | YES |
| adverse pattern persists beyond a single date/cluster | YES |
| original supporting splits fail persistently | YES, at least three material split failures |
| source lineage retained | YES |
| operator explicitly approves terminal invalidation | YES |

Terminal invalidation wording:

`INVALIDATED`: the `09h10h` session-edge claim no longer survives review because the target fails to produce durable positive asymmetry, controls persistently outperform, and the original supporting BTC/YES/lifecycle/price-bucket structure remains adverse after minimum evidence gates.

## Operator Review

Operator review is mandatory before terminal invalidation.

The operator should check:

- evidence windows are comparable
- target and control samples are matched and path-truth-backed
- completed-date coverage is sufficient
- split failures are not just missing data
- `02h` is not accidentally treated as the entire outside-control baseline
- no executable, runtime, replay, trading, or threshold action is inferred from invalidation

Allowed operator outcomes:

| outcome | meaning |
|---|---|
| `CONTINUE_REVIEW` | Minimum gates not met, or adverse pattern is inconclusive. |
| `PARTIALLY_INVALIDATED` | Current target/control or split evidence is adverse but not terminal. |
| `INVALIDATED` | Minimum gates met and adverse persistence confirmed. |
| `REOPEN_AS_NEW_HYPOTHESIS` | Original claim invalidated, but a narrower future hypothesis may be created separately. |

## Promotion Blockers

Promotion remains blocked while any of the following are active:

- current `09h10h` target is `0 TP / 3 SL`
- controls outperform target
- BTC split is adverse
- YES split is adverse
- OPENING / ACTIVE split is adverse
- `0.50-0.70` split is adverse
- terminal sample gates are not yet met
- executable PnL remains blocked
- runtime truth authority remains unavailable
- MOS authority remains unavailable
- operator review has not approved any promotion

No `SURVIVES`, promotion, runtime policy, replay, threshold, execution, risk, or live-trading implication is allowed from this rule note.

## Current Application

Current classification: `PARTIALLY_INVALIDATED`.

Current terminal status: `NOT_INVALIDATED_YET`.

Reason: current evidence is directionally adverse and controls outperform, but the target sample remains `3` trades against a terminal minimum of `20`, and the completed-date gate remains below `7`. The refreshed splits are adverse and should be treated as terminal-watch evidence, not terminal invalidation by themselves.

## Evidence Links

- Control review: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/CM-20260525-CA5703_CONTROL_REVIEW.md`
- Collection plan: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/CM-20260525-CA5703_COLLECTION_PLAN.md`
- Progress tracker: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/CM-20260525-CA5703_PROGRESS_TRACKER.md`
- Requirement review: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/CM-20260525-CA5703_REQUIREMENT_REVIEW.md`
- Early gate review: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/CM-20260525-CA5703_EARLY_RESEARCH_GATE_REVIEW.md`
- Resolution criteria: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/RESOLUTION_CRITERIA.md`
- Review policy: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/SESSION_EDGE_REVIEW_POLICY.md`
- Contradiction memory: `obsidian_quant_research_os/76_CONTRADICTION_MEMORY/REVIEWING/CM-20260525-CA5703.md`

## Safety

Docs-only criteria note. No code change, runtime read, runtime mutation, replay, bot run, trading change, truth promotion, contradiction resolution, threshold change, or implementation authority.
