# Operator Review Template

phase: 58A
scope: research_only
authority: advisory_only

## Purpose

Copy this template for each decision record that reaches `UNDER_REVIEW` state.
Fill in all fields. Return the completed review to `OPERATOR_DECISIONS/` for
permanent record.

---

## Review Block

```text
DECISION_ID:        DM-YYYYMMDD-NNNN
REVIEW_DATE:        YYYY-MM-DD
REVIEWED_BY:        OPERATOR_NAME
CURRENT_STATE:      UNDER_REVIEW
DECISION:           ACCEPTED | REJECTED | INVALIDATED | ARCHIVED
REASON:             Free text — why this decision was accepted or rejected.
INVALIDATION_BASIS: (If INVALIDATED) Name the evidence note or finding that contradicts.
ARCHIVE_REASON:     (If ARCHIVED) Why this record is being retired.
OPERATOR_NOTES:     Any additional governance notes.
```

---

## Review Checklist

- [ ] Source links verified and still accessible in vault
- [ ] Reason is well-stated and traceable to evidence
- [ ] Uncertainty has been explicitly assessed
- [ ] Safety flags reviewed — none escalated to runtime concern
- [ ] No runtime authority granted by this decision
- [ ] No replay execution authorized by this decision
- [ ] No trading action authorized by this decision

---

## Terminal States Reference

| Decision | Effect |
|---|---|
| `ACCEPTED` | Record moves to `ACCEPTED/`. Valid for research governance reference. |
| `REJECTED` | Record moves to `REJECTED/`. Not valid for research use. |
| `INVALIDATED` | Record moves to `INVALIDATED/`. Later evidence contradicts this decision. |
| `ARCHIVED` | Record moves to `ARCHIVED/`. Retired; not currently active. |

---

## Safety Confirmation

- Runtime behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Runtime repo modified: No
- Truth promoted: No
