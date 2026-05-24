# Real Decision Protection

## Audit: Phase 60J — 2026-05-24

Policy protecting genuine operator decisions from isolation and ensuring they remain connected in the active knowledge graph.

---

## What is a Real Decision?

A real decision is a decision-memory note that represents an actual operator judgment about research direction, system behavior, or strategic posture. Real decisions:

- Were created by the operator (not by automated test scaffolding)
- Contain substantive reasoning, not test fixtures
- May need link repair or context enrichment — but should NOT be isolated

---

## Protection Criteria

A decision-memory orphan is **protected** (never isolated) if it meets all of the following:

1. `classification` is NOT `ARCHIVED_STATE` or `DRAFT_STUB`
2. `capture_state` is NOT `ARCHIVED`
3. The stem does NOT match any test/smoke/synthetic pattern

If any eligibility condition is met, isolation is allowed. Otherwise, protection applies.

---

## Known Protected Decisions (as of Phase 60J)

From Phase 60I live scan, the following NEAR_MISS notes are protected real decisions:

| Stem | Classification | Protection |
|---|---|---|
| `DM-20260523-234B_Quant_Reasoning_Layer_Adoption` | NEAR_MISS | REAL_DECISION |
| `DM-20260523-4D79_gBrain_Shared_Memory_Architecture` | NEAR_MISS | REAL_DECISION |
| `DM-20260523-5674_Quant_Learning_OS_Adoption` | NEAR_MISS | REAL_DECISION |
| `DM-20260523-DF6D_Autonomous_Truth_Promotion_Rejected` | NEAR_MISS | REAL_DECISION |

These notes have outlinks but no inlinks — they are NEAR_MISS, not isolated. The repair action for these is `add_inbound_reference` from a synthesis or frontier note.

---

## Protection Is Not Bypass

A protected decision is still an orphan in graph terms — it still appears in the orphan report, still has a repair action, and still contributes to graph pressure.

Protection means: isolation cannot be applied to it automatically. The operator must address graph health for protected decisions through link repair (per [[GRAPH_REPAIR_PLAN]]) rather than isolation.

---

## Override Protocol

If the operator determines that a protected decision should be isolated (e.g., the decision was invalidated and archived outside the system), the operator may:

1. Manually add the stem to `isolated_decisions.json` with `isolation_reason: OPERATOR_OVERRIDE`
2. Document the reason in operator notes
3. Re-run `--decision-orphan-isolation-dry-run` to confirm the updated state

This is an operator-level action. The automated isolation pipeline will never override protection.

---

## Audit Trail Guarantee

The isolation pipeline provides these audit guarantees for real decisions:

- Protected stems appear in `isolation_plan.json` under `"protected"` list
- Each protected entry carries `"protection_reason": "REAL_DECISION"`
- Protected stems are never written to `isolated_decisions.json` by automation
- Re-running the pipeline does not change protection status

---

## Related Policies

- [[ORPHAN_ISOLATION_POLICY]] — eligibility rules and registry
- [[ARCHIVED_DECISION_GRAPH_POLICY]] — how archived notes are handled
- [[DECISION_ORPHAN_POLICY]] — Phase 60I orphan classification
- [[BIDIRECTIONAL_LINK_POLICY]] — how to repair real decision orphans
