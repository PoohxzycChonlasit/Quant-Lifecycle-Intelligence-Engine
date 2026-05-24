"""
operator_action_center.py — Phase 59H: Operator Action Center.

Maps governance channel states to concrete operator actions.
Advisory only. No execution. No runtime mutation. No replay.
Reads from governance router outputs. Writes to outputs/operator_actions/.
"""

from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from hermes_paths import HERMES
from hermes_governance_router import (
    GOVERNANCE_CHANNELS,
    OUTPUTS_BASE,
    STATE_TO_PRIORITY,
    compute_executable_reality,
    normalize_state,
    _read_channel_data,
    _extract_channel_state,
)

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

ACTION_DIR = HERMES / "outputs" / "operator_actions"

OPERATOR_ACTIONS_JSON = ACTION_DIR / "operator_actions.json"
ACTION_QUEUE_JSON = ACTION_DIR / "action_queue.json"
ESCALATION_ACTIONS_JSON = ACTION_DIR / "escalation_actions.json"

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

PRIORITY_ORDER: dict[str, int] = {
    "CRITICAL": 0,
    "HIGH": 1,
    "WARNING": 2,
    "INFO": 3,
    "NORMAL": 4,
}

CHANNEL_NAMES: dict[str, str] = {
    "ontology-pressure": "Ontology Pressure",
    "compression": "Compression",
    "external-queue": "External Queue",
    "graph-health": "Graph Health",
    "decision-memory": "Decision Memory",
    "memory-decay": "Memory Decay",
    "executable-reality": "Executable Reality",
}

# ---------------------------------------------------------------------------
# Action map: channel_id -> state -> action spec
# ---------------------------------------------------------------------------

ACTION_MAP: dict[str, dict[str, dict[str, str]]] = {
    "ontology-pressure": {
        "CRITICAL": {
            "action": "Pause bridge generation",
            "detail": (
                "Stop the discovery bridge pipeline to prevent further ontology expansion. "
                "Review ontology_pressure_status.json for pressure hotspots."
            ),
            "priority": "CRITICAL",
            "runbook": "RUNBOOKS.md#ontology-pressure-critical",
            "eta": "30 min",
        },
        "HIGH": {
            "action": "Review ontology expansion rate",
            "detail": (
                "Check recent bridge synthesis notes. "
                "Identify topics adding excessive ontology nodes."
            ),
            "priority": "HIGH",
            "runbook": "RUNBOOKS.md#ontology-pressure-high",
            "eta": "1 hr",
        },
        "WARNING": {
            "action": "Monitor ontology growth trend",
            "detail": (
                "Watch ontology pressure dashboard. "
                "No immediate action required unless trend is accelerating."
            ),
            "priority": "WARNING",
            "runbook": "RUNBOOKS.md#ontology-pressure-warning",
            "eta": "4 hr",
        },
    },
    "compression": {
        "CRITICAL": {
            "action": "Review duplicate clusters",
            "detail": (
                "Run --duplicate-report to identify top duplicate clusters. "
                "Archive excess notes per COMPRESSION_SAFETY.md. Keep first chronologically."
            ),
            "priority": "CRITICAL",
            "runbook": "RUNBOOKS.md#compression-critical",
            "eta": "1 hr",
        },
        "HIGH": {
            "action": "Identify and schedule compression batch",
            "detail": (
                "Run --compression-status to assess cluster backlog. "
                "Plan archival batch within 24 hr."
            ),
            "priority": "HIGH",
            "runbook": "RUNBOOKS.md#compression-high",
            "eta": "4 hr",
        },
        "WARNING": {
            "action": "Monitor duplicate cluster growth",
            "detail": "Review compression status. Note any new cluster formations.",
            "priority": "WARNING",
            "runbook": "RUNBOOKS.md#compression-warning",
            "eta": "24 hr",
        },
    },
    "external-queue": {
        "CRITICAL": {
            "action": "Halt ingestion — dedup gate required",
            "detail": (
                "Run --external-dedup-status. Halt new ingestion runs until repeated ingestion "
                "batches are cleared. Apply dedup gate per EXTERNAL_DEDUP_POLICY.md."
            ),
            "priority": "CRITICAL",
            "runbook": "RUNBOOKS.md#external-queue-critical",
            "eta": "1 hr",
        },
        "HIGH": {
            "action": "Review and clear repeated ingestion batches",
            "detail": (
                "Run --external-ingestion-repeat-report. "
                "Archive excess notes from top clusters."
            ),
            "priority": "HIGH",
            "runbook": "RUNBOOKS.md#external-queue-high",
            "eta": "2 hr",
        },
        "WARNING": {
            "action": "Monitor external queue growth",
            "detail": (
                "Run --external-duplicate-report. "
                "Watch for emerging duplicate clusters."
            ),
            "priority": "WARNING",
            "runbook": "RUNBOOKS.md#external-queue-warning",
            "eta": "8 hr",
        },
    },
    "graph-health": {
        "CRITICAL": {
            "action": "Emergency graph repair — link orphan clusters immediately",
            "detail": (
                "Run --orphan-clusters to identify disconnected nodes. "
                "Manually link orphan clusters to nearest semantic anchor. "
                "Review graph_repair_status.json."
            ),
            "priority": "CRITICAL",
            "runbook": "RUNBOOKS.md#graph-health-critical",
            "eta": "30 min",
        },
        "HIGH": {
            "action": "Repair orphan clusters",
            "detail": (
                "Run --graph-repair-status and --orphan-clusters. "
                "Add Obsidian links to connect isolated clusters to main graph."
            ),
            "priority": "HIGH",
            "runbook": "RUNBOOKS.md#graph-health-high",
            "eta": "2 hr",
        },
        "WARNING": {
            "action": "Repair orphan clusters",
            "detail": (
                "Run --orphan-clusters. "
                "Identify and link isolated nodes to nearby semantic anchors."
            ),
            "priority": "WARNING",
            "runbook": "RUNBOOKS.md#graph-health-warning",
            "eta": "4 hr",
        },
    },
    "decision-memory": {
        "CRITICAL": {
            "action": "Immediate operator review of pending decisions",
            "detail": (
                "Review decision_memory_status.json. "
                "Resolve all records_needing_operator_attention before next research run."
            ),
            "priority": "CRITICAL",
            "runbook": "RUNBOOKS.md#decision-memory-critical",
            "eta": "15 min",
        },
        "HIGH": {
            "action": "Operator review — decision backlog",
            "detail": (
                "Multiple decisions awaiting attention. "
                "Review and resolve decision memory queue."
            ),
            "priority": "HIGH",
            "runbook": "RUNBOOKS.md#decision-memory-high",
            "eta": "1 hr",
        },
        "WARNING": {
            "action": "Operator review",
            "detail": "1-2 decisions awaiting attention. Review decision_memory_status.json.",
            "priority": "WARNING",
            "runbook": "RUNBOOKS.md#decision-memory-warning",
            "eta": "4 hr",
        },
    },
    "memory-decay": {
        "CRITICAL": {
            "action": "Emergency memory consolidation",
            "detail": (
                "Memory decay has reached critical levels. "
                "Run memory decay analysis and consolidate stale knowledge immediately."
            ),
            "priority": "CRITICAL",
            "runbook": "RUNBOOKS.md#memory-decay-critical",
            "eta": "1 hr",
        },
        "HIGH": {
            "action": "Schedule memory consolidation batch",
            "detail": (
                "Significant memory decay detected. "
                "Plan consolidation pass within 48 hr."
            ),
            "priority": "HIGH",
            "runbook": "RUNBOOKS.md#memory-decay-high",
            "eta": "12 hr",
        },
        "WARNING": {
            "action": "Monitor memory decay trend",
            "detail": (
                "Decay levels within acceptable range but trending up. "
                "Review decay report."
            ),
            "priority": "WARNING",
            "runbook": "RUNBOOKS.md#memory-decay-warning",
            "eta": "48 hr",
        },
    },
    "executable-reality": {
        "CRITICAL": {
            "action": "Stay in SIGNAL_MODE — no new research ingestion",
            "detail": (
                "Multiple governance channels critical. Freeze all research ingestion. "
                "Focus on resolving CRITICAL channels before resuming. "
                "Monitor executable_reality until NORMAL."
            ),
            "priority": "CRITICAL",
            "runbook": "RUNBOOKS.md#executable-reality-critical",
            "eta": "Resolve all CRITICAL channels first",
        },
        "HIGH": {
            "action": "Reduce research ingestion rate by 50%",
            "detail": (
                "Governance under pressure. Limit ingestion to highest-priority sources only. "
                "Resolve HIGH channels in parallel."
            ),
            "priority": "HIGH",
            "runbook": "RUNBOOKS.md#executable-reality-high",
            "eta": "Resolve all HIGH channels first",
        },
        "WARNING": {
            "action": "Proceed with caution — monitor governance dashboard",
            "detail": (
                "Governance showing warnings. Continue research with reduced frequency. "
                "Check dashboard before each run."
            ),
            "priority": "WARNING",
            "runbook": "RUNBOOKS.md#executable-reality-warning",
            "eta": "Resolve WARNING channels",
        },
    },
}

_SAFETY_BLOCK: dict[str, bool] = {
    "runtime_modified": False,
    "trading_modified": False,
    "vault_mutated": False,
}


# ---------------------------------------------------------------------------
# Pure helpers
# ---------------------------------------------------------------------------

def _now_iso() -> str:
    return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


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


# ---------------------------------------------------------------------------
# Action lookup
# ---------------------------------------------------------------------------

def get_channel_action(channel_id: str, state: str) -> dict[str, str] | None:
    """Return action spec for channel_id x state, or None if no action mapped."""
    norm = normalize_state(state)
    channel_map = ACTION_MAP.get(channel_id)
    if not channel_map:
        return None
    return channel_map.get(norm)


# ---------------------------------------------------------------------------
# Build functions
# ---------------------------------------------------------------------------

def build_operator_actions(
    channel_states: dict[str, str],
) -> dict[str, dict[str, Any]]:
    """Map channel states to operator actions.

    Returns dict keyed by channel_id. Only includes channels with a non-NORMAL state
    that have a mapped action.
    """
    actions: dict[str, dict[str, Any]] = {}
    for channel_id, raw_state in channel_states.items():
        state = normalize_state(raw_state)
        if state in ("NORMAL", "UNKNOWN"):
            continue
        action = get_channel_action(channel_id, state)
        if action:
            actions[channel_id] = {
                "channel_id": channel_id,
                "channel_name": CHANNEL_NAMES.get(channel_id, channel_id),
                "state": state,
                **action,
            }
    return actions


def build_action_queue(
    actions: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    """Build prioritized action queue sorted by severity (CRITICAL first).

    Includes only CRITICAL, HIGH, WARNING priority actions.
    """
    queue: list[dict[str, Any]] = []
    for action in actions.values():
        priority = action.get("priority", "INFO")
        if priority not in ("CRITICAL", "HIGH", "WARNING"):
            continue
        queue.append({
            "channel_id": action.get("channel_id", ""),
            "channel_name": action.get("channel_name", ""),
            "state": action.get("state", "UNKNOWN"),
            "action": action.get("action", ""),
            "priority": priority,
            "runbook": action.get("runbook", "RUNBOOKS.md"),
            "eta": action.get("eta", "TBD"),
        })
    queue.sort(key=lambda x: PRIORITY_ORDER.get(x["priority"], 99))
    return queue


def build_escalation_actions(
    actions: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    """Extract CRITICAL actions requiring immediate escalation."""
    escalations: list[dict[str, Any]] = []
    for action in actions.values():
        if action.get("priority") == "CRITICAL":
            escalations.append({
                "channel_id": action.get("channel_id", ""),
                "channel_name": action.get("channel_name", ""),
                "state": action.get("state", "UNKNOWN"),
                "action": action.get("action", ""),
                "priority": "CRITICAL",
                "runbook": action.get("runbook", "RUNBOOKS.md"),
                "eta": action.get("eta", "TBD"),
                "escalation_required": True,
            })
    escalations.sort(key=lambda x: x["channel_id"])
    return escalations


# ---------------------------------------------------------------------------
# Main run
# ---------------------------------------------------------------------------

def run_operator_action_center(
    output_dir: Path | None = None,
    outputs_base: Path | None = None,
) -> dict[str, Any]:
    """Read governance channel states, compute operator actions, write 3 JSONs.

    Advisory only. Does not execute any action. Does not mutate vault or runtime.
    """
    out_dir = output_dir or ACTION_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    base = outputs_base or OUTPUTS_BASE

    # Read all governance channel states
    channel_states: dict[str, str] = {}
    for channel in GOVERNANCE_CHANNELS:
        channel_id = str(channel["id"])
        data = _read_channel_data(channel, base)
        channel_states[channel_id] = _extract_channel_state(channel, data)

    # Compute executable reality and add as a meta-channel
    reality = compute_executable_reality(channel_states)
    channel_states["executable-reality"] = reality["overall_state"]

    overall_state = reality["overall_state"]
    generated_at = _now_iso()

    actions = build_operator_actions(channel_states)
    action_queue = build_action_queue(actions)
    escalation_actions = build_escalation_actions(actions)

    priority_counts: dict[str, int] = {"CRITICAL": 0, "HIGH": 0, "WARNING": 0}
    for item in action_queue:
        p = item.get("priority", "INFO")
        if p in priority_counts:
            priority_counts[p] += 1

    # Write operator_actions.json
    _write_json(
        out_dir / "operator_actions.json",
        {
            "generated_at": generated_at,
            "overall_state": overall_state,
            "channel_states": channel_states,
            "actions": actions,
            "safety": dict(_SAFETY_BLOCK),
        },
    )

    # Write action_queue.json
    _write_json(
        out_dir / "action_queue.json",
        {
            "generated_at": generated_at,
            "total_actions": len(action_queue),
            "critical_actions": priority_counts["CRITICAL"],
            "high_actions": priority_counts["HIGH"],
            "warning_actions": priority_counts["WARNING"],
            "action_queue": action_queue,
        },
    )

    # Write escalation_actions.json
    _write_json(
        out_dir / "escalation_actions.json",
        {
            "generated_at": generated_at,
            "escalation_required": bool(escalation_actions),
            "escalation_count": len(escalation_actions),
            "escalation_actions": escalation_actions,
            "safety": dict(_SAFETY_BLOCK),
        },
    )

    return {
        "generated_at": generated_at,
        "overall_state": overall_state,
        "channel_states": channel_states,
        "actions": actions,
        "action_queue": action_queue,
        "escalation_actions": escalation_actions,
        "total_actions": len(action_queue),
        "critical_actions": priority_counts["CRITICAL"],
        "high_actions": priority_counts["HIGH"],
        "warning_actions": priority_counts["WARNING"],
        "safety": dict(_SAFETY_BLOCK),
    }


def operator_action_status_check(
    output_dir: Path | None = None,
) -> dict[str, Any]:
    """Read-only: return current action queue from persisted outputs.

    Does not re-compute. Returns NOT_RUN if no outputs found.
    """
    out_dir = output_dir or ACTION_DIR
    queue_path = out_dir / "action_queue.json"
    esc_path = out_dir / "escalation_actions.json"

    queue_data = _read_json(queue_path)
    esc_data = _read_json(esc_path)

    if not queue_data:
        return {
            "status": "NOT_RUN",
            "generated_at": _now_iso(),
            "total_actions": 0,
            "critical_actions": 0,
            "high_actions": 0,
            "warning_actions": 0,
            "action_queue": [],
            "escalation_required": False,
            "safety": dict(_SAFETY_BLOCK),
        }

    return {
        "status": "READY",
        "generated_at": queue_data.get("generated_at", ""),
        "total_actions": queue_data.get("total_actions", 0),
        "critical_actions": queue_data.get("critical_actions", 0),
        "high_actions": queue_data.get("high_actions", 0),
        "warning_actions": queue_data.get("warning_actions", 0),
        "action_queue": queue_data.get("action_queue", []),
        "escalation_required": esc_data.get("escalation_required", False),
        "escalation_count": esc_data.get("escalation_count", 0),
        "safety": dict(_SAFETY_BLOCK),
    }
