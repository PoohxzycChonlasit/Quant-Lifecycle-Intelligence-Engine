"""Phase 60D bridge pipeline gate integration.

Advisory/research-only gate checks before bridge synthesis or discovery
candidate notes are materialized. Writes only governance decisions under
outputs/ingestion_governance/.
"""

from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from discovery_query_cooldown import (
    DISCOVERY_COOLDOWN_DIR,
    check_discovery_query,
    extract_frontier_key,
)
from hermes_paths import HERMES, OBSIDIAN_VAULT
from historical_saturation_bootstrap import (
    INGESTION_GOVERNANCE_DIR as HISTORICAL_SATURATION_DIR,
    check_historical_saturation,
)
from ingestion_dedup_gate import INGESTION_GATE_DIR, check_gate


INGESTION_GOVERNANCE_DIR = HERMES / "outputs" / "ingestion_governance"
BRIDGE_GATE_DECISIONS_FILE = INGESTION_GOVERNANCE_DIR / "bridge_gate_decisions.json"


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _safety() -> dict[str, bool]:
    return {
        "runtime_behavior_changed": False,
        "trading_runtime_modified": False,
        "replay_logic_modified": False,
        "runtime_repo_modified": False,
        "protected_runtime_repo_scanned": False,
        "vault_mutated": False,
        "replay_trading_runtime_executed": False,
        "compression_executed": False,
        "files_deleted": False,
    }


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


def compute_bridge_cluster_key(*values: str | None) -> str:
    """Compute the shared frontier/cluster key for bridge gate checks."""
    for value in values:
        key = extract_frontier_key(value or "")
        if key:
            return key
    return "UNTITLED"


def _cooldown_blocks(decision: str) -> bool:
    return decision in {"BLOCKED", "COOLDOWN"}


def check_bridge_gate(
    *,
    item_type: str,
    cluster_key: str,
    source_type: str,
    title: str | None = None,
    url: str | None = None,
    query: str | None = None,
    batch_id: str | None = None,
    representative_key: str | None = None,
    vault_dir: Path | None = None,
    gate_state_dir: Path | None = None,
    cooldown_registry_dir: Path | None = None,
    historical_registry_dir: Path | None = None,
) -> dict[str, Any]:
    """Run dedup + discovery cooldown checks before a pipeline write."""
    vdir = vault_dir or OBSIDIAN_VAULT
    gdir = gate_state_dir or INGESTION_GATE_DIR
    cdir = cooldown_registry_dir or DISCOVERY_COOLDOWN_DIR
    hdir = historical_registry_dir or HISTORICAL_SATURATION_DIR
    ck = compute_bridge_cluster_key(cluster_key, title, query, url)

    historical = check_historical_saturation(
        ck,
        title=title,
        query=query,
        url=url,
        registry_dir=hdir,
    )

    ingestion = check_gate(
        ck,
        source_type,
        title=title,
        url=url,
        query=query,
        vault_dir=vdir,
        gate_state_dir=gdir,
    )
    cooldown = check_discovery_query(
        ck,
        query=query,
        source_type=source_type,
        batch_id=batch_id,
        representative_key=representative_key or title,
        registry_dir=cdir,
    )

    ingestion_decision = ingestion.get("decision", "ALLOW")
    cooldown_decision = cooldown.get("decision", "OPEN")
    if historical.get("decision") == "BLOCK":
        decision = "HISTORICAL_BLOCK"
        action = "SKIP"
        blocked_by = "historical_saturation_registry"
        reason = historical.get("reason", "Historical saturation matched")
    elif ingestion_decision in {"BLOCK", "COOLDOWN"}:
        decision = ingestion_decision
        action = "SKIP"
        blocked_by = "ingestion_dedup_gate"
        reason = ingestion.get("reason", "")
    elif _cooldown_blocks(cooldown_decision):
        decision = "COOLDOWN_BLOCK"
        action = "SKIP"
        blocked_by = "discovery_query_cooldown"
        failed = cooldown.get("failed_checks", [])
        reason = failed[0].get("reason", "") if failed else cooldown.get("recommended_action", "")
    else:
        decision = "ALLOW"
        action = "ALLOW"
        blocked_by = ""
        reason = "Bridge gate checks passed"

    return {
        "timestamp": _now_iso(),
        "item_type": item_type,
        "cluster_key": ck,
        "source_type": source_type,
        "title": title or "",
        "url": url or "",
        "query": query or "",
        "batch_id": batch_id or "",
        "representative_key": representative_key or title or "",
        "decision": decision,
        "action": action,
        "blocked_by": blocked_by,
        "reason": reason,
        "historical_saturation": historical,
        "ingestion_gate": ingestion,
        "discovery_cooldown": cooldown,
        "safety": _safety(),
    }


def record_bridge_gate_decision(
    result: dict[str, Any],
    *,
    decisions_dir: Path | None = None,
    dry_run: bool = False,
    record_allowed: bool = False,
) -> None:
    """Append a blocked/skipped bridge gate decision to governance output."""
    if result.get("action") != "SKIP" and not record_allowed:
        return
    out_dir = decisions_dir or INGESTION_GOVERNANCE_DIR
    path = out_dir / BRIDGE_GATE_DECISIONS_FILE.name
    existing = _read_json(path)
    decisions = list(existing.get("decisions", []))
    entry = {
        "timestamp": result.get("timestamp", _now_iso()),
        "dry_run": dry_run,
        "item_type": result.get("item_type", ""),
        "cluster_key": result.get("cluster_key", ""),
        "source_type": result.get("source_type", ""),
        "title": result.get("title", ""),
        "query": result.get("query", ""),
        "decision": result.get("decision", ""),
        "action": result.get("action", ""),
        "blocked_by": result.get("blocked_by", ""),
        "reason": result.get("reason", ""),
        "historical_decision": result.get("historical_saturation", {}).get("decision", ""),
        "ingestion_decision": result.get("ingestion_gate", {}).get("decision", ""),
        "cooldown_decision": result.get("discovery_cooldown", {}).get("decision", ""),
        "safety": result.get("safety", _safety()),
    }
    decisions.append(entry)
    blocked_skipped = sum(1 for item in decisions if item.get("action") == "SKIP")
    _write_json(
        path,
        {
            "generated_at": _now_iso(),
            "authority": "advisory_only",
            "total_entries": len(decisions),
            "blocked_skipped_count": blocked_skipped,
            "dry_run_count": sum(1 for item in decisions if item.get("dry_run")),
            "decisions": decisions,
            "safety": _safety(),
        },
    )


def bridge_gate_status(*, decisions_dir: Path | None = None) -> dict[str, Any]:
    """Read-only status from bridge gate decision output."""
    out_dir = decisions_dir or INGESTION_GOVERNANCE_DIR
    path = out_dir / BRIDGE_GATE_DECISIONS_FILE.name
    data = _read_json(path)
    if not data:
        return {
            "status": "NOT_RUN",
            "generated_at": _now_iso(),
            "output_file": str(path),
            "total_entries": 0,
            "blocked_skipped_count": 0,
            "dry_run_count": 0,
            "recent_decisions": [],
            "safety": _safety(),
        }
    return {
        "status": "READY",
        "generated_at": data.get("generated_at", ""),
        "output_file": str(path),
        "total_entries": data.get("total_entries", 0),
        "blocked_skipped_count": data.get("blocked_skipped_count", 0),
        "dry_run_count": data.get("dry_run_count", 0),
        "recent_decisions": data.get("decisions", [])[-10:],
        "safety": data.get("safety", _safety()),
    }
