# Decision Orphan Policy

## Audit: Phase 60I — 2026-05-24

Policy governing the identification, classification, and handling of orphaned decision-memory notes.

---

## Definition of a Decision Orphan

A decision-memory note in `57_DECISION_MEMORY` is an **orphan** when it lacks adequate connections in the knowledge graph:

- **No inlinks** — no other note links to it (invisible from the graph)
- **No outlinks** — it does not link to any frontier, entity, or synthesis note

Notes with both inlinks AND outlinks are considered connected and are excluded from orphan scanning.

---

## Classification Rules

The scanner applies these rules in order:

1. **ARCHIVED_STATE** — `capture_state == "ARCHIVED"` in `decision_capture_map.json`
   - Reason: already marked for archival
   - Action: isolate to archive folder (operator action, not automatic)

2. **DRAFT_STUB** — 0 outlinks, 0 inlinks, content length < 200 chars
   - Reason: placeholder note with no meaningful content
   - Action: fill with substantive content or archive

3. **TRUE_ORPHAN** — 0 outlinks, 0 inlinks, content length ≥ 200 chars
   - Reason: substantive note but completely disconnected
   - Action: add wikilink to frontier/entity, or flag for manual review

4. **NEAR_MISS** — outlinks > 0, inlinks == 0
   - Reason: note references other topics but nothing references it
   - Action: add an inbound reference from a synthesis or frontier note

5. **ACTIVE_ISOLATED** — has links in one direction but not both
   - Reason: partially connected; missing governance anchor
   - Action: connect to frontier or entity; review connections

---

## Content Length Threshold

`DRAFT_STUB_MAX_CHARS = 200`

Notes under 200 characters are considered stubs and classified separately from true orphans. This threshold prevents empty placeholder notes from being treated as substantive disconnected research.

---

## Capture State Source

The capture state for each note is loaded from:
```
outputs/decision_memory/decision_capture_map.json
```

The map stores `state` per note path. Valid states: `DRAFT`, `ACTIVE`, `ARCHIVED`, `PENDING`.

If a note is not present in the capture map, its state is treated as `UNKNOWN` (not ARCHIVED).

---

## What This Policy Does NOT Do

- It does NOT delete orphaned notes
- It does NOT move notes to archive folders automatically
- It does NOT add wikilinks to note content automatically
- It does NOT modify `decision_capture_map.json`
- It does NOT merge or split notes

All repairs must be applied manually by the operator after reviewing the advisory output.

---

## Operator Response

When orphan health is WARNING or above:

1. Run `--decision-orphan-report` to review classified orphans
2. Run `--graph-repair-plan` to see priority-sorted actions
3. For `TRUE_ORPHAN` notes with proposed links: review proposed `[[targets]]` and add manually
4. For `NEAR_MISS` notes: identify an appropriate synthesis or frontier note and add a reference
5. For `DRAFT_STUB` notes: either fill the note or archive it
6. Re-run `--post-compression-graph-status` after repairs to update health

---

## Related Policies

- [[GRAPH_REPAIR_PLAN]] — repair actions and priority order
- [[BIDIRECTIONAL_LINK_POLICY]] — link quality standards
- [[COMPRESSION_REVIEW_QUEUE]] — compression workflow
