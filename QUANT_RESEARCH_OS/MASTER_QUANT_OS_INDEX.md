# MASTER_QUANT_OS_INDEX — QUANT_RESEARCH_OS Governance Layer

**Layer:** Phase 3 Governance
**Created:** 2026-05-18
**Authority Level:** Research governance only. No runtime authority.

---

## Purpose

Provide top-level navigation for the QUANT_RESEARCH_OS governance and doctrine layer. This index maps every governance document, its role, and its cross-links.

## Scope

All documents within `C:\Users\POOHXYZ\Desktop\quant\QUANT_RESEARCH_OS`. This index does not cover the source project, the Obsidian vault, or any runtime files.

## Rules

- This index must remain accurate. Update it when documents are added or removed.
- Do not add links to runtime, wallet, execution, or secret files.
- Do not promote this index as an authoritative statement of system behavior — it governs research only.

## Inputs

- Phase 3 governance file inventory
- `PROJECT_DISCOVERY_REPORT.md` folder structure

## Outputs

- Navigation map for agents entering this layer
- Entry point for any AI agent that reads governance first

## Failure Modes

- Index out of sync with actual files: agent navigates to non-existent documents. Mitigation: update on every file addition.
- Index falsely claims runtime authority: must never happen. This layer is research-only.

## Related Links

- [[README]]
- [[SAFETY_GOVERNANCE]]
- [[RUNTIME_BOUNDARIES]]
- [[RESEARCH_DOCTRINE]]
- [[MODEL_POLICY]]
- [[OPERATOR_WORKFLOW]]
- [[EVIDENCE_PROMOTION_RULES]]
- [[KNOWLEDGE_BASE_RULES]]
- [[SEMANTIC_LINKING_RULES]]
- [[CONTRADICTION_RULES]]
- [[RESEARCH_STATE_RULES]]
- [[MARKET_MEMORY_RULES]]
- [[AGENT_EXECUTION_RULES]]
- [[RETRIEVAL_LIMITS]]
- [[TASK_ROUTING]]
- [[PHASE_3_REPORT]]

## Next Action

Read [[SAFETY_GOVERNANCE]] first, then [[RUNTIME_BOUNDARIES]], before reading any other document in this layer.

---

## Document Index

### Root

| File | Purpose |
|------|---------|
| `README.md` | Layer overview, doctrine summary, hard rules |
| `MASTER_QUANT_OS_INDEX.md` | This file — navigation index |
| `PHASE_3_REPORT.md` | Delivery record; safety confirmation |

### GOVERNANCE/

| File | Purpose |
|------|---------|
| `SAFETY_GOVERNANCE.md` | Master safety rules governing all agent behavior |
| `RUNTIME_BOUNDARIES.md` | Explicit boundary map: what agents may and may not touch |
| `RESEARCH_DOCTRINE.md` | Research-first, evidence-first, paper-first doctrine |
| `MODEL_POLICY.md` | AI model selection, usage, and constraint policy |
| `OPERATOR_WORKFLOW.md` | Human operator workflow, approval gates, and escalation |

### COGNITION/

| File | Purpose |
|------|---------|
| `EVIDENCE_PROMOTION_RULES.md` | Rules for promoting hypothesis to fact |
| `KNOWLEDGE_BASE_RULES.md` | Rules for maintaining knowledge base integrity |
| `SEMANTIC_LINKING_RULES.md` | Obsidian wikilink and cross-linking conventions |
| `CONTRADICTION_RULES.md` | How to handle conflicting or irreconcilable evidence |
| `RESEARCH_STATE_RULES.md` | Rules for reading and writing research state files |
| `MARKET_MEMORY_RULES.md` | Rules for market memory and recurring condition tracking |

### AI_RUNTIME/

| File | Purpose |
|------|---------|
| `AGENT_EXECUTION_RULES.md` | Agent behavior, startup, shutdown, and execution constraints |
| `RETRIEVAL_LIMITS.md` | Context budget, file read limits, and retrieval rules |
| `TASK_ROUTING.md` | Task routing logic: which agent handles which task |
