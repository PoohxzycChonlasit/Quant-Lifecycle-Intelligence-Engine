"""
hermes_dashboard.py — Real-time terminal dashboard for governed Hermes runtime.

Observability-only. Read-only. No runtime authority.
Reads from runtime/HERMES_RUNTIME_STATE.json written by hermes_background_runtime.py.

Usage:
    python hermes_worker.py --dashboard
    python hermes_worker.py --runtime-ui
"""

from __future__ import annotations

import datetime
import json
import time
from pathlib import Path
from typing import Any

from rich.align import Align
from rich.columns import Columns
from rich.console import Console
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from hermes_background_runtime import (
    CONTINUITY_REFRESH_SECONDS,
    OLLAMA_CHECK_SECONDS,
    STALE_CHECK_SECONDS,
    STOP_FILE,
    STATE_FILE,
    TELEGRAM_SUMMARY_SECONDS,
    is_stop_requested,
    runtime_status,
)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

REFRESH_HZ = 1.0          # dashboard refresh rate (seconds)
EVENT_DISPLAY_COUNT = 18  # how many event log entries to show

HEADER_ART = (
    "[bold cyan]HERMES RESEARCH WORKER[/bold cyan]"
    "  [dim]|[/dim]  "
    "[bold green]LIVE RUNTIME DASHBOARD[/bold green]"
)

SAFETY_TAGLINE = (
    "[dim]governance:advisory-only  research:Yes  trading:[red]No[/red]"
    "  replay:[red]No[/red]  vault-mutation:[red]No[/red][/dim]"
)

# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------

def _now_utc() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc)


def _fmt_duration(seconds: float) -> str:
    if seconds == float("inf") or seconds < 0:
        return "—"
    s = int(seconds)
    if s < 60:
        return f"{s}s"
    if s < 3600:
        return f"{s // 60}m {s % 60:02d}s"
    h, rem = divmod(s, 3600)
    return f"{h}h {rem // 60}m {rem % 60:02d}s"


def _seconds_since(ts: str | None) -> float:
    if not ts:
        return float("inf")
    try:
        past = datetime.datetime.fromisoformat(ts)
        return (_now_utc() - past).total_seconds()
    except Exception:
        return float("inf")


def _seconds_until_next(last_ts: str | None, interval: int) -> float:
    elapsed = _seconds_since(last_ts)
    if elapsed == float("inf"):
        return 0.0
    remaining = interval - elapsed
    return max(0.0, remaining)


def _heartbeat_ago(last_hb: str | None) -> tuple[str, str]:
    """Returns (display_str, style)."""
    age = _seconds_since(last_hb)
    if age == float("inf"):
        return "never", "dim"
    if age < 10:
        return f"{age:.0f}s ago [blink]●[/blink]", "bold green"
    if age < 90:
        return f"{_fmt_duration(age)} ago", "green"
    if age < 300:
        return f"{_fmt_duration(age)} ago — SLOW", "yellow"
    return f"{_fmt_duration(age)} ago — STALE", "bold red"


def _loop_status_style(status: str) -> str:
    styles = {
        "running": "bold green",
        "stopped": "bold red",
        "error": "bold red",
        "not_started": "dim",
        "cooldown": "yellow",
    }
    return styles.get(status, "white")


def _bool_indicator(value: object, true_color: str = "green", false_color: str = "red") -> str:
    if value:
        return f"[{true_color}]● YES[/{true_color}]"
    return f"[{false_color}]○ NO[/{false_color}]"


def _derive_current_action(state: dict[str, Any]) -> str:
    """Infer what Hermes is currently doing from recent event log."""
    events: list[str] = state.get("event_log", [])
    if not events:
        return "Idle — waiting for first tick"
    last = events[-1]
    if "continuity_refresh" in last:
        return "Refreshing continuity (research_state + task_queue)"
    if "stale_check" in last:
        return "Checking stale research state"
    if "ollama_check" in last:
        return "Ollama / Qwen health check"
    if "telegram_summary" in last:
        return "Sending Telegram research summary"
    if "loop_start" in last:
        return "Starting up — initial health checks"
    if "loop_stop" in last:
        return "Loop stopping — clean shutdown"
    loop_status = state.get("loop_status", "not_started")
    if loop_status == "running":
        return "Idle — waiting for next cadence tick"
    return f"Status: {loop_status}"


# ---------------------------------------------------------------------------
# Panel builders
# ---------------------------------------------------------------------------

def _build_header() -> Panel:
    content = Align.center(
        Text.from_markup(f"{HEADER_ART}\n{SAFETY_TAGLINE}"),
        vertical="middle",
    )
    return Panel(content, style="bold", height=4)


def _build_loop_status_panel(state: dict[str, Any]) -> Panel:
    loop_status = state.get("loop_status", "not_started")
    style = _loop_status_style(loop_status)
    start_time = state.get("start_time")
    uptime_secs = _seconds_since(start_time) if start_time else float("inf")
    uptime_str = _fmt_duration(uptime_secs) if uptime_secs != float("inf") else "not started"
    hb_str, hb_style = _heartbeat_ago(state.get("last_heartbeat"))
    iteration = state.get("iteration_count", 0)
    stop_req = is_stop_requested()
    current_action = _derive_current_action(state)

    tbl = Table.grid(padding=(0, 1))
    tbl.add_column(style="dim", width=16)
    tbl.add_column()
    tbl.add_row("Status", Text(loop_status.upper(), style=style))
    tbl.add_row("Uptime", uptime_str)
    tbl.add_row("Iteration", f"#{iteration:,}")
    tbl.add_row("Heartbeat", Text.from_markup(f"[{hb_style}]{hb_str}[/{hb_style}]"))
    tbl.add_row("Stop signal", Text("YES — stopping soon", style="bold red") if stop_req else Text("No", style="green"))
    tbl.add_row("", "")
    tbl.add_row("Doing now", Text(current_action, style="italic cyan"))

    return Panel(tbl, title="[bold]Loop Status[/bold]", border_style="cyan")


def _build_cadence_panel(state: dict[str, Any]) -> Panel:
    loop_status = state.get("loop_status", "not_started")
    running = loop_status == "running"

    def _row(label: str, last_ts: str | None, interval: int, enabled: bool = True) -> tuple:
        if not enabled:
            return label, "[dim]disabled[/dim]", "[dim]—[/dim]"
        if not running:
            return label, "[dim]not running[/dim]", "[dim]—[/dim]"
        elapsed = _seconds_since(last_ts)
        remaining = _seconds_until_next(last_ts, interval)
        if elapsed == float("inf"):
            status_str = "[yellow]pending (first run)[/yellow]"
            countdown = "[yellow]at next tick[/yellow]"
        elif remaining < 60:
            status_str = "[bold green]DUE NOW[/bold green]"
            countdown = f"[bold green]{_fmt_duration(remaining)}[/bold green]"
        elif remaining < interval * 0.2:
            status_str = "[yellow]soon[/yellow]"
            countdown = f"[yellow]{_fmt_duration(remaining)}[/yellow]"
        else:
            status_str = "[green]OK[/green]"
            countdown = f"[dim]{_fmt_duration(remaining)}[/dim]"
        return label, status_str, countdown

    tg_enabled = state.get("telegram_enabled", False)

    tbl = Table.grid(padding=(0, 1))
    tbl.add_column(style="dim", width=14)
    tbl.add_column(width=18)
    tbl.add_column(justify="right")

    rows = [
        _row("Continuity", state.get("last_continuity_refresh"), CONTINUITY_REFRESH_SECONDS),
        _row("Stale check", state.get("last_stale_check"), STALE_CHECK_SECONDS),
        _row("Ollama check", state.get("last_ollama_check"), OLLAMA_CHECK_SECONDS),
        _row("Telegram", state.get("last_telegram_summary"), TELEGRAM_SUMMARY_SECONDS, tg_enabled),
    ]
    for label, status, countdown in rows:
        tbl.add_row(label, Text.from_markup(status), Text.from_markup(f"next in {countdown}"))

    return Panel(tbl, title="[bold]Cadence Timers[/bold]", border_style="blue")


def _build_health_panel(state: dict[str, Any]) -> Panel:
    ollama_reachable = state.get("ollama_reachable")
    ollama_model = state.get("ollama_model") or "NONE"
    telegram = state.get("telegram_enabled", False)
    stop_file_exists = is_stop_requested()
    state_file_ok = STATE_FILE.exists()

    tbl = Table.grid(padding=(0, 1))
    tbl.add_column(style="dim", width=14)
    tbl.add_column()

    ollama_status_str = (
        "[green]● REACHABLE[/green]" if ollama_reachable
        else "[red]○ UNREACHABLE[/red]" if ollama_reachable is False
        else "[dim]○ unknown[/dim]"
    )
    tbl.add_row("Ollama", Text.from_markup(ollama_status_str))
    tbl.add_row("Model", Text(ollama_model, style="cyan"))
    tbl.add_row(
        "Telegram",
        Text.from_markup("[green]● enabled[/green]" if telegram else "[dim]○ disabled[/dim]"),
    )
    tbl.add_row(
        "Stop file",
        Text.from_markup("[bold red]● PRESENT[/bold red]" if stop_file_exists else "[green]○ absent[/green]"),
    )
    tbl.add_row(
        "State file",
        Text.from_markup("[green]● OK[/green]" if state_file_ok else "[red]○ missing[/red]"),
    )
    tbl.add_row("", "")
    tbl.add_row("Research only", Text.from_markup("[green]● Yes[/green]"))
    tbl.add_row("Trading", Text.from_markup("[red]○ No[/red]"))

    return Panel(tbl, title="[bold]Health[/bold]", border_style="green")


def _build_timestamps_panel(state: dict[str, Any]) -> Panel:
    def _fmt_ts(ts: str | None) -> str:
        if not ts:
            return "[dim]never[/dim]"
        age = _seconds_since(ts)
        short_ts = ts.replace("+00:00", "Z")[:23] + "Z" if ts else ""
        age_str = _fmt_duration(age)
        if age < 300:
            return f"[green]{short_ts}[/green] [dim]({age_str} ago)[/dim]"
        if age < 3600:
            return f"[yellow]{short_ts}[/yellow] [dim]({age_str} ago)[/dim]"
        return f"[dim]{short_ts}[/dim] [red]({age_str} ago)[/red]"

    tbl = Table.grid(padding=(0, 1))
    tbl.add_column(style="dim", width=22)
    tbl.add_column()

    tbl.add_row("Last continuity", Text.from_markup(_fmt_ts(state.get("last_continuity_refresh"))))
    tbl.add_row("Last stale check", Text.from_markup(_fmt_ts(state.get("last_stale_check"))))
    tbl.add_row("Last Ollama check", Text.from_markup(_fmt_ts(state.get("last_ollama_check"))))
    tbl.add_row("Last Telegram", Text.from_markup(_fmt_ts(state.get("last_telegram_summary"))))
    tbl.add_row("Last heartbeat", Text.from_markup(_fmt_ts(state.get("last_heartbeat"))))
    tbl.add_row("Loop started", Text.from_markup(_fmt_ts(state.get("start_time"))))

    return Panel(tbl, title="[bold]Last Refresh Timestamps[/bold]", border_style="magenta")


def _build_event_feed_panel(state: dict[str, Any]) -> Panel:
    events: list[str] = state.get("event_log", [])
    recent = events[-EVENT_DISPLAY_COUNT:] if events else []

    tbl = Table.grid(padding=(0, 1))
    tbl.add_column(width=28, style="dim")
    tbl.add_column()

    if not recent:
        tbl.add_row("—", "[dim]no events yet — start --background-runtime first[/dim]")
    else:
        for entry in reversed(recent):
            parts = entry.split(" ", 1)
            ts_part = parts[0] if len(parts) > 1 else ""
            evt_part = parts[1] if len(parts) > 1 else parts[0]
            short_ts = ts_part.replace("+00:00", "Z")[:23] if ts_part else ""

            if "ERROR" in evt_part:
                style = "bold red"
            elif "loop_start" in evt_part or "loop_stop" in evt_part:
                style = "bold yellow"
            elif "continuity_refresh=OK" in evt_part:
                style = "bold green"
            elif "ollama_check=OK" in evt_part:
                style = "green"
            elif "stale_check" in evt_part:
                style = "cyan"
            elif "telegram" in evt_part:
                style = "blue"
            elif "STOP" in evt_part:
                style = "bold red"
            else:
                style = "white"

            tbl.add_row(
                Text(short_ts, style="dim"),
                Text(evt_part, style=style),
            )

    return Panel(tbl, title="[bold]Live Event Feed[/bold]", border_style="yellow")


def _build_footer(tick: int) -> Panel:
    dots = "●" * ((tick % 3) + 1) + "○" * (3 - (tick % 3) - 1)
    content = Align.center(
        Text.from_markup(
            f"[dim]Press [bold]Ctrl+C[/bold] to exit dashboard  •  "
            f"Refreshes every {REFRESH_HZ:.0f}s  •  "
            f"Read-only observability  •  {dots}[/dim]"
        )
    )
    return Panel(content, height=3, style="dim")


# ---------------------------------------------------------------------------
# Layout assembly
# ---------------------------------------------------------------------------

def _build_layout(state: dict[str, Any], tick: int) -> Layout:
    layout = Layout()

    layout.split_column(
        Layout(name="header", size=4),
        Layout(name="top_row", size=11),
        Layout(name="timestamps", size=9),
        Layout(name="events", size=EVENT_DISPLAY_COUNT + 4),
        Layout(name="footer", size=3),
    )

    layout["top_row"].split_row(
        Layout(name="loop_status", ratio=4),
        Layout(name="cadence", ratio=4),
        Layout(name="health", ratio=3),
    )

    layout["header"].update(_build_header())
    layout["loop_status"].update(_build_loop_status_panel(state))
    layout["cadence"].update(_build_cadence_panel(state))
    layout["health"].update(_build_health_panel(state))
    layout["timestamps"].update(_build_timestamps_panel(state))
    layout["events"].update(_build_event_feed_panel(state))
    layout["footer"].update(_build_footer(tick))

    return layout


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

def run_dashboard(refresh_seconds: float = REFRESH_HZ) -> None:
    """
    Start the live rich terminal dashboard.
    Blocking. Press Ctrl+C to exit.
    Observability-only — zero writes, zero runtime authority.
    """
    console = Console()

    if not STATE_FILE.exists():
        console.print(
            Panel(
                "[yellow]No runtime state file found.[/yellow]\n\n"
                "Start the background loop first:\n"
                "  [bold cyan]python hermes_worker.py --background-runtime[/bold cyan]\n\n"
                "Then run the dashboard in a second terminal:\n"
                "  [bold cyan]python hermes_worker.py --dashboard[/bold cyan]",
                title="[bold red]Hermes Not Running[/bold red]",
                border_style="red",
            )
        )
        # Still start dashboard — it will show not_started state
        console.print("[dim]Starting dashboard in observe-only mode...[/dim]")
        time.sleep(2)

    tick = 0
    try:
        with Live(
            console=console,
            screen=True,
            auto_refresh=False,
            transient=False,
        ) as live:
            while not is_stop_requested():
                state = runtime_status()
                layout = _build_layout(state, tick)
                live.update(layout, refresh=True)
                tick += 1
                time.sleep(refresh_seconds)

    except KeyboardInterrupt:
        console.print("\n[dim]Dashboard exited. Background loop continues running.[/dim]")
