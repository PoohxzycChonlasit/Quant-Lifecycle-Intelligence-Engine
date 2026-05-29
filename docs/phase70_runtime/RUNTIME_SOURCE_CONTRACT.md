# Runtime Source Contract

Phase: PH70C
Status: READ_ONLY_DESIGN
Runtime state: PLANNING

## Purpose

This contract defines source classes Hermes may reference in future research planning. It does not authorize runtime reads, runtime mutation, execution, replay, bot operation, automation, executable approval, or truth promotion.

## Source Classes

| Source Class | Read Permission | Write Permission | Frequency | Safety Rule | Operator Approval | Blocked Condition |
|---|---|---|---|---|---|---|
| OBSIDIAN_MEMORY | allowed within workspace research vault | blocked | scheduled planning or manual review | preserve provenance and active review state | required for cleanup/archive decisions | active review, high-link risk |
| HERMES_DOCS | allowed within Hermes planning docs | blocked | scheduled planning or manual review | docs are advisory and cannot imply execution | required for phase transitions | missing checkpoint or handoff |
| RUNTIME_REPORTS | future read-only approval required | blocked | manual or approved scheduled planning only | no runtime mutation, no report generation | required before any access | no read-only scope approval |
| RUNTIME_JSONL | blocked until explicit policy exists | blocked | none until policy exists | do not open logs or jsonl streams without operator scope | explicit operator approval required | `runtime_jsonl_access_policy` missing |
| GIT_STATUS | allowed for current workspace only | blocked for mutation | manual validation | status is audit-only, no commit or push implied | required for staging/commit/push, not for status check | requested mutation or push |
| EXTERNAL_RESEARCH | allowed for existing research docs; new external access requires scope | blocked | manual or digest planning | preserve source confidence and dedup lineage | required for new source expansion | source confidence unknown or dedup risk high |
| TELEGRAM_OUTPUT | future read-only alert output review only | blocked | manual or approved notification review | no sending implied by read contract | required before notify/send behavior | delivery implementation not approved |

## Contract Position

All source classes are write-blocked. Runtime-adjacent sources require future explicit read-only operator approval before any access. `RUNTIME_JSONL` remains the top source gap.

## Outputs

- `source_class_count`: `7`
- `read_only_sources`: `4`
- `write_blocked_sources`: `7`
- `top_source_gap`: `runtime_jsonl_access_policy`
- `runtime_state`: `PLANNING`
- `expected_next_phase`: `PH70D automation approval boundary`

## Safety

Docs only. No runtime reads. No runtime mutation. No replay. No execution. No bot. No executable approval. No truth promotion.
