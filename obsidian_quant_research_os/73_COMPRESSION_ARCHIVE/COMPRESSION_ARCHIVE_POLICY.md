# Compression Archive Policy

## Audit: Phase 61B — 2026-05-24

Policy governing the formal lifecycle of compression executor artifacts that have been physically moved to `ARCHIVED_DUPLICATES`.

---

## Scope

This policy covers files in:

```
69_COMPRESSION_EXECUTOR/ARCHIVED_DUPLICATES/
  bridge_syntheses/        ← BRIDGE_SYNTHESIS archive type
  discovery_candidates/    ← DISCOVERY_CANDIDATE archive type
```

As of Phase 61B: **337 files** (294 BRIDGE_SYNTHESIS, 43 DISCOVERY_CANDIDATE).

---

## Two-Layer Isolation Model

Files undergo two-layer isolation:

| Layer | What Happens | When |
|---|---|---|
| Physical isolation | File moved to ARCHIVED_DUPLICATES subdir | Compression executor run |
| Registry isolation | Stem registered in archive_registry.json | Phase 61B (`--compression-archive-apply`) |

Physical isolation alone does not exclude files from debt calculations. Registry isolation is the formal record that triggers exclusion.

---

## Registry

The archive registry lives at:

```
hermes_research_worker/outputs/compression_archive_lifecycle/archive_registry.json
```

It is **append-only** — entries are never overwritten or deleted.

Each entry records:
- `registered_at` — ISO timestamp
- `source_path` — relative vault path
- `archive_type` — BRIDGE_SYNTHESIS or DISCOVERY_CANDIDATE
- `cluster_key` — extracted concept key from filename
- `operator_approved` — always `true` when applied

---

## Exclusion Effect

Once registered, a file's stem is excluded from active memory debt calculations:

```
active_note_count = total_vault_notes - total_registered
```

Phase 61B registration: 1013 → 676 active notes (CRITICAL → HIGH).

---

## No Physical Mutations

This policy does NOT authorize:
- Moving files between directories
- Deleting any notes
- Overwriting archive entries
- Modifying graph links

Files already physically reside in ARCHIVED_DUPLICATES. The registry is advisory metadata.

---

## CLI Commands

| Command | Action |
|---|---|
| `--compression-archive-status` | Scan, build plan + status (dry-run) |
| `--compression-archive-plan` | Read-only: show last plan |
| `--compression-archive-apply --operator-approved` | Register pending candidates |

---

## Related Policies

- [[HISTORICAL_DUPLICATE_POLICY]] — how duplicates were identified and moved
- [[ARCHIVE_ISOLATION_POLICY]] — exclusion semantics and downstream consumers
- [[MEMORY_DEBT_POLICY]] — overall debt classification framework
