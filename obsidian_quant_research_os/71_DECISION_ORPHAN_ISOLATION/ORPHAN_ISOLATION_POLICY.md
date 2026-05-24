# Orphan Isolation Policy

## Audit: Phase 60J — 2026-05-24

Policy governing the identification and isolation of archived/test decision-memory orphans from the active graph pressure calculation.

---

## Purpose

After post-compression graph repair (Phase 60I), many orphan notes are archived scaffolding or synthetic test records that were never real operator decisions. Including these in graph pressure metrics inflates orphan counts and masks genuine connectivity problems.

Isolation records these notes in a registry so they can be excluded from active graph health calculations — without deleting, moving, or modifying the notes themselves.

---

## Isolation vs. Deletion

**Isolation** means:
- The note stem is recorded in `outputs/decision_orphan_isolation/isolated_decisions.json`
- Downstream health calculators skip isolated stems in orphan ratio computation
- The original note file is untouched

**Isolation does NOT mean:**
- Deleting the note
- Moving the note to an archive folder
- Removing wikilinks from or to the note
- Modifying `decision_capture_map.json`

---

## Isolation Eligibility

A decision-memory orphan is eligible for isolation if it falls into any of these categories:

| Category | Rule | Isolation Reason |
|---|---|---|
| Archived | `classification == ARCHIVED_STATE` or `capture_state == ARCHIVED` | `ARCHIVED_STATE` |
| Test/smoke | Stem matches test pattern regex | `TEST_STEM` |
| Draft stub | `classification == DRAFT_STUB` | `DRAFT_STUB` |
| Schema file | Stem in `{DECISION_CAPTURE_SCHEMA, DECISION_LIFECYCLE, OPERATOR_REVIEW_TEMPLATE, PROPOSAL_STATUS_MATRIX, README}` | `TEST_STEM` |

---

## Test Stem Patterns

The following regex patterns are used to identify test/synthetic notes (case-insensitive):

```
_Test_ | _Test$ | Test_Proposal | _Smoke_ | _Smoke$
CLI_Unit_Test | CLI_Subprocess | Move_Test | Invalid_Move
Invalidation_Move | Valid_Invalidation | Multi-Link_Proposal
Full_Smoke | Phase_58F_Cleanup_Archive | Synthetic_CLI | Summary_Count_Test
```

Notes matching these patterns were created during automated testing and smoke runs, not real operator decisions.

---

## Protection of Real Decisions

Notes that do NOT match eligibility criteria are marked `PROTECTED` with reason `REAL_DECISION`. These are never isolated, even if they have no inlinks or outlinks.

Real operator decisions include:
- `DM-*_Quant_Reasoning_Layer_Adoption`
- `DM-*_gBrain_Shared_Memory_Architecture`
- `DM-*_Quant_Learning_OS_Adoption`
- `DM-*_Autonomous_Truth_Promotion_Rejected`
- Any NEAR_MISS or TRUE_ORPHAN not matching a test pattern

---

## Registry Semantics

The isolation registry (`isolated_decisions.json`) is **append-only**:
- New stems can be added
- Existing entries are never removed or overwritten
- `total_submissions` is never decremented
- The `isolated_at` timestamp of an existing entry is preserved on re-apply

To remove an entry, the operator must manually edit the registry and document the reason.

---

## CLI Commands

```
python hermes_worker.py --decision-orphan-isolation-plan         # Build plan (dry-run)
python hermes_worker.py --decision-orphan-isolation-dry-run     # Read current plan
python hermes_worker.py --decision-orphan-isolation-apply --operator-approved  # Apply
```

The `--apply` command requires `--operator-approved`. Without it, the command returns dry-run status.

---

## Related Policies

- [[ARCHIVED_DECISION_GRAPH_POLICY]] — archived note graph treatment
- [[REAL_DECISION_PROTECTION]] — protection rules for real decisions
- [[DECISION_ORPHAN_POLICY]] — Phase 60I orphan classification
- [[GRAPH_REPAIR_PLAN]] — upstream repair plan
