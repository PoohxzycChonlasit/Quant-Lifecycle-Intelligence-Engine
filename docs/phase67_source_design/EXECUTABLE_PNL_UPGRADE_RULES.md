# Executable PnL Upgrade Rules

## Upgrade Ladder

| from_level | to_level | required_upgrade | prohibited_shortcut | operator_action |
|---|---|---|---|---|
| SIGNAL_PNL | PAPER_PNL | Add paper PnL, sample count, replay-realism key, and source lineage. | Treating signal PnL as executable PnL. | Review paper-only status. |
| PAPER_PNL | PATH_PNL | Add canonical path truth with `run_id` and `paper_trade_replay_key`. | Running replay or assuming path truth from paper evidence. | Keep path blocker active until criteria are met. |
| PATH_PNL | EXECUTABLE_PNL | Add fill, cancel, partial-fill, minimum size, MOS, and runtime truth authority. | Treating canonical path truth as executable truth. | Require separate executable source review. |
| BLOCKED | REVIEWABLE | Operator approves source criteria and future read-only evidence plan. | Auto-unlock, truth promotion, runtime mutation, replay execution, or bot run. | Maintain `EXECUTABLE_PNL_BLOCKED`. |

## Authority Rules

- Fill authority requires source-backed filled size, fill price, timestamp, and lineage.
- Cancel authority requires source-backed cancel state, reason if available, timestamp, and lineage.
- Partial-fill authority requires source-backed partial size, remaining size, fill price, and lineage.
- Minimum executable size must be operator-defined before executable PnL can be reviewable.
- MOS authority must be defined before executable maturity can be reviewed.
- Runtime truth authority must be defined before executable truth can be reviewed.

## Expected Unlock Path

1. Keep `EXECUTABLE_PNL_BLOCKED`.
2. Define executable source authority criteria.
3. Define approved future read-only source paths.
4. Define fill/cancel/partial-fill and size requirements.
5. Require operator review before evidence farming can advance state.
