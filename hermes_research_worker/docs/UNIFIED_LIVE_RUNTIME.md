# Unified Hermes Live Runtime

## Purpose

Run the complete Hermes governed research runtime with a single command.
Orchestrates the runtime loop, terminal dashboard, web dashboard, and supervisor
as a coordinated stack — no multiple terminals required.

## Quick Start

```bash
# Full stack (runtime + terminal dashboard + web dashboard)
python hermes_worker.py --live

# Full stack with Telegram notifications
python hermes_worker.py --live --telegram

# Headless (runtime + web dashboard, no terminal UI)
python hermes_worker.py --live --headless

# Terminal dashboard only (no web dashboard)
python hermes_worker.py --live --dashboard-only

# Auto-open browser
python hermes_worker.py --live --open-browser

# Custom web port
python hermes_worker.py --live --web-port 9000

# Minimal (runtime loop only)
python hermes_worker.py --live --live-profile minimal
```

## What `--live` Launches

| Service | Thread | Purpose |
|---|---|---|
| Runtime loop | Background thread | 15m continuity refresh, 1h stale check, heartbeat |
| Web dashboard | Background thread | http://127.0.0.1:8484, read-only, auto-refresh 2s |
| Runtime supervisor | Background thread | Bounded health monitoring + restart (max 3×) |
| Terminal dashboard | **Main thread** | rich.Live real-time UI, Ctrl+C exits all |

## Profiles

See `LIVE_RUNTIME_PROFILES.md` for detailed profile descriptions.

| Profile | Terminal UI | Web Dashboard | Telegram |
|---|---|---|---|
| `full` (default) | Yes | Yes | No |
| `dashboard` | Yes | No | No |
| `headless` | No | Yes | No |
| `minimal` | No | No | No |
| `telegram` | Yes | Yes | Yes |

Use `--live-profile <name>` to select. Use `--telegram` to add Telegram to any profile.

## Graceful Shutdown

Press `Ctrl+C` at any time:

1. Terminal dashboard or headless monitor exits
2. Stop event is set
3. `HERMES_STOP` file is written
4. Runtime loop exits within one tick (~30s)
5. Web dashboard thread stops
6. Supervisor thread stops
7. Process exits cleanly

All shutdown steps are logged. Runtime state file shows `loop_status=stopped`.

## Runtime Supervisor

The supervisor thread monitors the runtime loop health every 15 seconds.
If the runtime loop thread dies unexpectedly:

- Attempts bounded restart (max 3 attempts)
- Clears HERMES_STOP before restarting
- Logs recovery events to runtime state
- After 3 failures: marks status as `error` and stops restarting

## Safety Constraints

- Never modifies `Polymarket-Adaptive-Quant-Engine-v.1`
- Never executes replay or trading logic
- Web dashboard binds to `127.0.0.1` ONLY
- All safety flags are hard-coded (not configurable via environment)
- Telegram is notification-only — never sends commands

## Safety Confirmation

- Runtime behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Runtime repo modified: No
- Autonomous trading enabled: No
- Secrets exposed: No
