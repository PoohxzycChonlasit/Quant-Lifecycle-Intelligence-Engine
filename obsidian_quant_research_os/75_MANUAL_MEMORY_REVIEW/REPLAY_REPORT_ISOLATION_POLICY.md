# Replay & Report Isolation Policy

## Audit: Phase 61D — 2026-05-25

Per-note classification for `04_REPLAY` and `10_REPORTS` candidate notes.

---

## 04_REPLAY — Classification Detail

| Note | Classification | Reason |
|---|---|---|
| `REPLAY_COLLECTION_CHECKLIST` | SAFE_REVIEW | 0 active inbound links, no governance suffix |
| `REPLAY_COMMAND_PLAN` | SAFE_REVIEW | 0 active inbound links, no governance suffix |
| `REPLAY_EVIDENCE_MAP` | SAFE_REVIEW | 0 active inbound links, no governance suffix |
| `REPLAY_RESULT_INDEX` | SAFE_REVIEW | 0 active inbound links, no governance suffix |
| `REPLAY_RESULT_INTAKE` | SAFE_REVIEW | 0 active inbound links, no governance suffix |
| `REPLAY_SOURCE_INDEX` | SAFE_REVIEW | 0 active inbound links, no governance suffix |
| `REPLAY_EVIDENCE_CLASSIFICATION` | NEEDS_OPERATOR | 2 active inbound references — review before isolating |
| `WEAK_SIGNAL_REPLAY_REQUIREMENTS` | NEEDS_OPERATOR | Governance template suffix — operator review required |
| `REPLAY_INTELLIGENCE_SUMMARY` | PROTECTED | 20 active inbound links — strongly anchored |

### Safe Isolation Candidates (04_REPLAY)

These 6 notes have **zero active inbound links** and are not governance templates:

- `REPLAY_COLLECTION_CHECKLIST` — collection checklist artifact
- `REPLAY_COMMAND_PLAN` — replay execution plan
- `REPLAY_EVIDENCE_MAP` — evidence mapping output
- `REPLAY_RESULT_INDEX` — result index artifact
- `REPLAY_RESULT_INTAKE` — intake intake record
- `REPLAY_SOURCE_INDEX` — source index

All are machine-generated replay pipeline outputs with no active cross-references. Operator may isolate.

### Operator Decision Required (04_REPLAY)

- **`REPLAY_EVIDENCE_CLASSIFICATION`** (2 inbound) — verify the 2 referencing notes before isolating. If they can be updated to remove the wikilink, isolation becomes safe.
- **`WEAK_SIGNAL_REPLAY_REQUIREMENTS`** (governance suffix) — contains replay methodology requirements. Even with 0 inbound links, a requirements document may encode active research constraints. Operator must verify it is superseded before isolating.

### Protected (04_REPLAY)

- **`REPLAY_INTELLIGENCE_SUMMARY`** — 20 active inbound links. Core reference document. Must not be isolated.

---

## 10_REPORTS — Classification Detail

| Note | Classification | Reason |
|---|---|---|
| `PROJECT_STATUS_SNAPSHOT_2026-05-19` | NEEDS_OPERATOR | 1 active inbound reference — review before isolating |

### Operator Decision Required (10_REPORTS)

- **`PROJECT_STATUS_SNAPSHOT_2026-05-19`** (1 inbound) — status snapshot from 2026-05-19. Likely stale, but 1 note references it. Operator should verify whether that reference is still active before isolating.

---

## Related Policies

- [[MANUAL_REVIEW_POLICY]] — Phase 61D classification system
- [[SESSION_INTELLIGENCE_REVIEW_POLICY]] — 20_SESSION_INTELLIGENCE candidates
- [[REAL_COGNITION_PROTECTION]] — what is never a target
