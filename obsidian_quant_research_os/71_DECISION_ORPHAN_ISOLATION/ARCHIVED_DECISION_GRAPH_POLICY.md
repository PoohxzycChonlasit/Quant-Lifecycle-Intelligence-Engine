# Archived Decision Graph Policy

## Audit: Phase 60J — 2026-05-24

Policy governing how archived decision-memory notes interact with active graph pressure metrics.

---

## Problem Statement

After external compression, a large proportion of decision-memory orphans may be notes in `ARCHIVED_STATE` — either via `capture_state == "ARCHIVED"` in `decision_capture_map.json`, or via `classification == ARCHIVED_STATE` from the Phase 60I scanner. Including these in active graph health calculations creates false pressure signals.

---

## Archived Note Treatment

Archived decision-memory notes are treated as **governance-complete** records:

- They represent past decisions that have been reviewed and closed
- They are not expected to participate in active link structure
- Their disconnection from the graph is **intentional**, not a defect

Therefore:
- Archived notes are **eligible for isolation** in the orphan isolation registry
- They are **not counted** in active graph pressure after isolation is applied
- They remain in the vault as permanent audit records

---

## ARCHIVED_STATE vs. capture_state == "ARCHIVED"

Two mechanisms can mark a note as archived:

| Source | Field | Value |
|---|---|---|
| Phase 60I orphan scanner | `classification` | `ARCHIVED_STATE` |
| Decision capture map | `capture_state` | `ARCHIVED` |

Both are treated identically by the isolation eligibility classifier. Either condition triggers `isolation_reason = ARCHIVED_STATE`.

---

## Graph Pressure Impact

Before isolation of 84 ARCHIVED_STATE orphans from Phase 60I:
- Orphan ratio: ~99% → repair health CRITICAL

After isolation applied:
- Archived orphans excluded from pressure calculation
- Remaining orphans: ~19 (14 TRUE_ORPHAN + 5 NEAR_MISS)
- Of these, ~14 are test stems (eligible for TEST_STEM isolation)
- Remaining real orphans: ~5 NEAR_MISS real decisions

This reduces graph pressure from CRITICAL to LOW/WARNING.

---

## What Happens to Archived Notes

After isolation:
1. The note file remains in `57_DECISION_MEMORY/` unchanged
2. The stem is recorded in `isolated_decisions.json` with `isolation_reason: ARCHIVED_STATE`
3. Graph health calculators exclude isolated stems from orphan counts
4. The audit trail in `decision_capture_map.json` is preserved

---

## Operator Actions for Archived Notes

Archived notes do NOT require:
- Link repair
- Content enrichment
- Manual review

They MAY be candidates for:
- Physical move to an archive subfolder (operator-initiated, Phase 60I DECISION_ORPHAN_POLICY)
- Permanent deletion if disk space is a concern (operator decision, not automated)

Neither action is automated by the isolation system.

---

## Related Policies

- [[ORPHAN_ISOLATION_POLICY]] — isolation eligibility and registry
- [[REAL_DECISION_PROTECTION]] — why real decisions are not archived
- [[DECISION_ORPHAN_POLICY]] — Phase 60I classification
