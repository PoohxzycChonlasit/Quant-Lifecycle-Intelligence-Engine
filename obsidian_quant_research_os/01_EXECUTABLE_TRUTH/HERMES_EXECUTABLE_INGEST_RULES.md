# Hermes Executable Ingest Rules

Created: 2026-05-26

Status: canonical Hermes cognition policy

Runtime source repo: `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1`

Related: [[Path Truth]], [[Replay]], [[Lifecycle]], [[Hermes cognition]], [[Research frontier]], [[EXECUTABLE_TRUTH_FRONTIER]], [[EXECUTABLE_UNLOCK_CONDITIONS]]

## Core Rule

Hermes must ingest current runtime evidence as:

```text
SIGNAL_MODE / EVIDENCE_FARMING
EXECUTABLE_TRUTH_NOT_REACHED
EXECUTABLE_PNL = BLOCKED / N_A
```

The current evidence can teach blockers and research frontiers. It cannot teach executable profitability.

## Allow

Hermes may ingest:

| Evidence | Allowed Use |
|---|---|
| signal evidence | simulated paper signal outcomes, paper PnL direction, win/loss distributions |
| dust evidence | trades below assumed MOS thresholds, simulation-only sizing evidence |
| blocker evidence | missing fill/cancel/partial-fill truth, MOS uncertainty, join gaps |
| path truth evidence | checkpoint coverage, fast-close behavior, path-depth limits |
| session evidence | session candidates as research hypotheses only |
| lifecycle evidence | OPENING/ACTIVE behavior as research context only |

Allowed labels:

```text
SIGNAL_TRUTH
PATH_TRUTH
DUST_ZONE
BLOCKER_EVIDENCE
SIMULATION_ONLY
RESEARCH_ONLY
```

## Block

Hermes must not ingest or promote:

| Claim | Status |
|---|---|
| `executable_pnl` | BLOCKED |
| Growth Mode readiness | BLOCKED |
| live profitability | BLOCKED |
| live readiness | BLOCKED |
| executable PnL approval | BLOCKED |
| path-truth proxy join as canonical direct join | BLOCKED |
| assumed MOS as exchange-confirmed truth | BLOCKED |

Blocked labels:

```text
EXECUTABLE_PNL_APPROVED
GROWTH_READY
LIVE_PROFITABLE
LIVE_READY
```

## Current Label Map

| Field | Hermes Status |
|---|---|
| `signal_pnl` | AVAILABLE |
| `dust_zone` | DERIVABLE |
| `executable_minimum_met` | DERIVABLE_FALSE_FOR_CURRENT_SAMPLE |
| `executable_candidate` | PARTIAL / ZERO_CURRENT_ROWS |
| `executable_pnl` | BLOCKED_N_A |
| runtime truth | PARTIAL_RAW_EVIDENCE |
| Growth Mode | BLOCKED |

## Interpretation Guardrails

Hermes should preserve these distinctions:

- paper != executable
- signal != growth
- path truth != executable truth
- dust != executable

If a future note references paper PnL, Hermes must label it as signal truth unless executable truth fields are explicitly present and approved.

If a future note references path truth, Hermes must label it as path evidence unless fill, cancel, partial-fill, quote, depth, and minimum-size truth are present.

