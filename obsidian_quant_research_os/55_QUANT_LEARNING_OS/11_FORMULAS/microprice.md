# Microprice (Formula)

## Summary
Mathematical definition and weighting structures for calculating the microprice of an order book.

## Why It Matters
Standardizes the mid-price adjustments used across all pricing models.

## Formula / Model
$$P_{micro} = \frac{Q_b P_a + Q_a P_b}{Q_b + Q_a}$$ where $P_b, P_a$ are best bid and ask prices, and $Q_b, Q_a$ are their respective quantities.

## Linked Concepts
[[Replay]]
[[Inventory]]
[[Lifecycle]]

## Related Frontiers
- [[ENTITY_OBSERVABILITY_GAP]]
- [[FRONTIER_OBSERVABILITY]]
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
- Is the microprice an unbiased estimator of transaction prices in the next 100 milliseconds?
- What is the mathematical relation between OBI and microprice?

Governance:
- truth_status: unverified
- confidence: educational
- operator_review: required
