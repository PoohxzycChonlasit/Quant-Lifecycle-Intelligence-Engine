# Executable Ingest Mapping

Created: 2026-05-26

Status: canonical Hermes passive ingestion mapping

Runtime source repo: `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1`

Memory scope: cognition only. No runtime data is stored here.

Related: [[EXECUTABLE_TRUTH_FRONTIER]], [[EXECUTABLE_BLOCKER_TAXONOMY]], [[EXECUTABLE_OBSERVATORY]], [[HERMES_EXECUTABLE_INGEST_RULES]], [[EXECUTABLE_UNLOCK_CONDITIONS]], [[Path Truth]], [[Replay]], [[Lifecycle]], [[Hermes cognition]], [[Research frontier]]

## Current State

```text
SIGNAL_MODE / EVIDENCE_FARMING
EXECUTABLE_TRUTH_NOT_REACHED
EXECUTABLE_PNL = BLOCKED / N_A
```

This note maps runtime evidence into Hermes memory types.

The mapping is passive:

- no runtime wiring
- no replay
- no bot run
- no live use
- no executable PnL approval

## Runtime Source Map

| Runtime Source | Runtime Field / Evidence | Hermes Type | Confidence | Hermes Destination | Notes |
|---|---|---|---|---|---|
| `trade_journal` | `pnl_usdc` | `SIGNAL_EVIDENCE` | SAFE | signal truth memory | Alias as `signal_pnl`; never ingest as executable PnL. |
| `trade_journal` | `entry_price`, `size` / shares | `BLOCKER_EVIDENCE` or `UNLOCK_EVIDENCE` | SAFE for blocker, PARTIAL for unlock | executable blocker taxonomy | Enables MOS and dust tests under assumptions. |
| derived ledger | `shares < MOS` | `BLOCKER_EVIDENCE` | SAFE | `DUST_ZONE`, `EXECUTABLE_MIN_REJECT` | Safe because it rejects claims rather than approves them. |
| derived ledger | `shares >= MOS` | `UNLOCK_EVIDENCE` | PARTIAL | executable frontier progress | Unlock candidate only; needs MOS source and microstructure truth. |
| derived ledger | `notional >= entry_price * MOS` | `UNLOCK_EVIDENCE` | PARTIAL | executable frontier progress | Necessary but insufficient for executable evidence. |
| docs / assumptions | MOS 1 / 3 / 5 | `BLOCKER_EVIDENCE` | PARTIAL | MOS assumption memory | Can reject rows; cannot approve executable PnL. |
| runtime docs | missing authoritative MOS | `BLOCKER_EVIDENCE` | SAFE | blocker taxonomy | MOS authority missing blocks approval. |
| `trade_journal` + `execution_log` + `decision_log` + `research_log` | direct `(run_id, paper_trade_replay_key)` joins | `UNLOCK_EVIDENCE` | SAFE for those producers | lineage progress memory | Supports signal/dust ledger construction, not full executable PnL. |
| `path_truth` | direct `(run_id, paper_trade_replay_key)` join | `UNLOCK_EVIDENCE` when present | BLOCKED today | path truth memory | Current sampled direct path join is `0 / 77`. |
| `path_truth` | proxy join by run/condition/asset/side | `BLOCKER_EVIDENCE` | PARTIAL | `PATH_TRUTH_BLOCKER` | Useful for path research, blocked for executable approval. |
| `path_truth` | checkpoint coverage / fast close | `PATH_TRUTH_EVIDENCE` | SAFE for path, BLOCKED for executable | path truth memory | Does not approve executable PnL. |
| `execution_log` | `quote_stale_ms` where joinable | `UNLOCK_EVIDENCE` | PARTIAL | execution reality memory | Helpful for quote freshness, but not enough alone. |
| `trade_journal` / decisions | depth, liquidity, spread state | `UNLOCK_EVIDENCE` | PARTIAL | microstructure memory | Can support later candidate review; does not prove fills. |
| future fill source | fill source, filled size, fill ratio, fill truth label | `EXECUTABLE_EVIDENCE` | BLOCKED today | executable truth memory | Required for executable PnL approval. |
| future cancel source | cancel submit, ack, result, latency, late-fill flag | `EXECUTABLE_EVIDENCE` | BLOCKED today | final derisk truth memory | Required for cancel realism. |
| future partial-fill source | requested size, filled size, residual size, partial flag | `EXECUTABLE_EVIDENCE` | BLOCKED today | fill realism memory | Required for queue/depth realism. |
| any current paper fill | simulated fill | `BLOCKER_EVIDENCE` | SAFE | paper simulation memory | Must remain labeled `PAPER_SIMULATED`. |
| any current `executable_pnl` claim | executable PnL value | blocked ingest | BLOCKED | do not ingest as value | Current status remains null / N/A. |

## Hermes Destination

### SIGNAL_EVIDENCE

Allowed runtime inputs:

- `pnl_usdc`
- TP / SL / expiry outcome
- entry price
- exit price
- size / shares
- asset, side, session, lifecycle context

Required Hermes label:

```text
SIGNAL_MODE / PAPER_SIMULATED
NOT_EXECUTABLE_PNL
```

Confidence:

```text
SAFE
```

### BLOCKER_EVIDENCE

Allowed runtime or derived inputs:

- dust reject
- minimum size failure
- MOS failure
- assumed MOS without authority
- path proxy join
- missing path direct join
- missing fill truth
- missing cancel truth
- missing partial-fill truth
- paper simulated fill

Required Hermes labels:

```text
BLOCKER_EVIDENCE
DUST_ZONE
EXECUTABLE_MIN_REJECT
PATH_TRUTH_BLOCKER
EXECUTION_REALITY_BLOCKER
FINAL_DERISK_BLOCKER
FILL_REALISM_BLOCKER
```

Confidence:

```text
SAFE for negative/blocking claims
PARTIAL when based on proxy joins or assumptions
```

### UNLOCK_EVIDENCE

Allowed inputs when they appear:

- MOS pass
- minimum notional pass
- direct path join
- nonzero path direct join rate
- quote age present at submit/fill
- spread and depth present with costability
- fill truth fields present but not yet approval-complete
- cancel truth fields present but not yet approval-complete
- partial-fill fields present but not yet approval-complete

Required Hermes label:

```text
UNLOCK_EVIDENCE
FRONTIER_PROGRESS
NOT_EXECUTABLE_APPROVAL
```

Confidence:

```text
PARTIAL
```

Unlock evidence means a blocker is weakening. It is not executable evidence.

### EXECUTABLE_EVIDENCE

Allowed only when all approval dependencies exist:

- executable minimum met
- MOS source labeled
- direct or strong joins across trade, execution, path, decision, and research context
- quote freshness
- depth and spread support
- fill truth
- cancel truth where relevant
- partial-fill truth
- paper/live truth level
- explicit `executable_pnl_status = APPROVED`

Current confidence:

```text
BLOCKED
```

Hermes must not ingest current evidence as executable evidence.

## Confidence

| Confidence | Meaning | Current Examples |
|---|---|---|
| SAFE | Can be ingested without promoting executable claims | `pnl_usdc -> signal_pnl`, dust rejects, current MOS failures |
| PARTIAL | Can indicate frontier progress or context but cannot approve executable truth | quote staleness, depth, spread state, proxy path joins, MOS assumptions |
| BLOCKED | Must not be ingested as executable truth | executable PnL, live readiness, current fill/cancel/partial-fill truth |

Current confidence summary:

```text
SIGNAL_EVIDENCE: SAFE
BLOCKER_EVIDENCE: SAFE / PARTIAL
UNLOCK_EVIDENCE: PARTIAL when present
EXECUTABLE_EVIDENCE: BLOCKED
```

## Blocked Fields

Hermes must block these fields or claims as executable truth:

| Field / Claim | Reason |
|---|---|
| `executable_pnl` | no approval contract and all sampled rows fail MOS |
| `EXECUTABLE_PNL_APPROVED` | missing minimum size, direct path joins, fill/cancel/partial-fill truth |
| Growth Mode readiness | executable truth not reached |
| live profitability | paper evidence only |
| assumed MOS as exchange truth | MOS authority missing |
| proxy path truth as direct continuity | path truth direct key missing |
| paper simulated fill as live fill truth | truth level mismatch |

## Future Unlocks

Future evidence can move from blocker to unlock when:

| Runtime Evidence | Becomes | Confidence |
|---|---|---|
| first row clears MOS1 | `UNLOCK_EVIDENCE` | PARTIAL |
| rows clear MOS3 / MOS5 | stronger `UNLOCK_EVIDENCE` | PARTIAL |
| authoritative MOS source appears | `UNLOCK_EVIDENCE` | PARTIAL to SAFE for MOS labeling |
| path truth joins by `(run_id, paper_trade_replay_key)` | `UNLOCK_EVIDENCE` | SAFE for lineage, not PnL |
| quote age is present at submit/fill | `UNLOCK_EVIDENCE` | PARTIAL |
| fill source and fill ratio are present | possible `EXECUTABLE_EVIDENCE` component | PARTIAL until approval-complete |
| cancel submit/ack/latency are present | possible `EXECUTABLE_EVIDENCE` component | PARTIAL until approval-complete |
| partial-fill state is present | possible `EXECUTABLE_EVIDENCE` component | PARTIAL until approval-complete |
| all dependencies present and approved | `EXECUTABLE_EVIDENCE` | SAFE only after contract approval |

## Future Telegram Ideas

Telegram should remain sparse and state-transition based.

Allowed future examples:

```text
EXECUTABLE BLOCKER: 77/77 sampled rows remain dust under MOS1/MOS3/MOS5.
UNLOCK WATCH: first MOS1 pass observed; executable PnL remains blocked.
PATH UNLOCK WATCH: direct path join rate is now nonzero.
FILL TRUTH WATCH: fill ratio field appeared; approval still blocked.
```

Blocked future examples:

```text
EXECUTABLE PNL PROFITABLE
GROWTH READY
LIVE READY
```

Telegram should never promote signal PnL into executable PnL.

## Future Cognition Notifications

Hermes cognition notifications should use these labels:

| Trigger | Hermes Notification |
|---|---|
| paper PnL update | `SIGNAL_EVIDENCE_UPDATED` |
| dust count changes | `DUST_BLOCKER_UPDATED` |
| MOS reject rate changes | `MINIMUM_SIZE_BLOCKER_UPDATED` |
| first MOS pass appears | `UNLOCK_EVIDENCE_DETECTED` |
| path direct join appears | `PATH_LINEAGE_UNLOCK_DETECTED` |
| fill truth field appears | `FILL_TRUTH_UNLOCK_DETECTED` |
| cancel truth field appears | `CANCEL_TRUTH_UNLOCK_DETECTED` |
| partial-fill truth field appears | `PARTIAL_FILL_UNLOCK_DETECTED` |
| executable PnL remains blocked | `EXECUTABLE_PNL_BLOCKED_CONFIRMED` |

Every notification must carry:

```text
truth_level = SIGNAL_MODE / PAPER_SIMULATED unless proven otherwise
executable_pnl_status = BLOCKED_N_A unless approval-complete
growth_readiness = BLOCKED
```

## Mapping Rule

Hermes should ingest the runtime evidence ladder this way:

```text
pnl_usdc -> SIGNAL_EVIDENCE
dust reject -> BLOCKER_EVIDENCE
MOS pass -> UNLOCK_EVIDENCE
path join direct -> UNLOCK_EVIDENCE
fill truth -> EXECUTABLE_EVIDENCE component
cancel truth -> EXECUTABLE_EVIDENCE component
partial fill truth -> EXECUTABLE_EVIDENCE component
all approval dependencies -> EXECUTABLE_EVIDENCE
```

Until all approval dependencies exist:

```text
EXECUTABLE_EVIDENCE = BLOCKED
```

