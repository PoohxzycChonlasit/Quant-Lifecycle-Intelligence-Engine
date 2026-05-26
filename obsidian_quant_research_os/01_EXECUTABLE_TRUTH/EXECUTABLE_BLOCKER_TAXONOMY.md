# Executable Blocker Taxonomy

Created: 2026-05-26

Status: canonical Hermes blocker taxonomy

Runtime source repo: `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1`

Memory scope: cognition only. No runtime data is stored here.

Related: [[EXECUTABLE_TRUTH_FRONTIER]], [[EXECUTABLE_OBSERVATORY]], [[HERMES_EXECUTABLE_INGEST_RULES]], [[EXECUTABLE_UNLOCK_CONDITIONS]], [[Path Truth]], [[Replay]], [[Lifecycle]], [[Hermes cognition]], [[Research frontier]]

## Blocker Types

| Blocker | Hermes Label | Evidence Class | Current Read |
|---|---|---|---|
| minimum size failure | `MINIMUM_SIZE_FAIL` | blocker evidence | active |
| MOS failure | `MOS_FAIL` | blocker evidence | active under MOS 1/3/5 assumptions |
| dust zone | `DUST_ZONE` | blocker evidence | active / simulation-only |
| path join failure | `PATH_JOIN_FAILURE` | blocker evidence | active for path truth direct joins |
| missing fill truth | `FILL_TRUTH_MISSING` | blocker evidence | active |
| missing cancel truth | `CANCEL_TRUTH_MISSING` | blocker evidence | active |
| missing partial fill truth | `PARTIAL_FILL_TRUTH_MISSING` | blocker evidence | active |

Secondary blockers:

- `MOS_AUTHORITY_MISSING`
- `QUOTE_FRESHNESS_MISSING`
- `SPREAD_COST_MISSING`
- `DEPTH_SUPPORT_MISSING`
- `PAPER_SIMULATION_ONLY`

## Definitions

### Minimum Size Failure

A trade fails minimum size when its observed shares or notional are below the executable threshold being tested.

Current research formula:

```text
dynamic_min_cost = entry_price * mos_assumption
notional = entry_price * shares
executable_minimum_met = shares >= mos_assumption and notional >= dynamic_min_cost
```

Hermes interpretation:

- blocker evidence: yes
- unlock evidence: only when rows begin clearing the threshold
- executable evidence: no, because passing minimum size is necessary but not sufficient

### MOS Failure

MOS failure means the trade does not clear the current margin-of-safety share assumption.

Current MOS scenarios:

```text
mos = 1 share
mos = 3 shares
mos = 5 shares
```

MOS can safely reject executable claims. MOS cannot safely approve executable PnL unless its source is authoritative or explicitly preserved as an assumption.

### Dust Zone

Dust-zone evidence means the trade is useful for signal research but too small for executable truth.

Hermes must remember:

```text
dust != executable
paper != executable
signal != growth
```

### Path Join Failure

Path join failure means path truth exists, but the row cannot be joined to a trade by a canonical direct key.

Current preferred key:

```text
(run_id, paper_trade_replay_key)
```

Proxy path truth can support path coverage research. It cannot approve executable PnL.

### Missing Fill Truth

Fill truth is missing when paper fill evidence is simulated, or live/realistic fill evidence is absent.

Required later:

- fill source
- requested size
- filled size
- fill ratio
- fill timestamp
- paper/live truth label

### Missing Cancel Truth

Cancel truth is missing when cancel submit, cancel ack, cancel latency, late-fill, or final-derisk effects are not observable.

Required later:

- `cancel_submit_ts`
- `cancel_ack_ts`
- cancel result
- cancel latency
- late-fill / ghost-inventory signal

### Missing Partial Fill Truth

Partial-fill truth is missing when the system cannot distinguish full fill, partial fill, no fill, residual exposure, or queue risk.

Depth can reject weak executable claims, but depth alone cannot approve fill mechanics.

## Observed Evidence

Current sampled runtime evidence from the offline ledger audit:

| Metric | Value |
|---|---:|
| sampled closes | 77 |
| closes below `mos=1` | 77 / 77 |
| closes below `mos=3` | 77 / 77 |
| closes below `mos=5` | 77 / 77 |
| direct trade/execution/decision/research joins | 77 / 77 |
| direct path-truth joins by preferred key | 0 / 77 |
| proxy path-truth joins | 60 / 77 |
| executable PnL approved | 0 |

Hermes read:

```text
SIGNAL_MODE / EVIDENCE_FARMING
EXECUTABLE_TRUTH_NOT_REACHED
EXECUTABLE_PNL = BLOCKED / N_A
```

The observed evidence is strong blocker evidence. It is not executable evidence.

## Evidence Classes

### Blocker Evidence

Evidence that explains why executable truth is not reached.

Examples:

- minimum size failure
- MOS failure
- dust zone
- path join failure
- missing fill truth
- missing cancel truth
- missing partial-fill truth

Hermes may ingest blocker evidence.

### Unlock Evidence

Evidence that shows a blocker is weakening or cleared, but does not itself approve executable PnL.

Examples:

- at least one row clears MOS1
- MOS source becomes authoritative or explicitly labeled
- path truth gains direct trade linkage
- quote age is present at submit/fill
- fill/cancel/partial-fill fields become present and labeled

Hermes may ingest unlock evidence as frontier progress.

### Executable Evidence

Evidence that supports executable PnL only after every required blocker is cleared.

Required:

- executable minimum met
- MOS source labeled
- direct or strong joins across trade, execution, path, decision, and research context
- quote freshness
- spread and depth support
- fill truth
- cancel truth
- partial-fill truth
- paper/live truth level
- explicit `executable_pnl_status = APPROVED`

Hermes must not treat current evidence as executable evidence.

## Unlock Conditions

| Blocker | Unlock Condition |
|---|---|
| minimum size failure | sampled rows clear the tested MOS threshold |
| MOS failure | `shares >= MOS` and `notional >= entry_price * MOS` |
| MOS authority missing | MOS source is exchange metadata, config truth, or clearly labeled assumption |
| dust zone | row no longer falls below practical executable size |
| path join failure | path truth joins by direct or strong trade identity |
| missing fill truth | fill source, filled size, fill ratio, and truth label are present |
| missing cancel truth | cancel submit/ack/result/latency and late-fill status are present |
| missing partial-fill truth | partial fill state, residual size, and queue/depth consequence are observable |

Unlock evidence moves a row toward executable truth. It does not approve executable PnL by itself.

## Hermes Ingest Policy

Allowed:

- `SIGNAL_TRUTH`
- `PATH_TRUTH`
- `DUST_ZONE`
- `BLOCKER_EVIDENCE`
- `UNLOCK_EVIDENCE`
- `SIMULATION_ONLY`
- `RESEARCH_ONLY`

Blocked:

- `EXECUTABLE_PNL_APPROVED`
- `GROWTH_READY`
- `LIVE_PROFITABLE`
- `LIVE_READY`

Mandatory labels for current state:

```text
hermes_ingest_status = BLOCKER_EVIDENCE_ONLY
executable_pnl_status = BLOCKED_N_A
growth_readiness = BLOCKED
truth_level = SIGNAL_MODE / PAPER_SIMULATED
```

Hermes must preserve:

- blocker evidence != unlock evidence
- unlock evidence != executable evidence
- executable evidence != Growth Mode

