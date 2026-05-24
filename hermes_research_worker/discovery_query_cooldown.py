"""
Phase 60C: Discovery Query Cooldown
Pre-discovery advisory gate to prevent repeated frontier ingestion.
Advisory only — no vault mutation, no archive, no delete.
"""
from __future__ import annotations

import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

HERMES = Path(__file__).parent
DISCOVERY_COOLDOWN_DIR = HERMES / "outputs" / "discovery_cooldown"
INGESTION_GATE_DIR = HERMES / "outputs" / "ingestion_gate"

# Escalation thresholds — repeat x1 WARNING, x2 COOLDOWN, x3+ BLOCKED
WARNING_THRESHOLD = 1
COOLDOWN_THRESHOLD = 2
BLOCKED_THRESHOLD = 3

COOLDOWN_HOURS_COOLDOWN = 24
COOLDOWN_HOURS_BLOCKED = 48

_KEY_NORM_RE = re.compile(r"[^A-Z0-9\-]")
_WHITESPACE_RE = re.compile(r"[\s_]+")
_HASH_SUFFIX_RE = re.compile(r"-[0-9A-F]{8,}$")

_STATE_ORDER = {"BLOCKED": 0, "COOLDOWN": 1, "WARNING": 2, "OPEN": 3}


def extract_frontier_key(text: str) -> str:
    """Normalize text to frontier key: uppercase, spaces/underscores→hyphens, strip non-alphanum-hyphen, strip hash suffix."""
    if not text:
        return ""
    key = text.strip().upper()
    key = _WHITESPACE_RE.sub("-", key)
    key = _KEY_NORM_RE.sub("", key)
    key = _HASH_SUFFIX_RE.sub("", key)
    return key.strip("-")


def compute_dimension_state(count: int) -> str:
    """Map submission count to escalation state."""
    if count <= 0:
        return "OPEN"
    if count == WARNING_THRESHOLD:
        return "WARNING"
    if count == COOLDOWN_THRESHOLD:
        return "COOLDOWN"
    return "BLOCKED"


def _cooldown_hours_for_state(state: str) -> int:
    if state == "BLOCKED":
        return COOLDOWN_HOURS_BLOCKED
    if state == "COOLDOWN":
        return COOLDOWN_HOURS_COOLDOWN
    return 0


def _now_epoch() -> int:
    return int(time.time())


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _load_registry(registry_dir: Path) -> dict:
    path = registry_dir / "query_cooldown_registry.json"
    if not path.exists():
        return {"frontiers": {}, "queries": {}, "sources": {}, "batches": {}, "representatives": {}}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {"frontiers": {}, "queries": {}, "sources": {}, "batches": {}, "representatives": {}}


def _save_registry(registry: dict, registry_dir: Path) -> None:
    registry_dir.mkdir(parents=True, exist_ok=True)
    registry["generated_at"] = _now_iso()
    (registry_dir / "query_cooldown_registry.json").write_text(
        json.dumps(registry, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def _check_dimension(key: str, check_name: str, dim_entries: dict, label: str) -> dict:
    """Generic dimension check — returns a gate check result dict."""
    if not key:
        return {"passed": True, "check": check_name, "category": "OPEN", "reason": "empty key"}

    entry = dim_entries.get(key)
    if entry is None:
        return {"passed": True, "check": check_name, "category": "OPEN",
                "reason": f"No {label} record found"}

    state = entry.get("state", "OPEN")
    count = entry.get("total_submissions", 0)
    until_epoch = entry.get("cooldown_until_epoch")
    until_iso = entry.get("cooldown_until_iso")

    # If a cooldown timer exists and has expired, allow
    if until_epoch is not None and _now_epoch() > until_epoch:
        return {"passed": True, "check": check_name, "category": "OPEN",
                "reason": f"Cooldown expired (was {state})"}

    if state == "OPEN":
        return {"passed": True, "check": check_name, "category": "OPEN",
                "reason": f"{label} has no prior submissions"}

    if state == "WARNING":
        return {"passed": False, "check": check_name, "category": "WARNING",
                "reason": f"{label} submitted {count}x — WARNING (repeat x{count})",
                "count": count, "key": key}

    if state == "COOLDOWN":
        return {"passed": False, "check": check_name, "category": "COOLDOWN",
                "reason": f"{label} submitted {count}x — COOLDOWN active until {until_iso}",
                "count": count, "key": key, "until_iso": until_iso}

    # BLOCKED
    return {"passed": False, "check": check_name, "category": "BLOCKED",
            "reason": f"{label} submitted {count}x — BLOCKED (saturated)",
            "count": count, "key": key, "until_iso": until_iso}


def check_frontier_cooldown(frontier_key: str, registry: dict) -> dict:
    return _check_dimension(frontier_key, "frontier_cooldown",
                            registry.get("frontiers", {}), "Frontier")


def check_query_cooldown(query_key: str, registry: dict) -> dict:
    return _check_dimension(query_key, "query_cooldown",
                            registry.get("queries", {}), "Query")


def check_source_cooldown(source_key: str, registry: dict) -> dict:
    return _check_dimension(source_key, "source_cooldown",
                            registry.get("sources", {}), "Source")


def check_batch_cooldown(batch_key: str, registry: dict) -> dict:
    return _check_dimension(batch_key, "batch_cooldown",
                            registry.get("batches", {}), "Batch")


def check_representative_cooldown(representative_key: str, registry: dict) -> dict:
    return _check_dimension(representative_key, "representative_cooldown",
                            registry.get("representatives", {}), "Representative")


def decide_cooldown_state(check_results: list[dict]) -> str:
    """Aggregate check results → worst-case state. BLOCKED > COOLDOWN > WARNING > OPEN."""
    worst = "OPEN"
    for r in check_results:
        cat = r.get("category", "OPEN")
        if _STATE_ORDER.get(cat, 3) < _STATE_ORDER.get(worst, 3):
            worst = cat
    return worst


def check_discovery_query(
    frontier_key: str,
    query: Optional[str] = None,
    source_type: Optional[str] = None,
    batch_id: Optional[str] = None,
    representative_key: Optional[str] = None,
    registry_dir: Optional[Path] = None,
) -> dict:
    """
    Pure advisory check — no side effects, no registry writes.
    Returns gate decision for a proposed discovery query submission.
    """
    if registry_dir is None:
        registry_dir = DISCOVERY_COOLDOWN_DIR

    registry = _load_registry(registry_dir)

    fk = extract_frontier_key(frontier_key) if frontier_key else ""
    qk = extract_frontier_key(query) if query else ""
    sk = f"{source_type}:{fk}" if source_type and fk else ""
    bk = extract_frontier_key(batch_id) if batch_id else ""
    rk = extract_frontier_key(representative_key) if representative_key else ""

    raw_checks = [
        check_frontier_cooldown(fk, registry),
        check_query_cooldown(qk, registry),
        check_source_cooldown(sk, registry),
        check_batch_cooldown(bk, registry),
        check_representative_cooldown(rk, registry),
    ]
    # Drop empty-key checks — they carry no signal
    checks = [c for c in raw_checks if "empty key" not in c.get("reason", "")]

    decision = decide_cooldown_state(checks)
    failed = [c for c in checks if not c["passed"]]
    passed_checks = [c for c in checks if c["passed"]]

    recommended_action = {
        "OPEN": "Proceed with discovery query",
        "WARNING": "Review before submitting — frontier has prior ingestion",
        "COOLDOWN": "Defer query — cooldown window active",
        "BLOCKED": "Do not submit — frontier is saturated",
    }.get(decision, "Unknown")

    eta = None
    for c in failed:
        if c.get("until_iso"):
            eta = c["until_iso"]
            break

    return {
        "decision": decision,
        "frontier_key": fk,
        "query_key": qk,
        "source_key": sk,
        "batch_key": bk,
        "representative_key": rk,
        "failed_checks": failed,
        "passed_checks": passed_checks,
        "recommended_action": recommended_action,
        "eta": eta,
        "checked_at": _now_iso(),
        "vault_mutated": False,
    }


def _upsert_dimension(
    dim_dict: dict,
    key: str,
    dimension: str,
    source_type: str = "",
) -> None:
    """Increment submission count and recompute escalation state for one dimension key."""
    if not key:
        return

    existing = dim_dict.get(key, {
        "key": key,
        "state": "OPEN",
        "total_submissions": 0,
        "dimension": dimension,
        "source_type": source_type,
        "first_seen_iso": _now_iso(),
        "first_seen_epoch": _now_epoch(),
    })

    existing["total_submissions"] = existing.get("total_submissions", 0) + 1
    existing["last_seen_iso"] = _now_iso()
    existing["last_seen_epoch"] = _now_epoch()

    count = existing["total_submissions"]
    new_state = compute_dimension_state(count)
    existing["state"] = new_state
    existing["reason"] = f"repeat x{count}"

    hours = _cooldown_hours_for_state(new_state)
    if hours > 0:
        until_epoch = _now_epoch() + hours * 3600
        existing["cooldown_until_epoch"] = until_epoch
        existing["cooldown_until_iso"] = datetime.fromtimestamp(
            until_epoch, tz=timezone.utc
        ).isoformat()
        existing["cooldown_hours"] = hours
    else:
        existing.pop("cooldown_until_epoch", None)
        existing.pop("cooldown_until_iso", None)
        existing.pop("cooldown_hours", None)

    dim_dict[key] = existing


def record_discovery_submission(
    result: dict,
    registry_dir: Optional[Path] = None,
    apply_escalation: bool = True,
) -> None:
    """
    Record a discovery submission and update escalation states.
    Call after check_discovery_query() when the submission proceeds.
    Advisory only — no vault mutation.
    """
    if not apply_escalation:
        return
    if registry_dir is None:
        registry_dir = DISCOVERY_COOLDOWN_DIR

    registry = _load_registry(registry_dir)

    fk = result.get("frontier_key", "")
    qk = result.get("query_key", "")
    sk = result.get("source_key", "")
    bk = result.get("batch_key", "")
    rk = result.get("representative_key", "")

    if fk:
        _upsert_dimension(registry.setdefault("frontiers", {}), fk, "frontier")
    if qk:
        _upsert_dimension(registry.setdefault("queries", {}), qk, "query")
    if sk:
        _upsert_dimension(registry.setdefault("sources", {}), sk, "source")
    if bk:
        _upsert_dimension(registry.setdefault("batches", {}), bk, "batch")
    if rk:
        _upsert_dimension(registry.setdefault("representatives", {}), rk, "representative")

    _save_registry(registry, registry_dir)


def _write_output_files(registry: dict, registry_dir: Path) -> None:
    """Write frontier_saturation.json, blocked_frontiers.json, cooldown_actions.json."""
    registry_dir.mkdir(parents=True, exist_ok=True)
    now = _now_iso()
    frontiers = registry.get("frontiers", {})

    saturated = [e for e in frontiers.values() if e.get("state") == "BLOCKED"]
    cooldown_f = [e for e in frontiers.values() if e.get("state") == "COOLDOWN"]
    warning_f = [e for e in frontiers.values() if e.get("state") == "WARNING"]
    open_f = [e for e in frontiers.values() if e.get("state") == "OPEN"]

    (registry_dir / "frontier_saturation.json").write_text(
        json.dumps({
            "generated_at": now,
            "saturated_frontiers": sorted(saturated, key=lambda x: -x.get("total_submissions", 0)),
            "cooldown_frontiers": sorted(cooldown_f, key=lambda x: -x.get("total_submissions", 0)),
            "warning_frontiers": sorted(warning_f, key=lambda x: -x.get("total_submissions", 0)),
            "open_frontiers": sorted(open_f, key=lambda x: x.get("key", "")),
            "total_frontiers": len(frontiers),
            "saturated_count": len(saturated),
            "cooldown_count": len(cooldown_f),
            "warning_count": len(warning_f),
            "open_count": len(open_f),
        }, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    blocked_entries = [
        {
            "key": e.get("key"),
            "state": e.get("state"),
            "reason": e.get("reason", ""),
            "total_submissions": e.get("total_submissions", 0),
            "cooldown_until_iso": e.get("cooldown_until_iso"),
            "last_seen_iso": e.get("last_seen_iso"),
            "recommended_action": (
                "Do not re-submit — frontier is saturated"
                if e.get("state") == "BLOCKED"
                else "Defer — cooldown window active"
            ),
        }
        for e in frontiers.values()
        if e.get("state") in ("BLOCKED", "COOLDOWN")
    ]
    blocked_entries.sort(key=lambda x: -x.get("total_submissions", 0))

    (registry_dir / "blocked_frontiers.json").write_text(
        json.dumps({
            "generated_at": now,
            "blocked": [e for e in blocked_entries if e["state"] == "BLOCKED"],
            "cooldown": [e for e in blocked_entries if e["state"] == "COOLDOWN"],
            "total_blocked": sum(1 for e in blocked_entries if e["state"] == "BLOCKED"),
            "total_cooldown": sum(1 for e in blocked_entries if e["state"] == "COOLDOWN"),
        }, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    actions = []
    for e in frontiers.values():
        state = e.get("state", "OPEN")
        if state == "OPEN":
            continue
        priority = {"BLOCKED": "CRITICAL", "COOLDOWN": "HIGH", "WARNING": "WARNING"}.get(state, "INFO")
        action_text = {
            "BLOCKED": f"Stop querying {e.get('key')} — saturated",
            "COOLDOWN": f"Defer {e.get('key')} — cooldown active",
            "WARNING": f"Review {e.get('key')} before resubmitting",
        }.get(state, "Review")
        actions.append({
            "frontier_key": e.get("key"),
            "state": state,
            "priority": priority,
            "action": action_text,
            "reason": e.get("reason", ""),
            "total_submissions": e.get("total_submissions", 0),
            "eta": e.get("cooldown_until_iso", "N/A"),
        })
    actions.sort(key=lambda x: {"CRITICAL": 0, "HIGH": 1, "WARNING": 2}.get(x["priority"], 3))

    (registry_dir / "cooldown_actions.json").write_text(
        json.dumps({
            "generated_at": now,
            "actions": actions,
            "total_actions": len(actions),
            "critical_count": sum(1 for a in actions if a["priority"] == "CRITICAL"),
            "high_count": sum(1 for a in actions if a["priority"] == "HIGH"),
            "warning_count": sum(1 for a in actions if a["priority"] == "WARNING"),
        }, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def _bootstrap_from_gate(registry: dict, gate_dir: Path) -> dict:
    """Seed frontier registry from ingestion gate dedup report if available."""
    report_path = gate_dir / "dedup_gate_report.json"
    if not report_path.exists():
        return registry

    try:
        gate_data = json.loads(report_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return registry

    cluster_index = gate_data.get("cluster_key_index", {})
    frontiers = registry.setdefault("frontiers", {})

    for key, paths in cluster_index.items():
        if not key or key in frontiers:
            continue  # Already tracked — don't overwrite recorded history
        count = len(paths) if isinstance(paths, list) else int(paths or 0)
        if count <= 0:
            continue
        state = compute_dimension_state(count)
        hours = _cooldown_hours_for_state(state)
        entry: dict = {
            "key": key,
            "state": state,
            "total_submissions": count,
            "dimension": "frontier",
            "source_type": "bootstrapped",
            "reason": f"repeat x{count} (bootstrapped from gate)",
            "first_seen_iso": _now_iso(),
            "last_seen_iso": _now_iso(),
            "first_seen_epoch": _now_epoch(),
            "last_seen_epoch": _now_epoch(),
        }
        if hours > 0:
            until_epoch = _now_epoch() + hours * 3600
            entry["cooldown_until_epoch"] = until_epoch
            entry["cooldown_until_iso"] = datetime.fromtimestamp(
                until_epoch, tz=timezone.utc
            ).isoformat()
            entry["cooldown_hours"] = hours
        frontiers[key] = entry

    return registry


def build_cooldown_status(
    gate_dir: Optional[Path] = None,
    registry_dir: Optional[Path] = None,
) -> dict:
    """
    Full cooldown status build.
    Optionally bootstraps from ingestion gate dedup report.
    Writes query_cooldown_registry.json + 3 output files.
    Advisory only — no vault mutation.
    """
    if gate_dir is None:
        gate_dir = INGESTION_GATE_DIR
    if registry_dir is None:
        registry_dir = DISCOVERY_COOLDOWN_DIR

    registry = _load_registry(registry_dir)
    registry = _bootstrap_from_gate(registry, gate_dir)
    _save_registry(registry, registry_dir)
    _write_output_files(registry, registry_dir)

    frontiers = registry.get("frontiers", {})
    blocked_count = sum(1 for e in frontiers.values() if e.get("state") == "BLOCKED")
    cooldown_count = sum(1 for e in frontiers.values() if e.get("state") == "COOLDOWN")
    warning_count = sum(1 for e in frontiers.values() if e.get("state") == "WARNING")
    total = len(frontiers)

    gate_health = "NORMAL"
    if blocked_count >= 5:
        gate_health = "CRITICAL"
    elif blocked_count > 0:
        gate_health = "HIGH"
    elif cooldown_count > 0 or warning_count > 0:
        gate_health = "WARNING"

    return {
        "gate_health": gate_health,
        "total_frontiers": total,
        "blocked_count": blocked_count,
        "cooldown_count": cooldown_count,
        "warning_count": warning_count,
        "open_count": total - blocked_count - cooldown_count - warning_count,
        "generated_at": _now_iso(),
        "vault_mutated": False,
    }


# ─── Read-only status functions ───────────────────────────────────────────────

def cooldown_frontiers_check(registry_dir: Optional[Path] = None) -> dict:
    """Read-only: summary of cooldown/blocked frontiers from registry."""
    if registry_dir is None:
        registry_dir = DISCOVERY_COOLDOWN_DIR

    path = registry_dir / "query_cooldown_registry.json"
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False,
                "message": "Run --cooldown-frontiers first"}

    registry = _load_registry(registry_dir)
    frontiers = registry.get("frontiers", {})
    non_open = [
        {"key": k, "state": v.get("state"), "count": v.get("total_submissions"),
         "until": v.get("cooldown_until_iso")}
        for k, v in frontiers.items()
        if v.get("state") != "OPEN"
    ]
    non_open.sort(key=lambda x: _STATE_ORDER.get(x.get("state", "OPEN"), 3))

    return {
        "status": "READY",
        "total_frontiers": len(frontiers),
        "non_open_frontiers": non_open,
        "blocked_count": sum(1 for e in non_open if e["state"] == "BLOCKED"),
        "cooldown_count": sum(1 for e in non_open if e["state"] == "COOLDOWN"),
        "warning_count": sum(1 for e in non_open if e["state"] == "WARNING"),
        "vault_mutated": False,
    }


def frontier_saturation_check(registry_dir: Optional[Path] = None) -> dict:
    """Read-only: frontier saturation summary."""
    if registry_dir is None:
        registry_dir = DISCOVERY_COOLDOWN_DIR

    path = registry_dir / "frontier_saturation.json"
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False,
                "message": "Run --cooldown-frontiers first"}

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {"status": "ERROR", "vault_mutated": False}

    return {
        "status": "READY",
        "total_frontiers": data.get("total_frontiers", 0),
        "saturated_count": data.get("saturated_count", 0),
        "cooldown_count": data.get("cooldown_count", 0),
        "warning_count": data.get("warning_count", 0),
        "open_count": data.get("open_count", 0),
        "top_saturated": data.get("saturated_frontiers", [])[:5],
        "vault_mutated": False,
    }


def blocked_frontiers_check(registry_dir: Optional[Path] = None) -> dict:
    """Read-only: blocked and cooldown frontiers."""
    if registry_dir is None:
        registry_dir = DISCOVERY_COOLDOWN_DIR

    path = registry_dir / "blocked_frontiers.json"
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False,
                "message": "Run --cooldown-frontiers first"}

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {"status": "ERROR", "vault_mutated": False}

    return {
        "status": "READY",
        "total_blocked": data.get("total_blocked", 0),
        "total_cooldown": data.get("total_cooldown", 0),
        "blocked": data.get("blocked", [])[:10],
        "cooldown": data.get("cooldown", [])[:10],
        "vault_mutated": False,
    }


def cooldown_actions_check(registry_dir: Optional[Path] = None) -> dict:
    """Read-only: recommended cooldown actions."""
    if registry_dir is None:
        registry_dir = DISCOVERY_COOLDOWN_DIR

    path = registry_dir / "cooldown_actions.json"
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False,
                "message": "Run --cooldown-frontiers first"}

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {"status": "ERROR", "vault_mutated": False}

    return {
        "status": "READY",
        "total_actions": data.get("total_actions", 0),
        "critical_count": data.get("critical_count", 0),
        "high_count": data.get("high_count", 0),
        "warning_count": data.get("warning_count", 0),
        "actions": data.get("actions", [])[:10],
        "vault_mutated": False,
    }
