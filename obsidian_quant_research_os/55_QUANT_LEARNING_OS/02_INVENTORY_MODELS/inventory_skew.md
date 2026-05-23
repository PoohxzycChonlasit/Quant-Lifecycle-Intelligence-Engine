# Inventory Skew

## Summary
The deliberate shift of bid and ask spreads away from the mid-price to encourage trades that reduce inventory variance.

## Why It Matters
Protects capital by making inventory-reducing trades cheaper and inventory-increasing trades more expensive to counterparties.

## Formula / Model
$$\delta^a = R - s + \frac{1}{\gamma}\ln\left(1 + \frac{\gamma}{\kappa}\right)$$
$$\delta^b = s - R + \frac{1}{\gamma}\ln\left(1 + \frac{\gamma}{\kappa}\right)$$

## Linked Concepts
[[Replay]]
[[Inventory]]
[[Lifecycle]]

## Related Frontiers
- [[ENTITY_CONTRADICTION_PRESSURE]]
- [[FRONTIER_CONTRADICTION_PRESSURE]]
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
- Under what conditions does inventory skew fail to induce mean reversion (e.g., trend regimes)?
- What is the optimal asymmetry ratio for one-sided prediction contracts?

Governance:
- truth_status: unverified
- confidence: educational
- operator_review: required
