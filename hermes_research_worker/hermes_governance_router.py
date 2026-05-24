"""
hermes_governance_router.py — Phase 59G: Telegram Governance Upgrade.

Priority-based notification routing for governance alerts.
Promotes: Decision Memory, Ontology Pressure, Compression, External Queue,
          Graph Health, Executable Reality.
Suppresses: Discovery Bridge, Novel Synthesis, mock discoveries, bridge loops.

Advisory only. No runtime mutation. No replay. Telegram formatting only.
Reads from existing engine output JSON files. Writes router state to
outputs/governance/governance_router_state.json.
"""

from __future__ import annotations

import datetime
import json
import time
from pathlib import Path
from typing import Any

from hermes_paths import HERMES

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

GOVERNANCE_DIR = HERMES / "outputs" / "governance"
OUTPUTS_BASE = HERMES / "outputs"

GOVERNANCE_ROUTER_STATE_JSON   = GOVERNANCE_DIR / "governance_router_state.json"
GOVERNANCE_NOTIFICATION_LOG_JSON = GOVERNANCE_DIR / "governance_notification_log.json"

PRIORITY_LEVELS = ("CRITICAL", "HIGH", "WARNING", "INFO")

# Seconds between repeated notifications at each priority level
PRIORITY_RATE_LIMITS: dict[str, int] = {
    "CRITICAL": 300,    # 5 min — repeat while critical
    "HIGH": 1800,       # 30 min
    "WARNING": 3600,    # 1 hr  — change only
    "INFO": 86400,      # 24 hr — effectively suppressed
    "NORMAL": 86400,
}

# Notification kinds that are suppressed (discovery spam, mock, bridge loops)
SUPPRESSED_KINDS: frozenset[str] = frozenset({
    "discovery-bridge",
    "novel-synthesis",
    "external-bridge",
    "watchlist-discovery",
    "mock-discovery",
    "rss-discovery",
    "bridge-synthesis",
    "watchlist-discover",
})

# Map varied engine state strings to canonical 4-tier states
_STATE_NORMALIZATION: dict[str, str] = {
    "NORMAL": "NORMAL",
    "OK": "NORMAL",
    "HEALTHY": "NORMAL",
    "WARNING": "WARNING",
    "HIGH": "HIGH",
    "HIGH_FRAGMENTATION": "HIGH",
    "CRITICAL": "CRITICAL",
    "UNKNOWN": "UNKNOWN",
    "NOT_RUN": "UNKNOWN",
    "ERROR": "UNKNOWN",
}

STATE_SEVERITY: dict[str, int] = {
    "CRITICAL": 3,
    "HIGH": 2,
    "WARNING": 1,
    "NORMAL": 0,
    "UNKNOWN": 0,
}

STATE_TO_PRIORITY: dict[str, str] = {
    "CRITICAL": "CRITICAL",
    "HIGH": "HIGH",
    "WARNING": "WARNING",
    "NORMAL": "INFO",
    "UNKNOWN": "INFO",
}

# Governance channels: id, human name, output subpath, state field
# state_field = None → computed by custom extractor
GOVERNANCE_CHANNELS: list[dict[str, str | None]] = [
    {
        "id": "decision-memory",
        "name": "Decision Memory",
        "output_path": "decision_memory/decision_memory_status.json",
        "state_field": None,  # custom: based on records_needing_operator_attention
    },
    {
        "id": "memory-decay",
        "name": "Memory Decay",
        "output_path": "memory_decay/memory_decay_status.json",
        "state_field": "overall_health",
    },
    {
        "id": "ontology-pressure",
        "name": "Ontology Pressure",
        "output_path": "ontology_pressure/ontology_pressure_status.json",
        "state_field": "overall_health",
    },
    {
        "id": "compression",
        "name": "Compression",
        "output_path": "compression/compression_status.json",
        "state_field": "compression_state",
    },
    {
        "id": "external-queue",
        "name": "External Queue",
        "output_path": "external_compression/external_dedup_status.json",
        "state_field": "risk_state",
    },
    {
        "id": "graph-health",
        "name": "Graph Health",
        "output_path": "graph_repair/graph_repair_status.json",
        "state_field": "graph_health",
    },
]


# ---------------------------------------------------------------------------
# Pure helpers
# ---------------------------------------------------------------------------

def _now_iso() -> str:
    return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def normalize_state(raw: str) -> str:
    """Map varied engine state strings to canonical CRITICAL/HIGH/WARNING/NORMAL."""
    return _STATE_NORMALIZATION.get((raw or "").upper().strip(), "UNKNOWN")


def state_severity(state: str) -> int:
    """Return numeric severity for a state string (0=NORMAL, 3=CRITICAL)."""
    return STATE_SEVERITY.get(normalize_state(state), 0)


def compute_decision_memory_state(data: dict[str, Any]) -> str:
    """Compute governance state from decision memory data.

    Based on records_needing_operator_attention:
      0   → NORMAL
      1-2 → WARNING
      3-5 → HIGH
      >5  → CRITICAL
    """
    attention = int(data.get("records_needing_operator_attention", 0) or 0)
    if attention > 5:
        return "CRITICAL"
    if attention > 2:
        return "HIGH"
    if attention > 0:
        return "WARNING"
    return "NORMAL"


def compute_executable_reality(
    channel_states: dict[str, str],
) -> dict[str, Any]:
    """Compute aggregate executable reality from all channel states.

    Returns a dict summarising cross-channel governance health, suitable
    for passing to format_executable_reality_card().
    """
    by_severity: dict[str, list[str]] = {
        "CRITICAL": [],
        "HIGH": [],
        "WARNING": [],
        "NORMAL": [],
        "UNKNOWN": [],
    }
    for channel_id, state in channel_states.items():
        norm = normalize_state(state)
        bucket = norm if norm in by_severity else "UNKNOWN"
        by_severity[bucket].append(channel_id)

    max_sev = max(
        (STATE_SEVERITY.get(normalize_state(s), 0) for s in channel_states.values()),
        default=0,
    )
    overall_state = {0: "NORMAL", 1: "WARNING", 2: "HIGH", 3: "CRITICAL"}[
        min(max_sev, 3)
    ]
    action_required = bool(
        by_severity["CRITICAL"] or by_severity["HIGH"]
    )

    return {
        "generated_at": _now_iso(),
        "overall_state": overall_state,
        "channel_count": len(channel_states),
        "by_severity": by_severity,
        "critical_channels": by_severity["CRITICAL"],
        "high_channels": by_severity["HIGH"],
        "warning_channels": by_severity["WARNING"],
        "normal_channels": by_severity["NORMAL"],
        "action_required": action_required,
        "safety": {
            "runtime_modified": False,
            "trading_modified": False,
            "vault_mutated": False,
        },
    }


def should_suppress_kind(kind: str) -> bool:
    """Return True if a notification kind should be suppressed as discovery spam."""
    return kind in SUPPRESSED_KINDS


def _should_notify(
    current_state: str,
    last_notified_state: str,
    last_notified_epoch: float,
    now: float,
) -> tuple[bool, str]:
    """Decide whether to send a notification for a channel.

    Priority:
      CRITICAL → notify on entry; repeat at rate_limit["CRITICAL"]
      HIGH     → notify on entry; repeat at rate_limit["HIGH"]
      WARNING  → notify on state change only
      NORMAL   → never notify
      Recovery from CRITICAL/HIGH → always notify once
    """
    norm_current = normalize_state(current_state)
    norm_last = normalize_state(last_notified_state)
    elapsed = now - last_notified_epoch

    # Recovery from CRITICAL
    if norm_last == "CRITICAL" and norm_current != "CRITICAL":
        return True, "CRITICAL_RECOVERY"

    # Recovery from HIGH
    if norm_last == "HIGH" and norm_current not in ("HIGH", "CRITICAL"):
        return True, "HIGH_RECOVERY"

    if norm_current == "CRITICAL":
        if norm_current != norm_last:
            return True, "STATE_CHANGE_TO_CRITICAL"
        if elapsed >= PRIORITY_RATE_LIMITS["CRITICAL"]:
            return True, "CRITICAL_PERIODIC_UPDATE"
        return False, "CRITICAL_RATE_LIMITED"

    if norm_current == "HIGH":
        if norm_current != norm_last:
            return True, "STATE_CHANGE_TO_HIGH"
        if elapsed >= PRIORITY_RATE_LIMITS["HIGH"]:
            return True, "HIGH_PERIODIC_UPDATE"
        return False, "HIGH_RATE_LIMITED"

    if norm_current == "WARNING":
        if norm_current != norm_last:
            return True, "STATE_CHANGE_TO_WARNING"
        return False, "WARNING_NO_CHANGE"

    # NORMAL / UNKNOWN / INFO
    return False, "NORMAL_SUPPRESSED"


# ---------------------------------------------------------------------------
# I/O helpers
# ---------------------------------------------------------------------------

def _read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _read_governance_state(output_dir: Path) -> dict[str, Any]:
    return _read_json(output_dir / "governance_router_state.json")


def _write_governance_state(output_dir: Path, state: dict[str, Any]) -> None:
    _write_json(output_dir / "governance_router_state.json", state)


def _write_notification_log(
    output_dir: Path,
    channel_results: list[dict[str, Any]],
    reality: dict[str, Any],
) -> None:
    _write_json(
        output_dir / "governance_notification_log.json",
        {
            "generated_at": _now_iso(),
            "executable_reality_state": reality.get("overall_state", "UNKNOWN"),
            "notifications_to_send": sum(
                1 for r in channel_results if r.get("should_send")
            ),
            "channel_results": [
                {k: v for k, v in r.items() if k != "message"}
                for r in channel_results
            ],
            "suppressed_kinds": sorted(SUPPRESSED_KINDS),
        },
    )


# ---------------------------------------------------------------------------
# Channel state extraction
# ---------------------------------------------------------------------------

def _read_channel_data(
    channel: dict[str, str | None],
    outputs_base: Path,
) -> dict[str, Any]:
    path = outputs_base / str(channel["output_path"])
    data = _read_json(path)
    if not data:
        return {"status": "NOT_RUN"}
    return data


def _extract_channel_state(
    channel: dict[str, str | None],
    data: dict[str, Any],
) -> str:
    if not data or data.get("status") == "NOT_RUN":
        return "UNKNOWN"
    channel_id = channel["id"]
    if channel_id == "decision-memory":
        return compute_decision_memory_state(data)
    state_field = channel.get("state_field")
    if state_field:
        raw = data.get(state_field, "UNKNOWN")
        return normalize_state(str(raw))
    return "UNKNOWN"


def _format_channel_message(channel_id: str, data: dict[str, Any]) -> str:
    """Call the appropriate format function for a governance channel."""
    from hermes_telegram_formatter import (
        format_compression_card,
        format_decision_memory_card,
        format_external_queue_card,
        format_graph_health_card,
        format_memory_decay_card,
        format_ontology_pressure_card,
    )

    fn_map = {
        "decision-memory": format_decision_memory_card,
        "memory-decay": format_memory_decay_card,
        "ontology-pressure": format_ontology_pressure_card,
        "compression": format_compression_card,
        "external-queue": format_external_queue_card,
        "graph-health": format_graph_health_card,
    }
    fn = fn_map.get(channel_id)
    if fn is None:
        return f"[Governance] Channel {channel_id!r}: no formatter registered."
    return fn(data)


# ---------------------------------------------------------------------------
# Main governance check
# ---------------------------------------------------------------------------

def run_governance_check(
    output_dir: Path | None = None,
    outputs_base: Path | None = None,
    now: float | None = None,
) -> dict[str, Any]:
    """Run full governance check across all channels.

    Returns notification decisions. Does NOT send notifications — caller
    handles sending. Writes updated state to governance_router_state.json
    and governance_notification_log.json.
    """
    out_dir = output_dir or GOVERNANCE_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    base = outputs_base or OUTPUTS_BASE
    now_ts = float(time.time() if now is None else now)

    persisted = _read_governance_state(out_dir)
    prev_channels = persisted.get("channel_states", {})

    channel_results: list[dict[str, Any]] = []
    channel_states: dict[str, str] = {}

    for channel in GOVERNANCE_CHANNELS:
        channel_id = str(channel["id"])

        data = _read_channel_data(channel, base)
        current_state = _extract_channel_state(channel, data)
        channel_states[channel_id] = current_state

        prev = prev_channels.get(channel_id, {})
        last_state = str(prev.get("last_notified_state", "UNKNOWN"))
        last_epoch = float(prev.get("last_notified_epoch", 0) or 0)

        should_send, reason = _should_notify(
            current_state, last_state, last_epoch, now_ts
        )

        message = _format_channel_message(channel_id, data) if should_send else None

        channel_results.append(
            {
                "channel_id": channel_id,
                "channel_name": str(channel["name"]),
                "current_state": current_state,
                "last_notified_state": last_state,
                "should_send": should_send,
                "reason": reason,
                "priority": STATE_TO_PRIORITY.get(current_state, "INFO"),
                "message": message,
            }
        )

        # Persist state update on send
        if should_send:
            prev_channels[channel_id] = {
                "current_state": current_state,
                "last_notified_state": current_state,
                "last_notified_at": _now_iso(),
                "last_notified_epoch": now_ts,
            }

    reality = compute_executable_reality(channel_states)

    # Update persisted state
    persisted["updated_at"] = _now_iso()
    persisted["channel_states"] = prev_channels
    _write_governance_state(out_dir, persisted)
    _write_notification_log(out_dir, channel_results, reality)

    return {
        "generated_at": _now_iso(),
        "channel_results": channel_results,
        "executable_reality": reality,
        "notifications_to_send": sum(
            1 for r in channel_results if r["should_send"]
        ),
        "suppressed_kinds": sorted(SUPPRESSED_KINDS),
        "safety": {
            "runtime_modified": False,
            "trading_modified": False,
            "vault_mutated": False,
        },
    }


def governance_status_check(
    output_dir: Path | None = None,
    outputs_base: Path | None = None,
) -> dict[str, Any]:
    """Read-only governance status — reads channel outputs without updating state."""
    base = outputs_base or OUTPUTS_BASE
    channel_states: dict[str, str] = {}

    for channel in GOVERNANCE_CHANNELS:
        channel_id = str(channel["id"])
        data = _read_channel_data(channel, base)
        channel_states[channel_id] = _extract_channel_state(channel, data)

    reality = compute_executable_reality(channel_states)

    return {
        "status": "READY",
        "generated_at": _now_iso(),
        "channel_states": channel_states,
        "executable_reality_state": reality["overall_state"],
        "action_required": reality["action_required"],
        "critical_channels": reality["critical_channels"],
        "high_channels": reality["high_channels"],
        "suppressed_kinds": sorted(SUPPRESSED_KINDS),
    }
