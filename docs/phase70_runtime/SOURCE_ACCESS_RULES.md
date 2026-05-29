# Source Access Rules

Phase: PH70C
Status: RULE_MODEL
Runtime state: PLANNING

## Access Rules

| Rule | Requirement |
|---|---|
| Contract-only | PH70C defines access categories but performs no access |
| Write-blocked | every source class is write-blocked |
| Runtime-read-blocked | runtime-adjacent reads require future operator-approved scope |
| JSONL-blocked | `RUNTIME_JSONL` is blocked until `runtime_jsonl_access_policy` exists |
| Audit-only git | `GIT_STATUS` may be used only as status audit, not mutation |
| Existing-docs-only | external research is limited to existing docs unless operator expands scope |
| Notification-safe | Telegram output review does not imply sending or delivery integration |
| Operator-final | operator approval is required before any future source expansion |

## Blocked Conditions

| Source Class | Blocked Condition |
|---|---|
| OBSIDIAN_MEMORY | active review, high-link risk, requested cleanup action |
| HERMES_DOCS | missing checkpoint/handoff, requested phase mutation |
| RUNTIME_REPORTS | read-only scope not approved |
| RUNTIME_JSONL | `runtime_jsonl_access_policy` missing |
| GIT_STATUS | mutation, commit, or push requested without approval |
| EXTERNAL_RESEARCH | confidence unknown, dedup risk high, new source expansion requested |
| TELEGRAM_OUTPUT | delivery integration not approved |

## Frequency Rules

| Source Class | Frequency |
|---|---|
| OBSIDIAN_MEMORY | scheduled planning or manual review |
| HERMES_DOCS | scheduled planning or manual review |
| RUNTIME_REPORTS | none until future read-only scope approval |
| RUNTIME_JSONL | none until policy exists |
| GIT_STATUS | manual validation |
| EXTERNAL_RESEARCH | manual or digest planning for existing docs |
| TELEGRAM_OUTPUT | none until notification delivery scope exists |

## Outputs

- `source_class_count`: `7`
- `read_only_sources`: `4`
- `write_blocked_sources`: `7`
- `top_source_gap`: `runtime_jsonl_access_policy`
- `runtime_state`: `PLANNING`
- `expected_next_phase`: `PH70D automation approval boundary`

## Safety

Docs only. No runtime reads. No runtime mutation. No replay. No execution. No bot. No executable approval. No truth promotion.
