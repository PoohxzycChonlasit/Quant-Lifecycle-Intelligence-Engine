# Session Intelligence Review Policy

## Audit: Phase 61D — 2026-05-25

Per-note classification for `20_SESSION_INTELLIGENCE` candidate notes.

---

## 20_SESSION_INTELLIGENCE — Classification Detail

| Note | Classification | Reason |
|---|---|---|
| `RESEARCH_SESSION_ROUTING` | NEEDS_OPERATOR | 1 active inbound reference — review before isolating |
| `SESSION_END_SUMMARY_EXAMPLE` | NEEDS_OPERATOR | 2 active inbound references — review before isolating |
| `SESSION_START_GUIDANCE_EXAMPLE` | NEEDS_OPERATOR | 1 active inbound reference — review before isolating |
| `SESSION_START_GUIDANCE_MODEL` | NEEDS_OPERATOR | 2 active inbound references — review before isolating |
| `OPERATOR_ATTENTION_ROUTING` | PROTECTED | 5 active inbound links — strongly anchored |
| `SESSION_END_REVIEW_MODEL` | PROTECTED | 4 active inbound links — at protection threshold |

No notes in `20_SESSION_INTELLIGENCE` qualify as SAFE_REVIEW.

---

## Operator Decision Required

All 4 NEEDS_OPERATOR notes contain session governance content (routing logic, example templates, guidance models). Even with 1–2 inbound references, these may encode active operational patterns.

- **`RESEARCH_SESSION_ROUTING`** (1 inbound) — routing document. May still be operationally referenced. Verify referencing note before isolating.
- **`SESSION_END_SUMMARY_EXAMPLE`** (2 inbound) — example template. If used as a live reference for session closes, isolation would break the pattern.
- **`SESSION_START_GUIDANCE_EXAMPLE`** (1 inbound) — example guidance. Verify whether it is actively consulted or is historical scaffolding.
- **`SESSION_START_GUIDANCE_MODEL`** (2 inbound) — model document. High risk of encoding active session-start invariants. Operator should confirm it is superseded by a newer model before isolating.

---

## Protected Notes

- **`OPERATOR_ATTENTION_ROUTING`** — 5 active inbound links. Core operator routing reference. Must not be isolated.
- **`SESSION_END_REVIEW_MODEL`** — 4 active inbound links (exactly at threshold). Core session-end model. Must not be isolated.

---

## Summary: 20_SESSION_INTELLIGENCE Cannot Reduce Active Count Without Operator Risk

All 6 notes in this folder either require operator review (4 notes with live references) or are protected (2 notes at ≥ 4 inbound). There are zero mechanical safe isolations available here.

---

## Related Policies

- [[MANUAL_REVIEW_POLICY]] — Phase 61D classification system
- [[REPLAY_REPORT_ISOLATION_POLICY]] — 04_REPLAY and 10_REPORTS candidates
- [[REAL_COGNITION_PROTECTION]] — protected folders
