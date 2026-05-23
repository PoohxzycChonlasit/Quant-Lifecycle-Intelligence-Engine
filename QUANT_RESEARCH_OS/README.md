# QUANT_RESEARCH_OS — Governance and Doctrine Layer

**Phase 3 — Governance Layer** · **Research Governance OS stack: 2026-05-23**  
**Created:** 2026-05-18  
**Authority Level:** Research governance only. No runtime authority.

---

## Purpose

QUANT_RESEARCH_OS is the governance, doctrine, and safety layer for all AI agents operating within the Quant Lifecycle Intelligence Engine workspace. It defines the rules, boundaries, and cognitive protocols that govern how research is conducted, how evidence is managed, and how agents must behave.

This layer has **no runtime authority**. It cannot modify trading behavior, execute orders, handle wallets, or influence live execution in any way. It is a document layer, not an execution layer.

This layer is a **governed cognition system**, not a note vault. Structural truth lives here before scattered Obsidian rules.

**Governance architect entry:** [[SKILL]] → [[RESEARCH_OS_TOPOLOGY]] → domain policy for the task.

**Topology source of truth:** [[RESEARCH_OS_TOPOLOGY]] — update first; then align `RESEARCH_STATE`, `17_CANONICAL_ENTITIES`, and `RESEARCH_TASK_QUEUE`.

### Research Governance OS document stack (2026-05-23)

| Document | Role |
|----------|------|
| [[SKILL]] | Cursor identity, philosophy, boundaries |
| [[RESEARCH_OS_TOPOLOGY]] | Entities, layers, capacity, debt, pressure, lineage, baseline |
| [[GOVERNANCE_RULES]] | Authority model and prohibitions |
| [[MEMORY_GROWTH_POLICY]] | Sustainable memory expansion |
| [[ENTITY_GOVERNANCE]] | Canonical entities, promotion, retirement |
| [[CONTRADICTION_POLICY]] | Conflict visibility and resolution |
| [[FRONTIER_TOPOLOGY]] | Frontier caps and graph discipline |
| [[DECISION_MEMORY_ARCHITECTURE]] | Durable decisions and Hermes capture |
| [[COGNITION_LAYER_POLICY]] | Hermes / synthesis boundaries |
| [[ANTI_ENTROPY_SYSTEMS]] | Entropy enemies and control map |

Core doctrine:

| Principle | Meaning |
|-----------|---------|
| Research-first | Understand before acting. No action without evidence. |
| Replay-first | Historical data drives conclusions. Live signals inform, not direct. |
| Evidence-first | Claims require evidence. Hypotheses are not facts. |
| Paper-first | Paper mode is the safe default. Live mode requires explicit approval. |

---

## Scope

This layer governs:
- AI agent behavior and execution constraints within the research workspace
- Evidence promotion, knowledge base integrity, and semantic linking rules
- Operator workflow, approval gates, and human-in-the-loop requirements
- Research state management and market memory rules

This layer explicitly does **not** govern or touch:
- Trading systems or execution engines
- Strategy mutation logic
- Wallet or risk controllers
- Live-data consumers with feedback loops
- The `Polymarket-Adaptive-Quant-Engine-v.1` runtime or replay code
- Any wallet, risk, or execution files

Folder structure covered by this layer:

```
QUANT_RESEARCH_OS/
├── README.md                            ← This file
├── SKILL.md                             ← Research Governance Architect skill
├── RESEARCH_OS_TOPOLOGY.md              ← Topology source of truth
├── GOVERNANCE_RULES.md
├── MEMORY_GROWTH_POLICY.md
├── ENTITY_GOVERNANCE.md
├── CONTRADICTION_POLICY.md
├── FRONTIER_TOPOLOGY.md
├── DECISION_MEMORY_ARCHITECTURE.md
├── COGNITION_LAYER_POLICY.md
├── ANTI_ENTROPY_SYSTEMS.md
├── MASTER_QUANT_OS_INDEX.md             ← Navigation index
├── PHASE_3_REPORT.md                    ← Phase 3 delivery record
│
├── GOVERNANCE/
│   ├── SAFETY_GOVERNANCE.md             ← Master safety rules
│   ├── RUNTIME_BOUNDARIES.md            ← What agents may and may not touch
│   ├── RESEARCH_DOCTRINE.md             ← Research-first, paper-first doctrine
│   ├── MODEL_POLICY.md                  ← AI model usage policy
│   └── OPERATOR_WORKFLOW.md             ← Human operator workflow and approval gates
│
├── COGNITION/
│   ├── EVIDENCE_PROMOTION_RULES.md      ← How hypotheses become facts
│   ├── KNOWLEDGE_BASE_RULES.md          ← Knowledge base integrity rules
│   ├── SEMANTIC_LINKING_RULES.md        ← Obsidian wikilink and cross-linking rules
│   ├── CONTRADICTION_RULES.md           ← How to handle conflicting evidence
│   ├── RESEARCH_STATE_RULES.md          ← Research state file management
│   └── MARKET_MEMORY_RULES.md           ← Market memory and recurring condition rules
│
└── AI_RUNTIME/
    ├── AGENT_EXECUTION_RULES.md         ← Agent behavior and execution constraints
    ├── RETRIEVAL_LIMITS.md              ← Context budget and file retrieval limits
    └── TASK_ROUTING.md                  ← How tasks are routed to agents
```

---

## Rules

Hard rules — non-negotiable and enforced at all times:

1. No runtime authority
2. No autonomous trading
3. No strategy mutation
4. No wallet handling
5. No live execution
6. No secret exposure
7. No full vault scan without operator approval
8. Preserve uncertainty — do not collapse unknowns
9. Facts require validation before promotion
10. Hypotheses are not truth

See [[SAFETY_GOVERNANCE]] and [[RUNTIME_BOUNDARIES]] for full rule definitions and enforcement context.

---

## Inputs

This layer accepts the following as valid inputs:

- Operator-supplied research questions and hypotheses
- Historical market data references (read-only, replay context)
- Agent-generated draft research notes pending evidence review
- External governance documents referenced via wikilinks
- Human approval signals that unlock evidence promotion or state transitions

This layer does **not** accept live execution signals, wallet state, or strategy parameters as inputs.

---

## Outputs

This layer produces the following outputs:

- Validated governance documents and doctrine files
- Evidence promotion decisions (hypothesis → confirmed fact)
- Approved research state transitions
- Operator-facing workflow checklists and approval gate records
- Contradiction resolution notes
- Market memory entries for recurring conditions

This layer does **not** produce trade signals, execution orders, or strategy mutations.

---

## Failure Modes

Known failure modes and mitigations:

| Failure Mode | Description | Mitigation |
|---|---|---|
| Evidence leakage | Hypothesis promoted to fact without sufficient validation | Require explicit operator sign-off per [[EVIDENCE_PROMOTION_RULES]] |
| Scope creep | Agent attempts to read or write runtime/execution files | Hard boundary enforcement per [[RUNTIME_BOUNDARIES]] |
| Context overflow | Agent scans full vault without approval | Retrieval limits enforced per [[RETRIEVAL_LIMITS]] |
| Contradiction collapse | Conflicting evidence silently resolved | Contradiction must be logged and surfaced per [[CONTRADICTION_RULES]] |
| Secret exposure | Agent prints or logs secrets, keys, or credentials | Agents must refuse all secret-adjacent reads; halt and alert operator |
| Stale doctrine | Governance docs fall out of sync with workspace evolution | Operator review required before each new research phase begins |

---

## Related Links

- [[SKILL]]
- [[RESEARCH_OS_TOPOLOGY]]
- [[ANTI_ENTROPY_SYSTEMS]]
- [[MASTER_QUANT_OS_INDEX]]
- [[SAFETY_GOVERNANCE]]
- [[RUNTIME_BOUNDARIES]]
- [[RESEARCH_DOCTRINE]]
- [[AGENT_EXECUTION_RULES]]
- [[OPERATOR_WORKFLOW]]
- [[EVIDENCE_PROMOTION_RULES]]

---

## Next Action

1. Operator reviews this README and confirms all sections are accurate for the current workspace state.
2. Operator confirms [[SAFETY_GOVERNANCE]] and [[RUNTIME_BOUNDARIES]] are current.
3. Any new research phase begins only after operator approval and a governance doc review pass.
4. Phase 4 planning (if applicable) requires a fresh `PHASE_4_REPORT.md` under this layer before any agent work begins.

---

## Source Documents

- `C:\quant\shared_ai_bootstrap\START_HERE_FOR_ALL_AGENTS.md`
- `C:\quant\PROJECT_DISCOVERY_REPORT.md`
- `C:\quant\obsidian_quant_research_os\90_MASTER_INDEX\MASTER_QUANT_OS_INDEX.md`
