# Source Confidence Taxonomy

## Scope

PH67B defines read-only confidence classes for executable evidence sources. It does not inspect runtime repositories, run replay, run bots, approve executable truth, promote truth, or unlock blockers.

## Confidence Classes

| class | meaning | truth_authority | upgrade_condition |
|---|---|---|---|
| DIRECT | Source is canonical for the advisory or blocker layer it represents. | Layer-local authority only | Operator verifies it remains current and linked. |
| STRONG | Source is highly reliable but not fully canonical. | Supporting authority | Add canonical joins or independent corroboration. |
| PARTIAL | Source covers part of the needed evidence. | Limited supporting authority | Add missing fields, join keys, or source paths. |
| PROXY | Source is indirect and can only guide planning. | No truth authority | Replace with direct or strong evidence. |
| UNKNOWN | Source may exist, but authority or availability is not established. | No truth authority | Define source path and acceptance criteria. |
| BLOCKED | Source cannot be used or approved in current scope. | No truth authority | Operator must approve future read-only source design. |

## Rules

- Signal evidence cannot become executable truth.
- Blocker evidence can preserve a block but cannot approve execution.
- Runtime truth requires explicit read-only source design before use.
- Executable truth remains blocked while executable PnL source authority is unavailable.
- No confidence class authorizes runtime mutation, replay, bot operation, executable approval, truth promotion, or auto-unlock.
