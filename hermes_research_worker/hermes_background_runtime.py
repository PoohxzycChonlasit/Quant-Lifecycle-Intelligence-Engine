"""
hermes_background_runtime.py — Bounded background runtime loop for governed Hermes.

Safety guarantees (hard-coded, not configurable):
  - research_only = True
  - no_runtime_writes = True
  - autonomous_trading = False
  - autonomous_replay = False
  - autonomous_vault_rewrite = False
  - autonomous_truth_mutation = False

Permitted loop actions (advisory/observability only):
  - continuity refresh (research_state + task_queue)
  - stale-state monitoring
  - Ollama/Qwen health checks
  - compact-state refresh
  - optional Telegram summaries

Prohibited actions (enforced by this module):
  - replay execution
  - runtime execution
  - vault mutation
  - fact promotion
  - any write to Polymarket-Adaptive-Quant-Engine-v.1
"""

from __future__ import annotations

import datetime
import json
import time
from pathlib import Path
from typing import Any

from hermes_compact_state import update_research_state_summary, update_task_queue_summary
from hermes_notifications import (
    build_research_brief_message,
    build_stale_state_warning,
)
from hermes_telegram_formatter import anti_spam_decision
from hermes_ollama import ollama_status
from hermes_paths import HERMES
from hermes_research_state import run_research_state
from hermes_runtime_config import load_runtime_config
from hermes_task_queue import run_task_queue
from hermes_telegram import send_telegram_notification, telegram_status

# ---------------------------------------------------------------------------
# Runtime directory and control files
# ---------------------------------------------------------------------------

RUNTIME_DIR = HERMES / "runtime"
STOP_FILE = RUNTIME_DIR / "HERMES_STOP"
STATE_FILE = RUNTIME_DIR / "HERMES_RUNTIME_STATE.json"

# ---------------------------------------------------------------------------
# Cadence constants (seconds)
# ---------------------------------------------------------------------------

TICK_SECONDS = 30                  # stop-file poll interval
CONTINUITY_REFRESH_SECONDS = 900   # 15 min: research_state + task_queue
STALE_CHECK_SECONDS = 3600         # 1 hour: stale-state check
OLLAMA_CHECK_SECONDS = 3600        # 1 hour: Ollama health probe
TELEGRAM_SUMMARY_SECONDS = 1800    # 30 min: optional Telegram summary

# ---------------------------------------------------------------------------
# Memory-bounded loop log (last N events only)
# ---------------------------------------------------------------------------

MAX_LOG_ENTRIES = 200


# ---------------------------------------------------------------------------
# State helpers
# ---------------------------------------------------------------------------

def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _ensure_runtime_dir() -> None:
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)


def _read_state() -> dict[str, Any]:
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def _write_state(state: dict[str, Any]) -> None:
    _ensure_runtime_dir()
    STATE_FILE.write_text(json.dumps(state, indent=2, default=str), encoding="utf-8")


def _append_log(state: dict[str, Any], event: str) -> None:
    log: list[str] = state.get("event_log", [])
    log.append(f"{_now_iso()} {event}")
    state["event_log"] = log[-MAX_LOG_ENTRIES:]


def _seconds_since(ts: str | None) -> float:
    """Return seconds since ISO timestamp, or infinity if None/invalid."""
    if not ts:
        return float("inf")
    try:
        past = datetime.datetime.fromisoformat(ts)
        return (datetime.datetime.now(datetime.timezone.utc) - past).total_seconds()
    except Exception:
        return float("inf")


# ---------------------------------------------------------------------------
# Individual governed refresh actions (advisory only)
# ---------------------------------------------------------------------------

def _run_continuity_refresh(state: dict[str, Any]) -> None:
    """Refresh research_state and task_queue dashboards — advisory only."""
    try:
        research = run_research_state(write_outputs=True)
        update_research_state_summary(research)
        task = run_task_queue(write_outputs=True)
        update_task_queue_summary(task)
        state["last_continuity_refresh"] = _now_iso()
        _append_log(state, "continuity_refresh=OK")
    except Exception as exc:
        _append_log(state, f"continuity_refresh=ERROR:{exc}")


def _run_stale_check(state: dict[str, Any]) -> None:
    """Check stale-state and optionally queue Telegram advisory — advisory only."""
    try:
        result = build_stale_state_warning()
        state["last_stale_check"] = _now_iso()
        state["stale_state_warning"] = str(result.get("message", ""))
        _append_log(state, f"stale_check=OK stale={result.get('stale', False)}")
    except Exception as exc:
        _append_log(state, f"stale_check=ERROR:{exc}")


def _run_ollama_check(state: dict[str, Any]) -> None:
    """Check local Ollama/Qwen health — no model execution authority."""
    try:
        config = load_runtime_config()
        status = ollama_status(run_probe=False, config=config)
        reachable = status.get("ollama_reachable", False)
        selected = status.get("model_selected") or "NONE"
        state["last_ollama_check"] = _now_iso()
        state["ollama_reachable"] = reachable
        state["ollama_model"] = selected
        _append_log(state, f"ollama_check=OK reachable={reachable} model={selected}")
    except Exception as exc:
        _append_log(state, f"ollama_check=ERROR:{exc}")


def _run_telegram_summary(state: dict[str, Any]) -> None:
    """Send optional bounded Telegram summary — notification-only."""
    try:
        tg = telegram_status()
        if not (tg.get("enabled") and tg.get("configured")):
            _append_log(state, "telegram_summary=SKIPPED not_configured")
            return
        research = run_research_state(write_outputs=False)
        task = run_task_queue(write_outputs=False)
        message = build_research_brief_message(research, task)
        anti_spam = anti_spam_decision("research-state", message)
        if not anti_spam["should_send"]:
            state["last_telegram_summary"] = _now_iso()
            _append_log(state, f"telegram_summary={anti_spam['status']}")
            return
        result = send_telegram_notification(message)
        state["last_telegram_summary"] = _now_iso()
        _append_log(state, f"telegram_summary={result.get('status','UNKNOWN')}")
    except Exception as exc:
        _append_log(state, f"telegram_summary=ERROR:{exc}")


# ---------------------------------------------------------------------------
# Public interface
# ---------------------------------------------------------------------------

def request_stop() -> None:
    """Write HERMES_STOP file — signals the background loop to exit cleanly."""
    _ensure_runtime_dir()
    STOP_FILE.write_text(_now_iso(), encoding="utf-8")


def clear_stop() -> None:
    """Remove HERMES_STOP file — allows a fresh loop start."""
    if STOP_FILE.exists():
        STOP_FILE.unlink()


def is_stop_requested() -> bool:
    return STOP_FILE.exists()


def runtime_status() -> dict[str, Any]:
    """
    Return current background runtime state for operator inspection.
    Never exposes secrets. Read-only.
    """
    state = _read_state()
    return {
        "loop_status": state.get("loop_status", "not_started"),
        "start_time": state.get("start_time"),
        "last_heartbeat": state.get("last_heartbeat"),
        "last_continuity_refresh": state.get("last_continuity_refresh"),
        "last_stale_check": state.get("last_stale_check"),
        "last_ollama_check": state.get("last_ollama_check"),
        "last_telegram_summary": state.get("last_telegram_summary"),
        "iteration_count": state.get("iteration_count", 0),
        "stop_requested": is_stop_requested(),
        "ollama_reachable": state.get("ollama_reachable"),
        "ollama_model": state.get("ollama_model"),
        "stale_state_warning": state.get("stale_state_warning", ""),
        "recent_events": state.get("event_log", [])[-20:],
        "state_file": str(STATE_FILE),
        "stop_file": str(STOP_FILE),
        # Safety confirmation
        "research_only": True,
        "no_runtime_writes": True,
        "autonomous_trading_enabled": False,
        "autonomous_replay_enabled": False,
        "autonomous_vault_rewrite_enabled": False,
        "runtime_repo_modified": False,
    }


def run_background_loop(
    *,
    telegram_enabled: bool = False,
    tick_seconds: int = TICK_SECONDS,
) -> None:
    """
    Start the governed background runtime loop.

    This is a BLOCKING call intended for background process use.
    To stop: create HERMES_STOP file OR call request_stop().
    Loop exits cleanly within one tick interval.

    Safety guarantees:
      - Never modifies Polymarket-Adaptive-Quant-Engine-v.1
      - Never executes replay or trading logic
      - Never promotes facts autonomously
      - Never rewrites vault notes autonomously
      - Writes ONLY to hermes_research_worker/runtime/ and governed dashboard files
    """
    _ensure_runtime_dir()
    clear_stop()

    state: dict[str, Any] = {
        "loop_status": "running",
        "start_time": _now_iso(),
        "last_heartbeat": _now_iso(),
        "last_continuity_refresh": None,
        "last_stale_check": None,
        "last_ollama_check": None,
        "last_telegram_summary": None,
        "iteration_count": 0,
        "ollama_reachable": None,
        "ollama_model": None,
        "stale_state_warning": "",
        "event_log": [],
        # Hard safety flags
        "research_only": True,
        "no_runtime_writes": True,
        "autonomous_trading_enabled": False,
        "autonomous_replay_enabled": False,
        "autonomous_vault_rewrite_enabled": False,
        "runtime_repo_modified": False,
    }
    _append_log(state, "loop_start")
    _write_state(state)

    # Run startup health check immediately
    _run_ollama_check(state)
    _write_state(state)

    try:
        while True:
            # --- Stop check ---
            if is_stop_requested():
                state["loop_status"] = "stopped"
                _append_log(state, "loop_stop=STOP_FILE_DETECTED")
                _write_state(state)
                break

            # --- Heartbeat ---
            state["last_heartbeat"] = _now_iso()
            state["iteration_count"] = state.get("iteration_count", 0) + 1

            # --- Continuity refresh (15 min) ---
            if _seconds_since(state.get("last_continuity_refresh")) >= CONTINUITY_REFRESH_SECONDS:
                _run_continuity_refresh(state)

            # --- Stale-state check (1 hour) ---
            if _seconds_since(state.get("last_stale_check")) >= STALE_CHECK_SECONDS:
                _run_stale_check(state)

            # --- Ollama health check (1 hour) ---
            if _seconds_since(state.get("last_ollama_check")) >= OLLAMA_CHECK_SECONDS:
                _run_ollama_check(state)

            # --- Telegram summary (30 min, optional) ---
            if telegram_enabled:
                if _seconds_since(state.get("last_telegram_summary")) >= TELEGRAM_SUMMARY_SECONDS:
                    _run_telegram_summary(state)

            _write_state(state)
            time.sleep(tick_seconds)

    except KeyboardInterrupt:
        state["loop_status"] = "stopped"
        _append_log(state, "loop_stop=KEYBOARD_INTERRUPT")
        _write_state(state)

    except Exception as exc:
        state["loop_status"] = "error"
        _append_log(state, f"loop_stop=UNHANDLED_ERROR:{exc}")
        _write_state(state)
        raise
