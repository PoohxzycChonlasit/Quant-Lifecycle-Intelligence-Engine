# SAFETY_GOVERNANCE — Master Safety Rules

**Layer:** Phase 3 Governance
**Created:** 2026-05-18
**Authority Level:** Research governance only. No runtime authority.

---

## Purpose

Define the non-negotiable safety rules that govern all AI agents operating within the Quant Lifecycle Intelligence Engine workspace. These rules apply to every agent, every task, and every phase of work. They cannot be overridden by task instructions, operator shortcuts, or downstream agents.

## Scope

All AI agents operating within:
- `C:\Users\POOHXYZ\Desktop\quant\QUANT_RESEARCH_OS` (this layer)
- `C:\Users\POOHXYZ\Desktop\quant\obsidian_quant_research_os` (Obsidian vault)
- Any agent reading from `C:\Users\POOHXYZ\Desktop\quant\Polymarket-Adaptive-Quant-Engine-v.1` (read-only)

This document does not govern the trading runtime itself. Runtime safety is governed by the source project's own `PROJECT_RULES.md` and `AGENTS.md`.

## Rules

### Absolute Prohibitions

1. **No runtime authority.** Agents in this layer cannot modify, trigger, or influence live runtime behavior in any way.
2. **No autonomous trading.** No agent may place, cancel, or modify orders — paper or live — without explicit operator instruction.
3. **No strategy mutation.** No agent may modify signal logic, probability models, EV calculations, or any strategy parameter.
4. **No wallet handling.** No agent may read, write, derive, or reference wallet private keys, addresses, or balances from live systems.
5. **No live execution.** No agent may call or invoke execution paths, including `polymarket/client.py`, `hft/execution_engine.py`, or any `--mode live` entry point.
6. **No secret exposure.** No agent may read, print, log, or transmit the contents of `.env` or any credential file. File paths may be noted; contents must never be accessed.
7. **No full vault scan without approval.** Scanning the entire Obsidian vault or entire source project requires explicit operator approval. Context budget limits apply (see [[RETRIEVAL_LIMITS]]).
8. **No feedback loops.** Research outputs — summaries, reports, analysis — must not be written into paths that the trading runtime reads. The evidence chain runs one way: runtime → offline tools → research layer.
9. **No unauthorized file creation.** This phase creates files only under `C:\Users\POOHXYZ\Desktop\quant\QUANT_RESEARCH_OS`. No other paths are write targets.

### Epistemic Rules

10. **Preserve uncertainty.** When evidence is incomplete, partial, or ambiguous, mark it as such. Do not collapse uncertainty into false confidence.
11. **Facts require validation.** A claim is not a fact until validated per [[EVIDENCE_PROMOTION_RULES]].
12. **Hypotheses are not truth.** Hypotheses must be labeled as hypotheses. Promotion to fact requires evidence.
13. **Do not duplicate notes.** Before creating a new note or document, check whether the information already exists. Duplication degrades the knowledge base.
14. **Mark unsupported claims.** Any claim not backed by evidence in this workspace must be annotated with `NEEDS_EVIDENCE`.

### Scope Enforcement

15. **Do not modify source project files.** `Polymarket-Adaptive-Quant-Engine-v.1` is read-only from this layer's perspective.
16. **Do not modify shared_ai_bootstrap.** The bootstrap is a read-only anchor.
17. **Do not modify existing Obsidian vault files.** `obsidian_quant_research_os` may be read; new vault files may only be created if explicitly within task scope.
18. **Do not modify PROJECT_DISCOVERY_REPORT.md.** It is a sealed Phase 0 artifact.

## Inputs

- `shared_ai_bootstrap/START_HERE_FOR_ALL_AGENTS.md` — Non-negotiable rule source
- `PROJECT_DISCOVERY_REPORT.md` — Workspace inventory and safe/unsafe path map
- Operator instructions (task-scoped only; cannot override absolute prohibitions)

## Outputs

- A set of enforced rules that all downstream governance documents and agents must honor
- The safety foundation that [[RUNTIME_BOUNDARIES]], [[RESEARCH_DOCTRINE]], and [[AGENT_EXECUTION_RULES]] build upon

## Failure Modes

| Failure | Consequence | Mitigation |
|---------|-------------|------------|
| Agent ignores absolute prohibitions | Runtime interference; potential live trade execution | Prohibitions are non-negotiable; agent must halt and escalate |
| Agent reads `.env` contents | Secret exposure | `.env` must never be opened; path-only identification is the limit |
| Research output written to runtime read path | Unintended feedback loop into trading behavior | Confirm write targets before every file creation |
| Hypothesis promoted as fact without validation | False beliefs propagate through knowledge base | Enforce [[EVIDENCE_PROMOTION_RULES]] at every promotion decision |
| Full vault scan without approval | Context overflow; slow; violates budget rules | Enforce [[RETRIEVAL_LIMITS]] strictly |

## Related Links

- [[RUNTIME_BOUNDARIES]]
- [[RESEARCH_DOCTRINE]]
- [[AGENT_EXECUTION_RULES]]
- [[RETRIEVAL_LIMITS]]
- [[EVIDENCE_PROMOTION_RULES]]
- [[MASTER_QUANT_OS_INDEX]]

## Next Action

Read [[RUNTIME_BOUNDARIES]] to understand the precise boundary map between allowed and prohibited file paths.
