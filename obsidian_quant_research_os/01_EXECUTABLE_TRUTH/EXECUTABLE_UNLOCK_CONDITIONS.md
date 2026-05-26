# Executable Unlock Conditions

Created: 2026-05-26

Status: canonical Hermes frontier roadmap

Runtime source repo: `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1`

Related: [[Path Truth]], [[Replay]], [[Lifecycle]], [[Hermes cognition]], [[Research frontier]], [[EXECUTABLE_TRUTH_FRONTIER]], [[HERMES_EXECUTABLE_INGEST_RULES]]

Current runtime state:

```text
SIGNAL_MODE / EVIDENCE_FARMING
EXECUTABLE_TRUTH_NOT_REACHED
```

## Stage A: Research Only

Current stage.

Allowed:

- collect and summarize signal evidence
- collect and summarize path truth
- identify dust-zone and executable blockers
- maintain Hermes cognition notes
- preserve blocker labels for future review

Blocked:

- executable PnL approval
- runtime field wiring without explicit gate approval
- Growth Mode claims
- live profitability claims

Exit criteria:

- stable research cognition
- path truth remains healthy
- early research gate reaches at least `3 / 3` completed dates
- no parse, duplicate-key, or writer-health regression

## Stage B: Offline Overlay

Next safe frontier after research-only cognition.

Allowed:

- offline executable truth ledger concept
- offline signal-vs-executable separation
- offline dust-zone classification
- offline MOS sensitivity analysis
- offline blocker tables

Still blocked:

- executable PnL approval
- automatic runtime decision use
- replay-as-live claims
- Growth Mode readiness

Unlock criteria:

- direct or strong joins for trade identity
- repeatable offline schema
- explicit MOS assumptions
- clear `BLOCKED / N_A` labels for executable PnL
- no mutation of runtime behavior

## Stage C: JSONL Truth Layer

Future implementation stage, not currently open.

Allowed only after explicit implementation scope:

- additive JSONL fields
- direct path-truth linkage
- quote-age field wiring
- candidate and decision identity wiring
- fail-soft payload shape tests

Required fields:

- `quote_age_ms` or equivalent quote freshness truth
- `candidate_id`
- `decision_id`
- direct path-truth join key
- fill truth fields
- cancel truth fields
- partial-fill truth fields
- paper/live truth labels

Unlock criteria:

- path truth implementation gate reaches at least `7 / 7` completed dates
- coverage remains stable
- tests prove backward compatibility
- fields are additive and fail-soft
- no strategy, risk, execution, or live behavior changes unless separately scoped

## Stage D: Growth Readiness

Future promotion stage. Not reached.

Required before Growth Mode:

- trades clear practical minimum size
- MOS source is authoritative or explicitly labeled as assumption
- direct joins across trade, execution, decision, research, and path truth
- quote, spread, depth, and liquidity truth are present
- fill, cancel, and partial-fill truth are present
- executable PnL has an approval state
- risk and sizing gates pass independent review
- live readiness remains separately validated

Growth readiness remains blocked until executable truth is proven.

## What Unlocks Executable PnL

Executable PnL can only become available when all required truth conditions are met:

1. Minimum size clears MOS.
2. MOS authority is documented.
3. Trade identity joins are direct or strong.
4. Quote freshness is available.
5. Spread, depth, and liquidity are available.
6. Fill truth is available.
7. Cancel truth is available.
8. Partial-fill truth is available.
9. Paper/live truth level is labeled.
10. Derived executable PnL has an explicit approval state.

Until then:

```text
executable_pnl = BLOCKED / N_A
Hermes ingest = signal + path + blocker evidence only
Growth Mode = blocked
```
