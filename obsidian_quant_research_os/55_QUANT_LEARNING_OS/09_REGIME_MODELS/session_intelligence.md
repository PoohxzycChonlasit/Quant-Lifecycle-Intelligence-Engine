# Session Intelligence

## Summary
Analyzing intraday trading patterns and volume seasonalities based on time-of-day, geographic sessions, and weekly cycles.

## Why It Matters
Adjusts liquidity provisioning to match historical active trading hours, reducing exposure during quiet, low-liquidity zones.

## Formula / Model
Hourly volume seasonality index: $$S_h = \frac{Volume_h}{Volume_{avg}}$$ where $h \in [0, 23]$.

## Linked Concepts
[[Replay]]
[[Inventory]]
[[Lifecycle]]

## Related Frontiers
- [[ENTITY_LIFECYCLE_FRACTURE]]
- [[FRONTIER_LIFECYCLE_TIMING]]
- [[52_NOVEL_SYNTHESIS/NOVEL-SYNTH-ARCHITECTURE_BLINDNESS_CLUSTER-b2151443b13d|Novel Synthesis: ARCHITECTURE_BLINDNESS_CLUSTER]]
- [[52_NOVEL_SYNTHESIS/NOVEL-SYNTH-BLINDNESS_CONTINUITY_DRIFT-8c15e8350b9f|Novel Synthesis: BLINDNESS_CONTINUITY_DRIFT]]
- [[52_NOVEL_SYNTHESIS/NOVEL-SYNTH-BLINDNESS_CONTINUITY_FRACTURE-01a561e2c5a5|Novel Synthesis: BLINDNESS_CONTINUITY_FRACTURE]]
- [[53_EMERGENT_FRONTIERS/EMERGENT-FRONTIER-ARCHITECTURE_BLINDNESS_CLUSTER-b2151443b13d|Emergent Frontier: Novel Synthesis: ARCHITECTURE_BLINDNESS_CLUSTER]]
- [[53_EMERGENT_FRONTIERS/EMERGENT-FRONTIER-BLINDNESS_CONTINUITY_DRIFT-8c15e8350b9f|Emergent Frontier: Novel Synthesis: BLINDNESS_CONTINUITY_DRIFT]]
- [[53_EMERGENT_FRONTIERS/EMERGENT-FRONTIER-BLINDNESS_CONTINUITY_FRACTURE-01a561e2c5a5|Emergent Frontier: Novel Synthesis: BLINDNESS_CONTINUITY_FRACTURE]]
- [[53_GRAPH_INTELLIGENCE/GRAPH_INTELLIGENCE_INDEX|Graph Intelligence Index]]
- [[04_REPLAY/REPLAY_RESULT_INDEX|Replay Result Index]]
- [[05_LIFECYCLE/LIFECYCLE_INTELLIGENCE|Lifecycle Intelligence]]

## Open Questions
- Are prediction market volume distributions primarily correlated with US Eastern Time or UTC?
- How does weekend trading volume behave compared to weekday sessions in political contracts?

Governance:
- truth_status: unverified
- confidence: educational
- operator_review: required
