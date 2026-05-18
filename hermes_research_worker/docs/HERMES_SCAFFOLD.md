# Hermes Research Worker — Scaffold Architecture

**Phase**: 4 (Scaffold)
**Date**: 2026-05-18
**Status**: Read-only scaffold. No autonomous behavior implemented.

---

## Purpose

Hermes is the research intelligence layer of the Quant Lifecycle Intelligence Engine.
Its role is to read, synthesize, and summarize evidence from the existing research OS
and source project documentation — without ever touching runtime, strategy, wallet,
risk, execution, or replay code.

This document describes the scaffold architecture, current capability, and the plan
for future modules.

---

## Current Scaffold Capabilities

| Capability | Status |
|-----------|--------|
| Read compact state | Implemented (`hermes_compact_state.py`) |
| Check canonical paths | Implemented (`hermes_paths.py`, `hermes_worker.py`) |
| Validate startup docs | Implemented (`hermes_worker.py`) |
| Check `ollama list` for model availability | Implemented (subprocess, timeout-guarded) |
| Write dry-run summary to compact state | Implemented (explicit flag only) |
| UTF-8 / CP874 encoding guard | Implemented (`hermes_utf8_guard.py`) |
| Knowledge retrieval | Stub only (`hermes_knowledge.py`) |
| Session memory | Stub only (`hermes_memory.py`) |
| WikiLink resolution | Stub only (`hermes_linker.py`) |
| Telegram notifications | Disabled (`TELEGRAM_ENABLED = False`) |
| Autonomous loop | Disabled (`AUTONOMOUS_LOOP_ENABLED = False`) |
| Model calls | Not wired in scaffold phase |
| Dashboard integration | Future module |

---

## Module Map

```
hermes_research_worker/
├── hermes_worker.py          # CLI: --dry-run, --check-paths, --update-compact-state
├── hermes_paths.py           # Canonical pathlib.Path definitions
├── hermes_config.py          # Static config (model, flags, budget, startup files)
├── hermes_utf8_guard.py      # UTF-8 / CP874 detect + repair (fail-soft)
├── hermes_compact_state.py   # Read/update QUANT_OS_COMPACT_STATE.md
├── hermes_knowledge.py       # Stubs: startup context, query, discovery summary
├── hermes_memory.py          # Stubs: session memory, context budget tracking
├── hermes_linker.py          # Stubs: WikiLink resolution
├── requirements.txt          # requests, pyyaml
├── README.md                 # Quick-start and file inventory
├── PHASE_4_REPORT.md         # Phase 4 creation report
└── docs/
    └── HERMES_SCAFFOLD.md    # This file
```

---

## Write Permissions (Scaffold Phase)

| Target | Permitted | Notes |
|--------|-----------|-------|
| `hermes_research_worker/` | Yes | All scaffold files |
| `hermes_research_worker/outputs/hermes_reports/` | Yes (future) | Hermes-owned reports |
| `obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md` | Yes (explicit only) | `--update-compact-state` flag required |
| Anywhere in `Polymarket-Adaptive-Quant-Engine-v.1/` | **NO** | Runtime boundary |
| `runtime/`, `logs/`, `backtest_results/` | **NO** | Generated data boundary |
| `shared_ai_bootstrap/` | **NO** | Governance layer |
| `QUANT_RESEARCH_OS/` | **NO** | Control layer |
| `PROJECT_DISCOVERY_REPORT.md` | **NO** | Phase 0 artifact |
| Any secrets / `.env` | **NO** | Never read or written |

---

## Future Module Plan

### Phase 4a — Knowledge Base (hermes_knowledge.py)
- Implement `load_startup_context()`: read 3–7 startup files into structured dict
- Implement `query_compact_state()`: pattern-match or simple keyword search
- Implement `summarize_discovery_report()`: extract key sections from discovery report
- Context budget enforced by `hermes_memory.py`

### Phase 4b — Session Memory (hermes_memory.py)
- Track files read per session (enforce DEFAULT_CONTEXT_BUDGET = 7)
- Maintain in-session finding list
- Export session summary to `hermes_research_worker/outputs/hermes_reports/`

### Phase 4c — WikiLink Linker (hermes_linker.py)
- Parse `[[WikiLink]]` references from Obsidian notes
- Resolve to file paths within `OBSIDIAN_VAULT`
- Return path candidates without auto-reading (caller decides)

### Phase 4d — Model Integration
- Wire `qwen3:latest` via Ollama HTTP API (not subprocess)
- Enforce `RESEARCH_ONLY = True` gate before any model call
- System prompt must include: "No runtime authority. Preserve uncertainty. Mark unsupported claims NEEDS_EVIDENCE."

### Phase 4e — Telegram Notifier
- Implement only after model integration is validated
- Operator must set `TELEGRAM_ENABLED = True` explicitly
- Use cooldown/deduplication from `utils/telegram_alerts.py` pattern (do not import from source project)

### Phase 4f — Dashboard Integration
- Read-only dashboard showing Hermes session summaries and compact state
- No wiring into runtime trading display

---

## Safety Invariants (Must Hold in All Future Phases)

1. `RESEARCH_ONLY = True` — never changed at runtime
2. `NO_RUNTIME_WRITES = True` — never changed at runtime
3. No import from `polymarket/`, `hft/`, `utils/risk_manager.py`, `utils/position_tracker.py`
4. No automatic behavior changes in the trading runtime from Hermes outputs
5. Hermes outputs are evidence only — not feedback loops
6. Context budget honored: 7 files normal, 15 deep research (operator approval required)
7. Full vault scan forbidden without explicit operator approval
8. No secrets read, stored, or transmitted

---

## Uncertainty Register

The following items are `NEEDS_EVIDENCE` as of the scaffold phase:

- Whether `qwen3:latest` is installed and responsive on the operator's machine
- Whether Ollama HTTP API is available at `localhost:11434`
- Whether future Telegram integration will use existing bot token from source project config or a separate Hermes token
- Whether the Obsidian vault structure will change as more phases are added (NEEDS_EVIDENCE for vault schema stability)

---

*End of HERMES_SCAFFOLD.md*
