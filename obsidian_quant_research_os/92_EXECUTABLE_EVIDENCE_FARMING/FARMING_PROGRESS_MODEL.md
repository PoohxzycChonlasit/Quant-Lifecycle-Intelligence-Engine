# Farming Progress Model

Tracked targets:

- `PATH_JOIN_PROGRESS`
- `MOS_DISCOVERY`
- `DUST_REDUCTION`
- `RUNTIME_TRUTH_DISCOVERY`
- `EXECUTABLE_PNL_DISCOVERY`

States:

- `SEEDING`: target exists but no accepted farming evidence is ready.
- `GROWING`: research-only evidence is being gathered.
- `PARTIAL`: evidence exists but cannot clear blockers.
- `READY_FOR_REVIEW`: operator may review evidence; no approval is implied.

