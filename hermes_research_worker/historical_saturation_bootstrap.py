"""Phase 60E historical saturation bootstrap.

Builds governance-only memory from historical duplicate/compression reports.
No vault mutation. No archive. No delete. No compression execution.
"""

from __future__ import annotations

import datetime
import json
import re
from pathlib import Path
from typing import Any

from discovery_query_cooldown import extract_frontier_key
from hermes_paths import HERMES


INGESTION_GOVERNANCE_DIR = HERMES / "outputs" / "ingestion_governance"
EXTERNAL_COMPRESSION_DIR = HERMES / "outputs" / "external_compression"
COMPRESSION_PLAN_DIR = HERMES / "outputs" / "compression_plan"

HISTORICAL_REGISTRY_FILE = INGESTION_GOVERNANCE_DIR / "historical_saturation_registry.json"
HISTORICAL_BLOCKLIST_FILE = INGESTION_GOVERNANCE_DIR / "historical_blocklist.json"
SATURATION_BOOTSTRAP_REPORT_FILE = INGESTION_GOVERNANCE_DIR / "saturation_bootstrap_report.json"

DEFAULT_SATURATION_THRESHOLD = 3
DEFAULT_LARGEST_CLUSTER_LIMIT = 5

_SAFETY = {
    "runtime_behavior_changed": False,
    "trading_runtime_modified": False,
    "replay_logic_modified": False,
    "runtime_repo_modified": False,
    "protected_runtime_repo_scanned": False,
    "protected_runtime_repo_modified": False,
    "vault_mutated": False,
    "replay_trading_runtime_executed": False,
    "compression_executed": False,
    "files_deleted": False,
    "archive_mutation_performed": False,
    "commit_performed": False,
    "push_performed": False,
}


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str), encoding="utf-8")


def _cluster_key(value: str | None) -> str:
    return extract_frontier_key(value or "")


def _frontier_from_cluster(cluster_key: str) -> str:
    key = _cluster_key(cluster_key)
    match = re.search(r"FRONTIER[-_][A-Z0-9-]+", key)
    if match:
        frontier = match.group(0)
        parts = frontier.split("-")
        collapsed: list[str] = []
        for part in parts:
            if collapsed and collapsed[-1] == part:
                continue
            collapsed.append(part)
        return "-".join(collapsed)
    return key


def _representative(notes: Any) -> str:
    if isinstance(notes, list) and notes:
        return str(notes[0])
    return ""


def _repeat_index(report: dict[str, Any]) -> dict[str, dict[str, Any]]:
    indexed: dict[str, dict[str, Any]] = {}
    for batch in report.get("batches", []) or []:
        key = _cluster_key(batch.get("cluster_key"))
        if not key:
            continue
        current = indexed.setdefault(
            key,
            {
                "repeat_batches": 0,
                "high_repeat_batches": 0,
                "signals": [],
            },
        )
        signal = str(batch.get("ingestion_repeat_signal", "")).upper()
        current["repeat_batches"] += 1
        if signal == "HIGH":
            current["high_repeat_batches"] += 1
        if signal:
            current["signals"].append(signal)
    return indexed


def _state_for_cluster(
    *,
    duplicate_count: int,
    note_count: int,
    repeat_info: dict[str, Any],
    largest_keys: set[str],
    cluster_key: str,
    saturation_threshold: int,
) -> tuple[str, str]:
    reasons: list[str] = []
    if duplicate_count >= saturation_threshold:
        reasons.append(f"duplicate_count {duplicate_count} >= threshold {saturation_threshold}")
    if cluster_key in largest_keys:
        reasons.append("largest historical duplicate cluster")
    if repeat_info.get("high_repeat_batches", 0) > 0:
        reasons.append("historical repeated ingestion signal HIGH")

    if cluster_key in largest_keys or repeat_info.get("high_repeat_batches", 0) > 0:
        return "BLOCK", "; ".join(reasons)
    if duplicate_count >= saturation_threshold:
        return "SATURATED", "; ".join(reasons)
    return "WARNING", f"historical duplicate cluster with {note_count} notes"


def build_historical_saturation_registry(
    *,
    duplicate_clusters_path: Path | None = None,
    repeated_ingestion_path: Path | None = None,
    compression_plan_path: Path | None = None,
    bridge_decisions_path: Path | None = None,
    output_dir: Path | None = None,
    saturation_threshold: int = DEFAULT_SATURATION_THRESHOLD,
    largest_cluster_limit: int = DEFAULT_LARGEST_CLUSTER_LIMIT,
    largest_cluster_block_count: int | None = None,
) -> dict[str, Any]:
    """Bootstrap historical duplicate knowledge into governance JSON outputs."""
    duplicate_clusters_path = duplicate_clusters_path or (
        EXTERNAL_COMPRESSION_DIR / "external_duplicate_clusters.json"
    )
    repeated_ingestion_path = repeated_ingestion_path or (
        EXTERNAL_COMPRESSION_DIR / "external_repeated_ingestion_report.json"
    )
    compression_plan_path = compression_plan_path or (COMPRESSION_PLAN_DIR / "compression_plan.json")
    bridge_decisions_path = bridge_decisions_path or (
        INGESTION_GOVERNANCE_DIR / "bridge_gate_decisions.json"
    )
    output_dir = output_dir or INGESTION_GOVERNANCE_DIR
    if largest_cluster_block_count is not None:
        largest_cluster_limit = largest_cluster_block_count
    if largest_cluster_block_count is not None:
        largest_cluster_limit = largest_cluster_block_count

    duplicate_report = _read_json(duplicate_clusters_path)
    repeated_report = _read_json(repeated_ingestion_path)
    compression_plan = _read_json(compression_plan_path)
    bridge_decisions = _read_json(bridge_decisions_path)

    clusters = list(duplicate_report.get("clusters", []) or [])
    repeat_by_key = _repeat_index(repeated_report)
    saturated_clusters = [
        c for c in clusters
        if max(0, int(c.get("size", 0) or 0) - 1) >= saturation_threshold
    ]
    largest_keys = {
        _cluster_key(c.get("cluster_key"))
        for c in sorted(saturated_clusters, key=lambda x: int(x.get("size", 0) or 0), reverse=True)[
            :largest_cluster_limit
        ]
    }

    entries: list[dict[str, Any]] = []
    for cluster in clusters:
        key = _cluster_key(cluster.get("cluster_key"))
        if not key:
            continue
        notes = cluster.get("notes", []) or []
        note_count = int(cluster.get("size", len(notes)) or len(notes))
        duplicate_count = max(0, note_count - 1)
        repeat_info = repeat_by_key.get(key, {"repeat_batches": 0, "high_repeat_batches": 0})
        state, reason = _state_for_cluster(
            duplicate_count=duplicate_count,
            note_count=note_count,
            repeat_info=repeat_info,
            largest_keys=largest_keys,
            cluster_key=key,
            saturation_threshold=saturation_threshold,
        )
        entries.append(
            {
                "cluster_key": key,
                "frontier": _frontier_from_cluster(key),
                "representative": _representative(notes),
                "duplicate_count": duplicate_count,
                "note_count": note_count,
                "repeat_batches": int(repeat_info.get("repeat_batches", 0) or 0),
                "state": state,
                "reason": reason,
            }
        )

    entries.sort(
        key=lambda x: (
            {"BLOCK": 0, "SATURATED": 1, "WARNING": 2}.get(x["state"], 3),
            -int(x.get("note_count", 0)),
            x.get("cluster_key", ""),
        )
    )
    blocked_entries = [entry for entry in entries if entry["state"] == "BLOCK"]
    saturated_entries = [entry for entry in entries if entry["state"] == "SATURATED"]

    generated_at = _now_iso()
    registry = {
        "generated_at": generated_at,
        "authority": "governance_only",
        "saturation_threshold": saturation_threshold,
        "historical_clusters_loaded": len(entries),
        "blocklist_count": len(blocked_entries),
        "saturated_count": len(saturated_entries),
        "warning_count": sum(1 for entry in entries if entry["state"] == "WARNING"),
        "entries": entries,
        "blocked_cluster_keys": [entry["cluster_key"] for entry in blocked_entries],
        "blocked_frontiers": sorted({entry["frontier"] for entry in blocked_entries if entry["frontier"]}),
        "safety": dict(_SAFETY),
    }
    blocklist = {
        "generated_at": generated_at,
        "authority": "governance_only",
        "blocklist_count": len(blocked_entries),
        "blocked": blocked_entries,
        "blocked_cluster_keys": registry["blocked_cluster_keys"],
        "blocked_frontiers": registry["blocked_frontiers"],
        "safety": dict(_SAFETY),
    }
    report = {
        "generated_at": generated_at,
        "historical_clusters_loaded": len(entries),
        "blocklist_count": len(blocked_entries),
        "saturated_count": len(saturated_entries),
        "warning_count": registry["warning_count"],
        "inputs": {
            "duplicate_clusters": str(duplicate_clusters_path),
            "repeated_ingestion": str(repeated_ingestion_path),
            "compression_plan": str(compression_plan_path),
            "bridge_decisions": str(bridge_decisions_path),
        },
        "input_status": {
            "duplicate_clusters_loaded": bool(duplicate_report),
            "repeated_ingestion_loaded": bool(repeated_report),
            "compression_plan_loaded": bool(compression_plan),
            "bridge_decisions_loaded": bool(bridge_decisions),
        },
        "dry_run_before": {
            "total_entries": bridge_decisions.get("total_entries", 0),
            "blocked_skipped_count": bridge_decisions.get("blocked_skipped_count", 0),
            "dry_run_count": bridge_decisions.get("dry_run_count", 0),
        },
        "outputs": {
            "registry": str(output_dir / HISTORICAL_REGISTRY_FILE.name),
            "blocklist": str(output_dir / HISTORICAL_BLOCKLIST_FILE.name),
            "report": str(output_dir / SATURATION_BOOTSTRAP_REPORT_FILE.name),
            "historical_saturation_registry": str(output_dir / HISTORICAL_REGISTRY_FILE.name),
            "historical_blocklist": str(output_dir / HISTORICAL_BLOCKLIST_FILE.name),
            "saturation_bootstrap_report": str(output_dir / SATURATION_BOOTSTRAP_REPORT_FILE.name),
        },
        "safety": dict(_SAFETY),
    }

    _write_json(output_dir / HISTORICAL_REGISTRY_FILE.name, registry)
    _write_json(output_dir / HISTORICAL_BLOCKLIST_FILE.name, blocklist)
    _write_json(output_dir / SATURATION_BOOTSTRAP_REPORT_FILE.name, report)
    return report


def _load_registry(registry_dir: Path) -> dict[str, Any]:
    return _read_json(registry_dir / HISTORICAL_REGISTRY_FILE.name)


def check_historical_saturation(
    cluster_key: str,
    *,
    title: str | None = None,
    query: str | None = None,
    url: str | None = None,
    registry_dir: Path | None = None,
) -> dict[str, Any]:
    """Read-only check against historical saturation registry."""
    registry_dir = registry_dir or INGESTION_GOVERNANCE_DIR
    registry = _load_registry(registry_dir)
    if not registry:
        return {
            "decision": "ALLOW",
            "matched_by": "",
            "reason": "Historical saturation registry not found",
            "registry_status": "NOT_RUN",
            "safety": dict(_SAFETY),
        }

    candidates = {
        "cluster_key": _cluster_key(cluster_key),
        "frontier": _frontier_from_cluster(cluster_key),
        "title": _cluster_key(title),
        "query": _cluster_key(query),
        "url": _cluster_key(url),
    }
    blocked_keys = set(registry.get("blocked_cluster_keys", []) or [])
    blocked_frontiers = set(registry.get("blocked_frontiers", []) or [])
    entries = registry.get("entries", []) or []

    for label, value in candidates.items():
        if value and value in blocked_keys:
            entry = next((item for item in entries if item.get("cluster_key") == value), {})
            return {
                "decision": "BLOCK",
                "matched_by": label,
                "matched_key": value,
                "reason": entry.get("reason", "historical cluster blocked"),
                "entry": entry,
                "registry_status": "READY",
                "safety": dict(_SAFETY),
            }

    searchable = " ".join(value for value in candidates.values() if value)
    for frontier in blocked_frontiers:
        if frontier and any(value == frontier for value in candidates.values()):
            entry = next((item for item in entries if item.get("frontier") == frontier), {})
            return {
                "decision": "BLOCK",
                "matched_by": "frontier",
                "matched_key": frontier,
                "reason": entry.get("reason", "historical frontier blocked"),
                "entry": entry,
                "registry_status": "READY",
                "safety": dict(_SAFETY),
            }
        if frontier and frontier in searchable:
            entry = next((item for item in entries if item.get("frontier") == frontier), {})
            return {
                "decision": "BLOCK",
                "matched_by": "frontier_substring",
                "matched_key": frontier,
                "reason": entry.get("reason", "historical frontier blocked"),
                "entry": entry,
                "registry_status": "READY",
                "safety": dict(_SAFETY),
            }

    return {
        "decision": "ALLOW",
        "matched_by": "",
        "reason": "No historical saturation match",
        "registry_status": "READY",
        "safety": dict(_SAFETY),
    }


def historical_saturation_status(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only status for persisted historical saturation outputs."""
    output_dir = output_dir or INGESTION_GOVERNANCE_DIR
    registry = _read_json(output_dir / HISTORICAL_REGISTRY_FILE.name)
    blocklist = _read_json(output_dir / HISTORICAL_BLOCKLIST_FILE.name)
    if not registry:
        return {
            "status": "NOT_RUN",
            "generated_at": _now_iso(),
            "historical_clusters_loaded": 0,
            "blocklist_count": 0,
            "safety": dict(_SAFETY),
        }
    return {
        "status": "READY",
        "generated_at": registry.get("generated_at", ""),
        "historical_clusters_loaded": registry.get("historical_clusters_loaded", 0),
        "blocklist_count": registry.get("blocklist_count", blocklist.get("blocklist_count", 0)),
        "saturated_count": registry.get("saturated_count", 0),
        "warning_count": registry.get("warning_count", 0),
        "top_blocked": (blocklist.get("blocked") or registry.get("entries", []))[:10],
        "output_file": str(output_dir / HISTORICAL_REGISTRY_FILE.name),
        "blocklist_file": str(output_dir / HISTORICAL_BLOCKLIST_FILE.name),
        "safety": dict(_SAFETY),
    }
