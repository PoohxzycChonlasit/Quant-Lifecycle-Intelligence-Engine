# Source Joinability Matrix

## Scope

PH67C designs source joinability for executable evidence paths. This is read-only design only: no runtime reads, replay, bot operation, executable approval, truth promotion, or auto-unlock.

## Join Matrix

| source_a | source_b | join_key | joinability | confidence | canonical_status | gap_reason | upgrade_path | operator_action |
|---|---|---|---|---|---|---|---|---|
| SIGNAL_MODE_FINDINGS | SESSION_EDGE_INTAKE_SCHEMA | `condition_id, asset, side` | PROXY | PARTIAL | ADVISORY_SIGNAL | Signal fields can align to intake schema but not executable truth. | Add explicit session, lifecycle, and paper-trade replay keys. | Use as planning context only. |
| EXECUTABLE_BLOCKER_REGISTRY | EXECUTABLE_FARMING_TARGETS | `blocker_id` | DIRECT | DIRECT | CANONICAL_BLOCKER | None for blocker-to-target mapping. | Maintain registry-target linkage. | Keep blockers active. |
| PATH_JOIN_AUDIT | EXECUTABLE_FARMING_TARGETS | `blocker_id, target_id` | BLOCKED | PARTIAL | CANONICAL_BLOCKER | `PATH_JOIN_0_77` has no accepted executable evidence join path. | Define path truth source candidates and join keys. | Keep `PATH_JOIN_0_77` blocked. |
| RUNTIME_TRUTH_REQUIREMENTS | SESSION_EDGE_INTAKE_SCHEMA | `run_id, paper_trade_replay_key` | PROXY | PARTIAL | REQUIREMENTS_ONLY | Requirements exist, but no authorized runtime source is joined. | Define read-only source paths and accepted fields. | Do not read runtime in PH67C. |
| RUNTIME_TRUTH_REQUIREMENTS | EXECUTABLE_PNL_SOURCE | `run_id, paper_trade_replay_key` | BLOCKED | BLOCKED | BLOCKED | Executable PnL source remains blocked. | Operator-approved source criteria required. | Keep `EXECUTABLE_PNL_BLOCKED` active. |
| DUST_CLUSTER_AUDIT | PATH_JOIN_AUDIT | `condition_id, asset, side` | PROXY | STRONG | CANONICAL_BLOCKER | Dust evidence can guide path review but cannot prove executable truth. | Add canonical path source and dust metric thresholds. | Keep dust blocker active. |
| MOS_STATUS_AUDIT | RUNTIME_TRUTH_REQUIREMENTS | `run_id` | BLOCKED | UNKNOWN | CANONICAL_BLOCKER | MOS source is unknown and runtime truth is requirements-only. | Define MOS source fields and runtime truth acceptance rules. | Keep `MOS_UNKNOWN` active. |
| PATH_JOIN_AUDIT | EXECUTABLE_PNL_SOURCE | `run_id, paper_trade_replay_key` | BLOCKED | BLOCKED | BLOCKED | No canonical executable PnL path exists. | Define executable evidence path before any future probe. | No executable approval. |

## Output

- `direct_join_count`: `1`
- `proxy_join_count`: `3`
- `blocked_join_count`: `4`
- `top_join_gap`: `PATH_JOIN_0_77`
- `expected_upgrade_path`: define canonical path truth source candidates, then bind `run_id` and `paper_trade_replay_key` to approved future read-only evidence.
