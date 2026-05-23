# Research Attention Engine

phase: 59A
scope: research_governance_only
authority: advisory_only

_Last updated: 2026-05-23_

## Purpose

Controls cognition growth before scaling cognition.
Prevents operator overload by modeling attention as a finite resource.

## Attention Tiers

| Tier | Definition | Age Window | Action |
|---|---|---|---|
| ACTIVE | Being worked on right now | Last 24 hours | Protect — do not archive |
| HOT | Recent work, top of queue | Last 7 days | Monitor — next operator focus |
| WARM | Moderate activity | Last 30 days | Review — assess for promotion or cold |
| COLD | Low recent activity | Last 90 days | Prune — candidate for archival |
| ARCHIVED | Terminal state | >90 days | Ignore — no active attention |

## Tracked Metrics

| Metric | Description | Threshold |
|---|---|---|
| attention_budget | Remaining capacity in HOT+ACTIVE tiers | max_hot_folders=15 |
| memory_pressure | Total vault notes vs capacity | warn=300, critical=600 |
| frontier_pressure | Active frontier count vs capacity | capacity=10 |
| operator_load | PROPOSED+UNDER_REVIEW decisions | warn=3, critical=8 |
| stale_memory | COLD+ARCHIVED notes as % of total | warn=40%, critical=70% |
| contradiction_load | Open contradictions | capacity=15 |

## Tier Assignment Rules

1. Tier is assigned per vault folder based on most-recent note modification time.
2. Tier is advisory — it does not block writes or reads.
3. ARCHIVED tier does not mean files are deleted.
4. Tier promotes up (COLD → WARM) when new notes are written to the folder.

## Budget Rules

- Max ACTIVE folders: 5 (operator can directly focus on ≤5 areas simultaneously)
- Max HOT folders: 15 (total "on radar" folders)
- Budget exhaustion is a WARNING signal, not a hard block

## Output Files

| File | Description |
|---|---|
| outputs/governance/attention_status.json | Full tier + pressure snapshot |
| outputs/governance/attention_budget.json | Budget breakdown by tier |
| outputs/governance/memory_pressure.json | Pressure metrics |

## Safety

- Runtime behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Truth promoted: No
