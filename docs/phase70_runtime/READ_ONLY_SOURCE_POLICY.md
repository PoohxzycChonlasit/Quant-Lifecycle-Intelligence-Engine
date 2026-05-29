# Read-Only Source Policy

Phase: PH70C
Status: POLICY_MODEL
Runtime state: PLANNING

## Policy

Hermes may use source contracts for research planning only. A source being listed here does not grant access. Runtime-adjacent source reads require a future operator-approved read-only scope.

## Source Policy Matrix

| Source Class | Read Status | Write Status | Operator Approval | Policy Note |
|---|---|---|---|---|
| OBSIDIAN_MEMORY | READ_ONLY_ALLOWED | WRITE_BLOCKED | required for cleanup/archive decisions | workspace memory notes may be reviewed for research context |
| HERMES_DOCS | READ_ONLY_ALLOWED | WRITE_BLOCKED | required for phase movement | planning docs may be reviewed for continuity |
| RUNTIME_REPORTS | READ_SCOPE_REQUIRED | WRITE_BLOCKED | required before access | existing reports may be considered only after future approval |
| RUNTIME_JSONL | READ_BLOCKED | WRITE_BLOCKED | explicit approval required | top gap: `runtime_jsonl_access_policy` |
| GIT_STATUS | READ_ONLY_ALLOWED | WRITE_BLOCKED | not required for status; required for mutation | status checks only, no staging/commit/push implied |
| EXTERNAL_RESEARCH | READ_ONLY_ALLOWED_FOR_EXISTING | WRITE_BLOCKED | required for new expansion | source confidence and dedup lineage must be preserved |
| TELEGRAM_OUTPUT | READ_SCOPE_REQUIRED | WRITE_BLOCKED | required before send/read integration | notification delivery is not implemented by PH70C |

## Read-Only Requirements

- Reads must be scoped to research planning.
- Runtime reports need future operator-approved scope before access.
- Runtime JSONL remains blocked until policy is created.
- Writes are blocked for every source class.
- No source access may imply truth promotion or executable approval.

## Outputs

- `source_class_count`: `7`
- `read_only_sources`: `4`
- `write_blocked_sources`: `7`
- `top_source_gap`: `runtime_jsonl_access_policy`
- `runtime_state`: `PLANNING`
- `expected_next_phase`: `PH70D automation approval boundary`

## Safety

Docs only. No runtime reads. No runtime mutation. No replay. No execution. No bot.
