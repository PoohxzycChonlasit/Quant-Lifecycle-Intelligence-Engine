# Phase 4 Report — Hermes Research Worker Scaffold

**Phase**: 4
**Date**: 2026-05-18
**Author**: Claude Code (Phase 4 scaffold, no source modifications made)
**Target directory**: `C:\Users\POOHXYZ\Desktop\quant\hermes_research_worker`

---

## Files Created

| File | Purpose |
|------|---------|
| `hermes_paths.py` | Canonical `pathlib.Path` definitions. Mandatory paths: ROOT, SOURCE_PROJECT, OBSIDIAN_VAULT, QUANT_RESEARCH_OS, BOOTSTRAP, HERMES, COMPACT_STATE_FILE. Optional/future path: HERMES_REPORTS (not required to exist; excluded from `canonical_paths()`). Exposes `canonical_paths()`, `optional_paths()`, and `expected_startup_files()`. |
| `hermes_config.py` | Static safe config: MODEL, RESEARCH_ONLY, NO_RUNTIME_WRITES, DEFAULT_CONTEXT_BUDGET, STARTUP_FILES, OLLAMA_HOST/TIMEOUT, TELEGRAM_ENABLED, AUTONOMOUS_LOOP_ENABLED. |
| `hermes_utf8_guard.py` | Fail-soft UTF-8 / CP874 guard: `detect_thai_mojibake()`, `repair_cp874_mojibake()`, `guard_text()`. |
| `hermes_compact_state.py` | Read/update for `QUANT_OS_COMPACT_STATE.md`: `read_compact_state()`, `build_dry_run_update()`, `update_compact_state()`. Section heading: `## Last Hermes Scaffold Dry-Run`. No update on import or dry-run unless `--update-compact-state` is explicitly passed. |
| `hermes_worker.py` | CLI with `--dry-run`, `--check-paths`, `--update-compact-state`. Dry-run checks paths, startup docs, compact state, and `ollama list` (subprocess, timeout-guarded). No model calls, no Telegram, no autonomous loop. Standard library only. |
| `hermes_knowledge.py` | Placeholder module with safe docstring and fail-soft stubs: `load_startup_context()`, `query_compact_state()`, `summarize_discovery_report()`. |
| `hermes_memory.py` | Placeholder module with safe docstring and fail-soft stubs: `init_session()`, `record_file_read()`, `get_context_budget_remaining()`, `clear_session()`. |
| `hermes_linker.py` | Placeholder module with safe docstring and fail-soft stubs: `resolve_wikilink()`, `extract_wikilinks()`, `build_link_map()`. |
| `requirements.txt` | `requests`, `pyyaml` — minimal, no heavy frameworks. |
| `README.md` | Quick-start, file inventory, safety constraints. |
| `docs/HERMES_SCAFFOLD.md` | Architecture, module map, write permissions table, future module plan (4a–4f), safety invariants, uncertainty register. |
| `PHASE_4_REPORT.md` | This file. |

**Total files created**: 12
**New directories created**: `hermes_research_worker/`, `hermes_research_worker/docs/`

---

## Safety Confirmation

| Constraint | Status |
|-----------|--------|
| Runtime behavior changed | **No** |
| Live behavior changed | **No** |
| Secrets touched | **No** |
| `Polymarket-Adaptive-Quant-Engine-v.1` modified | No |
| `shared_ai_bootstrap` modified | No |
| `QUANT_RESEARCH_OS` modified | No |
| `obsidian_quant_research_os` modified (except compact state) | No |
| `PROJECT_DISCOVERY_REPORT.md` modified | No |
| Runtime/replay/wallet/risk/execution files modified | No |
| Files created outside `hermes_research_worker/` | No |
| Secrets read or printed | No |
| Trading, replay, tests, Telegram, model calls, or autonomous loops triggered | No |

---

## Write Boundary Verification

All 12 files are located under:
`C:\Users\POOHXYZ\Desktop\quant\hermes_research_worker\`

The only external file Hermes is permitted to update at runtime is:
`C:\Users\POOHXYZ\Desktop\quant\obsidian_quant_research_os\90_MASTER_INDEX\QUANT_OS_COMPACT_STATE.md`
— and only when `--update-compact-state` is explicitly passed on the CLI.

---

## Known Uncertainties (NEEDS_EVIDENCE)

- `qwen3:latest` availability on operator's Ollama installation — scaffold checks but does not require it.
- Ollama HTTP API at `localhost:11434` — not tested in scaffold phase.
- Future Telegram integration token source — deferred to Phase 4e.
- Obsidian vault schema stability as phases progress — deferred.

---

## Next Safe Actions

1. Run `python hermes_worker.py --dry-run` from `hermes_research_worker/` to validate scaffold.
2. Run `python hermes_worker.py --check-paths` to confirm all workspace paths resolve.
3. If paths are clean and model is available, run `--dry-run --update-compact-state` to record first scaffold dry-run in compact state.
4. Implement `hermes_knowledge.py` (Phase 4a) once scaffold is validated.

---

*End of Phase 4 Report*
