# Real Cognition Protection

## Audit: Phase 61C — 2026-05-24

Documents the protected folders and note categories that are permanently excluded from secondary memory reduction targeting.

---

## Protected Folders (Never Targets)

These folders are explicitly excluded from any 61C isolation, regardless of stem pattern:

| Folder | Reason |
|---|---|
| `55_QUANT_LEARNING_OS` | Active quantitative learning curriculum — operator-curated |
| `56_QUANT_REASONING_LAYER` | Active reasoning layer — computational logic, not pipeline artifacts |
| `57_DECISION_MEMORY` | Operator trade decisions — governed by Phase 60J, not 61C |
| `05_ACTIVE_FRONTIERS` | Active research frontiers |
| `17_CANONICAL_ENTITIES` | Canonical entity definitions |
| `18_COGNITION_PROPOSALS` | Active cognition proposals |
| `09_OPERATOR` | Operator governance notes |
| `00_DASHBOARD` | Research state dashboard |
| `90_MASTER_INDEX` | Master index |
| `12_CONTRADICTIONS` | Active contradiction tracking |
| `11_EVIDENCE_PROMOTION` | Evidence promotion queue |
| `06_MICROSTRUCTURE` | Active microstructure research (40 notes, all substantial) |

---

## Protected Source Subdirectories

Within `50_EXTERNAL_RESEARCH/`, these subdirectories contain **real external source notes** that must not be isolated:

| Subdirectory | Type | Count |
|---|---|---|
| `GITHUB/` | Real GitHub repository notes | 12 |
| `POLYMARKET/` | Real Polymarket market notes | 10 |
| `YOUTUBE/` | Real YouTube research notes | 4 |
| `BLOGS/` | Real blog posts | 1 |
| `WATCHLISTS/` | Market watchlists | 11 |
| `X_THREADS/` | Twitter/X research threads | 2 |
| `LEARNING_QUEUE/` | Operator-selected learning items | 3 |

**Protection rule:** path wins over stem pattern. A `BRIDGE-*` file in `GITHUB/` is protected because it's in a protected source subdir, regardless of its stem matching a machine-artifact pattern.

---

## Decision Memory (Phase 60J Domain)

The `57_DECISION_MEMORY` folder contains real operator trade decisions. These are governed exclusively by Phase 60J (Decision Orphan Isolation). Phase 61C does not scan, classify, or register any notes from this folder.

Real decisions referenced in:
- `outputs/decision_orphan_isolation/isolated_decisions.json` — the 60J registry
- Any stem NOT in the isolated list is a real, active decision record

Phase 61C's cross-dedup check excludes 60J stems but does not scan the decision memory folder at all.

---

## Health-Impact Priority

Even with all safe isolations applied (394 total across 61B + 61C), the vault remains at **HIGH** health (630 active notes). Reaching WARNING (<600) requires targeting additional safe categories:

- The gap is ~31 notes
- Candidate areas for a future 61D: stale `04_REPLAY` outputs, legacy `10_REPORTS`, closed `20_SESSION_INTELLIGENCE` outputs
- These require individual operator review before isolation is appropriate

No automated isolation of these categories is authorized by this policy.

---

## Related Policies

- [[SECONDARY_REDUCTION_POLICY]] — 61C lifecycle
- [[SAFE_ISOLATION_TARGETS]] — what is safe
- [[ORPHAN_ISOLATION_POLICY]] — 60J decision memory governance
- [[MEMORY_DEBT_POLICY]] — debt thresholds
