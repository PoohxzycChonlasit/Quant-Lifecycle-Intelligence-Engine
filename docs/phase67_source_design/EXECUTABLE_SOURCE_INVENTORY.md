# Executable Source Inventory

## Scope

PH67A read-only design inventory for executable evidence sources. This inventory does not read runtime repositories, run replay, run bots, approve execution, promote truth, or unlock blockers.

## Source Inventory

| source_id | evidence_class | related_blocker | source | availability | confidence | joinability | canonical_status | operator_action |
|---|---|---|---|---|---|---|---|---|
| SIGNAL_MODE_FINDINGS | signal evidence | EXECUTABLE_PNL_BLOCKED | Existing Hermes signal-mode findings and research notes | DIRECT | MEDIUM | PARTIAL | ADVISORY_SIGNAL | Review as signal-only context; do not treat as executable truth. |
| EXECUTABLE_BLOCKER_REGISTRY | blocker evidence | EXECUTABLE_PNL_BLOCKED | PH65 executable blocker registry | DIRECT | HIGH | DIRECT | CANONICAL_BLOCKER | Keep blocker active until executable PnL source design is approved. |
| PATH_JOIN_AUDIT | path truth | PATH_JOIN_0_77 | Existing PH65 path join blocker state | DIRECT | HIGH | PARTIAL | CANONICAL_BLOCKER | Define read-only join source candidates before review. |
| MOS_STATUS_AUDIT | blocker evidence | MOS_UNKNOWN | Existing PH65 MOS unknown blocker state | DIRECT | HIGH | PARTIAL | CANONICAL_BLOCKER | Define MOS evidence source requirements before review. |
| RUNTIME_TRUTH_REQUIREMENTS | runtime truth | RUNTIME_TRUTH_UNKNOWN | Phase64 runtime truth requirements docs | PARTIAL | MEDIUM | PARTIAL | REQUIREMENTS_ONLY | Map required runtime truth fields without reading runtime. |
| DUST_CLUSTER_AUDIT | blocker evidence | DUST_CLUSTER_77_CLOSES | Existing PH65 dust cluster blocker state | DIRECT | HIGH | PARTIAL | CANONICAL_BLOCKER | Define non-mutating dust evidence source plan. |
| SESSION_EDGE_INTAKE_SCHEMA | signal evidence | EXECUTABLE_PNL_BLOCKED | Phase63/64 SESSION_EDGE intake schema | DIRECT | MEDIUM | PARTIAL | SCHEMA_ONLY | Use as field structure only; no ingestion. |
| EXECUTABLE_FARMING_TARGETS | blocker evidence | RUNTIME_TRUTH_UNKNOWN | PH66 farming registry and progress targets | DIRECT | HIGH | DIRECT | CANONICAL_TARGETS | Keep targets seeded until source design is approved. |

## Counts

- `source_count`: `8`
- `direct_sources`: `6`
- `partial_sources`: `2`
- `blocked_sources`: `1`
- `top_gap`: `EXECUTABLE_PNL_BLOCKED`

## Safety

This inventory is advisory and read-only. It cannot approve executable evidence, resolve blockers, promote truth, mutate runtime, run replay, run bots, or auto-unlock executable truth.
