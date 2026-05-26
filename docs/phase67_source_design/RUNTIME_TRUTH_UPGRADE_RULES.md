# Runtime Truth Upgrade Rules

## Upgrade Ladder

| from_level | to_level | required_upgrade | prohibited_shortcut | operator_action |
|---|---|---|---|---|
| SIGNAL_TRUTH | PAPER_TRUTH | Add paper outcome, sample count, replay-realism key, and lineage. | Treating signal truth as runtime truth. | Keep advisory. |
| PAPER_TRUTH | PATH_TRUTH | Add canonical path source lineage through `run_id` and `paper_trade_replay_key`. | Running replay or assuming canonical path from paper truth. | Keep `PATH_JOIN_0_77` blocked. |
| PATH_TRUTH | RUNTIME_TRUTH | Add approved runtime source authority and quote/fill/cancel/partial-fill lineage. | Reading runtime without approval or treating path truth as runtime truth. | Define read-only source criteria first. |
| RUNTIME_TRUTH | EXECUTABLE_TRUTH | Add executable PnL authority, MOS authority, minimum size, and operator review. | Auto-unlock or executable approval from runtime truth alone. | Keep executable truth locked. |
| UNKNOWN | REVIEWABLE | Operator approves runtime source design and future probe scope. | Runtime mutation, replay, bot run, truth promotion. | Preserve `RUNTIME_TRUTH_UNKNOWN`. |

## Authority Rules

- Quote truth must include source-backed market state and timestamp lineage.
- Fill truth must include source-backed fill size, fill price, timestamp, and lineage.
- Cancel truth must include source-backed cancel status and lineage.
- Partial-fill truth must include source-backed partial and remaining size lineage.
- Runtime truth requires canonical path truth before review.
- Runtime truth cannot approve execution without executable PnL and MOS authority.

## Expected Unlock Path

1. Keep `RUNTIME_TRUTH_UNKNOWN`.
2. Define runtime truth source authority criteria.
3. Define quote/fill/cancel/partial-fill required fields.
4. Define future read-only source path approval gate.
5. Require operator review before any blocker state changes.
