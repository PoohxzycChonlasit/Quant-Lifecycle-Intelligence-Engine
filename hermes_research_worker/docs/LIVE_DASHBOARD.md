# Hermes Live Runtime Dashboard

## Purpose

Provide the operator with real-time visual observability of the governed Hermes
background runtime loop. Both a terminal and web dashboard are available.

## Safety Constraints

- Observability-only — zero writes, zero runtime authority
- Never modifies `Polymarket-Adaptive-Quant-Engine-v.1`
- Never executes replay or trading logic
- Web dashboard binds to `127.0.0.1` only (no external access)
- Web dashboard exposes GET endpoints only (no mutation)

## Terminal Dashboard

Built with `rich.Live`. Refreshes every 1 second.

```bash
# Start the background loop first (in terminal 1)
python hermes_worker.py --background-runtime

# Start the dashboard (in terminal 2)
python hermes_worker.py --dashboard
# or equivalently:
python hermes_worker.py --runtime-ui
```

### Layout

```
╔══ HERMES RESEARCH WORKER — LIVE RUNTIME DASHBOARD ══╗
║ governance:advisory-only  research:Yes  trading:No   ║
╠══════════════╦══════════════════╦═════════════════════╣
║ LOOP STATUS  ║ CADENCE TIMERS   ║ HEALTH              ║
║ Status: RUN  ║ Continuity: 12m  ║ Ollama: ● REACHABLE ║
║ Uptime: 2h   ║ Stale: 45m       ║ Model:  qwen3       ║
║ Iter: #142   ║ Ollama: 45m      ║ Telegram: disabled  ║
║ Heartbeat    ║ Telegram: off    ║ Stop file: absent   ║
║ Current: ... ║                  ║ Research only: Yes  ║
╠══════════════╩══════════════════╩═════════════════════╣
║ LAST REFRESH TIMESTAMPS                               ║
║ Continuity: 2026-05-19T18:30:00Z  (12m ago)          ║
║ Stale:      2026-05-19T17:30:00Z  (1h 15m ago)       ║
╠═══════════════════════════════════════════════════════╣
║ LIVE EVENT FEED                                       ║
║ 18:30:01Z  continuity_refresh=OK                     ║
║ 18:29:31Z  ollama_check=OK reachable=True            ║
║ ...                                                   ║
╚═══════════════════════════════════════════════════════╝
```

## Web Dashboard

Pure stdlib (`http.server`). No external dependencies.

```bash
python hermes_worker.py --dashboard-web              # default port 8484
python hermes_worker.py --dashboard-web --web-port 9000
```

Then open: http://127.0.0.1:8484

### Features
- Dark-theme GitHub-inspired design
- Auto-refreshes every 2 seconds (JavaScript polling)
- Color-coded status badges
- Cadence countdown progress bars
- Scrolling live event feed
- All safety constraints displayed in banner

## Dashboard Panels

| Panel | Data shown |
|---|---|
| Loop Status | status, uptime, iteration count, heartbeat age, current action |
| Cadence Timers | countdown to next continuity/stale/Ollama/Telegram refresh |
| Health | Ollama reachable, model name, Telegram, stop file, safety flags |
| Last Refresh Timestamps | ISO timestamps + age for every refresh type |
| Live Event Feed | Last 18-20 bounded event log entries, color-coded by type |

## Cadence Colors

| Color | Meaning |
|---|---|
| Green | Healthy, >20% of interval remaining |
| Yellow | Due soon, <20% of interval remaining |
| Red / Bold | Due now or overdue (<60s) |
| Dim | Disabled or loop not running |

## No Runtime Authority

The dashboards are strictly read-only:

- Read `runtime/HERMES_RUNTIME_STATE.json` only
- No writes to any file
- No calls to Ollama
- No Telegram sends
- No vault modification
- No trading runtime access

## Safety Confirmation

- Runtime behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Autonomous trading enabled: No
- Secrets exposed: No
