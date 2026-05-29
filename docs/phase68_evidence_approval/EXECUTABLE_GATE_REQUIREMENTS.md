# Executable Gate Requirements

Phase: PH68E
Status: REQUIREMENT_MODEL

## Gate Requirements

| Gate | Required Evidence | Required Authority | Dependency | Blocked State | Operator Requirement |
|---|---|---|---|---|---|
| PATH_GATE | canonical path join keys, source lineage, replay key lineage | path truth authority | none | `PATH_JOIN_0_77` | approve path evidence review scope |
| RUNTIME_GATE | quote truth, fill truth, cancel truth, partial-fill truth, runtime lineage | runtime truth authority | PATH_GATE | `RUNTIME_TRUTH_UNKNOWN` | approve runtime source review scope |
| MOS_GATE | minimum executable size, executable threshold, fill-size, partial-fill, executable cost evidence | MOS authority | RUNTIME_GATE | `MOS_UNKNOWN` | approve MOS evidence review scope |
| EXECUTABLE_GATE | executable PnL source with path truth, runtime truth, and MOS authority | executable PnL authority | MOS_GATE | `EXECUTABLE_PNL_BLOCKED` | approve executable evidence review readiness only |

## Exit Requirements

| Gate | Exit Requirement |
|---|---|
| PATH_GATE | operator-reviewed canonical path evidence is ready for downstream runtime review |
| RUNTIME_GATE | operator-reviewed runtime truth evidence is ready for MOS review |
| MOS_GATE | operator-reviewed executable threshold evidence is ready for executable PnL review |
| EXECUTABLE_GATE | operator-reviewed executable PnL evidence is ready for future approval review, not executable approval |

## Block Rules

- PATH_GATE blocks every downstream gate.
- RUNTIME_GATE cannot be evaluated until PATH_GATE exits.
- MOS_GATE cannot be evaluated until RUNTIME_GATE exits.
- EXECUTABLE_GATE cannot be evaluated until MOS_GATE exits.
- No gate exit implies executable approval or truth promotion.

## Outputs

- gate_count: `4`
- blocked_gate_count: `4`
- top_gate_blocker: `PATH_JOIN_0_77`
- truth_state: `LOCKED`
- approval_readiness: `BLOCKED`
