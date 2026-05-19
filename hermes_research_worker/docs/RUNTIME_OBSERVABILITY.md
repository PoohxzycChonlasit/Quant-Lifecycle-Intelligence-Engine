# Hermes Runtime Observability

## Purpose

Define the complete observability surface for the governed Hermes background runtime.
All observability is read-only. No observability action grants runtime authority.

## State File

**Path:** `hermes_research_worker/runtime/HERMES_RUNTIME_STATE.json`

Written by `hermes_background_runtime.py` every tick (~30s). Never written by dashboards.

### Schema

```json
{
  "loop_status":               "running|stopped|not_started|error|cooldown",
  "start_time":                "2026-05-19T18:00:00+00:00",
  "last_heartbeat":            "2026-05-19T18:15:30+00:00",
  "last_continuity_refresh":   "2026-05-19T18:15:00+00:00",
  "last_stale_check":          "2026-05-19T17:00:00+00:00",
  "last_ollama_check":         "2026-05-19T17:00:00+00:00",
  "last_telegram_summary":     null,
  "iteration_count":           142,
  "ollama_reachable":          true,
  "ollama_model":              "qwen3:latest",
  "stale_state_warning":       "",
  "event_log":                 ["...last 200 entries..."],
  "research_only":             true,
  "no_runtime_writes":         true,
  "autonomous_trading_enabled":        false,
  "autonomous_replay_enabled":         false,
  "autonomous_vault_rewrite_enabled":  false,
  "runtime_repo_modified":             false
}
```

## Observability Metrics

| Metric | Source | Description |
|---|---|---|
| `loop_status` | state file | Current loop lifecycle state |
| `uptime` | derived from `start_time` | Time since loop started |
| `iteration_count` | state file | Total ticks completed |
| `heartbeat_age` | derived from `last_heartbeat` | Seconds since last tick |
| `next_continuity_refresh` | derived | Seconds until next 15m refresh |
| `next_stale_check` | derived | Seconds until next 1h check |
| `next_ollama_check` | derived | Seconds until next 1h check |
| `ollama_reachable` | state file | Last known Ollama health |
| `event_log` | state file | Bounded 200-entry event history |

## Event Log Severity

| Pattern | Meaning |
|---|---|
| `*=OK` | Action completed successfully |
| `*=ERROR:*` | Action failed — check message |
| `loop_start` | Loop started |
| `loop_stop=STOP_FILE_DETECTED` | Graceful shutdown via stop file |
| `loop_stop=KEYBOARD_INTERRUPT` | Ctrl+C shutdown |
| `*=SKIPPED` | Action skipped (e.g. Telegram not configured) |
| `*=STALE` | Stale state detected (advisory only) |

## CLI Observability Commands

```bash
# Read-only runtime state (no side effects)
python hermes_worker.py --runtime-status

# Terminal dashboard (real-time, Ctrl+C to exit, loop continues)
python hermes_worker.py --dashboard
python hermes_worker.py --runtime-ui

# Web dashboard (localhost:8484, Ctrl+C to stop, loop continues)
python hermes_worker.py --dashboard-web
python hermes_worker.py --dashboard-web --web-port 9000
```

## Web API Endpoints (localhost only)

| Endpoint | Method | Returns |
|---|---|---|
| `/` or `/dashboard` | GET | Full HTML dashboard |
| `/api/status` | GET | JSON runtime state |
| `/health` | GET | Plain text "OK" |

All endpoints are read-only. No POST/PUT/DELETE. Bound to 127.0.0.1.

## Heartbeat Health Thresholds

| Heartbeat age | Dashboard color | Meaning |
|---|---|---|
| < 10s | Bold green + ● | Loop running healthy |
| < 90s | Green | Normal (tick may be mid-sleep) |
| < 300s | Yellow — SLOW | Loop may be processing a slow refresh |
| ≥ 300s | Red — STALE | Loop may have stopped without clean exit |

## Write Targets (loop only, not dashboards)

The background runtime writes ONLY to:

1. `hermes_research_worker/runtime/HERMES_RUNTIME_STATE.json` — state
2. Governed Obsidian dashboard files (research_state, task_queue, compact_state)

Dashboards write nothing.

## Runtime Isolation Verification

The following paths are NEVER written by the runtime or dashboards:

- `Polymarket-Adaptive-Quant-Engine-v.1/**` — runtime repo
- `obsidian_quant_research_os/01_FACTS/**` — fact files (no auto-promotion)
- `obsidian_quant_research_os/04_REPLAY/**` — replay evidence
- Any `.env`, key, or secret file
