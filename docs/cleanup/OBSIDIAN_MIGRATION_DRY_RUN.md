# Obsidian Migration Dry Run

## Scope

Read-only dry-run simulation for future folder normalization. No files were moved, renamed, archived, deleted, relinked, or rewritten.

## Estimated Migration Scope

- Estimated mapped folders: about `39`
- Root phase freeze note groups: `2`
- Estimated mapped notes in inspected folders: about `890`
- Highest-volume mapped folders:
  - `69_COMPRESSION_EXECUTOR`: about `341` notes
  - `50_EXTERNAL_RESEARCH`: about `327` notes
  - `57_DECISION_MEMORY`: about `104` notes
  - `09_OPERATOR`: about `16` notes
  - `82_SESSION_EDGE_REVIEW`: about `11` notes

## Migration Batches

| batch | folder group | estimated notes | risk | dry-run decision |
|---|---|---:|---|---|
| 0 | create future topology and dashboards | 0 moves | low | planning only |
| 1 | low-risk index/dashboard stubs | 0 moves | low | additive only |
| 2 | root checkpoint/handoff to `phase_freeze/` | about 7 phase notes plus templates if approved | medium | delay until phase-freeze index |
| 3 | external/generated archive candidates | 600+ | high | delay until archive eligibility registry |
| 4 | memory folders | 100+ | high | delay until memory dashboard and link impact review |
| 5 | executable folders | about 45 | high | delay; authority-sensitive |
| 6 | SESSION_EDGE and contradiction folders | about 40 | very high | delay; active review |
| 7 | frontier folders | about 17 | medium | after frontier dashboard |
| 8 | master/dashboard relink | unknown | very high | last |

## Dashboard Relink Impact

Future migration would affect:

- `00_DASHBOARD`
- `90_MASTER_INDEX`
- `80_CONTRADICTION_DASHBOARD`
- `85_SESSION_EDGE_DASHBOARD`
- `90_EXECUTABLE_DASHBOARD`
- `95_EXECUTABLE_FARMING_DASHBOARD`
- governance summary notes in `66_GOVERNANCE_CONSOLIDATION`

Dashboard relink must happen after migration manifests exist, not before.

## Index Impact

Indexes created in OBS-A would need either:

- updates to new paths, or
- old-location redirect/index notes left behind.

High-impact indexes:

- `50_EXTERNAL_RESEARCH/INDEX.md`
- `69_COMPRESSION_EXECUTOR/INDEX.md`
- `76_CONTRADICTION_MEMORY/INDEX.md`
- `82_SESSION_EDGE_REVIEW/INDEX.md`
- executable folder indexes
- `90_MASTER_INDEX/MASTER_QUANT_OS_INDEX.md`

## Dry-Run Conclusion

Do not migrate active review, executable, contradiction, external ingestion, or compression/archive folders first. The first safe migration-like activity should be additive: future topology stubs, dashboard hub, archive eligibility registry, and link impact report.

## Safety

Planning only. No moves, renames, deletes, archives, relinks, runtime access, replay, bot operation, truth promotion, or push.
