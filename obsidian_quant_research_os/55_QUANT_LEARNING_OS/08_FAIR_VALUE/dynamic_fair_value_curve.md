# Dynamic Fair Value Curve

## Summary
A parameterized curve adjusting the fair value estimate over time as the contract expiration date nears.

## Why It Matters
Captures the accelerating rate of informational convergence in binary contracts as $T \to 0$.

## Formula / Model
$$FV(t) = P_{base}(t) + g(t) \cdot (P_{event}(t) - P_{base}(t))$$ where $g(t) \to 1$ as $t \to T$.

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
- How do event-driven information shocks affect the curve parameterization?
- What models best represent the non-linear decay of time value in binary contracts?

Governance:
- truth_status: unverified
- confidence: educational
- operator_review: required
