# Governed Runtime Loop — Technical Reference

## Module

`hermes_background_runtime.py`

## Architecture

The governed runtime loop is a single-process, single-thread, blocking main loop
with time-based scheduling. There is no threading, no async, no autonomous branching.

```
start
  └─ clear HERMES_STOP
  └─ write initial HERMES_RUNTIME_STATE.json
  └─ run startup Ollama health check
  └─ LOOP (every 30 seconds):
       ├─ check HERMES_STOP → exit if present
       ├─ write heartbeat timestamp
       ├─ if 15+ min since last continuity refresh → run_continuity_refresh()
       ├─ if 60+ min since last stale check → run_stale_check()
       ├─ if 60+ min since last Ollama check → run_ollama_check()
       ├─ if telegram_enabled AND 30+ min since last summary → run_telegram_summary()
       └─ write HERMES_RUNTIME_STATE.json
  └─ on KeyboardInterrupt or HERMES_STOP → clean exit
```

## Allowed Actions (advisory/observability only)

| Action | Module called | Writes |
|---|---|---|
| Continuity refresh | hermes_research_state, hermes_task_queue | obsidian_quant_research_os dashboards + compact_state |
| Stale-state check | hermes_notifications | HERMES_RUNTIME_STATE.json only |
| Ollama health check | hermes_ollama | HERMES_RUNTIME_STATE.json only |
| Telegram summary | hermes_telegram, hermes_notifications | External notification only |

## Prohibited Actions (enforced — no configuration overrides these)

- Executing replay commands or jobs
- Running trading or execution logic
- Writing to `Polymarket-Adaptive-Quant-Engine-v.1`
- Modifying vault notes other than governed dashboard files
- Promoting hypotheses or weak signals to facts
- Branching or creating new research tasks autonomously
- Exposing secrets or tokens

## Stop Mechanism

Three ways to stop the loop:

1. `python hermes_worker.py --stop-runtime` (writes `runtime/HERMES_STOP`)
2. Manually create `hermes_research_worker/runtime/HERMES_STOP`
3. `Ctrl+C` in the terminal running the loop

All three result in a clean exit with `loop_status=stopped` written to state.

## Memory Bounds

The event log in `HERMES_RUNTIME_STATE.json` is bounded to the last 200 entries.
`--runtime-status` displays only the last 20 events.
The state file is a single small JSON file — no unbounded growth.

## Error Handling

- Individual refresh actions catch and log exceptions without crashing the loop.
- Only unhandled exceptions outside the per-action try/except bubble up.
- On crash, `loop_status=error` is written before re-raising.

## Public API

```python
from hermes_background_runtime import (
    run_background_loop,   # blocking loop entry point
    request_stop,          # write HERMES_STOP
    clear_stop,            # remove HERMES_STOP
    is_stop_requested,     # bool check
    runtime_status,        # read current state dict
)
```

## Operator Governance

The loop respects all Hermes governance rules:
- Startup order: START_HERE_FOR_ALL_AGENTS.md sequence is pre-satisfied
  by the CLI entry point reading hermes_config.py / hermes_paths.py at import time.
- Scoped retrieval only — no broad vault scan.
- All writes are to allowed hermes_research_worker targets only.
- Safety flags are hard-coded True/False — not env-configurable.
