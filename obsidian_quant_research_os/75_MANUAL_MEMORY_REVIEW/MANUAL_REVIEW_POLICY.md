# Manual Memory Review Policy

## Audit: Phase 61D — 2026-05-25

Policy governing operator-led review of notes in `04_REPLAY`, `10_REPORTS`, and `20_SESSION_INTELLIGENCE` for potential isolation to reduce active memory debt.

---

## Scope

Phase 61D scans three folders that contain a mix of stale pipeline outputs and live governance documents:

| Folder | Contents |
|---|---|
| `04_REPLAY` | Replay collection artifacts, result indexes, evidence maps |
| `10_REPORTS` | Project status snapshots, periodic reports |
| `20_SESSION_INTELLIGENCE` | Session start/end templates, routing documents |

**Total candidates identified:** 16 notes (as of 2026-05-25)

---

## Classification System

| Label | Criteria | Action |
|---|---|---|
| `SAFE_REVIEW` | 0 active inbound links, no governance/model suffix | Operator may isolate |
| `NEEDS_OPERATOR` | 1–3 active inbound links, OR governance suffix at 0 links | Operator decision required before isolating |
| `PROTECTED` | ≥ 4 active inbound links | Must not be isolated |

**Governance suffixes triggering NEEDS_OPERATOR regardless of link count:**
`_MODEL`, `_ROUTING`, `_REQUIREMENTS`, `_GUIDANCE`, `_TEMPLATE`, `_SCHEMA`, `_STANDARD`, `_POLICY`

**PROTECTED_INBOUND_THRESHOLD = 4** (anchored at ≥ 4 active inbound links)

---

## Isolated-Source Filtering

Inbound link counts exclude links from notes already registered in isolation registries:
- Phase 61B: `outputs/compression_archive_lifecycle/archive_registry.json`
- Phase 61C: `outputs/secondary_memory_debt_reducer/secondary_reduction_registry.json`
- Phase 60J: `outputs/decision_orphan_isolation/isolated_decisions.json`

This prevents already-isolated notes from inflating protection scores.

---

## Health State (2026-05-25)

| Metric | Value |
|---|---|
| Total vault notes | 1,027 |
| Total isolated (61B + 61C + 60J) | 493 |
| Active now | 534 |
| Health tier | WARNING (400–599) |
| Gap to 600 | 0 — already in WARNING |

Projection if SAFE_REVIEW notes isolated: **528 active** (remains WARNING)
Projection if SAFE + NEEDS_OPERATOR isolated: **521 active** (remains WARNING)
Projection if all 16 isolated: **518 active** (remains WARNING)

No isolation in these 3 folders can reach NORMAL (<400).

---

## Advisory-Only Design

Phase 61D is **review and recommendation only**. No notes are moved, deleted, registered, or automatically isolated. No registry exists for this phase. Operator decision is required for every action.

---

## CLI Commands

| Command | Action |
|---|---|
| `--manual-memory-review-status` | Scan 3 folders, classify all notes, write plan + status JSON |
| `--manual-memory-review-plan` | Read-only: display last saved plan with per-note detail |

Outputs written to `outputs/manual_memory_review/` (review_status.json, review_plan.json). No registry file.

---

## Related Policies

- [[REPLAY_REPORT_ISOLATION_POLICY]] — 04_REPLAY and 10_REPORTS candidate detail
- [[SESSION_INTELLIGENCE_REVIEW_POLICY]] — 20_SESSION_INTELLIGENCE candidate detail
- [[REAL_COGNITION_PROTECTION]] — protected folders that are never targets
- [[SECONDARY_REDUCTION_POLICY]] — Phase 61C (predecessor)
- [[MEMORY_DEBT_POLICY]] — debt thresholds
