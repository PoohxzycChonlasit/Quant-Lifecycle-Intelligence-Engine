"""
ingestion_dedup_gate.py — Phase 60B: Ingestion Dedup Gate.

Pre-ingestion advisory check. Evaluates whether a proposed note ingestion
should be ALLOWED, WARNED, BLOCKED, or put in COOLDOWN.

Advisory only. No vault mutation. No archive. No delete.
Reads existing vault notes to build a cluster-key index.
Writes gate state to outputs/ingestion_gate/.
"""

from __future__ import annotations

import datetime
import json
import re
import time
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

INGESTION_GATE_DIR = HERMES / "outputs" / "ingestion_gate"

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

BLOCK_THRESHOLD = 2           # cluster count >= 2 → BLOCK
WARN_THRESHOLD = 1            # cluster count == 1 → WARNING
REPEATED_FRONTIER_THRESHOLD = 3  # cluster count >= 3 → repeated-frontier BLOCK
COOLDOWN_HOURS_DEFAULT = 24   # default query-cooldown window in hours

DECISIONS = ("ALLOW", "WARNING", "BLOCK", "COOLDOWN")

# Source subfolders relative to OBSIDIAN_VAULT
SOURCE_SUBFOLDERS: list[tuple[str, str]] = [
    ("50_EXTERNAL_RESEARCH/INGESTION_QUEUE/bridge_syntheses", "bridge"),
    ("50_EXTERNAL_RESEARCH/INGESTION_QUEUE/discovery_candidates", "discovery"),
    ("INGESTION_QUEUE/bridge_syntheses", "bridge"),
    ("INGESTION_QUEUE/discovery_candidates", "discovery"),
    ("YOUTUBE", "youtube"),
    ("X_THREADS", "x_thread"),
    ("GITHUB", "github"),
    ("POLYMARKET", "polymarket"),
    ("INGESTION_QUEUE/manual_intake", "manual"),
]

_HASH_SUFFIX_RE = re.compile(r"-[0-9a-f]{8,}$", re.IGNORECASE)
_URL_RE = re.compile(r"https?://[^\s\)\]>\"']+")

_SAFETY_BLOCK: dict[str, bool] = {
    "runtime_modified": False,
    "trading_modified": False,
    "vault_mutated": False,
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _now_iso() -> str:
    return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def _epoch_to_iso(epoch: float) -> str:
    return datetime.datetime.utcfromtimestamp(epoch).strftime("%Y-%m-%dT%H:%M:%SZ")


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


def extract_cluster_key(stem: str) -> str:
    """Strip trailing hash suffix and normalise to uppercase hyphen key."""
    key = re.sub(r"[\s_]+", "-", stem.strip())
    return _HASH_SUFFIX_RE.sub("", key).upper().strip("-")


def _gate_health_from_block_count(block_count: int) -> str:
    if block_count >= 50:
        return "CRITICAL"
    if block_count >= 10:
        return "HIGH"
    if block_count > 0:
        return "WARNING"
    return "NORMAL"


def _recommend_action(decision: str, cluster_key: str, reason: str) -> str:
    if decision == "ALLOW":
        return "Safe to ingest. Proceed."
    if decision == "WARNING":
        return f"Review existing note for '{cluster_key}' before ingesting."
    if decision == "BLOCK":
        return f"Do not ingest. '{cluster_key}' is already represented in vault."
    if decision == "COOLDOWN":
        return f"Wait for cooldown to expire before re-ingesting '{cluster_key}'."
    return "Review manually."


# ---------------------------------------------------------------------------
# Vault index
# ---------------------------------------------------------------------------

def build_cluster_key_index(
    vault_dir: Path,
) -> dict[str, list[Path]]:
    """Build {cluster_key: [note_paths]} from all external source subfolders."""
    index: dict[str, list[Path]] = {}
    for subfolder, _ in SOURCE_SUBFOLDERS:
        folder = vault_dir / subfolder
        if not folder.exists():
            continue
        for p in folder.iterdir():
            if p.is_file() and p.suffix.lower() in (".md", ".txt"):
                key = extract_cluster_key(p.stem)
                index.setdefault(key, []).append(p)
    return index


def build_url_set(vault_dir: Path, max_notes: int = 200) -> set[str]:
    """Scan note content for URLs (most-recently-modified first, capped at max_notes)."""
    urls: set[str] = set()
    count = 0
    for subfolder, _ in SOURCE_SUBFOLDERS:
        folder = vault_dir / subfolder
        if not folder.exists():
            continue
        notes = [
            p for p in folder.iterdir()
            if p.is_file() and p.suffix.lower() in (".md", ".txt")
        ]
        for p in sorted(notes, key=lambda x: x.stat().st_mtime, reverse=True):
            if count >= max_notes:
                break
            try:
                content = p.read_text(encoding="utf-8", errors="ignore")
                urls.update(_URL_RE.findall(content))
                count += 1
            except OSError:
                pass
    return urls


# ---------------------------------------------------------------------------
# Individual gate checks
# ---------------------------------------------------------------------------

def check_duplicate_cluster_key(
    cluster_key: str,
    index: dict[str, list[Path]],
) -> dict[str, Any]:
    """BLOCK if cluster_key already has >= BLOCK_THRESHOLD notes; WARNING if == WARN_THRESHOLD."""
    count = len(index.get(cluster_key, []))
    if count >= BLOCK_THRESHOLD:
        return {
            "passed": False,
            "check": "duplicate_cluster_key",
            "category": "BLOCK",
            "reason": (
                f"Cluster key '{cluster_key}' already has {count} notes "
                f"(block threshold: {BLOCK_THRESHOLD})"
            ),
            "existing_count": count,
        }
    if count >= WARN_THRESHOLD:
        return {
            "passed": False,
            "check": "duplicate_cluster_key",
            "category": "WARNING",
            "reason": (
                f"Cluster key '{cluster_key}' already has {count} note "
                f"(warn threshold: {WARN_THRESHOLD})"
            ),
            "existing_count": count,
        }
    return {"passed": True, "check": "duplicate_cluster_key", "existing_count": 0}


def check_repeated_frontier(
    cluster_key: str,
    index: dict[str, list[Path]],
    threshold: int = REPEATED_FRONTIER_THRESHOLD,
) -> dict[str, Any]:
    """BLOCK if cluster_key has >= threshold notes (repeated frontier ingestion)."""
    count = len(index.get(cluster_key, []))
    if count >= threshold:
        return {
            "passed": False,
            "check": "repeated_frontier",
            "category": "BLOCK",
            "reason": (
                f"Repeated frontier: '{cluster_key}' has {count} notes "
                f"(threshold: {threshold})"
            ),
            "existing_count": count,
        }
    return {"passed": True, "check": "repeated_frontier", "existing_count": count}


def check_cooldown(
    cluster_key: str,
    cooldown_state: dict[str, Any],
) -> dict[str, Any]:
    """COOLDOWN if cluster_key is in active cooldown window."""
    now = time.time()
    entry = cooldown_state.get(cluster_key)
    if isinstance(entry, dict):
        until = float(entry.get("until_epoch", 0) or 0)
        if now < until:
            until_iso = entry.get("until_iso", _epoch_to_iso(until))
            hours_remaining = round((until - now) / 3600, 1)
            return {
                "passed": False,
                "check": "recent_ingestion_window",
                "category": "COOLDOWN",
                "reason": (
                    f"'{cluster_key}' is in cooldown until {until_iso} "
                    f"({hours_remaining}h remaining)"
                ),
                "cooldown_until": until_iso,
                "hours_remaining": hours_remaining,
            }
    return {"passed": True, "check": "recent_ingestion_window"}


def check_same_query_batch(
    query: str | None,
    query_history: dict[str, Any],
    cooldown_hours: int = COOLDOWN_HOURS_DEFAULT,
) -> dict[str, Any]:
    """COOLDOWN if the same discovery query was run within cooldown_hours."""
    if not query:
        return {"passed": True, "check": "same_query_batch"}
    now = time.time()
    entry = query_history.get(query)
    if isinstance(entry, dict):
        last_run = float(entry.get("last_run_epoch", 0) or 0)
        elapsed_h = (now - last_run) / 3600
        if elapsed_h < cooldown_hours:
            remaining_h = round(cooldown_hours - elapsed_h, 1)
            return {
                "passed": False,
                "check": "same_query_batch",
                "category": "COOLDOWN",
                "reason": (
                    f"Query '{query}' was run {elapsed_h:.1f}h ago "
                    f"(cooldown: {cooldown_hours}h, {remaining_h}h remaining)"
                ),
                "hours_remaining": remaining_h,
            }
    return {"passed": True, "check": "same_query_batch"}


def check_same_source(
    cluster_key: str,
    source_type: str,
    index: dict[str, list[Path]],
) -> dict[str, Any]:
    """WARNING if same source_type already has a note for this cluster_key."""
    for path in index.get(cluster_key, []):
        if source_type.lower() in str(path).replace("\\", "/").lower():
            return {
                "passed": False,
                "check": "same_source",
                "category": "WARNING",
                "reason": (
                    f"Source type '{source_type}' already has a note for "
                    f"cluster key '{cluster_key}'"
                ),
            }
    return {"passed": True, "check": "same_source"}


def check_same_title(
    title: str | None,
    index: dict[str, list[Path]],
) -> dict[str, Any]:
    """BLOCK if proposed title normalises to a cluster key that already exists."""
    if not title:
        return {"passed": True, "check": "same_title"}
    norm = extract_cluster_key(title.replace(" ", "-"))
    if norm in index:
        count = len(index[norm])
        return {
            "passed": False,
            "check": "same_title",
            "category": "BLOCK",
            "reason": (
                f"Title '{title}' normalises to existing cluster key '{norm}' ({count} notes)"
            ),
            "existing_count": count,
        }
    return {"passed": True, "check": "same_title"}


def check_same_url(
    url: str | None,
    url_set: set[str],
) -> dict[str, Any]:
    """BLOCK if URL already exists in vault notes."""
    if not url:
        return {"passed": True, "check": "same_url"}
    url_norm = url.strip().rstrip("/")
    for existing in url_set:
        if existing.strip().rstrip("/") == url_norm:
            return {
                "passed": False,
                "check": "same_url",
                "category": "BLOCK",
                "reason": f"URL '{url_norm}' already exists in vault",
            }
    return {"passed": True, "check": "same_url"}


def check_same_representative(
    cluster_key: str,
    representative_registry: set[str],
) -> dict[str, Any]:
    """BLOCK if a canonical representative note is already registered for this cluster."""
    if cluster_key in representative_registry:
        return {
            "passed": False,
            "check": "same_representative",
            "category": "BLOCK",
            "reason": (
                f"Cluster key '{cluster_key}' already has a registered "
                "representative note in vault"
            ),
        }
    return {"passed": True, "check": "same_representative"}


# ---------------------------------------------------------------------------
# Decision aggregation
# ---------------------------------------------------------------------------

def decide_gate(check_results: list[dict[str, Any]]) -> str:
    """Compute ALLOW/WARNING/BLOCK/COOLDOWN from a list of check results.

    Priority: BLOCK > COOLDOWN > WARNING > ALLOW.
    """
    failed = [r for r in check_results if not r["passed"]]
    if any(r.get("category") == "BLOCK" for r in failed):
        return "BLOCK"
    if any(r.get("category") == "COOLDOWN" for r in failed):
        return "COOLDOWN"
    if any(r.get("category") == "WARNING" for r in failed):
        return "WARNING"
    return "ALLOW"


# ---------------------------------------------------------------------------
# Full gate check
# ---------------------------------------------------------------------------

def check_gate(
    cluster_key: str,
    source_type: str,
    title: str | None = None,
    url: str | None = None,
    query: str | None = None,
    vault_dir: Path | None = None,
    gate_state_dir: Path | None = None,
    cooldown_hours: int = COOLDOWN_HOURS_DEFAULT,
) -> dict[str, Any]:
    """Run all 8 gate checks for a proposed ingestion. Returns advisory decision.

    Advisory only. Does not write to vault. Does not modify gate state.
    """
    vdir = vault_dir or OBSIDIAN_VAULT
    gdir = gate_state_dir or INGESTION_GATE_DIR

    # Build vault index
    index = build_cluster_key_index(vdir)

    # URL scan only when URL is provided (expensive)
    url_set: set[str] = build_url_set(vdir) if url else set()

    # Load gate state
    cooldown_state = _read_json(gdir / "cooldown_state.json")
    query_history: dict[str, Any] = cooldown_state.get("_query_history", {})
    representative_registry: set[str] = set(
        cooldown_state.get("_representative_registry", []) or list(index.keys())
    )

    # Normalise the cluster key
    ck = extract_cluster_key(cluster_key) if cluster_key else ""

    # Run all 8 checks
    check_results: list[dict[str, Any]] = [
        check_duplicate_cluster_key(ck, index),
        check_repeated_frontier(ck, index),
        check_cooldown(ck, cooldown_state),
        check_same_query_batch(query, query_history, cooldown_hours),
        check_same_source(ck, source_type, index),
        check_same_title(title, index),
        check_same_url(url, url_set),
        check_same_representative(ck, representative_registry),
    ]

    decision = decide_gate(check_results)
    failed = [r for r in check_results if not r["passed"]]
    reason = failed[0]["reason"] if failed else "All checks passed — safe to ingest"

    cooldown_until: str | None = None
    for r in check_results:
        if not r["passed"] and r.get("category") == "COOLDOWN":
            cooldown_until = r.get("cooldown_until")
            break

    existing_count = max(
        (r.get("existing_count", 0) for r in check_results if isinstance(r.get("existing_count"), int)),
        default=0,
    )

    return {
        "decision": decision,
        "cluster_key": ck,
        "source_type": source_type,
        "reason": reason,
        "failed_checks": [r["check"] for r in failed],
        "passed_checks": [r["check"] for r in check_results if r["passed"]],
        "all_checks": check_results,
        "cooldown_until": cooldown_until,
        "existing_note_count": existing_count,
        "recommended_action": _recommend_action(decision, ck, reason),
        "safety": dict(_SAFETY_BLOCK),
    }


# ---------------------------------------------------------------------------
# Persistence
# ---------------------------------------------------------------------------

def record_gate_decision(
    result: dict[str, Any],
    gate_state_dir: Path | None = None,
    apply_cooldown: bool = True,
    cooldown_hours: int = COOLDOWN_HOURS_DEFAULT,
) -> None:
    """Persist a BLOCK or COOLDOWN gate decision to the blocked log and cooldown state.

    Advisory only. Only writes to gate state files, never to vault.
    """
    decision = result.get("decision")
    if decision not in ("BLOCK", "COOLDOWN"):
        return

    gdir = gate_state_dir or INGESTION_GATE_DIR
    gdir.mkdir(parents=True, exist_ok=True)

    # Append to blocked ingestion log
    blocked_path = gdir / "blocked_ingestions.json"
    existing = _read_json(blocked_path)
    blocked_log: list[dict[str, Any]] = existing.get("blocked", [])
    blocked_log.append({
        "timestamp": _now_iso(),
        "decision": decision,
        "cluster_key": result.get("cluster_key", ""),
        "source_type": result.get("source_type", ""),
        "reason": result.get("reason", ""),
        "failed_checks": result.get("failed_checks", []),
        "existing_note_count": result.get("existing_note_count", 0),
    })
    _write_json(blocked_path, {
        "generated_at": _now_iso(),
        "total_entries": len(blocked_log),
        "blocked": blocked_log,
    })

    # Apply cooldown on BLOCK
    if apply_cooldown and decision == "BLOCK":
        cooldown_path = gdir / "cooldown_state.json"
        cooldown_state = _read_json(cooldown_path)
        cluster_key = result.get("cluster_key", "")
        if cluster_key:
            until_epoch = time.time() + cooldown_hours * 3600
            cooldown_state[cluster_key] = {
                "until_epoch": until_epoch,
                "until_iso": _epoch_to_iso(until_epoch),
                "set_at": _now_iso(),
                "hours": cooldown_hours,
                "reason": result.get("reason", ""),
            }
            _write_json(cooldown_path, cooldown_state)


# ---------------------------------------------------------------------------
# Build + status functions
# ---------------------------------------------------------------------------

def build_gate_status(
    vault_dir: Path | None = None,
    gate_state_dir: Path | None = None,
) -> dict[str, Any]:
    """Scan vault, compute gate state, write 4 JSON output files.

    Advisory only. Reads vault notes. Does not mutate vault.
    """
    vdir = vault_dir or OBSIDIAN_VAULT
    gdir = gate_state_dir or INGESTION_GATE_DIR
    gdir.mkdir(parents=True, exist_ok=True)

    generated_at = _now_iso()

    # Build cluster key index
    index = build_cluster_key_index(vdir)

    # Classify clusters
    block_clusters: dict[str, int] = {
        k: len(v) for k, v in index.items() if len(v) >= BLOCK_THRESHOLD
    }
    warn_clusters: dict[str, int] = {
        k: len(v) for k, v in index.items() if len(v) == WARN_THRESHOLD
    }
    top_clusters = sorted(block_clusters.items(), key=lambda x: -x[1])[:20]

    gate_health = _gate_health_from_block_count(len(block_clusters))

    # Load and update cooldown state
    cooldown_path = gdir / "cooldown_state.json"
    cooldown_state = _read_json(cooldown_path)
    cooldown_state["_representative_registry"] = list(index.keys())
    cooldown_state["_updated_at"] = generated_at

    now = time.time()
    active_cooldowns = {
        k: v for k, v in cooldown_state.items()
        if not k.startswith("_")
        and isinstance(v, dict)
        and now < float(v.get("until_epoch", 0) or 0)
    }

    # Load existing blocked log (do not modify)
    blocked_log = _read_json(gdir / "blocked_ingestions.json").get("blocked", [])

    gate_status = {
        "generated_at": generated_at,
        "gate_health": gate_health,
        "total_cluster_keys": len(index),
        "block_threshold": BLOCK_THRESHOLD,
        "warn_threshold": WARN_THRESHOLD,
        "repeated_frontier_threshold": REPEATED_FRONTIER_THRESHOLD,
        "blocked_cluster_count": len(block_clusters),
        "warning_cluster_count": len(warn_clusters),
        "active_cooldown_count": len(active_cooldowns),
        "total_blocked_log_entries": len(blocked_log),
        "safety": dict(_SAFETY_BLOCK),
    }

    dedup_report = {
        "generated_at": generated_at,
        "total_cluster_keys": len(index),
        "blocked_cluster_count": len(block_clusters),
        "warning_cluster_count": len(warn_clusters),
        "top_repeated_clusters": [
            {"cluster_key": k, "note_count": count}
            for k, count in top_clusters
        ],
        "gate_thresholds": {
            "block_threshold": BLOCK_THRESHOLD,
            "warn_threshold": WARN_THRESHOLD,
            "repeated_frontier_threshold": REPEATED_FRONTIER_THRESHOLD,
            "cooldown_hours_default": COOLDOWN_HOURS_DEFAULT,
        },
        "safety": dict(_SAFETY_BLOCK),
    }

    _write_json(gdir / "ingestion_gate_status.json", gate_status)
    _write_json(cooldown_path, cooldown_state)
    _write_json(gdir / "dedup_gate_report.json", dedup_report)

    # Create blocked log if it doesn't exist yet
    blocked_path = gdir / "blocked_ingestions.json"
    if not blocked_path.exists():
        _write_json(blocked_path, {
            "generated_at": generated_at,
            "total_entries": 0,
            "blocked": [],
        })

    return {
        "generated_at": generated_at,
        "gate_health": gate_health,
        "total_cluster_keys": len(index),
        "blocked_cluster_count": len(block_clusters),
        "warning_cluster_count": len(warn_clusters),
        "active_cooldown_count": len(active_cooldowns),
        "top_repeated_clusters": top_clusters,
        "blocked_log_count": len(blocked_log),
        "safety": dict(_SAFETY_BLOCK),
    }


def gate_status_check(gate_state_dir: Path | None = None) -> dict[str, Any]:
    """Read-only: return current gate status from persisted files."""
    gdir = gate_state_dir or INGESTION_GATE_DIR
    data = _read_json(gdir / "ingestion_gate_status.json")
    if not data:
        return {
            "status": "NOT_RUN",
            "generated_at": _now_iso(),
            "gate_health": "UNKNOWN",
            "blocked_cluster_count": 0,
            "active_cooldown_count": 0,
            "safety": dict(_SAFETY_BLOCK),
        }
    return {"status": "READY", **data}


def blocked_ingestions_check(gate_state_dir: Path | None = None) -> dict[str, Any]:
    """Read-only: return blocked ingestion log."""
    gdir = gate_state_dir or INGESTION_GATE_DIR
    data = _read_json(gdir / "blocked_ingestions.json")
    if not data:
        return {
            "status": "NOT_RUN",
            "generated_at": _now_iso(),
            "total_entries": 0,
            "blocked": [],
            "safety": dict(_SAFETY_BLOCK),
        }
    return {
        "status": "READY",
        "generated_at": data.get("generated_at", ""),
        "total_entries": data.get("total_entries", 0),
        "blocked": data.get("blocked", []),
        "safety": dict(_SAFETY_BLOCK),
    }


def cooldown_status_check(gate_state_dir: Path | None = None) -> dict[str, Any]:
    """Read-only: return active and expired cooldowns."""
    gdir = gate_state_dir or INGESTION_GATE_DIR
    cooldown_state = _read_json(gdir / "cooldown_state.json")
    if not cooldown_state:
        return {
            "status": "NOT_RUN",
            "generated_at": _now_iso(),
            "active_cooldown_count": 0,
            "active_cooldowns": [],
            "expired_cooldowns": [],
            "safety": dict(_SAFETY_BLOCK),
        }

    now = time.time()
    active: list[dict[str, Any]] = []
    expired: list[dict[str, Any]] = []

    for k, v in cooldown_state.items():
        if k.startswith("_") or not isinstance(v, dict):
            continue
        until = float(v.get("until_epoch", 0) or 0)
        entry = {
            "cluster_key": k,
            "until_iso": v.get("until_iso", ""),
            "set_at": v.get("set_at", ""),
            "hours": v.get("hours", COOLDOWN_HOURS_DEFAULT),
            "reason": v.get("reason", ""),
        }
        if now < until:
            entry["hours_remaining"] = round((until - now) / 3600, 1)
            active.append(entry)
        else:
            expired.append(entry)

    return {
        "status": "READY",
        "generated_at": cooldown_state.get("_updated_at", ""),
        "active_cooldown_count": len(active),
        "expired_cooldown_count": len(expired),
        "active_cooldowns": active,
        "expired_cooldowns": expired,
        "safety": dict(_SAFETY_BLOCK),
    }
