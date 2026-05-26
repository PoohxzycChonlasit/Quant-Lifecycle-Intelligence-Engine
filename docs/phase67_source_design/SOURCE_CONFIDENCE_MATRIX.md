# Source Confidence Matrix

## Matrix

| source_name | confidence | joinability | canonical_status | truth_authority | upgrade_path | operator_action |
|---|---|---|---|---|---|---|
| SIGNAL_MODE_FINDINGS | PARTIAL | PARTIAL | ADVISORY_SIGNAL | Signal-only | Add executable realism joins and runtime truth criteria. | Use as context only. |
| EXECUTABLE_BLOCKER_REGISTRY | DIRECT | DIRECT | CANONICAL_BLOCKER | Blocker authority | Keep linked to farming targets and review queue. | Preserve active blockers. |
| PATH_JOIN_AUDIT | PARTIAL | PARTIAL | CANONICAL_BLOCKER | Path blocker authority | Define join keys and source path requirements. | Prepare PH67 source criteria. |
| MOS_STATUS_AUDIT | UNKNOWN | PARTIAL | CANONICAL_BLOCKER | Blocker authority only | Define MOS fields, source path, and acceptance criteria. | Keep `MOS_UNKNOWN` active. |
| RUNTIME_TRUTH_REQUIREMENTS | PARTIAL | PARTIAL | REQUIREMENTS_ONLY | No runtime truth authority | Define future read-only source paths and evidence fields. | Do not read runtime in PH67B. |
| DUST_CLUSTER_AUDIT | STRONG | PARTIAL | CANONICAL_BLOCKER | Blocker authority | Define dust metric joins and acceptance thresholds. | Keep dust blocker active. |
| SESSION_EDGE_INTAKE_SCHEMA | PROXY | PARTIAL | SCHEMA_ONLY | No truth authority | Bind schema fields to approved evidence sources. | Use only as structure. |
| EXECUTABLE_FARMING_TARGETS | DIRECT | DIRECT | CANONICAL_TARGETS | Farming target authority | Link targets to source criteria and future review gates. | Keep targets seeded. |
| EXECUTABLE_PNL_SOURCE | BLOCKED | BLOCKED | BLOCKED | No truth authority | Operator-approved read-only source design required. | Keep `EXECUTABLE_PNL_BLOCKED` active. |

## Counts

- `direct_count`: `2`
- `strong_count`: `1`
- `partial_count`: `3`
- `proxy_count`: `1`
- `unknown_count`: `1`
- `blocked_count`: `1`
- `top_confidence_gap`: `EXECUTABLE_PNL_BLOCKED`
