# Fair Value Estimation

## Summary
The calculated equilibrium price of an asset, stripping away temporary local liquidity imbalances.

## Why It Matters
Forms the baseline reference price for identifying profitable trading opportunities and managing spreads.

## Formula / Model
$$FV_t = P_{mid, t} + f(Imbalance_t)$$ where $f$ is a calibrated adjustment function.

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
- Should fair value be modeled as a discrete state or a continuous probability density?
- How do we scale fair value updates when transaction volume is extremely low?

Governance:
- truth_status: unverified
- confidence: educational
- operator_review: required
