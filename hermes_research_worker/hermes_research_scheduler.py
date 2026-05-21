"""
Governed Research Scheduler for Hermes — Phase 39.

Runs a bounded research loop:
  Stage 1: External intake scan
  Stage 2: Bridge synthesis
  Stage 3: Fast proposal generation
  Stage 4: Cognition summary update
  Stage 5: Telegram digest generation

Safety hard-codes:
- No trading authority
- No replay execution
- No autonomous browsing
- No FACT promotion
- No recursive loop spawning
- No autonomous truth mutation
"""

from __future__ import annotations

import datetime
import hashlib
import json
import time
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT
from hermes_telegram_formatter import format_daily_digest_card


# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

LOOP_DIR = HERMES / "outputs" / "research_loop"
LOOP_STATUS_FILE = LOOP_DIR / "latest_loop_status.json"
LOOP_DIGEST_FILE = LOOP_DIR / "latest_digest.json"
LOOP_CYCLE_FILE = LOOP_DIR / "latest_cycle_summary.json"
LOOP_HISTORY_FILE = LOOP_DIR / "loop_history.json"
LOOP_STOP_FILE = HERMES / "runtime" / "RESEARCH_LOOP_STOP"

# ---------------------------------------------------------------------------
# Configurable intervals (seconds)
# ---------------------------------------------------------------------------

DEFAULT_CYCLE_INTERVAL = 3600    # 1 hour full cycle
DEFAULT_INTAKE_INTERVAL = 300    # 5 min
DEFAULT_BRIDGE_INTERVAL = 600    # 10 min
DEFAULT_PROPOSAL_INTERVAL = 900  # 15 min
DEFAULT_DIGEST_INTERVAL = 1800   # 30 min
DEFAULT_WATCHLIST_LOOP_PROVIDER = "MOCK"

# ---------------------------------------------------------------------------
# Bounded limits (hard-coded safety)
# ---------------------------------------------------------------------------

MAX_PROPOSALS_PER_CYCLE = 3
MAX_TELEGRAM_PER_CYCLE = 1
MAX_HISTORY_ENTRIES = 100

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _utcnow() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _ensure_dirs() -> None:
    LOOP_DIR.mkdir(parents=True, exist_ok=True)
    (HERMES / "runtime").mkdir(parents=True, exist_ok=True)


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")


def _read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _digest_hash(content: str) -> str:
    return hashlib.sha256(content.encode()).hexdigest()[:16]


def _safety_block() -> dict[str, bool]:
    return {
        "runtime_behavior_changed": False,
        "trading_runtime_modified": False,
        "replay_logic_modified": False,
        "runtime_repo_modified": False,
        "protected_runtime_repo_scanned": False,
        "autonomous_browsing_enabled": False,
        "autonomous_trading_enabled": False,
        "autonomous_replay_execution_enabled": False,
        "autonomous_truth_mutation_enabled": False,
        "replay_trading_runtime_executed": False,
        "secrets_exposed": False,
        "recursive_loop_spawning": False,
        "fact_auto_promoted": False,
    }


def _append_history(entry: dict) -> None:
    history = _read_json(LOOP_HISTORY_FILE)
    entries: list = history.get("entries", [])
    entries.append(entry)
    if len(entries) > MAX_HISTORY_ENTRIES:
        entries = entries[-MAX_HISTORY_ENTRIES:]
    _write_json(LOOP_HISTORY_FILE, {
        "authority": "advisory_only",
        "total_cycles_recorded": len(entries),
        "entries": entries,
    })


# ---------------------------------------------------------------------------
# Stop file mechanism
# ---------------------------------------------------------------------------


def request_loop_stop() -> None:
    LOOP_STOP_FILE.parent.mkdir(parents=True, exist_ok=True)
    LOOP_STOP_FILE.write_text("STOP", encoding="utf-8")


def clear_loop_stop() -> None:
    if LOOP_STOP_FILE.exists():
        LOOP_STOP_FILE.unlink()


def is_loop_stop_requested() -> bool:
    return LOOP_STOP_FILE.exists()


# ---------------------------------------------------------------------------
# Stage implementations
# ---------------------------------------------------------------------------


def _stage1_intake_scan() -> dict[str, Any]:
    """Stage 1: scan manual intake queue (advisory read-only)."""
    try:
        from hermes_external_intake import manual_intake_status
        status = manual_intake_status()
        return {
            "stage": "intake_scan",
            "status": "ok",
            "total_queued": status.get("total_queued_notes", 0),
            "queued_url_drafts": status.get("queued_url_drafts", 0),
            "queued_text_notes": status.get("queued_text_notes", 0),
        }
    except Exception as exc:
        return {"stage": "intake_scan", "status": "error", "error": str(exc)}


def _stage_curated_learning_review() -> dict[str, Any]:
    """Stage 1B: summarize curated learning queue without browsing."""
    try:
        from hermes_curated_learning import curated_learning_review
        result = curated_learning_review()
        return {
            "stage": "curated_learning_review",
            "status": "ok",
            "review_items": result.get("review_count", result.get("source_count", 0)),
            "autonomous_browsing": False,
        }
    except Exception as exc:
        return {"stage": "curated_learning_review", "status": "error", "error": str(exc)}


def _stage_watchlist_discovery_bridge(
    *,
    provider: str = DEFAULT_WATCHLIST_LOOP_PROVIDER,
    create_proposals: bool = False,
) -> dict[str, Any]:
    """Stage 1C: run mock/local watchlist discovery and discovery bridge.

    Real providers stay disabled in the loop. They are available only via
    explicit operator CLI commands.
    """
    provider_mode = provider.strip().upper()
    if provider_mode != "MOCK":
        return {
            "stage": "watchlist_discovery_bridge",
            "status": "skipped_real_provider_disabled",
            "provider": provider_mode,
            "candidates_discovered": 0,
            "candidates_bridged": 0,
            "proposals_created": 0,
            "real_provider_auto_execution_enabled": False,
        }
    try:
        from hermes_external_discovery import run_mock_discovery
        from hermes_discovery_bridge import build_discovery_bridge

        discovery = run_mock_discovery(priority=None)
        bridge = build_discovery_bridge(create_proposals=create_proposals)
        result = {
            "stage": "watchlist_discovery_bridge",
            "status": "ok",
            "provider": "MOCK",
            "last_run_at": _utcnow(),
            "candidates_discovered": discovery.get("candidate_count", 0),
            "candidates_bridged": bridge.get("candidates_bridged", 0),
            "proposals_created": bridge.get("proposals_created_count", 0),
            "duplicates_skipped": bridge.get("duplicates_skipped", 0),
            "noise_blocked": bridge.get("noise_blocked_from_proposals", 0),
            "create_proposals": create_proposals,
            "real_provider_auto_execution_enabled": False,
            "safety": _safety_block(),
        }
        _write_json(LOOP_DIR / "latest_watchlist_loop.json", result)
        return result
    except Exception as exc:
        return {
            "stage": "watchlist_discovery_bridge",
            "status": "error",
            "provider": "MOCK",
            "error": str(exc),
            "real_provider_auto_execution_enabled": False,
        }


def _stage2_bridge() -> dict[str, Any]:
    """Stage 2: run external signal bridge synthesis."""
    try:
        from hermes_external_signal_bridge import build_external_signal_bridge
        result = build_external_signal_bridge(
            create_proposals=False,
            allow_hype_proposals=False,
        )
        return {
            "stage": "bridge_synthesis",
            "status": "ok",
            "bridge_count": result.get("bridge_count", 0),
            "hype_filtered": result.get("hype_filtered_count", 0),
        }
    except Exception as exc:
        return {"stage": "bridge_synthesis", "status": "error", "error": str(exc)}


def _stage3_proposals() -> dict[str, Any]:
    """Stage 3: fast proposal generation (bounded)."""
    try:
        from hermes_proposal_generation import generate_fast_proposals
        result = generate_fast_proposals(
            max_proposals=MAX_PROPOSALS_PER_CYCLE,
            max_source_candidates=25,
        )
        return {
            "stage": "proposal_generation",
            "status": "ok",
            "proposals_generated": result.get("proposals_generated", 0),
            "duplicates_skipped": result.get("duplicates_skipped", 0),
            "max_proposals_cap": MAX_PROPOSALS_PER_CYCLE,
        }
    except Exception as exc:
        return {"stage": "proposal_generation", "status": "error", "error": str(exc)}


def _stage4_cognition_update() -> dict[str, Any]:
    """Stage 4: update cognition summary and index."""
    results: dict[str, Any] = {"stage": "cognition_update", "status": "ok"}
    try:
        from hermes_cognition_index import build_cognition_index
        idx = build_cognition_index()
        results["index_notes"] = idx.get("notes_indexed", 0)
    except Exception as exc:
        results["index_error"] = str(exc)

    try:
        from hermes_cognition_runtime import build_frontier_pressure_summary
        fp = build_frontier_pressure_summary()
        results["frontier_count"] = fp.get("frontier_count", 0)
        results["top_frontier"] = fp.get("top_frontier", "none")
    except Exception as exc:
        results["frontier_error"] = str(exc)

    return results


def _stage5_digest(telegram_enabled: bool = False) -> dict[str, Any]:
    """Stage 5: build Telegram-ready digest and optionally send."""
    digest_data = _build_digest_data()
    digest_text = _format_digest(digest_data)
    digest_hash = _digest_hash(digest_text)

    # Duplicate prevention
    previous = _read_json(LOOP_DIGEST_FILE)
    if previous.get("digest_hash") == digest_hash:
        return {
            "stage": "digest",
            "status": "skipped_duplicate",
            "digest_hash": digest_hash,
        }

    telegram_sent = False
    if telegram_enabled:
        try:
            from hermes_telegram import send_message
            send_message(digest_text)
            telegram_sent = True
        except Exception:
            pass

    payload = {
        "authority": "advisory_only",
        "stage": "digest",
        "status": "ok",
        "created_at": _utcnow(),
        "digest_hash": digest_hash,
        "digest_text": digest_text,
        "digest_data": digest_data,
        "telegram_sent": telegram_sent,
        "safety": _safety_block(),
    }
    _write_json(LOOP_DIGEST_FILE, payload)
    return {"stage": "digest", "status": "ok", "telegram_sent": telegram_sent, "digest_hash": digest_hash}


def _build_digest_data() -> dict[str, Any]:
    """Collect latest stats from output files for digest."""
    data: dict[str, Any] = {}

    # Proposals
    try:
        props = _read_json(HERMES / "outputs" / "proposals" / "latest_fast_proposals.json")
        data["proposals_count"] = len(props.get("proposals", []))
        data["proposals_generated_at"] = props.get("generated_at", "unknown")
    except Exception:
        data["proposals_count"] = 0

    # External intake
    try:
        intake = _read_json(HERMES / "outputs" / "external_ingestion" / "manual_intake_status.json")
        data["external_queued"] = intake.get("total_queued_notes", 0)
    except Exception:
        data["external_queued"] = 0

    # Bridge
    try:
        bridge = _read_json(HERMES / "outputs" / "external_ingestion" / "external_bridge_status.json")
        data["bridge_count"] = bridge.get("bridge_note_count", 0)
    except Exception:
        data["bridge_count"] = 0

    # Frontier pressure
    try:
        fp = _read_json(HERMES / "outputs" / "cognition" / "frontier_pressure.json")
        data["frontier_count"] = fp.get("frontier_count", 0)
        data["top_frontier"] = fp.get("top_frontier", "none")
        data["contradiction_count"] = fp.get("contradiction_count", 0)
    except Exception:
        data["frontier_count"] = 0
        data["top_frontier"] = "none"
        data["contradiction_count"] = 0

    # Task queue
    try:
        tq = _read_json(HERMES / "outputs" / "cognition" / "proposal_queue.json")
        data["operator_next_action"] = tq.get("next_operator_action", "Review cognition state")
    except Exception:
        data["operator_next_action"] = "Review cognition state"

    # Loop history
    history = _read_json(LOOP_HISTORY_FILE)
    data["total_cycles"] = history.get("total_cycles_recorded", 0)

    # Watchlist discovery bridge
    watchlist_loop = _read_json(LOOP_DIR / "latest_watchlist_loop.json")
    discovery = _read_json(HERMES / "outputs" / "external_watchlist" / "latest_discovery_candidates.json")
    bridge = _read_json(HERMES / "outputs" / "external_watchlist" / "latest_discovery_bridge.json")
    data["watchlist_discovery"] = {
        "provider": watchlist_loop.get("provider", discovery.get("provider", "MOCK")),
        "candidates": watchlist_loop.get("candidates_discovered", discovery.get("candidate_count", 0)),
        "bridged": watchlist_loop.get("candidates_bridged", bridge.get("candidates_bridged", 0)),
        "proposals": watchlist_loop.get("proposals_created", bridge.get("proposals_created_count", 0)),
        "last_run_at": watchlist_loop.get("last_run_at"),
        "real_provider_auto_execution_enabled": False,
    }

    return data


def _format_digest(data: dict) -> str:
    """Format digest as Telegram-ready markdown."""
    return format_daily_digest_card(data)
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    proposals = data.get("proposals_count", 0)
    external = data.get("external_queued", 0)
    contradictions = data.get("contradiction_count", 0)
    frontiers = data.get("frontier_count", 0)
    top_frontier = data.get("top_frontier", "none")
    next_action = data.get("operator_next_action", "Review cognition state")
    cycles = data.get("total_cycles", 0)

    lines = [
        "🧠 *Hermes Daily Cognition Digest*",
        f"📅 {now}",
        "",
        f"🧠 *Proposals*: {proposals} in queue",
        f"🌐 *External Signals*: {external} queued",
        f"⚠️ *Contradictions*: {contradictions} active",
        f"🔥 *Frontier Pressure*: {frontiers} frontiers",
    ]
    if top_frontier and top_frontier != "none":
        lines.append(f"   Top: {top_frontier}")
    lines += [
        "",
        f"📌 *Operator Action*: {next_action[:120]}",
        "",
        f"_Cycle \\#{cycles} \\| Research\\-only \\| No trading_",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Single cycle runner
# ---------------------------------------------------------------------------


def run_research_once(
    telegram_enabled: bool = False,
    watchlist_loop_enabled: bool = True,
    watchlist_loop_provider: str = DEFAULT_WATCHLIST_LOOP_PROVIDER,
    watchlist_loop_create_proposals: bool = False,
) -> dict[str, Any]:
    """Run one complete research cycle. Returns cycle summary."""
    _ensure_dirs()
    cycle_start = _utcnow()
    stage_results = []

    stage_fns = [
        _stage1_intake_scan,
        _stage_curated_learning_review,
    ]
    if watchlist_loop_enabled:
        stage_fns.append(
            lambda: _stage_watchlist_discovery_bridge(
                provider=watchlist_loop_provider,
                create_proposals=watchlist_loop_create_proposals,
            )
        )
    else:
        stage_results.append({
            "stage": "watchlist_discovery_bridge",
            "status": "disabled",
            "provider": watchlist_loop_provider,
            "real_provider_auto_execution_enabled": False,
        })
    stage_fns.extend([
        _stage2_bridge,
        _stage3_proposals,
        _stage4_cognition_update,
        lambda: _stage5_digest(telegram_enabled),
    ])

    for stage_fn in stage_fns:
        try:
            result = stage_fn()
        except Exception as exc:
            result = {"stage": "unknown", "status": "error", "error": str(exc)}
        stage_results.append(result)

    cycle_summary = {
        "authority": "advisory_only",
        "cycle_start": cycle_start,
        "cycle_end": _utcnow(),
        "stages_run": len(stage_results),
        "stages_ok": sum(1 for r in stage_results if r.get("status") in ("ok", "skipped_duplicate")),
        "stages_error": sum(1 for r in stage_results if r.get("status") == "error"),
        "telegram_enabled": telegram_enabled,
        "watchlist_loop_enabled": watchlist_loop_enabled,
        "watchlist_loop_provider": watchlist_loop_provider,
        "watchlist_loop_create_proposals": watchlist_loop_create_proposals,
        "stage_results": stage_results,
        "safety": _safety_block(),
    }
    _write_json(LOOP_CYCLE_FILE, cycle_summary)
    _append_history({
        "cycle_start": cycle_start,
        "stages_ok": cycle_summary["stages_ok"],
        "stages_error": cycle_summary["stages_error"],
    })
    return cycle_summary


# ---------------------------------------------------------------------------
# Continuous loop runner
# ---------------------------------------------------------------------------


def run_research_loop(
    telegram_enabled: bool = False,
    cycle_interval: int = DEFAULT_CYCLE_INTERVAL,
    watchlist_loop_enabled: bool = True,
    watchlist_loop_provider: str = DEFAULT_WATCHLIST_LOOP_PROVIDER,
    watchlist_loop_create_proposals: bool = False,
) -> None:
    """Run the bounded research loop until stop is requested (blocking).

    Caller is responsible for clearing any pre-existing stop file before
    calling this function if a clean start is desired.
    """
    _ensure_dirs()
    cycle_count = 0

    loop_status = {
        "authority": "advisory_only",
        "loop_started_at": _utcnow(),
        "loop_state": "running",
        "cycle_interval_seconds": cycle_interval,
        "cycle_count": 0,
        "telegram_enabled": telegram_enabled,
        "watchlist_loop_enabled": watchlist_loop_enabled,
        "watchlist_loop_provider": watchlist_loop_provider,
        "watchlist_loop_create_proposals": watchlist_loop_create_proposals,
        "safety": _safety_block(),
    }
    _write_json(LOOP_STATUS_FILE, loop_status)

    while not is_loop_stop_requested():
        cycle_count += 1
        summary = run_research_once(
            telegram_enabled=telegram_enabled,
            watchlist_loop_enabled=watchlist_loop_enabled,
            watchlist_loop_provider=watchlist_loop_provider,
            watchlist_loop_create_proposals=watchlist_loop_create_proposals,
        )

        loop_status = {
            "authority": "advisory_only",
            "loop_started_at": loop_status["loop_started_at"],
            "loop_state": "running",
            "cycle_interval_seconds": cycle_interval,
            "cycle_count": cycle_count,
            "last_cycle_at": summary["cycle_start"],
            "last_cycle_stages_ok": summary["stages_ok"],
            "last_cycle_stages_error": summary["stages_error"],
            "telegram_enabled": telegram_enabled,
            "watchlist_loop_enabled": watchlist_loop_enabled,
            "watchlist_loop_provider": watchlist_loop_provider,
            "watchlist_loop_create_proposals": watchlist_loop_create_proposals,
            "safety": _safety_block(),
        }
        _write_json(LOOP_STATUS_FILE, loop_status)

        # Sleep in 30s ticks to allow timely stop detection
        elapsed = 0
        tick = 30
        while elapsed < cycle_interval and not is_loop_stop_requested():
            time.sleep(min(tick, cycle_interval - elapsed))
            elapsed += tick

    # Write stopped state
    loop_status["loop_state"] = "stopped"
    loop_status["loop_stopped_at"] = _utcnow()
    _write_json(LOOP_STATUS_FILE, loop_status)


# ---------------------------------------------------------------------------
# Status
# ---------------------------------------------------------------------------


def research_loop_status() -> dict[str, Any]:
    """Return current loop status without starting anything."""
    _ensure_dirs()
    loop = _read_json(LOOP_STATUS_FILE)
    history = _read_json(LOOP_HISTORY_FILE)
    digest = _read_json(LOOP_DIGEST_FILE)
    attention = _read_json(HERMES / "outputs" / "research_scoring" / "calibrated_attention_queue.json")
    proposals = _read_json(HERMES / "outputs" / "proposals" / "latest_fast_generated_proposals.json")
    watchlist = _read_json(LOOP_DIR / "latest_watchlist_loop.json")

    return {
        "authority": "advisory_only",
        "loop_state": loop.get("loop_state", "not_started"),
        "loop_started_at": loop.get("loop_started_at"),
        "cycle_interval_seconds": loop.get("cycle_interval_seconds"),
        "cycle_count": loop.get("cycle_count", 0),
        "last_cycle_at": loop.get("last_cycle_at"),
        "last_cycle_stages_ok": loop.get("last_cycle_stages_ok", 0),
        "last_cycle_stages_error": loop.get("last_cycle_stages_error", 0),
        "telegram_enabled": loop.get("telegram_enabled", False),
        "total_cycles_recorded": history.get("total_cycles_recorded", 0),
        "last_digest_at": digest.get("created_at"),
        "last_digest_hash": digest.get("digest_hash"),
        "latest_attention_queue_count": len(attention.get("attention_queue", [])),
        "latest_attention_queue_summary": attention.get("summary", {}),
        "latest_proposal_count": proposals.get("proposal_count", proposals.get("proposals_generated", 0)),
        "watchlist_loop": {
            "enabled": loop.get("watchlist_loop_enabled", True),
            "provider": loop.get("watchlist_loop_provider", watchlist.get("provider", "MOCK")),
            "create_proposals": loop.get("watchlist_loop_create_proposals", False),
            "last_run_at": watchlist.get("last_run_at"),
            "status": watchlist.get("status", "not_run"),
            "candidates_discovered": watchlist.get("candidates_discovered", 0),
            "candidates_bridged": watchlist.get("candidates_bridged", 0),
            "proposals_created": watchlist.get("proposals_created", 0),
            "real_provider_auto_execution_enabled": False,
        },
        "stop_requested": is_loop_stop_requested(),
        "loop_status_file": str(LOOP_STATUS_FILE),
        "loop_digest_file": str(LOOP_DIGEST_FILE),
        "loop_history_file": str(LOOP_HISTORY_FILE),
        "safety": _safety_block(),
    }


# ---------------------------------------------------------------------------
# Daily cognition digest (standalone, usable without loop)
# ---------------------------------------------------------------------------


def daily_cognition_digest(notify_telegram: bool = False) -> dict[str, Any]:
    """Build and optionally send the daily cognition digest."""
    _ensure_dirs()
    digest_data = _build_digest_data()
    digest_text = _format_digest(digest_data)
    digest_hash = _digest_hash(digest_text)

    telegram_sent = False
    if notify_telegram:
        try:
            from hermes_telegram import send_message
            send_message(digest_text)
            telegram_sent = True
        except Exception:
            pass

    payload = {
        "authority": "advisory_only",
        "created_at": _utcnow(),
        "digest_hash": digest_hash,
        "digest_text": digest_text,
        "digest_data": digest_data,
        "telegram_sent": telegram_sent,
        "safety": _safety_block(),
    }
    _write_json(LOOP_DIGEST_FILE, payload)
    return payload
