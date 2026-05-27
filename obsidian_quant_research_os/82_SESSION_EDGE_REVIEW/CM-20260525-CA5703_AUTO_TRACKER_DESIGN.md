# CM-20260525-CA5703 Auto Tracker Design

## Status

- contradiction_id: `CM-20260525-CA5703`
- conflict_type: `SESSION_EDGE`
- design_date: `2026-05-27`
- design_scope: `FUTURE_AUTO_UPDATE_DESIGN_ONLY`
- current_state: `REVIEWING`
- current_classification: `PARTIALLY_INVALIDATED`
- target_note: `CM-20260525-CA5703_PROGRESS_TRACKER.md`
- no_implementation: `true`
- no_runtime_mutation: `true`
- no_replay: `true`
- no_truth_promotion: `true`

## Purpose

Design a future automatic progress update model for `CM-20260525-CA5703` without implementing it.

The future updater would keep the progress tracker current for sample counts, progress percentages, next gates, review readiness, and notification checkpoints. It must remain advisory and must not resolve contradictions, promote truth, mutate runtime, run replay, or authorize trading changes.

## Design Choice

Recommended approach: `DOCS_GOVERNED_TRACKER_OVERLAY`.

The future updater should treat the tracker as a governed review artifact, not as runtime truth. It should update only explicitly approved progress fields and preserve evidence lineage for every count.

Rejected approaches:

| approach | reason rejected |
|---|---|
| direct runtime tracker writer | Too easy to blur evidence tracking with runtime mutation. |
| auto contradiction resolver | Violates operator-review requirement and no-truth-promotion policy. |
| notification-only tracker | Useful but insufficient because review readiness depends on synchronized counts. |

## Future Auto Fields

| field | target | source expectation | progress formula | readiness use |
|---|---:|---|---|---|
| `completed_dates` | `7` | Count distinct completed review dates with eligible rows. | `completed_dates / 7 * 100` | Required for terminal review. |
| `target_09h10h_count` | `20` | Count matched/path-truth-backed `09h10h` trades. | `target_09h10h_count / 20 * 100` | Required for target sample gate. |
| `controls_count` | `20` | Count matched outside-control trades from the same review window. | `controls_count / 20 * 100` | Required for target/control comparison. |
| `btc_split_count` | `8` | Count BTC-tagged target trades. | `btc_split_count / 8 * 100` | Required for BTC split review. |
| `yes_split_count` | `8` | Count YES-tagged target trades, or all available YES rows after target gate. | `yes_split_count / 8 * 100` | Required for YES-side review. |
| `opening_count` | `10` | Count OPENING-tagged target trades. | `opening_count / 10 * 100` | Required for OPENING split review. |
| `active_count` | `10` | Count ACTIVE-tagged target trades. | `active_count / 10 * 100` | Required for ACTIVE split review. |
| `price_bucket_050_070_count` | `15` | Count target trades in `0.50-0.70`. | `price_bucket_050_070_count / 15 * 100` | Required for original price-bucket review. |

Progress should be capped at `100.0%` for display while preserving raw counts separately.

## Derived Fields

| field | value rule |
|---|---|
| `progress_percent` | Per-field percentage, rounded to one decimal place. |
| `next_gate` | The earliest unmet high-priority threshold. |
| `next_gate_reason` | Plain-language explanation of why that gate matters. |
| `review_readiness` | `NOT_READY`, `CHECKPOINT_READY`, `TERMINAL_REVIEW_READY`, or `OPERATOR_REVIEW_REQUIRED`. |
| `terminal_review_ready` | `true` only when target, controls, completed dates, and material split gates are met. |
| `notification_state` | Last emitted notification checkpoint, to prevent duplicate alerts. |
| `source_lineage_complete` | `true` only when all counted rows retain source path, window, and matching method. |

## Readiness Model

| readiness | rule |
|---|---|
| `NOT_READY` | Minimum checkpoint gates are not met. |
| `CHECKPOINT_READY` | One checkpoint notification is reached, such as `4 / 7` dates or `10` target trades. |
| `TERMINAL_REVIEW_READY` | `7 / 7` dates, `20 / 20` target trades, `20 / 20` controls, and enough split evidence for invalidation review. |
| `OPERATOR_REVIEW_REQUIRED` | Terminal review is ready, or an auto field conflicts with prior classification. |

The updater must never set `INVALIDATED`, `SURVIVES`, or any promotion state by itself. It can only mark `TERMINAL_REVIEW_READY` and require operator review.

## Next Gate Logic

The next gate should be selected in this priority order:

| priority | gate | threshold | notification |
|---:|---|---:|---|
| 1 | completed dates checkpoint | `4 / 7` | `DATES_CHECKPOINT_READY` |
| 2 | target checkpoint | `10 / 20` | `TARGET_10_READY` |
| 3 | target terminal sample | `20 / 20` | `TARGET_20_READY` |
| 4 | controls terminal sample | `20 / 20` | `CONTROLS_20_READY` |
| 5 | completed dates terminal sample | `7 / 7` | `DATES_7_READY` |
| 6 | split readiness | BTC, YES, OPENING, ACTIVE, and `0.50-0.70` gates | `SPLIT_REVIEW_READY` |
| 7 | terminal review | all terminal gates met | `TERMINAL_REVIEW_READY` |

If multiple gates are crossed in one update, emit the highest-severity notification and list the lower-priority crossings in the notification detail.

## Notification Ideas

| notification | trigger | message intent |
|---|---|---|
| `DATES_CHECKPOINT_READY` | `completed_dates >= 4` and previous state below `4` | Review whether adverse behavior persists beyond the initial 3-date slice. |
| `TARGET_10_READY` | `target_09h10h_count >= 10` and previous state below `10` | Reassess `PARTIALLY_INVALIDATED`; do not terminally invalidate yet. |
| `TARGET_20_READY` | `target_09h10h_count >= 20` and previous state below `20` | Target sample gate is met; prepare terminal target review if adverse. |
| `TERMINAL_REVIEW_READY` | dates, target, controls, and required split gates are met | Operator terminal review can be opened. No auto-resolution. |

Optional secondary notifications:

| notification | trigger |
|---|---|
| `CONTROLS_20_READY` | `controls_count >= 20` |
| `BTC_SPLIT_READY` | `btc_split_count >= 8` |
| `YES_SPLIT_READY` | `yes_split_count >= 8` |
| `LIFECYCLE_SPLIT_READY` | `opening_count >= 10` and `active_count >= 10` |
| `PRICE_BUCKET_READY` | `price_bucket_050_070_count >= 15` |

## Tracker Update Shape

Future tracker updates should produce a compact block like this:

```text
auto_tracker_update:
  completed_dates: 4 / 7, 57.1%
  target_09h10h_count: 10 / 20, 50.0%
  controls_count: 20 / 20, 100.0%
  btc_split_count: 4 / 8, 50.0%
  yes_split_count: 5 / 8, 62.5%
  opening_count: 6 / 10, 60.0%
  active_count: 4 / 10, 40.0%
  price_bucket_050_070_count: 8 / 15, 53.3%
  next_gate: target_09h10h_count 20 / 20
  review_readiness: CHECKPOINT_READY
  notification: TARGET_10_READY
```

This block is illustrative only. It is not a runtime schema and should not be written by any process until implementation is separately approved.

## Validation Rules

| rule | requirement |
|---|---|
| count monotonicity | Counts should not decrease unless the source window is explicitly revised and the note records why. |
| lineage | Every count must preserve source path, review window, and matching method. |
| comparability | Target and controls must come from comparable windows before terminal readiness. |
| duplicate notification prevention | A notification fires only once per checkpoint unless the checkpoint is reset by operator action. |
| no terminal state mutation | Future updater may mark readiness, not contradiction state. |
| no promotion | Future updater cannot promote edge, truth, runtime, thresholds, replay, or live behavior. |

## Governance Boundaries

Allowed future behavior:

- update progress counts in a docs-governed tracker
- compute progress percentages
- compute next gate
- compute review readiness
- suggest notifications
- preserve source lineage and caveats

Forbidden future behavior:

- resolving `CM-20260525-CA5703`
- changing contradiction state to `INVALIDATED` or `SURVIVES`
- promoting any edge claim
- reading or mutating runtime without separate approval
- replay execution
- trading, risk, threshold, or live-system changes
- overwriting operator notes without review

## Operator Review

Operator review is required when:

- `TARGET_20_READY` fires and target remains adverse
- `TERMINAL_REVIEW_READY` fires
- progress counts conflict with the latest contradiction classification
- source lineage is incomplete
- split readiness suggests terminal invalidation or recovery

Allowed operator outcomes remain:

| outcome | meaning |
|---|---|
| `CONTINUE_REVIEW` | Keep collecting; gates or evidence quality are not sufficient. |
| `PARTIALLY_INVALIDATED` | Evidence is adverse but terminal review is not complete. |
| `INVALIDATED` | Operator confirms terminal invalidation after all gates and persistence checks. |
| `REOPEN_AS_NEW_HYPOTHESIS` | Original edge is invalidated but a narrower future hypothesis may be separately reviewed. |

## Evidence Links

- Progress tracker: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/CM-20260525-CA5703_PROGRESS_TRACKER.md`
- Collection plan: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/CM-20260525-CA5703_COLLECTION_PLAN.md`
- Invalidation rules: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/CM-20260525-CA5703_INVALIDATION_RULES.md`
- Control review: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/CM-20260525-CA5703_CONTROL_REVIEW.md`
- Session edge review policy: `obsidian_quant_research_os/82_SESSION_EDGE_REVIEW/SESSION_EDGE_REVIEW_POLICY.md`
- Contradiction memory: `obsidian_quant_research_os/76_CONTRADICTION_MEMORY/REVIEWING/CM-20260525-CA5703.md`

## Safety

Design-only note. No implementation, code change, runtime read, runtime mutation, replay, bot run, notification job creation, trading change, truth promotion, contradiction resolution, threshold change, or live-system authority.
