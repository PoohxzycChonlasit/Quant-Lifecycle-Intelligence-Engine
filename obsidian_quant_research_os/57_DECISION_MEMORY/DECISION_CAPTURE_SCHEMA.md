# Decision Capture Schema

phase: 58A
scope: research_only
authority: advisory_only

## Purpose

Defines the required fields for every decision record captured and governed inside
`57_DECISION_MEMORY`. All records are advisory governance metadata. No record
authorizes trading, replay execution, runtime changes, or fact promotion.

## Required Fields

| Field | Type | Description |
|---|---|---|
| `decision_id` | string | Unique ID — format `DM-YYYYMMDD-NNNN` |
| `title` | string | Short human-readable label |
| `state` | enum | Current lifecycle state (see DECISION_LIFECYCLE.md) |
| `source_links` | list[string] | Vault note paths or external references that motivated this decision |
| `reason` | string | Why this decision was captured |
| `uncertainty` | string | Known unknowns or confidence caveats |
| `operator_review_status` | enum | `PENDING` / `UNDER_REVIEW` / `REVIEWED` / `DEFERRED` |
| `safety_flags` | list[string] | Any safety concerns flagged at capture time |
| `created_at` | ISO-8601 | Timestamp of initial capture |
| `updated_at` | ISO-8601 | Timestamp of most recent state change |
| `phase` | string | Research phase that generated this record |
| `author` | string | Module or agent that built the record |

## Optional Fields

| Field | Type | Description |
|---|---|---|
| `linked_proposals` | list[string] | IDs of related `18_COGNITION_PROPOSALS` notes |
| `linked_entities` | list[string] | Entity IDs from graph intelligence |
| `operator_notes` | string | Free-text operator annotation |
| `invalidation_reason` | string | Required if state is `INVALIDATED` |
| `archive_reason` | string | Required if state is `ARCHIVED` |

## Transition Rules

- Only operator action may move a record to `ACCEPTED`, `REJECTED`, `INVALIDATED`, or `ARCHIVED`.
- Automated capture may only create `DRAFT` records.
- `move_decision_state()` enforces the transition matrix from DECISION_LIFECYCLE.md.

## Safety

- Runtime behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Runtime repo modified: No
- Truth promoted: No
- Vault auto rewrite performed: No
