"""
Phase 61B: Compression Archive Lifecycle

Scans 69_COMPRESSION_EXECUTOR/ARCHIVED_DUPLICATES/, classifies historical
compression artifacts, and (with operator approval) registers them in an
archive registry so they are excluded from active memory debt calculations.

Files already reside in ARCHIVED_DUPLICATES — no physical moves are performed.
The registry is the formal record of isolation. Advisory-first design.

Safety: NO delete. NO overwrite. Registry is append-only.
"""
from __future__ import annotations

import datetime
import json
import re
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT

ARCHIVE_LIFECYCLE_DIR   = HERMES / "outputs" / "compression_archive_lifecycle"
ARCHIVED_DUPLICATES_REL = "69_COMPRESSION_EXECUTOR/ARCHIVED_DUPLICATES"

ARCHIVE_REGISTRY_FILE = "archive_registry.json"
ARCHIVE_STATUS_FILE   = "archive_status.json"
ARCHIVE_PLAN_FILE     = "archive_plan.json"

# Archive type labels (by subdirectory)
ATYPE_BRIDGE    = "BRIDGE_SYNTHESIS"
ATYPE_DISCOVERY = "DISCOVERY_CANDIDATE"
ATYPE_UNKNOWN   = "UNKNOWN"

SUBDIR_TO_ATYPE: dict[str, str] = {
    "bridge_syntheses":    ATYPE_BRIDGE,
    "discovery_candidates": ATYPE_DISCOVERY,
}

# Debt thresholds (mirrors memory_debt_observatory)
DEBT_WARN     = 400
DEBT_HIGH     = 600
DEBT_CRITICAL = 800

# Cluster key extraction — strips trailing hash and numeric suffix
_CLUSTER_RE = re.compile(
    r"^(?:BRIDGE|DISCOVERY)-[A-Z]+-(.+?)-[0-9a-f]{6,12}(?:-\d+)?$",
    re.IGNORECASE,
)


def _now_iso() -> str:
    return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def _safety() -> dict[str, bool]:
    return {
        "files_moved":   False,
        "files_deleted": False,
        "vault_mutated": False,
        "notes_overwritten": False,
        "runtime_modified": False,
    }


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def _load_json(path: Path) -> Any:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


# ---------------------------------------------------------------------------
# Classification helpers
# ---------------------------------------------------------------------------

def extract_cluster_key(stem: str) -> str:
    """Extract the cluster key from an archived duplicate note stem."""
    m = _CLUSTER_RE.match(stem)
    if m:
        return m.group(1)
    # Fallback: strip last hash-like token
    parts = stem.rsplit("-", 1)
    return parts[0] if len(parts) == 2 else stem


def classify_archive_candidate(subdir_name: str) -> str:
    """Map subdirectory name to archive type label."""
    return SUBDIR_TO_ATYPE.get(subdir_name, ATYPE_UNKNOWN)


def assign_debt_health(note_count: int) -> str:
    if note_count >= DEBT_CRITICAL:
        return "CRITICAL"
    if note_count >= DEBT_HIGH:
        return "HIGH"
    if note_count >= DEBT_WARN:
        return "WARNING"
    return "NORMAL"


# ---------------------------------------------------------------------------
# Scan
# ---------------------------------------------------------------------------

def scan_archive_candidates(
    vault_dir: Path | None = None,
    archived_duplicates_rel: str = ARCHIVED_DUPLICATES_REL,
) -> list[dict[str, Any]]:
    """Scan ARCHIVED_DUPLICATES and return a record per .md file found."""
    vault = vault_dir or OBSIDIAN_VAULT
    archive_root = vault / archived_duplicates_rel

    if not archive_root.exists():
        return []

    candidates: list[dict[str, Any]] = []

    for subdir in sorted(archive_root.iterdir()):
        if not subdir.is_dir():
            continue
        atype = classify_archive_candidate(subdir.name)
        for note in sorted(subdir.glob("*.md")):
            rel_path = str(note.relative_to(vault))
            candidates.append({
                "stem":        note.stem,
                "subdir":      subdir.name,
                "archive_type": atype,
                "cluster_key": extract_cluster_key(note.stem),
                "source_path": rel_path,
            })

    return candidates


def count_total_vault_notes(vault_dir: Path | None = None) -> int:
    """Count all .md files in the vault."""
    vault = vault_dir or OBSIDIAN_VAULT
    if not vault.exists():
        return 0
    return sum(1 for _ in vault.rglob("*.md"))


# ---------------------------------------------------------------------------
# Plan
# ---------------------------------------------------------------------------

def build_archive_plan(
    candidates: list[dict[str, Any]],
    registry: dict[str, Any],
) -> list[dict[str, Any]]:
    """Return candidates not yet recorded in the registry."""
    return [c for c in candidates if c["stem"] not in registry]


# ---------------------------------------------------------------------------
# Apply
# ---------------------------------------------------------------------------

def apply_archive_registry(
    plan: list[dict[str, Any]],
    output_dir: Path,
    operator_approved: bool = False,
) -> dict[str, Any]:
    """Register pending candidates. Append-only — never overwrites existing entries."""
    if not operator_approved:
        return {
            "status": "DRY_RUN",
            "message": "Pass --operator-approved to apply archive registration.",
            "newly_registered": 0,
            "safety": _safety(),
        }

    registry_path = output_dir / ARCHIVE_REGISTRY_FILE
    registry: dict[str, Any] = _load_json(registry_path)
    if not isinstance(registry, dict):
        registry = {}

    ts = _now_iso()
    newly_registered = 0

    for entry in plan:
        stem = entry["stem"]
        if stem not in registry:          # append-only: never overwrite
            registry[stem] = {
                "registered_at": ts,
                "source_path":   entry["source_path"],
                "archive_type":  entry["archive_type"],
                "cluster_key":   entry["cluster_key"],
                "subdir":        entry["subdir"],
                "operator_approved": True,
            }
            newly_registered += 1

    _write_json(registry_path, registry)

    return {
        "status": "APPLIED",
        "total_registered": len(registry),
        "newly_registered": newly_registered,
        "safety": _safety(),
    }


# ---------------------------------------------------------------------------
# Full build
# ---------------------------------------------------------------------------

def build_compression_archive_status(
    vault_dir:    Path | None = None,
    output_dir:   Path | None = None,
    operator_approved: bool = False,
) -> dict[str, Any]:
    """
    Scan ARCHIVED_DUPLICATES, load registry, compute health, write 3 outputs.

    If operator_approved=True, applies any pending candidates to the registry.
    Otherwise writes plan only (dry-run).
    """
    vault   = vault_dir  or OBSIDIAN_VAULT
    out_dir = output_dir or ARCHIVE_LIFECYCLE_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = _now_iso()

    candidates = scan_archive_candidates(vault)
    total_vault = count_total_vault_notes(vault)

    registry_path = out_dir / ARCHIVE_REGISTRY_FILE
    registry: dict[str, Any] = _load_json(registry_path)
    if not isinstance(registry, dict):
        registry = {}

    plan = build_archive_plan(candidates, registry)

    # Type breakdown
    type_counts: dict[str, int] = {}
    for c in candidates:
        t = c["archive_type"]
        type_counts[t] = type_counts.get(t, 0) + 1

    already_registered = len(candidates) - len(plan)
    total_archived     = len(candidates)

    # Projected active count after registration
    active_after = max(0, total_vault - total_archived)
    health_before = assign_debt_health(total_vault)
    health_after  = assign_debt_health(active_after)

    # --- archive_plan.json ---
    plan_out: dict[str, Any] = {
        "generated_at":      ts,
        "total_candidates":  total_archived,
        "already_registered": already_registered,
        "pending_count":     len(plan),
        "pending":           plan[:500],
        "advisory": "Advisory only — apply with --operator-approved to register.",
        "safety":   _safety(),
    }
    _write_json(out_dir / ARCHIVE_PLAN_FILE, plan_out)

    # Apply if approved (updates registry in-place)
    apply_result: dict[str, Any] = {}
    if operator_approved and plan:
        apply_result = apply_archive_registry(plan, out_dir, operator_approved=True)
        # Reload registry after apply
        registry = _load_json(registry_path)
        if not isinstance(registry, dict):
            registry = {}

    total_registered = len(registry)

    # --- archive_registry.json already written by apply_archive_registry ---
    # Ensure it exists even on dry-run
    if not (out_dir / ARCHIVE_REGISTRY_FILE).exists():
        _write_json(out_dir / ARCHIVE_REGISTRY_FILE, registry)

    # --- archive_status.json ---
    status: dict[str, Any] = {
        "generated_at":       ts,
        "total_vault_notes":  total_vault,
        "total_archived":     total_archived,
        "total_registered":   total_registered,
        "pending_count":      len(plan) if not operator_approved else 0,
        "active_note_count":  max(0, total_vault - total_registered),
        "health_before_registration": health_before,
        "health_after_registration":  assign_debt_health(max(0, total_vault - total_archived)),
        "archive_type_counts": type_counts,
        "operator_approved":  operator_approved,
        "safety":             _safety(),
    }
    _write_json(out_dir / ARCHIVE_STATUS_FILE, status)

    return status


# ---------------------------------------------------------------------------
# Read-only checks
# ---------------------------------------------------------------------------

def compression_archive_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only: last saved archive status."""
    out_dir = output_dir or ARCHIVE_LIFECYCLE_DIR
    path = out_dir / ARCHIVE_STATUS_FILE
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False,
                "message": "Run --compression-archive-status first."}
    data = _load_json(path)
    return {
        "status":              "READY",
        "total_vault_notes":   data.get("total_vault_notes", 0),
        "total_archived":      data.get("total_archived", 0),
        "total_registered":    data.get("total_registered", 0),
        "active_note_count":   data.get("active_note_count", 0),
        "health_before":       data.get("health_before_registration", "UNKNOWN"),
        "health_after":        data.get("health_after_registration", "UNKNOWN"),
        "archive_type_counts": data.get("archive_type_counts", {}),
        "vault_mutated":       False,
    }


def compression_archive_plan_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only: last saved archive plan."""
    out_dir = output_dir or ARCHIVE_LIFECYCLE_DIR
    path = out_dir / ARCHIVE_PLAN_FILE
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False,
                "message": "Run --compression-archive-status first."}
    data = _load_json(path)
    return {
        "status":             "READY",
        "total_candidates":   data.get("total_candidates", 0),
        "already_registered": data.get("already_registered", 0),
        "pending_count":      data.get("pending_count", 0),
        "top_pending":        data.get("pending", [])[:10],
        "vault_mutated":      False,
    }


def compression_archive_registry_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only: current archive registry state."""
    out_dir = output_dir or ARCHIVE_LIFECYCLE_DIR
    path = out_dir / ARCHIVE_REGISTRY_FILE
    if not path.exists():
        return {"status": "NOT_APPLIED", "total_registered": 0, "vault_mutated": False}
    registry = _load_json(path)
    if not isinstance(registry, dict):
        registry = {}
    type_counts: dict[str, int] = {}
    for entry in registry.values():
        t = entry.get("archive_type", ATYPE_UNKNOWN)
        type_counts[t] = type_counts.get(t, 0) + 1
    return {
        "status":          "APPLIED" if registry else "EMPTY",
        "total_registered": len(registry),
        "type_counts":     type_counts,
        "vault_mutated":   False,
    }
