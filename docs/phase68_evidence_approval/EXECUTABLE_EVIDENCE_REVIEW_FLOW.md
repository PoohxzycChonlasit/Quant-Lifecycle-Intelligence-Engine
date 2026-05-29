# Executable Evidence Review Flow

## Review Flow

```text
PATH_EVIDENCE
-> RUNTIME_EVIDENCE
-> MOS_EVIDENCE
-> EXECUTABLE_PNL_EVIDENCE
```

## Flow Steps

| step | evidence_class | review_state | required_before_next |
|---:|---|---|---|
| 1 | PATH_EVIDENCE | BLOCKED | resolve `PATH_JOIN_0_77` through operator-approved path evidence |
| 2 | RUNTIME_EVIDENCE | BLOCKED | runtime source authority after PATH_EVIDENCE |
| 3 | MOS_EVIDENCE | BLOCKED | MOS authority after RUNTIME_EVIDENCE |
| 4 | EXECUTABLE_PNL_EVIDENCE | BLOCKED | executable PnL source authority after MOS_EVIDENCE |

## Stop Conditions

Stop review if:

- canonical path truth is missing,
- runtime truth is unknown,
- MOS authority is unknown,
- executable PnL is blocked,
- source lineage is missing,
- operator approval is absent,
- runtime read, replay, bot run, executable approval, or truth promotion would be required.

## Review Outcome

Current review outcome: `BLOCKED`.

Executable truth remains `LOCKED`.
