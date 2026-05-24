# Archive Recommendation Policy

## Audit: Phase 61A — 2026-05-24

Policy governing how the Memory Debt Observatory generates and ranks advisory archive candidates.

---

## Candidate Selection Rules

Archive candidates are selected from all non-ACTIVE vault folders. ACTIVE folders are governance-critical and permanently excluded (see [[MEMORY_DEBT_POLICY]] for the ALWAYS_ACTIVE list).

### Priority Order

| Priority | Tier | Note Count | Recommended Action |
|---|---|---|---|
| 1 | HOT | ≥ 50 | `archive_or_compress` |
| 2 | WARM | 10–49 | `review_and_prune` |
| 3 | COLD | < 10 | `low_priority_review` |

Within each tier, folders are sorted by note count descending — the most impactful candidates appear first.

---

## Action Definitions

### `archive_or_compress`
For HOT folders. The folder contains enough volume that bulk archival or pipeline compression would have measurable debt reduction impact. Operator should:
1. Review folder contents for completed/stale items
2. Archive completed executor plans or closed research threads
3. Consider compression of duplicate content

### `review_and_prune`
For WARM folders. The folder has moderate volume. Operator should:
1. Open the folder and scan for notes not referenced by any active research
2. Archive stale scaffold notes
3. Remove test/smoke notes that were not already isolated by Phase 60J

### `low_priority_review`
For COLD folders. Individual impact is small. Operator may:
1. Batch-review multiple COLD folders together
2. Archive entire folders if they represent completed phases

---

## Candidate Cap

The archive plan outputs up to **20 candidates** per scan. Candidates beyond rank 20 are excluded from the advisory plan but still appear in `memory_hotspots.json` under the full folder list.

---

## What This Policy Does NOT Do

- Does not authorize automated note movement
- Does not authorize automated deletion
- Does not remove candidates from the vault
- Does not modify `decision_capture_map.json` or any registry

All archive actions are operator-initiated and manually applied.

---

## Expected Impact from Top Candidates

Based on Phase 61A scan (935 notes, CRITICAL):

| Action | Folder | Notes Removed | Remaining Total | New Health |
|---|---|---|---|---|
| Archive executor outputs | 69_COMPRESSION_EXECUTOR | 340 | 595 | NORMAL |
| Archive external research | 50_EXTERNAL_RESEARCH | 105 | 490 | WARNING |
| Prune learning OS | 55_QUANT_LEARNING_OS | 54 | 436 | WARNING |
| Prune microstructure | 06_MICROSTRUCTURE | 40 | 396 | NORMAL |

**Archiving `69_COMPRESSION_EXECUTOR` alone resolves CRITICAL state.**

---

## Related Policies

- [[MEMORY_DEBT_POLICY]] — debt classification and health levels
- [[HOT_FOLDER_POLICY]] — HOT folder handling protocol
