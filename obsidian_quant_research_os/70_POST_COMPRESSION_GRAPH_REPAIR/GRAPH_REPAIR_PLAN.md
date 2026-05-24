# Graph Repair Plan

## Audit: Phase 60I — 2026-05-24

Advisory plan for repairing decision-memory orphan notes after external compression events.

---

## Purpose

After external compression removes duplicate notes from the vault, previously linked notes may become orphaned. The post-compression graph repair module scans `57_DECISION_MEMORY` for these orphans, classifies them, and proposes advisory repairs.

This is advisory only. No links are created automatically. No notes are moved or deleted.

---

## Orphan Classes

| Class | Condition | Repair Action |
|-------|-----------|---------------|
| `ARCHIVED_STATE` | capture_state = ARCHIVED | Archive folder isolation |
| `DRAFT_STUB` | 0 outlinks, 0 inlinks, content < 200 chars | Fill with content or archive |
| `TRUE_ORPHAN` | 0 outlinks, 0 inlinks, content ≥ 200 chars | Add wikilink or manual review |
| `NEAR_MISS` | outlinks > 0, 0 inlinks | Add inbound reference from synthesis/frontier |
| `ACTIVE_ISOLATED` | inlinks > 0 or outlinks > 0 (not both) | Connect to frontier/entity |

---

## Graph Repair Health Levels

| Orphan Ratio | Health Level | Operator Response |
|---|---|---|
| 0% | NORMAL | No action needed |
| < 10% | NORMAL | Monitor |
| 10–29% | WARNING | Review orphan report within 8h |
| 30–59% | HIGH | Repair within 2h |
| ≥ 60% | CRITICAL | Immediate action — run `--post-compression-graph-status` |

---

## Output Files

All outputs written to `outputs/post_compression_graph_repair/`:

- `post_compression_status.json` — health summary, orphan counts, classification breakdown
- `decision_orphan_report.json` — full classified orphan list (up to 200 entries)
- `graph_repair_plan.json` — priority-sorted advisory action list

---

## CLI Commands

```
python hermes_worker.py --post-compression-graph-status   # Full scan + write outputs
python hermes_worker.py --decision-orphan-report          # Read-only: classified orphans
python hermes_worker.py --graph-repair-plan               # Read-only: repair actions
```

---

## Repair Priority Order

Actions are sorted: HIGH → MEDIUM → LOW.

| Priority | Classes | Action |
|---|---|---|
| HIGH | TRUE_ORPHAN | add_wikilink or manual_review |
| MEDIUM | DRAFT_STUB | fill_or_archive |
| MEDIUM | NEAR_MISS | add_inbound_reference |
| LOW | ARCHIVED_STATE | archive_isolation |
| LOW | ACTIVE_ISOLATED | add_frontier_link or review_connections |

---

## Link Scan Boundary

The graph is built from notes in these folders:
- `57_DECISION_MEMORY` — primary scan target
- `05_ACTIVE_FRONTIERS` — link proposal candidates
- `17_CANONICAL_ENTITIES` — link proposal candidates
- `52_NOVEL_SYNTHESIS` — graph connectivity context
- `53_EMERGENT_FRONTIERS` — graph connectivity context
- `56_QUANT_REASONING_LAYER` — graph connectivity context
- `18_COGNITION_PROPOSALS` — graph connectivity context

---

## Related Policies

- [[DECISION_ORPHAN_POLICY]] — orphan classification definitions
- [[BIDIRECTIONAL_LINK_POLICY]] — link quality standards
- [[COMPRESSION_REVIEW_QUEUE]] — upstream compression guidance
