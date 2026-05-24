# Safe Isolation Targets

## Audit: Phase 61C — 2026-05-24

Documents what categories of notes are safe to isolate in secondary memory reduction, with evidence for each claim.

---

## Safe Target: INGESTION_QUEUE BRIDGE/DISCOVERY Artifacts

**Location:** `50_EXTERNAL_RESEARCH/INGESTION_QUEUE/bridge_syntheses/` and `discovery_candidates/`

**Pattern:** Stem starts with `BRIDGE-` or `DISCOVERY-`

**Why safe:**
1. These are compression executor pipeline outputs placed in the ingestion queue but never promoted to active research
2. External wikilink audit (Phase 61C): the **only** inbound wikilinks to these stems come from files already in `ARCHIVED_DUPLICATES` — themselves already Phase-61B registered
3. No active research note (outside ARCHIVED_DUPLICATES) references them
4. They represent superseded or duplicate synthesis attempts, not novel operator research

**Count:** 127 candidates (73 already covered by Phase 61B cross-dedup; 54 net new)

---

## Safe Target: INTAKE Test Artifacts

**Location:** `50_EXTERNAL_RESEARCH/INGESTION_QUEUE/` (root)

**Pattern:** `INTAKE-*[_-]TEST[_-]*` (case-insensitive)

**Why safe:**
- `INTAKE-BRIDGE_AFTER_TEST-fc65684f1915` — smoke test for bridge intake pipeline
- `INTAKE-MANUAL_TEST_SIGNAL-5cb75459c722` — smoke test for manual signal ingestion
- `INTAKE-MANUAL_URL_TEST-902c6bc5fcd4` — smoke test with example.com URL

All three were created during pipeline testing (2026-05-20), have `source_registry_status: CANDIDATE_SOURCE` and `truth_status: unverified`. None reference real research signals.

**Count:** 3 (all net new from 61C)

---

## Total Safe Candidates

| Type | Total Candidates | Already in 61B | Net New 61C |
|---|---|---|---|
| INGESTION_QUEUE_ARTIFACT | 127 | 73 | 54 |
| INTAKE_TEST_ARTIFACT | 3 | 0 | 3 |
| **Total** | **130** | **73** | **57** |

---

## Evidence for Safety

### Zero active-research wikilinks
Confirmed by scanning all `.md` files outside INGESTION_QUEUE and ARCHIVED_DUPLICATES for wikilinks to any of the 130 candidate stems. Result: 0 matches (only matches were from already-archived ARCHIVED_DUPLICATES notes).

### No operator-authored content
BRIDGE/DISCOVERY notes in INGESTION_QUEUE are fully machine-generated: auto-populated titles, UNKNOWN providers, unverified trust status. INTAKE-TEST notes were manually created for system testing.

---

## Related Policies

- [[SECONDARY_REDUCTION_POLICY]] — overall 61C lifecycle
- [[REAL_COGNITION_PROTECTION]] — what is NOT safe to isolate
