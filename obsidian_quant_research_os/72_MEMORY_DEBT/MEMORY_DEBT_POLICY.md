# Memory Debt Policy

## Audit: Phase 61A — 2026-05-24

Policy governing the identification, classification, and monitoring of vault memory debt.

---

## Definition of Memory Debt

**Memory debt** is the total volume of vault notes beyond what is required for active research governance. Notes that are historical, redundant, archived-in-place, or never referenced accumulate as debt and drive ENTITY_MEMORY_DEBT pressure toward CRITICAL.

Debt is measured as total vault note count. Thresholds:

| Level | Total Notes | State |
|-------|-------------|-------|
| Below limit | < 400 | NORMAL |
| Approaching | 400–599 | WARNING |
| Exceeded | 600–799 | HIGH |
| Critical | ≥ 800 | CRITICAL |

As of Phase 61A: **935 notes → CRITICAL**.

---

## Debt Tier Classification

Each vault folder is classified by note count:

| Tier | Condition | Meaning |
|------|-----------|---------|
| `ACTIVE` | Folder in governance allowlist | Always in use — not a debt target |
| `HOT` | ≥ 50 notes | Primary debt contributors |
| `WARM` | 10–49 notes | Moderate contributors |
| `COLD` | < 10 notes | Low individual impact |

### ALWAYS_ACTIVE folders (never debt targets):
```
05_ACTIVE_FRONTIERS, 17_CANONICAL_ENTITIES, 18_COGNITION_PROPOSALS,
57_DECISION_MEMORY, 09_OPERATOR, 00_DASHBOARD, 90_MASTER_INDEX,
12_CONTRADICTIONS, 11_EVIDENCE_PROMOTION
```

---

## Debt Concentration

As of Phase 61A, debt is highly concentrated:
- **Top 3 HOT folders hold 53.4% of all notes**
- `69_COMPRESSION_EXECUTOR`: 340 notes (36.4%)
- `50_EXTERNAL_RESEARCH`: 105 notes (11.2%)
- `55_QUANT_LEARNING_OS`: 54 notes (5.8%)

Reducing these three folders alone would drop the vault from CRITICAL to below WARNING.

---

## Health Impact Assessment

Reducing debt by folder:

| Folder | Notes | Removal Impact |
|---|---|---|
| 69_COMPRESSION_EXECUTOR (archive/compress) | 340 | CRITICAL → NORMAL (595 remaining) |
| 50_EXTERNAL_RESEARCH (prune 70%) | ~74 | Additional 74 note reduction |

Compression of `69_COMPRESSION_EXECUTOR` alone would resolve the CRITICAL state.

---

## Advisory Only

This policy does not authorize:
- Automated file moves
- Automated note deletion
- Automated archiving

All reductions are operator actions following the advisory recommendations in [[ARCHIVE_RECOMMENDATION_POLICY]].

---

## Related Policies

- [[HOT_FOLDER_POLICY]] — rules for HOT folder handling
- [[ARCHIVE_RECOMMENDATION_POLICY]] — how archive candidates are selected
