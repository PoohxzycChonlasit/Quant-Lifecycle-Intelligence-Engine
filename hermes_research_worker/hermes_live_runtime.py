"""
hermes_live_runtime.py — Unified single-command live runtime for governed Hermes.

Orchestrates:
  - Background runtime loop
  - Terminal rich dashboard
  - Localhost web dashboard
  - Telegram notifications (optional)
  - Lightweight runtime supervisor
  - Coordinated graceful shutdown

Usage:
    python hermes_worker.py --live                   # full profile
    python hermes_worker.py --live --headless        # no terminal UI
    python hermes_worker.py --live --telegram        # enable Telegram
    python hermes_worker.py --live --dashboard-only  # terminal UI only (no web)
    python hermes_worker.py --live --profile minimal # runtime loop only

Safety guarantees (non-configurable):
  - research_only = True
  - no_runtime_writes = True
  - autonomous_trading_enabled = False
  - autonomous_replay_enabled = False
  - autonomous_vault_rewrite_enabled = False
  - never writes to Polymarket-Adaptive-Quant-Engine-v.1
"""

from __future__ import annotations

import threading
import time
import sys
import webbrowser
from dataclasses import dataclass, field
from typing import Any

from rich.align import Align
from rich.console import Console
from rich.panel import Panel
from rich.rule import Rule
from rich.table import Table
from rich.text import Text

from hermes_background_runtime import (
    STOP_FILE,
    STATE_FILE,
    clear_stop,
    is_stop_requested,
    request_stop,
    run_background_loop,
    runtime_status,
)
from hermes_dashboard import run_dashboard
from hermes_ollama import ollama_status
from hermes_research_scheduler import (
    clear_loop_stop,
    request_loop_stop,
    research_loop_status,
    run_research_loop,
)
from hermes_runtime_config import load_runtime_config
from hermes_web_dashboard import BIND_HOST, DEFAULT_PORT, run_web_dashboard

# ---------------------------------------------------------------------------
# Runtime profiles
# ---------------------------------------------------------------------------

PROFILES: dict[str, dict[str, Any]] = {
    "full": {
        "terminal_dashboard": True,
        "web_dashboard": True,
        "telegram": False,
        "description": "Full: runtime loop + terminal dashboard + web dashboard",
    },
    "dashboard": {
        "terminal_dashboard": True,
        "web_dashboard": False,
        "telegram": False,
        "description": "Dashboard: runtime loop + terminal dashboard only",
    },
    "headless": {
        "terminal_dashboard": False,
        "web_dashboard": True,
        "telegram": False,
        "description": "Headless: runtime loop + web dashboard (no terminal UI)",
    },
    "minimal": {
        "terminal_dashboard": False,
        "web_dashboard": False,
        "telegram": False,
        "description": "Minimal: runtime loop only",
    },
    "telegram": {
        "terminal_dashboard": True,
        "web_dashboard": True,
        "telegram": True,
        "description": "Telegram: full stack + Telegram notifications",
    },
}

# ---------------------------------------------------------------------------
# Supervisor constants
# ---------------------------------------------------------------------------

SUPERVISOR_TICK = 15       # seconds between health checks
MAX_RESTART_ATTEMPTS = 3   # max supervised restarts before giving up
THREAD_JOIN_TIMEOUT = 8    # seconds to wait for thread cleanup on shutdown
DEFAULT_RESEARCH_CYCLE_INTERVAL = 900

# ---------------------------------------------------------------------------
# Service registry
# ---------------------------------------------------------------------------

@dataclass
class _ServiceState:
    name: str
    thread: threading.Thread | None = None
    started: bool = False
    restart_count: int = 0
    last_error: str = ""
    status: str = "not_started"  # not_started | running | stopped | error | restarting


# ---------------------------------------------------------------------------
# Startup banner
# ---------------------------------------------------------------------------

_BANNER = r"""
  _   _  _____  ____  __  __  _____  ____
 | | | || ____||  _ \|  \/  || ____||  _ \
 | |_| ||  _|  | |_) | |\/| ||  _|  | |_) |
 |  _  || |___ |  _ < | |  | || |___ |  _ <
 |_| |_||_____||_| \_\|_|  |_||_____||_| \_\
"""


def _make_console() -> Console:
    try:
        if getattr(sys.stdout, "encoding", "").lower() != "utf-8":
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    return Console()

def _print_banner(console: Console, profile_name: str, web_port: int) -> None:
    console.print()
    console.print(Rule(style="cyan"))
    console.print(Align.center(Text(_BANNER.strip(), style="bold cyan")))
    console.print(Align.center(Text("RESEARCH WORKER — LIVE RUNTIME", style="bold white")))
    console.print(Align.center(Text("governance-first  ·  advisory-only  ·  research-only", style="dim")))
    console.print(Rule(style="cyan"))
    console.print()

    tbl = Table.grid(padding=(0, 2))
    tbl.add_column(style="dim", width=20)
    tbl.add_column()
    tbl.add_row("Profile", Text(profile_name.upper(), style="bold cyan"))
    tbl.add_row("Web dashboard", Text(f"http://{BIND_HOST}:{web_port}", style="blue underline"))
    tbl.add_row("Stop", Text("Ctrl+C for graceful shutdown", style="dim"))
    tbl.add_row("Research only", Text("● Yes", style="green"))
    tbl.add_row("Trading auth", Text("○ No", style="red"))
    tbl.add_row("Replay exec", Text("○ No", style="red"))
    console.print(Panel(tbl, title="[bold]Hermes Live Runtime[/bold]", border_style="cyan"))
    console.print()


def _print_startup_health(console: Console) -> dict[str, Any]:
    console.print("[dim]Running startup health checks...[/dim]")
    config = load_runtime_config()
    status = ollama_status(run_probe=False, config=config)
    reachable = status.get("ollama_reachable", False)
    model = status.get("model_selected") or "NONE"

    tbl = Table.grid(padding=(0, 2))
    tbl.add_column(style="dim", width=20)
    tbl.add_column()
    tbl.add_row(
        "Ollama",
        Text("● REACHABLE", style="green") if reachable else Text("○ UNREACHABLE", style="yellow"),
    )
    tbl.add_row("Model", Text(model, style="cyan"))
    tbl.add_row(
        "Compact state",
        Text("● OK", style="green") if STATE_FILE.parent.parent.exists() else Text("checking...", style="dim"),
    )
    console.print(tbl)
    console.print()
    return status


def _print_services_starting(
    console: Console,
    profile: dict[str, Any],
    web_port: int,
    research_decision: dict[str, Any],
    research_cycle_interval: int,
) -> None:
    services = ["[green]●[/green] Runtime loop (15m continuity · 1h stale · heartbeat)"]
    if profile.get("web_dashboard"):
        services.append(f"[green]●[/green] Web dashboard → http://{BIND_HOST}:{web_port}")
    if research_decision.get("start"):
        services.append(
            f"[green]*[/green] Research loop scheduler ({research_cycle_interval}s cycle)"
        )
    elif research_decision.get("reason") == "already_running":
        services.append("[yellow]*[/yellow] Research loop already running (duplicate skipped)")
    else:
        services.append("[dim]-[/dim] Research loop scheduler (disabled)")
    if profile.get("telegram"):
        services.append("[green]●[/green] Telegram notifications (30m interval)")
    else:
        services.append("[dim]○[/dim] Telegram (disabled — pass --telegram to enable)")
    if profile.get("terminal_dashboard"):
        services.append("[green]●[/green] Terminal dashboard (transitioning...)")
    else:
        services.append("[dim]○[/dim] Terminal dashboard (headless mode)")
    services.append("[green]●[/green] Runtime supervisor (health monitoring)")

    console.print("[bold]Services launching:[/bold]")
    for svc in services:
        console.print(f"  {svc}")
    console.print()


# ---------------------------------------------------------------------------
# Thread factories
# ---------------------------------------------------------------------------

def _make_runtime_thread(telegram: bool, stop_event: threading.Event) -> threading.Thread:
    def _target() -> None:
        try:
            run_background_loop(telegram_enabled=telegram)
        except Exception:
            pass  # loop writes error state to file before raising

    t = threading.Thread(target=_target, name="hermes-runtime", daemon=True)
    return t


def _make_web_thread(port: int, stop_event: threading.Event | None = None) -> threading.Thread:
    def _target() -> None:
        try:
            run_web_dashboard(port=port, stop_event=stop_event)
        except Exception:
            pass

    t = threading.Thread(target=_target, name="hermes-web", daemon=True)
    return t


def _research_loop_start_decision(
    *,
    research_loop_enabled: bool,
    existing_status: dict[str, Any],
) -> dict[str, Any]:
    if not research_loop_enabled:
        return {
            "start": False,
            "reason": "disabled",
            "existing_loop_state": existing_status.get("loop_state", "unknown"),
        }
    if existing_status.get("loop_state") == "running" and not existing_status.get("stop_requested"):
        return {
            "start": False,
            "reason": "already_running",
            "existing_loop_state": "running",
        }
    return {
        "start": True,
        "reason": "start_requested",
        "existing_loop_state": existing_status.get("loop_state", "not_started"),
    }


def _make_research_loop_thread(
    telegram: bool,
    cycle_interval: int,
    watchlist_loop_enabled: bool = True,
    watchlist_loop_provider: str = "MOCK",
    watchlist_loop_create_proposals: bool = False,
) -> threading.Thread:
    def _target() -> None:
        try:
            clear_loop_stop()
            kwargs = {
                "telegram_enabled": telegram,
                "cycle_interval": cycle_interval,
            }
            if (
                watchlist_loop_enabled is not True
                or watchlist_loop_provider != "MOCK"
                or watchlist_loop_create_proposals is not False
            ):
                kwargs.update({
                    "watchlist_loop_enabled": watchlist_loop_enabled,
                    "watchlist_loop_provider": watchlist_loop_provider,
                    "watchlist_loop_create_proposals": watchlist_loop_create_proposals,
                })
            run_research_loop(**kwargs)
        except Exception:
            pass

    return threading.Thread(target=_target, name="hermes-research-loop", daemon=True)


# ---------------------------------------------------------------------------
# Supervisor
# ---------------------------------------------------------------------------

def _supervisor_loop(
    services: dict[str, _ServiceState],
    stop_event: threading.Event,
    telegram: bool,
) -> None:
    """
    Lightweight supervisor: check service health every SUPERVISOR_TICK seconds.
    Bounded restart of the runtime loop only (web dashboard is non-critical).
    Max MAX_RESTART_ATTEMPTS restarts before marking as failed.
    """
    while not stop_event.is_set():
        time.sleep(SUPERVISOR_TICK)
        if stop_event.is_set():
            break

        rt = services.get("runtime")
        if rt and rt.started and rt.thread and not rt.thread.is_alive():
            if rt.restart_count < MAX_RESTART_ATTEMPTS:
                rt.restart_count += 1
                rt.status = "restarting"
                clear_stop()
                new_thread = _make_runtime_thread(telegram, stop_event)
                rt.thread = new_thread
                new_thread.start()
                rt.status = "running"
            else:
                rt.status = "error"
                rt.last_error = f"Exceeded {MAX_RESTART_ATTEMPTS} restart attempts"

    # On stop: write stop file so runtime loop also exits cleanly
    if not is_stop_requested():
        request_stop()


# ---------------------------------------------------------------------------
# Headless monitor (main thread for headless/minimal profiles)
# ---------------------------------------------------------------------------

def _headless_monitor(
    stop_event: threading.Event,
    web_port: int,
    show_web: bool,
) -> None:
    """Simple terminal output for headless/minimal mode — no rich.Live."""
    console = _make_console()
    console.print("[dim]Headless mode active. Press Ctrl+C to stop.[/dim]")
    if show_web:
        console.print(f"[dim]Web dashboard → http://{BIND_HOST}:{web_port}[/dim]")
    console.print()

    last_hb = ""
    tick = 0
    try:
        while not stop_event.is_set() and not is_stop_requested():
            time.sleep(10)
            tick += 1
            if stop_event.is_set():
                break
            try:
                state = runtime_status()
                hb = state.get("last_heartbeat", "")
                ls = state.get("loop_status", "?")
                itr = state.get("iteration_count", 0)
                if hb != last_hb:
                    last_hb = hb
                    ts = hb.replace("+00:00", "Z")[:23] if hb else "—"
                    console.print(
                        f"[dim]{ts}[/dim]  "
                        f"[cyan]status={ls}[/cyan]  "
                        f"iter=#{itr}"
                    )
            except Exception:
                pass
    except KeyboardInterrupt:
        pass


# ---------------------------------------------------------------------------
# Unified shutdown
# ---------------------------------------------------------------------------

def _shutdown(
    console: Console,
    stop_event: threading.Event,
    threads: list[threading.Thread],
) -> None:
    console.print()
    console.print("[bold yellow]Shutting down Hermes Live Runtime...[/bold yellow]")

    stop_event.set()
    request_stop()
    request_loop_stop()

    for t in threads:
        t.join(timeout=THREAD_JOIN_TIMEOUT)
        if t.is_alive():
            console.print(f"  [dim]  {t.name}: timed out (daemon, will exit with process)[/dim]")
        else:
            console.print(f"  [green]✓[/green] {t.name}: stopped")

    console.print()
    console.print(
        Panel(
            "[green]Hermes Live Runtime stopped cleanly.[/green]\n"
            "[dim]Runtime repo: untouched  |  Trading: disabled  |  Replay: disabled[/dim]",
            border_style="green",
        )
    )


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

def run_live_runtime(
    *,
    profile_name: str = "full",
    telegram: bool = False,
    dashboard_only: bool = False,
    headless: bool = False,
    web_port: int = DEFAULT_PORT,
    open_browser: bool = False,
    research_loop_enabled: bool = True,
    research_cycle_interval: int = DEFAULT_RESEARCH_CYCLE_INTERVAL,
    watchlist_loop_enabled: bool = True,
    watchlist_loop_provider: str = "MOCK",
    watchlist_loop_create_proposals: bool = False,
) -> None:
    """
    Start the unified Hermes live runtime stack.

    Blocking call. Ctrl+C triggers coordinated graceful shutdown.

    Safety: research-only, no trading, no replay, no vault mutation.
    Web dashboard binds to 127.0.0.1 only.
    """
    # Resolve profile
    if headless:
        profile_name = "headless"
    elif dashboard_only:
        profile_name = "dashboard"
    if telegram and profile_name not in ("telegram",):
        # Inject telegram into chosen profile
        pass  # telegram flag overrides below

    profile = dict(PROFILES.get(profile_name, PROFILES["full"]))
    if telegram:
        profile["telegram"] = True

    console = _make_console()
    existing_research_status = research_loop_status()
    research_decision = _research_loop_start_decision(
        research_loop_enabled=research_loop_enabled,
        existing_status=existing_research_status,
    )

    # --- Startup banner ---
    _print_banner(console, profile_name, web_port)
    ollama_info = _print_startup_health(console)
    _print_services_starting(console, profile, web_port, research_decision, research_cycle_interval)

    # --- Clear any stale stop file ---
    clear_stop()

    stop_event = threading.Event()
    services: dict[str, _ServiceState] = {}
    bg_threads: list[threading.Thread] = []

    # --- Launch runtime loop thread ---
    rt_state = _ServiceState(name="runtime")
    rt_thread = _make_runtime_thread(profile["telegram"], stop_event)
    rt_state.thread = rt_thread
    rt_state.started = True
    rt_state.status = "running"
    services["runtime"] = rt_state
    rt_thread.start()
    bg_threads.append(rt_thread)

    # --- Launch governed research loop scheduler thread ---
    research_state = _ServiceState(name="research_loop")
    if research_decision.get("start"):
        research_thread = _make_research_loop_thread(
            telegram=profile["telegram"],
            cycle_interval=research_cycle_interval,
            watchlist_loop_enabled=watchlist_loop_enabled,
            watchlist_loop_provider=watchlist_loop_provider,
            watchlist_loop_create_proposals=watchlist_loop_create_proposals,
        )
        research_state.thread = research_thread
        research_state.started = True
        research_state.status = "running"
        services["research_loop"] = research_state
        research_thread.start()
        bg_threads.append(research_thread)
    else:
        research_state.status = research_decision.get("reason", "not_started")
        services["research_loop"] = research_state

    # Brief pause for initial state file creation
    time.sleep(1.5)

    # --- Launch web dashboard thread ---
    web_state = _ServiceState(name="web")
    if profile.get("web_dashboard"):
        web_thread = _make_web_thread(web_port, stop_event)
        web_state.thread = web_thread
        web_state.started = True
        web_state.status = "running"
        services["web"] = web_state
        web_thread.start()
        bg_threads.append(web_thread)

        if open_browser:
            time.sleep(0.5)
            try:
                webbrowser.open(f"http://{BIND_HOST}:{web_port}")
            except Exception:
                pass

    # --- Launch supervisor thread ---
    sup_thread = threading.Thread(
        target=_supervisor_loop,
        args=(services, stop_event, profile["telegram"]),
        name="hermes-supervisor",
        daemon=True,
    )
    sup_thread.start()
    bg_threads.append(sup_thread)

    # --- Show readiness summary ---
    console.print("[bold green]✓ Hermes Live Runtime is running.[/bold green]")
    if profile.get("web_dashboard"):
        console.print(f"  Web dashboard → [blue underline]http://{BIND_HOST}:{web_port}[/blue underline]")
    console.print(f"  Research loop interval -> {research_cycle_interval}s")
    console.print(f"  Research loop state    -> {research_state.status}")
    console.print(f"  Telegram enabled       -> {'Yes' if profile['telegram'] else 'No'}")
    console.print("  Safety flags           -> trading=No | replay=No | truth_mutation=No")
    console.print()

    # --- Main thread: terminal dashboard or headless monitor ---
    try:
        if profile.get("terminal_dashboard"):
            # Small pause to let runtime loop write its first state
            time.sleep(0.5)
            run_dashboard()  # blocks until Ctrl+C
        else:
            _headless_monitor(stop_event, web_port, show_web=profile.get("web_dashboard", False))
    except KeyboardInterrupt:
        pass
    finally:
        _shutdown(console, stop_event, bg_threads)
