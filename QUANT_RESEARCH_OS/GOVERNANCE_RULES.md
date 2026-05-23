# Governance Rules

**Authority:** Research governance only. No runtime authority.  
**Parent:** [[RESEARCH_OS_TOPOLOGY]]  
**Created:** 2026-05-23

---

## Why this document exists

The Quant platform spans four layers (runtime, replay intelligence, research OS, cognition). Without explicit governance, AI-assisted research **collapses into a note vault**: duplicate entities, silent truth promotion, and runtime bleed.

This document states **who may decide what** and **what is forbidden everywhere** in the cognition workspace.

---

## Authority model

| Layer | Location | Authority |
|-------|----------|-----------|
| 1 — Runtime Engine | `Polymarket-Adaptive-Quant-Engine-v.1` | Execution, paper/live paths — **out of scope** for Research OS agents |
| 2 — Research OS | `obsidian_quant_research_os` + `QUANT_RESEARCH_OS` | Evidence, topology, memory, contradiction — **this layer** |
| 3 — Hermes Cognition | `hermes_research_worker` | Advisory synthesis, proposals, graph links — **no truth authority** |
| 4 — Operator Review | Human | Durable decisions, promotion gates, retirement |

```text
Runtime → evidence (one way)
Research → interpretation (bounded)
Hermes → synthesis (bounded)
Operator → governance (final for durable decisions)
```

**No upward authority:** research outputs must not authorize runtime changes.

---

## Absolute prohibitions

Agents and governance architects must **never**:

1. Mutate runtime, execution, wallet, risk, strategy, or replay **code** in the protected repo
2. Place, simulate-autonomously, or configure live/paper trading behavior
3. Promote hypotheses, weak signals, or session pockets to **facts** without operator + evidence gates
4. Treat Decision Memory `ACCEPTED` as trading authorization
5. Run autonomous full-vault rewrite or bulk note generation without operator scope
6. Read or expose secrets (`.env`, keys, credentials)
7. Create feedback loops (writing research conclusions into runtime-read paths)
8. Delete canonical lineage (use `RETIRED` + `ARCHIVE_LAYER` instead)
9. Mint canonical entities beyond capacity without displacement plan
10. Redefine topology in scattered notes while `RESEARCH_OS_TOPOLOGY.md` drifts

See also `GOVERNANCE/SAFETY_GOVERNANCE.md` (Phase 3 layer rules).

---

## Epistemic rules

| Label | Meaning | May govern research behavior? |
|-------|---------|-------------------------------|
| `NEEDS_EVIDENCE` | Claim stated, support missing | No |
| `WEAK_SIGNAL` | Observed pattern, not validated | No |
| `REPLAY_VALIDATED` | Claim backed by reviewed replay summary | Advisory only |
| `FACT_CANDIDATE` | Ready for operator fact review | No until operator |
| `FACT` | Operator-approved vault fact | Yes, in vault only |
| `ACCEPTED` decision | Operator-approved durable decision | Yes, research governance only |

**Session entity `STABLE`** is not `FACT`. It is pocket-evidence maturity only.

---

## Change control

| Change type | First edit |
|-------------|------------|
| Entity cap, pressure, layers | `RESEARCH_OS_TOPOLOGY.md` |
| Growth limits, debt thresholds | `MEMORY_GROWTH_POLICY.md` |
| Entity promote/retire rules | `ENTITY_GOVERNANCE.md` |
| Contra workflow | `CONTRADICTION_POLICY.md` |
| Frontier caps | `FRONTIER_TOPOLOGY.md` |
| Decision states | `DECISION_MEMORY_ARCHITECTURE.md` + vault `DECISION_LIFECYCLE.md` |
| Hermes boundaries | `COGNITION_LAYER_POLICY.md` |
| Entropy controls | `ANTI_ENTROPY_SYSTEMS.md` |

Then align: `RESEARCH_STATE.md`, `17_CANONICAL_ENTITIES/`, `RESEARCH_TASK_QUEUE.md`.

---

## Workspace roots

```text
CANONICAL_COGNITION_ROOT = C:\quant\Quant-Lifecycle-Intelligence-Engine
PROTECTED_RUNTIME_ROOT   = C:\quant\Polymarket-Adaptive-Quant-Engine-v.1
```

Open Cursor at cognition root, not `C:\quant` container, unless auditing legacy drift.

---

## Operator supremacy

When governance docs conflict with an AI summary:

1. Operator instruction (task-scoped) wins for **execution of that task**
2. `QUANT_RESEARCH_OS/` topology wins for **structural truth**
3. Sealed discovery artifacts win for **historical inventory only**

Operator cannot override absolute prohibitions (runtime mutation, secret access) via chat alone—requires explicit scoped authorization documented in task record.

---

## Revision policy

- Version significant changes in document header or `QUANT_RESEARCH_OS/PHASE_*_REPORT.md` if batch-delivered
- Never silently weaken anti-explosion caps without operator acknowledgment
