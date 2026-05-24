# Secondary Memory Reduction Policy

## Audit: Phase 61C — 2026-05-24

Policy governing the identification and registry isolation of machine-generated artifacts in the external research ingestion queue that contribute to memory debt without providing active cognition value.

---

## Scope

Phase 61C targets files in:

```
50_EXTERNAL_RESEARCH/INGESTION_QUEUE/
  bridge_syntheses/         ← BRIDGE-* compression artifacts
  discovery_candidates/     ← DISCOVERY-* compression artifacts
  (root)                    ← INTAKE-*TEST* smoke/test notes
```

As of Phase 61C: **130 candidates identified** (127 INGESTION_QUEUE_ARTIFACT + 3 INTAKE_TEST_ARTIFACT).

Of these, **73 were already covered by Phase 61B** (same stems in ARCHIVED_DUPLICATES registry). **57 new notes** registered by 61C.

---

## Isolation Target Types

| Type | Pattern | Description |
|---|---|---|
| `INGESTION_QUEUE_ARTIFACT` | Stem starts with `BRIDGE-` or `DISCOVERY-` | Machine-generated compression artifacts placed in ingestion queue but never graduated to real research |
| `INTAKE_TEST_ARTIFACT` | `INTAKE-*[_-]TEST[_-]*` | Smoke/test manual intake notes created during pipeline testing |

---

## Cross-Registry Deduplication

Before registering a candidate, Phase 61C checks:
- Phase 61B registry (`archive_registry.json`) — stems already registered there are excluded
- Phase 60J registry (`isolated_decisions.json`) — decision-memory stems excluded

This prevents double-counting. The **net new contribution** of Phase 61C is the 57 stems not already covered by prior phases.

---

## Registry

The secondary reduction registry lives at:

```
hermes_research_worker/outputs/secondary_memory_debt_reducer/secondary_reduction_registry.json
```

It is **append-only** — entries are never overwritten or deleted. **Keyed by source_path** (not stem) to prevent cross-folder collisions.

---

## Active Count Projection

| Phase | Registered | Active Notes |
|---|---|---|
| Before 61B | 0 | 1,024 |
| After 61B | 337 | 687 |
| After 61C (+57) | 394 | 630 |

Health state: **HIGH** (600–799). Reaching WARNING (<600) requires ~31 additional safe isolations in future phases.

---

## CLI Commands

| Command | Action |
|---|---|
| `--secondary-memory-status` | Scan, build plan (dry-run) |
| `--secondary-memory-plan` | Read-only: last plan |
| `--secondary-memory-apply --operator-approved` | Register pending candidates |

---

## Related Policies

- [[SAFE_ISOLATION_TARGETS]] — what is and isn't safe to isolate
- [[REAL_COGNITION_PROTECTION]] — protected folders and source notes
- [[COMPRESSION_ARCHIVE_POLICY]] — Phase 61B registry (61C deduplicates against this)
- [[MEMORY_DEBT_POLICY]] — overall debt thresholds
