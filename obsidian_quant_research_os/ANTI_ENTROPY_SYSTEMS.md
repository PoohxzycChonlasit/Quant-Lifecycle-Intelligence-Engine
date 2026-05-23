# Anti-Entropy Systems

phase: 59A
scope: research_governance_only
authority: advisory_only

_Last updated: 2026-05-23_

## Purpose

Prevent cognition entropy: unchecked note accumulation, stale frontiers,
zombie proposals, and operator overload from unbounded growth.

## Entropy Sources

| Source | Description | Risk |
|---|---|---|
| Proposal accumulation | GEN-* and DM-* proposals never archived | Operator overload |
| Frontier proliferation | FRONTIER_* notes created but never resolved | Signal dilution |
| Stale synthesis | NOVEL-SYNTH notes with no downstream decision | Memory drift |
| Contradiction backlog | Contradictions logged but never addressed | Governance fracture |
| Inactive reasoning chains | QR-* notes not linked to any decision | Dead weight |
| Session cognition drift | Session notes that never reach a frontier | Entropy accumulation |

## Anti-Entropy Triggers

| Metric | Warn Threshold | Action |
|---|---|---|
| memory_pressure | >300 notes | Flag for archival review |
| memory_pressure | >600 notes | Operator archival required |
| stale_memory | >40% COLD/ARCHIVED | Review cold folders for pruning |
| frontier_pressure | >7 active frontiers | Review weakest frontier for closure |
| operator_load | >3 PROPOSED/UNDER_REVIEW | No new proposals until queue clears |
| contradiction_load | >8 open contradictions | Contradiction triage required |

## Anti-Entropy Rules

1. **No new frontiers** when frontier_pressure = CRITICAL.
2. **No new proposals** when operator_load = CRITICAL.
3. **Archive synthetic test records** after each test suite run (automated).
4. **Archive COLD decisions** when operator attention = 0 and age > 90 days.
5. **ARCHIVED tier** is permanent — no promotion back to ACTIVE.
6. **Contradiction resolution** precedes new synthesis on same frontier axis.

## Archival Policy

- DRAFT/PROPOSED/UNDER_REVIEW decisions: archived after 90 days of no operator action.
- ACCEPTED decisions: archived when superseded by a newer decision on same topic.
- Synthetic test artifacts: archived immediately after each test validation run.
- GEN-* proposals: archived when linked decision is ACCEPTED or REJECTED.

## Safety

- Runtime behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Truth promoted: No
