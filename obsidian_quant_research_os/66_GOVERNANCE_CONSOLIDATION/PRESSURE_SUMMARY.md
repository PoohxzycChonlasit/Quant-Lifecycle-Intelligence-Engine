# Pressure Summary

## Audit: Phase 60A — 2026-05-24

## Overall Pressure State: CRITICAL

Three independent pressure systems are simultaneously CRITICAL. All share the same root cause: unrestricted repeated ingestion has flooded the vault with duplicate notes.

---

## Ontology Pressure (pre-59A) — CRITICAL

Ontology pressure tracks how heavily the vault is taxing its structural limits.

| Dimension | State | Value |
|-----------|-------|-------|
| ENTITY_CAPACITY | NORMAL | 6 entities |
| ENTITY_MEMORY_DEBT | CRITICAL | 821 notes / 6 entities = 136.8 notes/entity |
| ENTITY_PRESSURE | HIGH | 98 decisions in flight |
| FRONTIER_PRESSURE | WARNING | 5 frontiers active |
| QUEUE_PRESSURE | CRITICAL | 364 notes in queue |
| GRAPH_PRESSURE | HIGH | — |
| EXTERNAL_RESEARCH_PRESSURE | HIGH | 364 external queue notes |

**2 dimensions CRITICAL, 3 HIGH, 1 WARNING, 1 NORMAL.**

### Root Causes

1. **ENTITY_MEMORY_DEBT CRITICAL**: 821 notes spread across only 6 entities creates extreme per-entity memory load. Normal is <100 notes/entity. At 136.8, the entity graph is overloaded.

2. **QUEUE_PRESSURE CRITICAL**: 364 notes sitting in the ingestion queue. These are the external research notes that are 85% duplicates. Until the external queue is cleared, queue pressure cannot resolve.

### Resolution Path

1. Clear external queue (see QUEUE_SUMMARY.md) → reduces queue_size from 364
2. Compression pass → reduces note_count from 821
3. Re-run `--ontology-pressure` after each step

---

## Compression Pressure (Phase 59E) — CRITICAL

The vault has accumulated a large duplicate note backlog requiring manual operator archival.

| Metric | Value | Status |
|--------|-------|--------|
| Total notes scanned | 454 | — |
| Duplicate pairs | 200+ (capped) | CRITICAL |
| Compression candidates | 177 | CRITICAL |
| External repeats | 200+ (capped) | CRITICAL |
| Cluster density avg | 0.0025 | Low |

### What the Numbers Mean

- **200 duplicate pairs** (capped at 200 — real count may be higher): These are pairs of notes with Jaccard similarity ≥ 0.60. The compression engine identified them as candidates for merge/archive.
- **177 candidates**: Notes that should be archived per COMPRESSION_SAFETY.md rules.
- **200 external repeats** (capped): External research notes that are exact or near-duplicates of existing notes.

### Resolution Path

1. Run `python hermes_worker.py --duplicate-report` to see top clusters
2. Archive excess notes in batches of 10–20 per session
3. Keep first chronological note per cluster
4. Re-run `--compression-status` after each batch

---

## Research Memory Pressure (Phase 59A) — CRITICAL

| Metric | Value |
|--------|-------|
| Total notes | 803 |
| Memory pressure | 133.8% |
| Budget (estimated) | ~600 notes |
| Over budget by | ~203 notes |

The vault has 133.8% of its attention budget in notes. This creates attention degradation — the system cannot prioritise effectively when too many notes compete for attention.

### Resolution Path

1. Clear external duplicates first (reduces ~200+ notes)
2. Run compression pass (reduces ~177 notes)
3. Run research lifecycle archival (reduces further based on decay scores)
4. Target: return to <100% memory pressure

---

## Pressure Interaction

The three pressure systems are not independent. They feed each other:

```
Repeated Ingestion
    ↓
External Queue grows (364 notes, 85% dup)
    ↓
Queue Pressure CRITICAL → Ontology Pressure CRITICAL
    ↓
Duplicate pairs grow → Compression CRITICAL
    ↓
Note count grows → Memory Pressure CRITICAL (133.8%)
    ↓
Entity Memory Debt CRITICAL
```

**The single fix that resolves all three**: halt ingestion, clear the external queue, and run a compression pass.

---

## Priority Resolution Order

1. Halt ingestion (stops the bleeding)
2. Clear external queue top clusters (reduces queue from 364)
3. Apply ingestion dedup gate (prevents recurrence — see MISSING_SYSTEMS)
4. Run compression pass (reduces compression candidates from 177)
5. Re-run all pressure checks to verify resolution
