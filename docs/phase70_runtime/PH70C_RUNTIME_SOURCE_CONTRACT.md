# PH70C Runtime Source Contract

Status: COMPLETE
Mode: READ_ONLY_DOCS_ONLY
Runtime state: PLANNING
Expected next phase: PH70D automation approval boundary

## Context

PH70A defined the research runtime model. PH70B defined scheduler planning. PH70C defines the read-only runtime source contract as design only. No runtime reads are authorized by this phase.

## Source Classes

| Source Class | Read Permission | Write Permission | Operator Approval | Blocked Condition |
|---|---|---|---|---|
| OBSIDIAN_MEMORY | allowed within workspace research vault | blocked | cleanup/archive decisions | active review or high-link risk |
| HERMES_DOCS | allowed within Hermes planning docs | blocked | phase transitions | missing checkpoint or handoff |
| RUNTIME_REPORTS | future read-only approval required | blocked | required before access | no read-only scope approval |
| RUNTIME_JSONL | blocked until explicit policy exists | blocked | explicit approval required | `runtime_jsonl_access_policy` missing |
| GIT_STATUS | allowed for current workspace status audit | blocked for mutation | required for mutation | requested mutation or push |
| EXTERNAL_RESEARCH | allowed for existing research docs | blocked | required for new expansion | confidence unknown or dedup risk high |
| TELEGRAM_OUTPUT | future read-only alert output review only | blocked | required before delivery integration | delivery implementation not approved |

## Outputs

- `source_class_count`: `7`
- `read_only_sources`: `4`
- `write_blocked_sources`: `7`
- `top_source_gap`: `runtime_jsonl_access_policy`
- `runtime_state`: `PLANNING`
- `expected_next_phase`: `PH70D automation approval boundary`

## Safety

- Docs only.
- No runtime reads.
- No runtime mutation.
- No replay.
- No execution.
- No bot.
- No executable approval.
- No truth promotion.
- No push.
