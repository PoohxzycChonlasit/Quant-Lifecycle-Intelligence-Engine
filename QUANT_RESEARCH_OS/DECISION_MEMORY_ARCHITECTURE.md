# Decision Memory Architecture

**Authority:** Research governance only.  
**Parent:** [[GOVERNANCE_RULES]] · [[ENTITY_GOVERNANCE]]  
**Created:** 2026-05-23

---

## Why this document exists

**Decision Memory** is durable operator-reviewed research governance—not a fact store, not runtime config, not agent long-term memory.

It bridges: observation → synthesis (Hermes) → **operator choice** → future research behavior.

---

## Vault location

```text
obsidian_quant_research_os/57_DECISION_MEMORY/
├── CAPTURED_PROPOSALS/    # DRAFT, PROPOSED, UNDER_REVIEW
├── ACCEPTED/              # operator accepted (research governance only)
├── REJECTED/
├── INVALIDATED/
├── ARCHIVED/
├── OPERATOR_DECISIONS/
└── DECISION_LIFECYCLE.md  # state machine (vault authority for transitions)
```

Hermes modules (`decision_memory_capture`, `decision_memory_graph`) **capture and link**—they do not auto-accept.

---

## State machine (summary)

```text
DRAFT → PROPOSED → UNDER_REVIEW → ACCEPTED | REJECTED | INVALIDATED | ARCHIVED
```

Terminal: `REJECTED`, `INVALIDATED`, `ARCHIVED` (may consolidate to `ARCHIVED`).

Only `move_decision_state()` (or operator-equivalent) may transition—see vault `DECISION_LIFECYCLE.md`.

| State | Governs trading? | Governs research? |
|-------|------------------|-------------------|
| `DRAFT` | No | No |
| `ACCEPTED` | **No** | Yes (advisory research discipline) |
| `INVALIDATED` | No | Retired reasoning |

---

## Record shape (required fields)

```yaml
decision_id: DM-2026-05-23-001
state: PROPOSED
canonical_entities: [SESSION_16H, FRONTIER_OBSERVABILITY]
evidence_paths:
  - obsidian_quant_research_os/06_MICROSTRUCTURE/session_survival_ranking.md
confidence: low | medium | high
uncertainty_notes: <explicit gaps>
replay_hook_targets: []   # required before ACCEPTED if entity-tagged
operator_review_required: true
lineage:
  predecessor_decisions: []
  related_contradictions: []
```

**Machine fields** use `canonical_id` only—never prose hour names alone.

---

## Decision graph intelligence

`DECISION_GRAPH_INDEX.md` links:

- Decisions ↔ `FRONTIER_*`
- Decisions ↔ `SESSION_*`
- Decisions ↔ bridge syntheses

Rules:

- Append to graph index on state change, do not fork duplicate index files
- Invalidated decisions remain in graph with `INVALIDATED` label (lineage)

---

## Relationship to entity governance

| Entity event | Decision Memory action |
|--------------|------------------------|
| `SESSION_*` → `RETIRED` | Optional `ARCHIVED` decision documenting reason |
| `CONTRA_WIN` | `INVALIDATED` or `REJECTED` on conflicting proposal |
| `STABLE` entity | **Does not** auto-create `ACCEPTED` decision |
| Operator accepts session frame | Explicit `ACCEPTED` with evidence links |

---

## Relationship to promotion

```text
Proposal ≠ Promotion
ACCEPTED decision ≠ FACT
ACCEPTED decision ≠ runtime authorization
```

Vault `FACTS.md` promotion follows `COGNITION/EVIDENCE_PROMOTION_RULES.md`—separate path.

---

## gBrain and shared memory

From `shared_ai_bootstrap/GBRAIN_ARCHITECTURE.md`:

```text
Research → shared memory categories → agent context → operator decisions → future guidance
```

Decision Memory is the **operator decisions** sink. gBrain categories remain advisory until operator populates them under scope.

---

## Safety

- No autonomous move to `ACCEPTED`
- No broad vault rewrite on capture
- No trading, replay-code, or runtime repo mutation
- Capture burst increases `MEMORY_DEBT` until replay hooks attached

---

## Scaling risks

| Risk | Mitigation |
|------|------------|
| Proposal pile-up | `PROPOSAL_STATUS_MATRIX.md`; operator queue |
| ACCEPTED without evidence | Block transition without `replay_hook_targets` or explicit waiver note |
| Decision ↔ entity drift | `canonical_entities` required field |
| Graph noise | Link only on state change |

---

## Related

- `obsidian_quant_research_os/57_DECISION_MEMORY/README.md`
- [[CONTRADICTION_POLICY]]
- [[COGNITION_LAYER_POLICY]]
