# Executable Unlock Progress Model

Tracked progress classes:

- `PATH_JOIN_PROGRESS`
- `MOS_PROGRESS`
- `DUST_REDUCTION`
- `EXECUTABLE_TRUTH_PROGRESS`

States:

- `LOCKED`: active blocker prevents review readiness.
- `PARTIAL`: some advisory evidence exists, but blocker remains.
- `READY_FOR_REVIEW`: operator may review evidence; no approval is implied.
- `UNLOCKED`: operator explicitly accepted unlock criteria.

