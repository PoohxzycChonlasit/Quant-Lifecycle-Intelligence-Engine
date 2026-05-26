# Source Relationship Matrix

## Purpose

Map signal evidence, blocker evidence, path truth, runtime truth, and executable truth into a read-only source relationship model.

## Matrix

| evidence_layer | primary_sources | blocker_relationship | join_path | canonical_status | risk |
|---|---|---|---|---|---|
| signal evidence | SIGNAL_MODE_FINDINGS, SESSION_EDGE_INTAKE_SCHEMA | Supports review context for EXECUTABLE_PNL_BLOCKED | Signal docs -> intake schema -> operator review | ADVISORY_SIGNAL | Signal evidence may look persuasive without executable realism. |
| blocker evidence | EXECUTABLE_BLOCKER_REGISTRY, DUST_CLUSTER_AUDIT, MOS_STATUS_AUDIT, EXECUTABLE_FARMING_TARGETS | Defines active blockers and farming targets | Blocker registry -> target registry -> dashboard | CANONICAL_BLOCKER | Blockers must not auto-resolve. |
| path truth | PATH_JOIN_AUDIT | Blocks executable truth while path join remains 0/77 | Path audit -> join evidence design -> operator review | CANONICAL_BLOCKER | Joinability is partial until source paths are designed. |
| runtime truth | RUNTIME_TRUTH_REQUIREMENTS | Blocks executable truth while runtime truth remains unknown | Requirements -> source design -> future read-only probe | REQUIREMENTS_ONLY | No runtime reads are authorized in PH67A. |
| executable truth | No direct executable PnL source approved | Blocked by EXECUTABLE_PNL_BLOCKED | Not joinable yet | BLOCKED | Executable approval is forbidden. |

## Blocker Coverage

| blocker | mapped_layer | source_status | operator_action |
|---|---|---|---|
| EXECUTABLE_PNL_BLOCKED | executable truth | BLOCKED | Design source criteria before any future read-only probe. |
| PATH_JOIN_0_77 | path truth | PARTIAL | Design join evidence sources. |
| MOS_UNKNOWN | blocker evidence | PARTIAL | Define MOS source requirements. |
| RUNTIME_TRUTH_UNKNOWN | runtime truth | PARTIAL | Define runtime truth source paths without reading runtime. |
| DUST_CLUSTER_77_CLOSES | blocker evidence | PARTIAL | Define dust evidence source requirements. |

## Summary

- `source_count`: `8`
- `direct_sources`: `6`
- `partial_sources`: `2`
- `blocked_sources`: `1`
- `top_gap`: `EXECUTABLE_PNL_BLOCKED`
