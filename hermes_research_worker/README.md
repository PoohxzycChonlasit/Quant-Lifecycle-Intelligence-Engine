# Hermes Research Worker — Scaffold (Phase 4)

**Status**: Scaffold only. No autonomous behavior. No runtime authority.

## What Hermes Is

Hermes is a research-only worker for the Quant Lifecycle Intelligence Engine workspace.
In this scaffold phase it can:

- Read compact state (`QUANT_OS_COMPACT_STATE.md`)
- Read discovery and governance docs (within the startup file budget)
- Perform a dry-run health check (paths, startup docs, model availability)
- Optionally write a single section to the compact state file when `--update-compact-state` is explicitly passed

## What Hermes Is NOT (in this phase)

- Not an autonomous agent
- Not a Telegram bot or notifier
- Not a model caller (no `ollama run`, no API calls during operation)
- Not a vault scanner
- Not a trading system — no runtime authority whatsoever

## Quick Start

```
cd C:\Users\POOHXYZ\Desktop\quant\hermes_research_worker
python hermes_worker.py --dry-run
python hermes_worker.py --check-paths
python hermes_worker.py --dry-run --update-compact-state
```

All commands run from the workspace root are also valid:
```
python hermes_research_worker\hermes_worker.py --dry-run
```

## File Inventory

| File | Purpose |
|------|---------|
| `hermes_worker.py` | CLI entry point (`--dry-run`, `--check-paths`, `--update-compact-state`) |
| `hermes_paths.py` | Canonical `pathlib.Path` definitions for all workspace directories |
| `hermes_config.py` | Static config (model, safety flags, context budget, startup file list) |
| `hermes_utf8_guard.py` | UTF-8 / CP874 encoding detection and repair helpers |
| `hermes_compact_state.py` | Read / light-update for `QUANT_OS_COMPACT_STATE.md` |
| `hermes_knowledge.py` | Knowledge retrieval stubs (not yet implemented) |
| `hermes_memory.py` | Session memory stubs (not yet implemented) |
| `hermes_linker.py` | WikiLink resolution stubs (not yet implemented) |
| `requirements.txt` | Minimal dependencies: `requests`, `pyyaml` |
| `docs/HERMES_SCAFFOLD.md` | Scaffold architecture and future module plan |
| `PHASE_4_REPORT.md` | Phase 4 creation report and safety confirmation |

## Safety Constraints

- **No writes outside `hermes_research_worker/`** except the single permitted compact state file.
- **No modification of** `Polymarket-Adaptive-Quant-Engine-v.1`, `shared_ai_bootstrap`,
  `QUANT_RESEARCH_OS`, `obsidian_quant_research_os` (except compact state),
  `PROJECT_DISCOVERY_REPORT.md`, or any runtime/replay/wallet/risk/execution files.
- **No secrets read or printed.**
- **No live trading, replay execution, Telegram calls, or model calls during operation.**

## Dependencies

Python standard library only for `hermes_worker.py`.
`requests` and `pyyaml` are listed in `requirements.txt` for future modules.

Install:
```
pip install -r requirements.txt
```
