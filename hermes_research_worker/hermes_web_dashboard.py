"""
hermes_web_dashboard.py — Localhost-only read-only web dashboard for Hermes.

Safety constraints (non-configurable):
  - Binds to 127.0.0.1 ONLY (no external access)
  - Read-only: no POST/PUT/DELETE endpoints
  - No runtime authority, no trading, no replay
  - Reads runtime/HERMES_RUNTIME_STATE.json only

Usage:
    python hermes_worker.py --dashboard-web              # default port 8484
    python hermes_worker.py --dashboard-web --web-port 9000
"""

from __future__ import annotations

import datetime
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any

from hermes_background_runtime import (
    CONTINUITY_REFRESH_SECONDS,
    OLLAMA_CHECK_SECONDS,
    STALE_CHECK_SECONDS,
    TELEGRAM_SUMMARY_SECONDS,
    is_stop_requested,
    runtime_status,
)
from hermes_cognition_runtime import build_cognition_status
from hermes_research_scheduler import research_loop_status

# ---------------------------------------------------------------------------
# Safety constants — never change these
# ---------------------------------------------------------------------------

BIND_HOST = "127.0.0.1"   # localhost ONLY — never 0.0.0.0
DEFAULT_PORT = 8484
ALLOWED_METHODS = {"GET"}  # read-only

# ---------------------------------------------------------------------------
# Dashboard HTML (single-file, no external CDN calls)
# ---------------------------------------------------------------------------

_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Hermes — Live Runtime Dashboard</title>
<style>
  :root {
    --bg: #0d1117; --bg2: #161b22; --bg3: #21262d;
    --border: #30363d; --text: #c9d1d9; --dim: #8b949e;
    --green: #3fb950; --red: #f85149; --yellow: #d29922;
    --blue: #58a6ff; --cyan: #79c0ff; --purple: #bc8cff;
    --orange: #ffa657;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { background: var(--bg); color: var(--text); font-family: 'Cascadia Code', 'Fira Code', 'Consolas', monospace; font-size: 13px; }
  .container { max-width: 1400px; margin: 0 auto; padding: 16px; }

  /* Header */
  .header { background: var(--bg2); border: 1px solid var(--border); border-radius: 8px; padding: 16px 24px; margin-bottom: 16px; display: flex; justify-content: space-between; align-items: center; }
  .header h1 { font-size: 18px; color: var(--cyan); letter-spacing: 1px; }
  .header .tagline { font-size: 11px; color: var(--dim); margin-top: 4px; }
  .header .live-indicator { display: flex; align-items: center; gap: 8px; }
  .pulse { width: 10px; height: 10px; border-radius: 50%; background: var(--green); animation: pulse 1.5s infinite; }
  @keyframes pulse { 0%,100% { opacity: 1; } 50% { opacity: 0.3; } }

  /* Grid */
  .grid-3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 12px; }
  .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 12px; }
  .grid-1 { margin-bottom: 12px; }

  /* Cards */
  .card { background: var(--bg2); border: 1px solid var(--border); border-radius: 8px; padding: 14px 16px; }
  .card-title { font-size: 11px; font-weight: 600; letter-spacing: 0.8px; color: var(--dim); text-transform: uppercase; margin-bottom: 12px; border-bottom: 1px solid var(--border); padding-bottom: 8px; }

  /* Metric rows */
  .metric-row { display: flex; justify-content: space-between; align-items: center; padding: 3px 0; border-bottom: 1px solid var(--bg3); }
  .metric-row:last-child { border-bottom: none; }
  .metric-label { color: var(--dim); font-size: 12px; }
  .metric-value { font-weight: 500; text-align: right; }

  /* Status badges */
  .badge { display: inline-block; padding: 2px 8px; border-radius: 4px; font-size: 11px; font-weight: 700; letter-spacing: 0.5px; }
  .badge-green { background: rgba(63,185,80,0.15); color: var(--green); border: 1px solid rgba(63,185,80,0.3); }
  .badge-red { background: rgba(248,81,73,0.15); color: var(--red); border: 1px solid rgba(248,81,73,0.3); }
  .badge-yellow { background: rgba(210,153,34,0.15); color: var(--yellow); border: 1px solid rgba(210,153,34,0.3); }
  .badge-blue { background: rgba(88,166,255,0.15); color: var(--blue); border: 1px solid rgba(88,166,255,0.3); }
  .badge-dim { background: var(--bg3); color: var(--dim); border: 1px solid var(--border); }

  /* Status indicator */
  .status-dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 6px; }
  .dot-green { background: var(--green); }
  .dot-red { background: var(--red); }
  .dot-yellow { background: var(--yellow); animation: pulse 1.5s infinite; }
  .dot-dim { background: var(--dim); }

  /* Big status */
  .big-status { font-size: 24px; font-weight: 700; letter-spacing: 1px; margin-bottom: 4px; }
  .big-uptime { font-size: 14px; color: var(--dim); }
  .current-action { font-size: 12px; color: var(--cyan); font-style: italic; margin-top: 8px; padding: 6px 10px; background: var(--bg3); border-radius: 4px; border-left: 3px solid var(--cyan); }

  /* Progress bar for cadence */
  .cadence-bar { height: 4px; background: var(--bg3); border-radius: 2px; margin-top: 4px; overflow: hidden; }
  .cadence-fill { height: 100%; border-radius: 2px; transition: width 0.5s ease; }
  .fill-green { background: var(--green); }
  .fill-yellow { background: var(--yellow); }
  .fill-red { background: var(--red); }

  /* Event feed */
  .event-feed { height: 320px; overflow-y: auto; font-size: 12px; }
  .event-feed::-webkit-scrollbar { width: 6px; }
  .event-feed::-webkit-scrollbar-track { background: var(--bg3); }
  .event-feed::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
  .event-entry { display: flex; gap: 12px; padding: 4px 0; border-bottom: 1px solid var(--bg3); align-items: baseline; }
  .event-entry:last-child { border-bottom: none; }
  .event-ts { color: var(--dim); flex-shrink: 0; width: 185px; font-size: 11px; }
  .event-msg { flex: 1; }
  .evt-ok { color: var(--green); }
  .evt-error { color: var(--red); font-weight: bold; }
  .evt-warn { color: var(--yellow); }
  .evt-start { color: var(--cyan); font-weight: bold; }
  .evt-stop { color: var(--orange); font-weight: bold; }
  .evt-default { color: var(--text); }

  /* Safety banner */
  .safety-banner { background: rgba(63,185,80,0.06); border: 1px solid rgba(63,185,80,0.2); border-radius: 6px; padding: 8px 14px; font-size: 11px; color: var(--dim); display: flex; gap: 16px; flex-wrap: wrap; }
  .safety-item { display: flex; align-items: center; gap: 6px; }
  .safety-no { color: var(--red); font-weight: bold; }
  .safety-yes { color: var(--green); font-weight: bold; }

  /* Footer */
  .footer { text-align: center; font-size: 11px; color: var(--dim); margin-top: 12px; padding-top: 12px; border-top: 1px solid var(--border); }

  /* Responsive */
  @media (max-width: 900px) { .grid-3 { grid-template-columns: 1fr 1fr; } }
  @media (max-width: 600px) { .grid-3, .grid-2 { grid-template-columns: 1fr; } }
</style>
</head>
<body>
<div class="container">
  <div class="header">
    <div>
      <h1>HERMES RESEARCH WORKER</h1>
      <div class="tagline">Live Runtime Dashboard — Observability Only — No Runtime Authority</div>
    </div>
    <div class="live-indicator">
      <div class="pulse" id="pulse"></div>
      <span id="update-ts" style="font-size:11px; color: var(--dim)">connecting...</span>
    </div>
  </div>

  <div class="grid-3">
    <!-- Loop Status -->
    <div class="card">
      <div class="card-title">Loop Status</div>
      <div id="big-status" class="big-status">—</div>
      <div id="big-uptime" class="big-uptime">uptime: —</div>
      <div id="current-action" class="current-action">—</div>
      <div style="margin-top:12px;">
        <div class="metric-row">
          <span class="metric-label">Iteration</span>
          <span class="metric-value" id="iteration">—</span>
        </div>
        <div class="metric-row">
          <span class="metric-label">Heartbeat</span>
          <span class="metric-value" id="heartbeat-age">—</span>
        </div>
        <div class="metric-row">
          <span class="metric-label">Stop signal</span>
          <span class="metric-value" id="stop-req">—</span>
        </div>
      </div>
    </div>

    <!-- Cadence Timers -->
    <div class="card">
      <div class="card-title">Cadence Timers</div>
      <div id="cadence-rows"></div>
    </div>

    <!-- Health -->
    <div class="card">
      <div class="card-title">Health</div>
      <div class="metric-row">
        <span class="metric-label">Ollama</span>
        <span class="metric-value" id="ollama-status">—</span>
      </div>
      <div class="metric-row">
        <span class="metric-label">Model</span>
        <span class="metric-value" id="ollama-model" style="color:var(--cyan)">—</span>
      </div>
      <div class="metric-row">
        <span class="metric-label">Telegram</span>
        <span class="metric-value" id="telegram-status">—</span>
      </div>
      <div class="metric-row">
        <span class="metric-label">Stop file</span>
        <span class="metric-value" id="stop-file">—</span>
      </div>
      <div class="metric-row">
        <span class="metric-label">State file</span>
        <span class="metric-value" id="state-file">—</span>
      </div>
      <div style="margin-top:12px; padding-top:8px; border-top:1px solid var(--border);">
        <div class="metric-row">
          <span class="metric-label">Research only</span>
          <span class="metric-value safety-yes">● YES</span>
        </div>
        <div class="metric-row">
          <span class="metric-label">Trading</span>
          <span class="metric-value safety-no">○ NO</span>
        </div>
        <div class="metric-row">
          <span class="metric-label">Replay exec</span>
          <span class="metric-value safety-no">○ NO</span>
        </div>
      </div>
    </div>
  </div>

  <!-- Timestamps -->
  <div class="card grid-1">
    <div class="card-title">Last Refresh Timestamps</div>
    <div class="grid-3">
      <div>
        <div class="metric-row"><span class="metric-label">Continuity refresh</span></div>
        <div id="ts-continuity" style="color:var(--green); font-size:12px; margin-top:2px;">—</div>
      </div>
      <div>
        <div class="metric-row"><span class="metric-label">Stale check</span></div>
        <div id="ts-stale" style="color:var(--green); font-size:12px; margin-top:2px;">—</div>
      </div>
      <div>
        <div class="metric-row"><span class="metric-label">Ollama check</span></div>
        <div id="ts-ollama" style="color:var(--green); font-size:12px; margin-top:2px;">—</div>
      </div>
      <div>
        <div class="metric-row"><span class="metric-label">Telegram summary</span></div>
        <div id="ts-telegram" style="color:var(--dim); font-size:12px; margin-top:2px;">—</div>
      </div>
      <div>
        <div class="metric-row"><span class="metric-label">Last heartbeat</span></div>
        <div id="ts-heartbeat" style="color:var(--green); font-size:12px; margin-top:2px;">—</div>
      </div>
      <div>
        <div class="metric-row"><span class="metric-label">Loop started</span></div>
        <div id="ts-start" style="color:var(--dim); font-size:12px; margin-top:2px;">—</div>
      </div>
    </div>
  </div>

  <!-- Research Loop -->
  <div class="grid-3">
    <div class="card">
      <div class="card-title">Research Loop</div>
      <div id="research-loop-state" class="big-status">-</div>
      <div class="metric-row"><span class="metric-label">Cycle interval</span><span id="research-loop-interval" class="metric-value">-</span></div>
      <div class="metric-row"><span class="metric-label">Cycle count</span><span id="research-loop-cycles" class="metric-value">-</span></div>
    </div>
    <div class="card">
      <div class="card-title">Digest Status</div>
      <div class="metric-row"><span class="metric-label">Latest digest</span><span id="research-loop-digest" class="metric-value">-</span></div>
      <div class="metric-row"><span class="metric-label">Latest cycle</span><span id="research-loop-last-cycle" class="metric-value">-</span></div>
    </div>
    <div class="card">
      <div class="card-title">Loop Safety</div>
      <div class="metric-row"><span class="metric-label">Telegram</span><span id="research-loop-telegram" class="metric-value">-</span></div>
      <div class="metric-row"><span class="metric-label">Stop requested</span><span id="research-loop-stop" class="metric-value">-</span></div>
    </div>
    <div class="card">
      <div class="card-title">Watchlist Discovery</div>
      <div class="metric-row"><span class="metric-label">Provider</span><span id="watchlist-provider" class="metric-value">-</span></div>
      <div class="metric-row"><span class="metric-label">Candidates</span><span id="watchlist-candidates" class="metric-value">-</span></div>
      <div class="metric-row"><span class="metric-label">Bridged</span><span id="watchlist-bridged" class="metric-value">-</span></div>
      <div class="metric-row"><span class="metric-label">Proposals</span><span id="watchlist-proposals" class="metric-value">-</span></div>
    </div>
  </div>

  <!-- Cognition Dashboard -->
  <div class="grid-3">
    <div class="card">
      <div class="card-title">Frontier Pressure</div>
      <div id="cog-pressure" class="big-status">-</div>
      <div id="cog-pressure-title" style="font-size:12px; color:var(--dim); margin-top:6px;">-</div>
    </div>
    <div class="card">
      <div class="card-title">Proposal Queue</div>
      <div class="metric-row"><span class="metric-label">Draft proposals</span><span id="cog-proposals" class="metric-value">-</span></div>
      <div class="metric-row"><span class="metric-label">Non-draft</span><span id="cog-non-draft" class="metric-value">-</span></div>
    </div>
    <div class="card">
      <div class="card-title">Cognition Focus</div>
      <div id="cog-next-action" style="font-size:12px; line-height:1.45; color:var(--fg);">-</div>
    </div>
    <div class="card">
      <div class="card-title">Cognition Memory</div>
      <div class="metric-row"><span class="metric-label">Bounded items</span><span id="cog-memory-items" class="metric-value">-</span></div>
      <div id="cog-memory-scope" style="font-size:12px; color:var(--dim); margin-top:6px;">-</div>
    </div>
    <div class="card">
      <div class="card-title">Pressure History</div>
      <div class="metric-row"><span class="metric-label">History records</span><span id="cog-pressure-history" class="metric-value">-</span></div>
      <div id="cog-pressure-escalation" style="font-size:12px; color:var(--dim); margin-top:6px;">-</div>
    </div>
    <div class="card">
      <div class="card-title">Proposal Lifecycle</div>
      <div class="metric-row"><span class="metric-label">Allowed states</span><span id="cog-proposal-states" class="metric-value">-</span></div>
      <div id="cog-proposal-history" style="font-size:12px; color:var(--dim); margin-top:6px;">-</div>
    </div>
    <div class="card">
      <div class="card-title">Research Heatmap</div>
      <div class="metric-row"><span class="metric-label">Hotspots</span><span id="cog-heatmap-count" class="metric-value">-</span></div>
      <div id="cog-heatmap" style="font-size:12px; color:var(--dim); margin-top:6px;">-</div>
    </div>
    <div class="card">
      <div class="card-title">Agent Coordination</div>
      <div class="metric-row"><span class="metric-label">Agent roles</span><span id="cog-agent-roles" class="metric-value">-</span></div>
      <div id="cog-frontier-owners" style="font-size:12px; color:var(--dim); margin-top:6px;">-</div>
    </div>
    <div class="card">
      <div class="card-title">Cognition Arbitration</div>
      <div class="metric-row"><span class="metric-label">Conflict score</span><span id="cog-conflict-score" class="metric-value">-</span></div>
      <div id="cog-arbitration" style="font-size:12px; color:var(--dim); margin-top:6px;">-</div>
    </div>
    <div class="card">
      <div class="card-title">Cross-Frontier Intelligence</div>
      <div class="metric-row"><span class="metric-label">Dependency edges</span><span id="cog-cross-edges" class="metric-value">-</span></div>
      <div id="cog-pressure-propagation" style="font-size:12px; color:var(--dim); margin-top:6px;">-</div>
    </div>
    <div class="card">
      <div class="card-title">Cognition Quality</div>
      <div class="metric-row"><span class="metric-label">Continuity integrity</span><span id="cog-quality" class="metric-value">-</span></div>
      <div id="cog-quality-note" style="font-size:12px; color:var(--dim); margin-top:6px;">-</div>
    </div>
    <div class="card">
      <div class="card-title">Emergent Patterns</div>
      <div class="metric-row"><span class="metric-label">Motifs</span><span id="cog-emergent" class="metric-value">-</span></div>
      <div id="cog-emergent-note" style="font-size:12px; color:var(--dim); margin-top:6px;">-</div>
    </div>
    <div class="card">
      <div class="card-title">Cognitive Stability</div>
      <div class="metric-row"><span class="metric-label">Stability score</span><span id="cog-stability" class="metric-value">-</span></div>
      <div id="cog-stability-note" style="font-size:12px; color:var(--dim); margin-top:6px;">-</div>
    </div>
    <div class="card">
      <div class="card-title">Strategic Routing</div>
      <div class="metric-row"><span class="metric-label">Leverage zones</span><span id="cog-routing" class="metric-value">-</span></div>
      <div id="cog-routing-note" style="font-size:12px; color:var(--dim); margin-top:6px;">-</div>
    </div>
    <div class="card">
      <div class="card-title">Long Horizon Continuity</div>
      <div class="metric-row"><span class="metric-label">Continuity notes</span><span id="cog-horizon" class="metric-value">-</span></div>
      <div id="cog-horizon-note" style="font-size:12px; color:var(--dim); margin-top:6px;">-</div>
    </div>
  </div>

  <!-- Event Feed -->
  <div class="card grid-1">
    <div class="card-title">Live Event Feed</div>
    <div class="event-feed" id="event-feed">
      <div class="event-entry"><span class="event-ts">—</span><span class="event-msg evt-default">Connecting to Hermes runtime...</span></div>
    </div>
  </div>

  <!-- Safety Banner -->
  <div class="safety-banner">
    <div class="safety-item"><span class="safety-no">✗</span> Autonomous trading</div>
    <div class="safety-item"><span class="safety-no">✗</span> Replay execution</div>
    <div class="safety-item"><span class="safety-no">✗</span> Vault mutation</div>
    <div class="safety-item"><span class="safety-no">✗</span> Fact auto-promotion</div>
    <div class="safety-item"><span class="safety-no">✗</span> Runtime repo writes</div>
    <div class="safety-item"><span class="safety-yes">✓</span> Research advisory only</div>
    <div class="safety-item"><span class="safety-yes">✓</span> Localhost read-only dashboard</div>
  </div>

  <div class="footer">
    Hermes Research Worker — governed advisory-only runtime &nbsp;|&nbsp;
    Dashboard refreshes every 2s &nbsp;|&nbsp;
    <span id="footer-ts">—</span>
  </div>
</div>

<script>
const CADENCE = { continuity: 900, stale: 3600, ollama: 3600, telegram: 1800 };

function fmtDuration(secs) {
  if (!isFinite(secs) || secs < 0) return '—';
  secs = Math.floor(secs);
  if (secs < 60) return secs + 's';
  if (secs < 3600) return Math.floor(secs/60) + 'm ' + String(secs%60).padStart(2,'0') + 's';
  const h = Math.floor(secs/3600), rem = secs % 3600;
  return h + 'h ' + Math.floor(rem/60) + 'm ' + String(rem%60).padStart(2,'0') + 's';
}

function ageSecs(isoStr) {
  if (!isoStr) return Infinity;
  try { return (Date.now() - new Date(isoStr).getTime()) / 1000; } catch(e) { return Infinity; }
}

function fmtTs(isoStr) {
  if (!isoStr) return '<span style="color:var(--dim)">never</span>';
  const age = ageSecs(isoStr);
  const short = isoStr.replace('+00:00','Z').slice(0,23) + 'Z';
  const ageStr = fmtDuration(age);
  if (age < 300) return `<span style="color:var(--green)">${short}</span> <span style="color:var(--dim)">(${ageStr} ago)</span>`;
  if (age < 3600) return `<span style="color:var(--yellow)">${short}</span> <span style="color:var(--dim)">(${ageStr} ago)</span>`;
  return `<span style="color:var(--dim)">${short}</span> <span style="color:var(--red)">(${ageStr} ago)</span>`;
}

function statusBadge(s) {
  const map = {
    running: '<span class="badge badge-green">RUNNING</span>',
    stopped: '<span class="badge badge-red">STOPPED</span>',
    error: '<span class="badge badge-red">ERROR</span>',
    not_started: '<span class="badge badge-dim">NOT STARTED</span>',
    cooldown: '<span class="badge badge-yellow">COOLDOWN</span>',
  };
  return map[s] || `<span class="badge badge-dim">${s}</span>`;
}

function cadenceRow(label, lastTs, interval, enabled) {
  if (!enabled) return `<div class="metric-row"><span class="metric-label">${label}</span><span class="metric-value" style="color:var(--dim)">disabled</span></div>`;
  const elapsed = ageSecs(lastTs);
  const remaining = isFinite(elapsed) ? Math.max(0, interval - elapsed) : 0;
  const pct = isFinite(elapsed) ? Math.min(100, (elapsed / interval) * 100) : 100;
  const fillClass = remaining < 60 ? 'fill-red' : remaining < interval * 0.2 ? 'fill-yellow' : 'fill-green';
  const countdownStyle = remaining < 60 ? 'color:var(--red);font-weight:bold' : remaining < interval*0.2 ? 'color:var(--yellow)' : 'color:var(--green)';
  const label2 = !lastTs ? '<span style="color:var(--yellow)">pending</span>' : `<span style="${countdownStyle}">${fmtDuration(remaining)}</span>`;
  return `
    <div class="metric-row">
      <span class="metric-label">${label}</span>
      <span class="metric-value">${label2}</span>
    </div>
    <div class="cadence-bar"><div class="cadence-fill ${fillClass}" style="width:${pct}%"></div></div>`;
}

function evtClass(msg) {
  if (msg.includes('ERROR')) return 'evt-error';
  if (msg.includes('loop_start') || msg.includes('loop_stop')) return 'evt-start';
  if (msg.includes('STOP')) return 'evt-stop';
  if (msg.includes('=OK')) return 'evt-ok';
  if (msg.includes('WARN') || msg.includes('SKIPPED')) return 'evt-warn';
  return 'evt-default';
}

function renderHeartbeat(hbTs) {
  const age = ageSecs(hbTs);
  if (!isFinite(age)) return '<span style="color:var(--dim)">never</span>';
  if (age < 10) return `<span style="color:var(--green);font-weight:bold">${fmtDuration(age)} ago ●</span>`;
  if (age < 90) return `<span style="color:var(--green)">${fmtDuration(age)} ago</span>`;
  if (age < 300) return `<span style="color:var(--yellow)">${fmtDuration(age)} ago — SLOW</span>`;
  return `<span style="color:var(--red);font-weight:bold">${fmtDuration(age)} ago — STALE</span>`;
}

async function refresh() {
  try {
    const r = await fetch('/api/status');
    if (!r.ok) throw new Error('HTTP ' + r.status);
    const d = await r.json();

    // Header pulse
    document.getElementById('update-ts').textContent = new Date().toISOString().slice(0,19) + 'Z';

    // Loop status
    const ls = d.loop_status || 'not_started';
    document.getElementById('big-status').innerHTML = statusBadge(ls);
    const uptime = ageSecs(d.start_time);
    document.getElementById('big-uptime').textContent = 'uptime: ' + (isFinite(uptime) ? fmtDuration(uptime) : 'not started');
    document.getElementById('current-action').textContent = d.current_action || '—';
    document.getElementById('iteration').textContent = '#' + (d.iteration_count || 0).toLocaleString();
    document.getElementById('heartbeat-age').innerHTML = renderHeartbeat(d.last_heartbeat);
    document.getElementById('stop-req').innerHTML = d.stop_requested
      ? '<span class="badge badge-red">YES</span>'
      : '<span style="color:var(--green)">No</span>';

    // Cadence
    const tgEnabled = d.telegram_enabled || false;
    document.getElementById('cadence-rows').innerHTML =
      cadenceRow('Continuity', d.last_continuity_refresh, CADENCE.continuity, true) +
      cadenceRow('Stale check', d.last_stale_check, CADENCE.stale, true) +
      cadenceRow('Ollama check', d.last_ollama_check, CADENCE.ollama, true) +
      cadenceRow('Telegram', d.last_telegram_summary, CADENCE.telegram, tgEnabled);

    // Health
    const or = d.ollama_reachable;
    document.getElementById('ollama-status').innerHTML = or === true
      ? '<span style="color:var(--green)">● REACHABLE</span>'
      : or === false
      ? '<span style="color:var(--red)">○ UNREACHABLE</span>'
      : '<span style="color:var(--dim)">○ unknown</span>';
    document.getElementById('ollama-model').textContent = d.ollama_model || 'NONE';
    document.getElementById('telegram-status').innerHTML = tgEnabled
      ? '<span style="color:var(--green)">● enabled</span>'
      : '<span style="color:var(--dim)">○ disabled</span>';
    document.getElementById('stop-file').innerHTML = d.stop_requested
      ? '<span style="color:var(--red);font-weight:bold">● PRESENT</span>'
      : '<span style="color:var(--green)">○ absent</span>';
    document.getElementById('state-file').innerHTML = d.state_file_exists
      ? '<span style="color:var(--green)">● OK</span>'
      : '<span style="color:var(--red)">○ missing</span>';

    // Timestamps
    document.getElementById('ts-continuity').innerHTML = fmtTs(d.last_continuity_refresh);
    document.getElementById('ts-stale').innerHTML = fmtTs(d.last_stale_check);
    document.getElementById('ts-ollama').innerHTML = fmtTs(d.last_ollama_check);
    document.getElementById('ts-telegram').innerHTML = fmtTs(d.last_telegram_summary);
    document.getElementById('ts-heartbeat').innerHTML = fmtTs(d.last_heartbeat);
    document.getElementById('ts-start').innerHTML = fmtTs(d.start_time);

    // Research loop status
    const rl = d.research_loop || {};
    document.getElementById('research-loop-state').innerHTML = statusBadge(rl.loop_state || 'not_started');
    document.getElementById('research-loop-interval').textContent = rl.cycle_interval_seconds ? rl.cycle_interval_seconds + 's' : '-';
    document.getElementById('research-loop-cycles').textContent = rl.cycle_count ?? 0;
    document.getElementById('research-loop-digest').innerHTML = fmtTs(rl.last_digest_at);
    document.getElementById('research-loop-last-cycle').innerHTML = fmtTs(rl.last_cycle_at);
    document.getElementById('research-loop-telegram').textContent = rl.telegram_enabled === true ? 'enabled' : 'disabled';
    document.getElementById('research-loop-stop').innerHTML = rl.stop_requested
      ? '<span class="badge badge-red">YES</span>'
      : '<span style="color:var(--green)">No</span>';
    const wl = rl.watchlist_loop || {};
    document.getElementById('watchlist-provider').textContent = wl.provider || 'MOCK';
    document.getElementById('watchlist-candidates').textContent = wl.candidates_discovered ?? 0;
    document.getElementById('watchlist-bridged').textContent = wl.candidates_bridged ?? 0;
    document.getElementById('watchlist-proposals').textContent = wl.proposals_created ?? 0;

    // Cognition status
    const cog = d.cognition || {};
    const fp = cog.frontier_pressure || {};
    const hp = fp.highest_pressure || {};
    const pq = cog.proposal_queue || {};
    const sg = cog.session_guidance || {};
    const cm = cog.cognition_memory || {};
    const ph = cog.pressure_history || {};
    const prh = cog.proposal_history || {};
    const heat = cog.research_heatmap || {};
    const ac = cog.agent_coordination || {};
    const arb = cog.cognition_arbitration || {};
    const xfi = cog.cross_frontier_intelligence || {};
    const cq = cog.cognition_quality || {};
    const ep = cog.emergent_patterns || {};
    const cs = cog.cognitive_stability || {};
    const sr = cog.strategic_routing || {};
    const lh = cog.long_horizon_continuity || {};
    document.getElementById('cog-pressure').textContent = hp.urgency || 'UNKNOWN';
    document.getElementById('cog-pressure-title').textContent = hp.title || 'No frontier pressure loaded';
    document.getElementById('cog-proposals').textContent = pq.draft_count ?? '-';
    document.getElementById('cog-non-draft').textContent = pq.non_draft_count ?? '-';
    document.getElementById('cog-next-action').textContent = sg.next_best_cognition_action || 'No cognition guidance loaded';
    const memTotal = (cm.frontier_memory_count || 0) + (cm.proposal_memory_count || 0) + (cm.contradiction_memory_count || 0);
    document.getElementById('cog-memory-items').textContent = memTotal || '-';
    document.getElementById('cog-memory-scope').textContent = cm.memory_scope || 'No memory summary loaded';
    document.getElementById('cog-pressure-history').textContent = ph.pressure_history_count ?? '-';
    document.getElementById('cog-pressure-escalation').textContent = 'Escalation detected: ' + (ph.escalation_detected === true ? 'Yes' : ph.escalation_detected === false ? 'No' : 'unknown');
    document.getElementById('cog-proposal-states').textContent = Array.isArray(prh.allowed_states) ? prh.allowed_states.length : '-';
    document.getElementById('cog-proposal-history').textContent = prh.state_counts ? JSON.stringify(prh.state_counts) : 'No proposal history loaded';
    const hotspots = heat.operator_attention_hotspots || [];
    document.getElementById('cog-heatmap-count').textContent = hotspots.length || '-';
    document.getElementById('cog-heatmap').textContent = (heat.hottest_frontier || {}).title || 'No heatmap loaded';
    document.getElementById('cog-agent-roles').textContent = ac.agent_role_count ?? '-';
    document.getElementById('cog-frontier-owners').textContent = 'Frontier owners: ' + (ac.frontier_ownership_count ?? '-');
    document.getElementById('cog-conflict-score').textContent = arb.conflict_score ?? '-';
    document.getElementById('cog-arbitration').textContent = arb.arbitration_authority || 'No arbitration summary loaded';
    document.getElementById('cog-cross-edges').textContent = xfi.dependency_edge_count ?? '-';
    document.getElementById('cog-pressure-propagation').textContent = ((xfi.pressure_propagation || {}).propagation_model) || 'No propagation summary loaded';
    document.getElementById('cog-quality').textContent = cq.continuity_integrity_score ?? '-';
    document.getElementById('cog-quality-note').textContent = cq.quality_authority || 'No quality summary loaded';
    document.getElementById('cog-emergent').textContent = ep.motif_count ?? '-';
    document.getElementById('cog-emergent-note').textContent = ep.pattern_authority || 'No emergent pattern summary loaded';
    document.getElementById('cog-stability').textContent = cs.stability_score ?? '-';
    document.getElementById('cog-stability-note').textContent = 'Volatility: ' + (cs.contradiction_volatility ?? '-');
    const leverage = sr.high_leverage_frontiers || [];
    document.getElementById('cog-routing').textContent = leverage.length || '-';
    document.getElementById('cog-routing-note').textContent = sr.execution_authority ? 'Execution authority: ' + sr.execution_authority : 'No strategic routing loaded';
    document.getElementById('cog-horizon').textContent = lh.long_horizon_note_count ?? '-';
    document.getElementById('cog-horizon-note').textContent = lh.governance_mutation_authority ? 'Governance mutation: ' + lh.governance_mutation_authority : 'No long-horizon summary loaded';

    // Events
    const events = (d.recent_events || []).slice().reverse();
    if (events.length) {
      const html = events.map(e => {
        const parts = e.split(' ');
        const ts = parts[0] || '';
        const msg = parts.slice(1).join(' ') || e;
        return `<div class="event-entry"><span class="event-ts">${ts.replace('+00:00','Z').slice(0,23)}</span><span class="event-msg ${evtClass(msg)}">${msg}</span></div>`;
      }).join('');
      document.getElementById('event-feed').innerHTML = html;
    }

    document.getElementById('footer-ts').textContent = new Date().toISOString().slice(0,19) + 'Z';
  } catch(err) {
    document.getElementById('update-ts').textContent = 'error: ' + err.message;
  }
}

refresh();
setInterval(refresh, 2000);
</script>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# API data builder (extends runtime_status with extra fields for dashboard)
# ---------------------------------------------------------------------------

def _build_api_status() -> dict[str, Any]:
    from hermes_background_runtime import STATE_FILE
    state = runtime_status()

    # Derive current action from event log
    events: list[str] = state.get("recent_events", [])
    last_evt = events[-1] if events else ""
    if "continuity_refresh" in last_evt:
        action = "Refreshing continuity (research_state + task_queue)"
    elif "stale_check" in last_evt:
        action = "Checking stale research state"
    elif "ollama_check" in last_evt:
        action = "Ollama / Qwen health check"
    elif "telegram_summary" in last_evt:
        action = "Sending Telegram research summary"
    elif "loop_start" in last_evt:
        action = "Starting up — initial health checks"
    elif "loop_stop" in last_evt:
        action = "Loop stopping — clean shutdown"
    elif state.get("loop_status") == "running":
        action = "Idle — waiting for next cadence tick"
    else:
        action = f"Status: {state.get('loop_status', 'not_started')}"

    state["current_action"] = action
    state["state_file_exists"] = STATE_FILE.exists()
    state["telegram_enabled"] = state.get("loop_status") == "running"  # reflects actual telegram flag if we had it
    # Re-use the full event log for the feed
    state["recent_events"] = state.get("recent_events", [])
    state["cognition"] = build_cognition_status(write_outputs=False)
    state["research_loop"] = research_loop_status()
    return state


# ---------------------------------------------------------------------------
# HTTP handler
# ---------------------------------------------------------------------------

class _DashboardHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args: object) -> None:
        pass  # suppress default access log

    def do_GET(self) -> None:  # noqa: N802
        from urllib.parse import urlparse
        parsed = urlparse(self.path)
        path = parsed.path

        if path in ("/", "/dashboard"):
            self._serve_html()
        elif path == "/api/status":
            self._serve_json()
        elif path == "/health":
            self._send(200, "text/plain", b"OK")
        else:
            self._send(404, "text/plain", b"Not found")

    def _serve_html(self) -> None:
        self._send(200, "text/html; charset=utf-8", _HTML.encode("utf-8"))

    def _serve_json(self) -> None:
        try:
            data = _build_api_status()
            body = json.dumps(data, default=str).encode("utf-8")
            self._send(200, "application/json", body)
        except Exception as exc:
            body = json.dumps({"error": str(exc)}).encode("utf-8")
            self._send(500, "application/json", body)

    def _send(self, code: int, content_type: str, body: bytes) -> None:
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Content-Type-Options", "nosniff")
        # Strict localhost CORS only
        self.send_header("Access-Control-Allow-Origin", f"http://{BIND_HOST}")
        self.end_headers()
        self.wfile.write(body)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def run_web_dashboard(port: int = DEFAULT_PORT, stop_event: threading.Event | None = None) -> None:
    """
    Start the localhost-only read-only web dashboard.
    Blocking. Ctrl+C to stop.

    Safety: binds to 127.0.0.1 ONLY. Read-only GET endpoints only.
    No runtime authority. No writes.
    """
    server = HTTPServer((BIND_HOST, port), _DashboardHandler)
    url = f"http://{BIND_HOST}:{port}"
    print(f"  Hermes web dashboard: {url}")
    print(f"  Safety: localhost-only ({BIND_HOST}), read-only, no runtime authority")
    print(f"  Press Ctrl+C to stop.")
    print()
    try:
        if stop_event is None:
            server.serve_forever()
        else:
            server.timeout = 1
            while not stop_event.is_set() and not is_stop_requested():
                server.handle_request()
    except KeyboardInterrupt:
        server.shutdown()
        print("\n  Web dashboard stopped.")
    finally:
        server.server_close()
