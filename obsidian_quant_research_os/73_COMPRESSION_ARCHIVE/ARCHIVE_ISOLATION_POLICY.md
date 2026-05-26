# Archive Isolation Policy

## Audit: Phase 61B — 2026-05-24

Policy governing how the archive registry exclusion propagates to downstream debt and health calculations.

---

## Isolation Semantics

Once a file stem is recorded in `archive_registry.json`, it is considered **formally isolated** from active memory pressure calculations. The physical file is not touched.

The registry acts as an exclusion list:

```
active_note_count = total_vault_notes - total_registered
```

---

## Downstream Consumers

| Consumer | What Changes |
|---|---|
| `--compression-archive-status` | Reports `active_note_count` and `health_after_registration` |
| `--memory-debt-status` | Total vault notes still reflect physical file count; registered files are advisory context |

Note: `memory_debt_observatory` currently reports total physical notes. The `compression_archive_lifecycle` module provides the isolation-adjusted view. Future integration may thread `total_registered` into the observatory's active count.

---

## Health Projection

Phase 61B registration effect:

| Metric            | Before   | After            |
| ----------------- | -------- | ---------------- |
| total_vault_notes | 1013     | 1013 (unchanged) |
| total_registered  | 0        | 337              |
| active_note_count | 1013     | 676              |
| health            | CRITICAL | HIGH             |

Archiving the ARCHIVED_DUPLICATES layer reduces active pressure from CRITICAL to HIGH. Combined with [[ORPHAN_ISOLATION_POLICY]] isolation of 99 decision-memory orphans, the effective active graph pressure is substantially reduced.

---

## Registry Append-Only Guarantee

The isolation registry is never overwritten:
- New entries are appended on each `--operator-approved` apply run
- Existing entries are never modified
- Re-running apply on already-registered stems is a no-op

This ensures isolation records are permanent and auditable.

---

## Reversal

Registry isolation has no reversal path by design. If a stem needs to be re-activated:
1. The operator must manually edit `archive_registry.json` (outside the CLI)
2. Document the reason in the operator log

---

## Related Policies

- [[COMPRESSION_ARCHIVE_POLICY]] — lifecycle and registry commands
- [[HISTORICAL_DUPLICATE_POLICY]] — what constitutes a historical duplicate
- [[MEMORY_DEBT_POLICY]] — overall debt thresholds
- [[ORPHAN_ISOLATION_POLICY]] — parallel isolation layer for decision-memory orphans
