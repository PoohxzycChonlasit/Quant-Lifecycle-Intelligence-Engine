# Executable Blocker Lifecycle

Allowed states:

- `ACTIVE`: blocker currently prevents executable approval.
- `WATCHING`: blocker remains open while evidence is monitored.
- `RESOLVED`: operator reviewed and explicitly resolved the blocker.
- `STALE`: blocker requires operator refresh before use.
- `ARCHIVED`: blocker retained for lineage only.

No state transition is automatic. This registry records blockers; it does not clear them.

