# RUNTIME_BOUNDARIES — Agent Boundary Map

**Layer:** Phase 3 Governance
**Created:** 2026-05-18
**Authority Level:** Research governance only. No runtime authority.

---

## Purpose

Define the explicit boundary map between paths and components that agents in this layer may read, may never read, may write, and may never write. This document eliminates ambiguity about what is in scope and what is not.

## Scope

All agents operating in the QUANT_RESEARCH_OS governance layer and the Obsidian research vault. This document covers both the source project and the research layer.

## Rules

### Read-Allowed Paths (Evidence Sources)

Agents may read the following for research purposes:

| Path | Notes |
|------|-------|
| `PROJECT_DISCOVERY_REPORT.md` | Phase 0 sealed artifact — read-only reference |
| `shared_ai_bootstrap/START_HERE_FOR_ALL_AGENTS.md` | Startup anchor — read-only |
| `Polymarket-Adaptive-Quant-Engine-v.1/README.md` | Safe to read |
| `Polymarket-Adaptive-Quant-Engine-v.1/CURRENT_PROJECT_STATUS.md` | Safe to read |
| `Polymarket-Adaptive-Quant-Engine-v.1/PROJECT_RULES.md` | Safe to read |
| `Polymarket-Adaptive-Quant-Engine-v.1/KNOWN_ISSUES.md` | Safe to read |
| `Polymarket-Adaptive-Quant-Engine-v.1/docs/**` | All docs safe to read |
| `Polymarket-Adaptive-Quant-Engine-v.1/runtime/research_state/latest_research_state.md` | Safe compact summary |
| `Polymarket-Adaptive-Quant-Engine-v.1/backtest_results/**` | Generated output, non-sensitive |
| `Polymarket-Adaptive-Quant-Engine-v.1/.env.example` | Template only — no real keys |
| `obsidian_quant_research_os/**` | Research vault — read for context |

### Read-Prohibited Paths (Never Read)

| Path | Reason |
|------|--------|
| `Polymarket-Adaptive-Quant-Engine-v.1/.env` | API keys, wallet config, private credentials |
| Any `*_key*`, `*_secret*`, `*wallet*`, `*private*` files | Credential material |
| `Polymarket-Adaptive-Quant-Engine-v.1/runtime/quant_data/**` | Generated JSONL — do not read in bulk; use offline tools |
| `Polymarket-Adaptive-Quant-Engine-v.1/logs/**` | App logs — system-owned |

Reading JSONL data for research is allowed only through offline tools (`tools/replay_analyzer.py`, `tools/session_runtime_evaluator.py`, etc.) or with explicit operator approval for a specific file.

### Write-Allowed Paths

| Path | Notes |
|------|-------|
| `QUANT_RESEARCH_OS/**` | This layer only — all file creation must land here |
| `obsidian_quant_research_os/**` | Only when task explicitly targets vault note creation |
| `runtime/research_state/latest_research_state.md` | Only via `tools/research_state_writer.py`; never direct edit |

### Write-Prohibited Paths (Never Write)

| Path | Reason |
|------|--------|
| `Polymarket-Adaptive-Quant-Engine-v.1/polymarket/**` | Core trading logic — must not be modified |
| `Polymarket-Adaptive-Quant-Engine-v.1/hft/**` | HFT module — must not be modified |
| `Polymarket-Adaptive-Quant-Engine-v.1/utils/**` | Utilities including risk manager — must not be modified |
| `Polymarket-Adaptive-Quant-Engine-v.1/config/**` | Config module — must not be modified |
| `Polymarket-Adaptive-Quant-Engine-v.1/tools/**` | Offline tools — must not be modified |
| `Polymarket-Adaptive-Quant-Engine-v.1/research/**` | Research modules — must not be modified |
| `Polymarket-Adaptive-Quant-Engine-v.1/runtime/**` | Generated data — system-owned |
| `Polymarket-Adaptive-Quant-Engine-v.1/logs/**` | App logs — system-owned |
| `Polymarket-Adaptive-Quant-Engine-v.1/.env` | Credentials — never touched |
| `shared_ai_bootstrap/**` | Bootstrap anchor — sealed |
| `PROJECT_DISCOVERY_REPORT.md` | Phase 0 sealed artifact |

### Execute-Prohibited Commands

Agents in this layer must never invoke:

| Command Pattern | Reason |
|----------------|--------|
| `python main.py --mode live` | Live trading execution |
| `python main.py --mode paper` | Paper trading execution (runtime) |
| `python -m hft.main` | HFT execution |
| `python crypto_scalper/live_runner.py` | Live scalper execution |
| Any pytest command | Test runner — not a research task |
| Any command that imports or calls `polymarket/client.py` directly | CLOB client with order placement capability |
| Any command that reads `.env` | Secret exposure |

### Paper Mode Boundary Note

Paper mode is the safe default for the trading runtime. However, even paper mode is a **runtime** activity. This governance layer does not initiate, manage, or monitor paper runs. Paper run evidence arrives as JSONL/CSV logs, which can then be analyzed via offline tools.

## Inputs

- `PROJECT_DISCOVERY_REPORT.md` sections 4, 8, 9 (runtime boundaries, safe-to-read, must-not-touch)
- `shared_ai_bootstrap/START_HERE_FOR_ALL_AGENTS.md` non-negotiable rules

## Outputs

- Unambiguous boundary map for all agents in this layer
- Reference for [[AGENT_EXECUTION_RULES]] and [[SAFETY_GOVERNANCE]]

## Failure Modes

| Failure | Consequence | Mitigation |
|---------|-------------|------------|
| Agent writes to `polymarket/` | Trading logic corrupted | Confirm write target before every file creation |
| Agent reads `.env` | Secret exposure | Path identification only; contents never accessed |
| Agent runs `main.py` | Runtime interference or live trade | No execute permission on runtime entry points |
| Agent writes to `runtime/` directly | Log corruption; data integrity loss | Use only `tools/research_state_writer.py` for runtime writes |
| Agent bulk-reads JSONL without tools | Context overflow; raw event data exposed | Route through offline tools; enforce [[RETRIEVAL_LIMITS]] |

## Related Links

- [[SAFETY_GOVERNANCE]]
- [[AGENT_EXECUTION_RULES]]
- [[RETRIEVAL_LIMITS]]
- [[RESEARCH_DOCTRINE]]
- [[MASTER_QUANT_OS_INDEX]]

## Next Action

Review [[SAFETY_GOVERNANCE]] for the complete list of absolute prohibitions, then [[AGENT_EXECUTION_RULES]] for agent startup and shutdown behavior.
