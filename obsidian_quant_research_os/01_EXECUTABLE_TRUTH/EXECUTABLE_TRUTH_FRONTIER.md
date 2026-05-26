# Executable Truth Frontier

Created: 2026-05-26

Status: canonical Hermes cognition

Runtime source repo: `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1`

Memory scope: cognition only. No runtime data is stored here.

Related: [[Path Truth]], [[Replay]], [[Lifecycle]], [[Hermes cognition]], [[Research frontier]], [[HERMES_EXECUTABLE_INGEST_RULES]], [[EXECUTABLE_UNLOCK_CONDITIONS]], [[EXECUTABLE_BLOCKER_TAXONOMY]], [[EXECUTABLE_OBSERVATORY]]

## Current State

```text
SIGNAL_MODE
EVIDENCE_FARMING
EXECUTABLE_TRUTH_NOT_REACHED
GROWTH_MODE_BLOCKED
```

Hermes must remember the current runtime state as signal and blocker evidence only.

The runtime can currently support:

- `signal_pnl`: available from paper trade outcomes.
- `dust_zone`: derivable from shares, entry price, and MOS assumptions.
- `executable_minimum_met`: derivable, and currently rejected in sampled closes.
- `executable_candidate`: partial concept only; no approved executable rows.
- `executable_pnl`: blocked / N/A.

Observed sampled closes:

- sampled closes: `77`
- MOS1: reject
- MOS3: reject
- MOS5: reject
- all sampled closes: dust zone / simulation only

## Truth Hierarchy

```text
Signal Truth
  -> Path Truth
  -> Executable Truth
  -> Growth Readiness
```

The ladder is strict:

- paper != executable
- signal != growth
- path truth != executable truth
- dust != executable

Signal Truth can describe whether the model/paper path made or lost simulated PnL.

Path Truth can describe observed intra-trade path checkpoints and fast-close behavior.

Executable Truth requires evidence that the trade could clear practical minimum size, fill realism, quote freshness, depth, cancel behavior, and partial-fill risk.

Growth Readiness requires executable truth plus risk, sizing, session, and operational review. It is not reached.

## Blockers

Detailed blocker memory:

- [[EXECUTABLE_BLOCKER_TAXONOMY]]
- [[EXECUTABLE_OBSERVATORY]]

Executable truth remains blocked by:

- minimum size evidence
- MOS authority
- path truth proxy joins
- missing fill truth
- missing cancel truth
- missing partial fill truth
- missing canonical executable PnL approval state

Hermes blocker classes:

| Blocker | Memory Link |
|---|---|
| minimum size failure | [[EXECUTABLE_BLOCKER_TAXONOMY]] |
| MOS failure | [[EXECUTABLE_BLOCKER_TAXONOMY]] |
| dust zone | [[EXECUTABLE_BLOCKER_TAXONOMY]] |
| path join failure | [[EXECUTABLE_BLOCKER_TAXONOMY]] |
| missing fill truth | [[EXECUTABLE_BLOCKER_TAXONOMY]] |
| missing cancel truth | [[EXECUTABLE_BLOCKER_TAXONOMY]] |
| missing partial fill truth | [[EXECUTABLE_BLOCKER_TAXONOMY]] |

Path truth is active but not sufficient. Current path-truth gate is still:

```text
EARLY_RESEARCH_GATE: 2 / 3 completed dates
IMPLEMENTATION_GATE: 2 / 7 completed dates
```

Known path-truth field gaps remain:

- `quote_age_ms`
- `candidate_id`
- `decision_id`

## Hermes Memory Rule

Hermes may reason over signal evidence, dust evidence, blocker evidence, and path truth evidence.

Hermes must not treat current paper outcomes as executable profitability.

Hermes must not infer Growth Mode readiness from paper PnL, path-truth checkpoints, or session-edge evidence alone.
