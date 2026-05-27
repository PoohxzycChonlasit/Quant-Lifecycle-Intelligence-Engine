# Obsidian Dashboard Audit

## Scope

Read-only dashboard structure audit. No vault dashboard, index, review note, runtime repo, replay, archive, or cleanup action was modified.

## Current Dashboard Inventory

| dashboard surface | location | role | status |
|---|---|---|---|
| Operator dashboard | `00_DASHBOARD/OPERATOR_DASHBOARD.md` | Human entry point | Exists, older starter posture |
| Research state dashboard | `00_DASHBOARD/RESEARCH_STATE.md` | Current research state | Exists |
| Memory health | `00_DASHBOARD/MEMORY_HEALTH.md` | Memory status | Exists |
| Active blockers | `00_DASHBOARD/ACTIVE_BLOCKERS.md` | Operator blocker surface | Exists |
| Master OS index | `90_MASTER_INDEX/MASTER_QUANT_OS_INDEX.md` | Vault navigation | Exists |
| Compact state | `90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md` | Compact state summary | Exists |
| Contradiction dashboard policy | `80_CONTRADICTION_DASHBOARD/` | Contradiction dashboard model | Exists |
| SESSION_EDGE dashboard policy | `85_SESSION_EDGE_DASHBOARD/` | Session edge dashboard model | Exists |
| Executable dashboard policy | `90_EXECUTABLE_DASHBOARD/` | Executable cognition dashboard model | Exists |
| Executable farming dashboard policy | `95_EXECUTABLE_FARMING_DASHBOARD/` | Evidence farming dashboard model | Exists |
| Governance summaries | `66_GOVERNANCE_CONSOLIDATION/` | Action/pressure/queue summaries | Exists |
| Evidence promotion dashboard | `11_EVIDENCE_PROMOTION/evidence_promotion_dashboard.md` | Promotion review surface | Exists |
| Replay approval dashboard | `09_OPERATOR/REPLAY_APPROVAL_DASHBOARD.md` | Replay approval surface | Exists |
| Microstructure harvest dashboard | `06_MICROSTRUCTURE/opening_scan_harvest_dashboard.md` | Microstructure review surface | Exists |

## Missing Dashboards

| missing dashboard | reason |
|---|---|
| memory dashboard | Memory notes exist across cognition, decision, contradiction, decay, debt, and archive folders. |
| review dashboard | Review queues are spread across contradiction, SESSION_EDGE, executable, and operator folders. |
| frontier dashboard | Frontier folders exist, but no unified frontier readiness/pressure dashboard is present. |
| governance dashboard | Governance surfaces are scattered across consolidation, ingestion, contradiction, and executable folders. |
| runtime mapping dashboard | Phase64/67 source authority docs sit outside Obsidian dashboard topology. |
| archive/isolation dashboard | High-density archive and compression folders need a dashboard before any cleanup. |
| external research dashboard | External ingestion is high-density and needs active vs queued vs archived visibility. |

## Duplicate Dashboards

| duplicate theme | current surfaces | risk |
|---|---|---|
| operator state | `00_DASHBOARD`, `09_OPERATOR`, `66_GOVERNANCE_CONSOLIDATION` | Operator action can fragment. |
| executable state | `90_EXECUTABLE_DASHBOARD`, `95_EXECUTABLE_FARMING_DASHBOARD`, PH86-PH96 indexes | Executable truth state can be split across phase folders. |
| contradiction review | `76_CONTRADICTION_MEMORY`, `78_CONTRADICTION_REVIEW_QUEUE`, `80_CONTRADICTION_DASHBOARD`, `82_SESSION_EDGE_REVIEW` | Contradiction state can drift from review state. |
| promotion/governance | `11_EVIDENCE_PROMOTION`, `66_GOVERNANCE_CONSOLIDATION`, `81_CONTRADICTION_GOVERNANCE_ROUTER`, `87_EXECUTABLE_APPROVAL_GATE` | Promotion blockers may be duplicated by domain. |

## Phase-Scattered Dashboards

Dashboard concepts are currently tied to phase-numbered folders:

- `80_CONTRADICTION_DASHBOARD`
- `85_SESSION_EDGE_DASHBOARD`
- `90_EXECUTABLE_DASHBOARD`
- `95_EXECUTABLE_FARMING_DASHBOARD`

This preserves provenance but makes discovery harder unless a central dashboard topology points to each domain surface.

## Dashboard Ownership Map

| owner domain | current dashboard surface | owner responsibility |
|---|---|---|
| master navigation | `90_MASTER_INDEX` | Vault-wide navigation and state references |
| operator | `00_DASHBOARD`, `09_OPERATOR` | Immediate operator action and approval surfaces |
| contradiction | `80_CONTRADICTION_DASHBOARD` | Contradiction counts, states, review queues |
| SESSION_EDGE | `85_SESSION_EDGE_DASHBOARD` | SESSION_EDGE contradiction review readiness |
| executable cognition | `90_EXECUTABLE_DASHBOARD` | Executable truth, blockers, operator review |
| executable farming | `95_EXECUTABLE_FARMING_DASHBOARD` | Farming state, pressure, readiness |
| governance | `66_GOVERNANCE_CONSOLIDATION` | Action center, pressure, queue summaries |
| evidence promotion | `11_EVIDENCE_PROMOTION` | Promotion maturity and approval constraints |

## Audit Conclusion

The dashboard layer exists but is not normalized. The safe next step is a planning-only dashboard topology, then a future additive dashboard hub, not a migration.

## Safety

Planning only. No modifications outside `docs/cleanup`.
