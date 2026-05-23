# Decision Lifecycle

phase: 58A
scope: research_only
authority: advisory_only

## States

| State | Description |
|---|---|
| `DRAFT` | Initial capture. Created by automated module. Operator has not seen it yet. |
| `PROPOSED` | Surfaced to operator for consideration. Not yet under formal review. |
| `UNDER_REVIEW` | Operator has acknowledged and is actively reviewing. |
| `ACCEPTED` | Operator has reviewed and accepted this decision for research governance. |
| `REJECTED` | Operator has reviewed and rejected this decision. Not valid for research use. |
| `INVALIDATED` | Later evidence contradicts the reasoning or assumptions behind this decision. |
| `ARCHIVED` | Retired. No longer active but not necessarily false. Kept for audit trail. |

## Transition Matrix

```
DRAFT         → PROPOSED
DRAFT         → REJECTED        (operator can reject early)
DRAFT         → ARCHIVED        (operator can archive early)
PROPOSED      → UNDER_REVIEW
PROPOSED      → REJECTED
PROPOSED      → ARCHIVED
UNDER_REVIEW  → ACCEPTED
UNDER_REVIEW  → REJECTED
UNDER_REVIEW  → INVALIDATED
UNDER_REVIEW  → ARCHIVED
ACCEPTED      → INVALIDATED     (new evidence contradicts)
ACCEPTED      → ARCHIVED        (retired, still valid at time of archive)
REJECTED      → ARCHIVED
INVALIDATED   → ARCHIVED
```

Terminal states: `REJECTED`, `INVALIDATED`, `ARCHIVED`
(Terminal records may still be moved to `ARCHIVED` for consolidation.)

## Folder Mapping

| State | Vault Folder |
|---|---|
| `DRAFT` / `PROPOSED` / `UNDER_REVIEW` | `CAPTURED_PROPOSALS/` |
| `ACCEPTED` | `ACCEPTED/` |
| `REJECTED` | `REJECTED/` |
| `INVALIDATED` | `INVALIDATED/` |
| `ARCHIVED` | `ARCHIVED/` |
| Explicit operator decisions | `OPERATOR_DECISIONS/` |

## Governance Rules

- Only `move_decision_state()` may change state on a record.
- `move_decision_state()` validates transitions against this matrix before writing.
- Invalid transitions raise `ValueError` and do not mutate any file.
- `build_decision_record()` always creates `DRAFT` state records.
- `write_proposal()` creates the physical file in `CAPTURED_PROPOSALS/` and updates
  `decision_capture_map.json`.

## Safety

- Runtime behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Runtime repo modified: No
- Truth promoted: No
- Vault auto rewrite performed: No
