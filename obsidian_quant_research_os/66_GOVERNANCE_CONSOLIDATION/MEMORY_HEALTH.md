# Memory Health

## Audit: Phase 60A — 2026-05-24

## Summary

| System | State | Key Metric |
|--------|-------|------------|
| Memory Decay | NORMAL | 0% stale, 0 archive candidates |
| Decision Memory | WARNING | 2 records needing attention, 6 draft |
| Research Attention | CRITICAL | 133.8% memory pressure, 803 notes |

---

## Memory Decay Engine (Phase 59D)

**State: NORMAL**

The memory decay system is healthy. Notes are being maintained within acceptable decay thresholds.

| Metric | Value |
|--------|-------|
| Notes scored | 42 |
| Average decay score | 69.54 |
| Stale % | 0.0% |
| Archive candidates | 0 |
| State distribution | All ACTIVE/COOLING |

**Assessment**: Memory decay is not contributing to governance pressure. The low note count (42 scored vs 821 total) suggests the decay engine may only score a subset of vault notes — this is expected for the folder coverage configured.

**Action**: No action required.

---

## Decision Memory (Phase 59C)

**State: WARNING**

The decision memory system is tracking 98 governance decisions. 2 require operator attention.

| Metric | Value |
|--------|-------|
| Total records | 98 |
| ARCHIVED | 84 (86%) |
| DRAFT | 6 |
| ACCEPTED | 3 |
| INVALIDATED | 2 |
| UNDER_REVIEW | 1 |
| PROPOSED | 1 |
| Attention needed | 2 |

**Active backlog**: 2 records awaiting operator review. 6 remain in DRAFT — these need either promotion or archival before they accumulate further.

**Decision health**: 84 archived decisions is a healthy signal — most decisions have been processed. The 6 DRAFT records represent unfinished decision-making loops.

**Action**:
1. Review 2 pending records via `python hermes_worker.py --decision-memory-capture`
2. Promote or archive the 6 DRAFT records
3. Resolve UNDER_REVIEW record

---

## Research Attention Engine (Phase 59A)

**State: CRITICAL — Memory Pressure 133.8%**

The vault has grown beyond the attention budget, creating memory pressure across the system.

| Metric | Value |
|--------|-------|
| Total notes | 803 |
| Memory pressure % | 133.8% |
| Memory pressure label | CRITICAL |
| Frontier count | 5 |
| Frontier pressure % | 50.0% |
| Operator load | 0 (no proposals pending) |

**Root cause**: 803 total notes against an attention budget of ~600. The excess is driven by:
1. External queue accumulation (344 notes, 85% duplicates)
2. Bridge synthesis repeated ingestion (236+ notes in repeated clusters)
3. Cognition notes from compression engine scans (454 scanned)

**Action**:
1. Clear external queue CRITICAL state first (see QUEUE_SUMMARY.md)
2. Run `--research-lifecycle` to archive stale/low-value notes
3. Run `--compression-status` to identify top compression candidates

---

## Memory Architecture Note

The three memory systems serve different scopes:

| System | Scope | Signal |
|--------|-------|--------|
| Memory Decay | Note-level temporal health | Is this note still relevant? |
| Decision Memory | Decision lifecycle tracking | Have past decisions been resolved? |
| Research Attention | Vault-level capacity | Is the vault over budget? |

All three must be in NORMAL or WARNING for research to operate cleanly. Currently only Memory Decay is healthy.
