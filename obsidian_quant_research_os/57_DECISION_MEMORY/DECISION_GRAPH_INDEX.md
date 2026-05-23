# Decision Graph Index

phase: 58C
scope: research_only
authority: advisory_only

_Generated: 2026-05-23T11:55:34Z_

## Summary

- Total decision records: 89
- Linked frontiers: 6
- Linked reasoning chains: 4
- Linked synthesis notes: 6
- Linked proposals: 11

## State Breakdown

| State | Count | Classification |
|---|---|---|
| DRAFT | 6 | weak_signal |
| PROPOSED | 1 | pending_review |
| UNDER_REVIEW | 1 | active_attention |
| ACCEPTED | 3 | durable_decision |
| REJECTED | 1 | rejected_path |
| INVALIDATED | 2 | invalidated_reasoning |
| ARCHIVED | 75 | inactive_memory |

## Top Linked Frontiers

- [[FRONTIER_CONTINUITY_GAPS]] — 6 decision(s)
- [[FRONTIER_EV_BLINDNESS]] — 6 decision(s)
- [[FRONTIER_LIFECYCLE_TIMING]] — 6 decision(s)
- [[FRONTIER_OBSERVABILITY]] — 6 decision(s)
- [[GEN-DISCOVERY-DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS]] — 6 decision(s)

## Advisory Notes

- ACCEPTED decisions are advisory context only.
- No ACCEPTED decision promotes truth or authorizes trading.
- REJECTED paths are not automatically suppressed — operator reviews required.
- INVALIDATED decisions provide historical governance context.
- All graph edges are read-only observability, not execution authority.

## Synthesis / Reasoning Integration

- `decision_synthesis_links.json` exposes which decisions reference synthesis notes.
- `decision_reasoning_links.json` exposes which decisions reference reasoning chains.
- These are advisory context only. Neither file changes synthesis or reasoning behavior.
- Callers must NOT use decision state to suppress or promote synthesis candidates.

## Safety

- Runtime behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Runtime repo modified: No
- Truth promoted: No
- Accepted decisions promote truth: No
- Rejected paths auto-suppressed: No
