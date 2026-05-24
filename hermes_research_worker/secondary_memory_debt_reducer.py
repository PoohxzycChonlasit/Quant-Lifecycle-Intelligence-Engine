"""
Phase 61C: Secondary Memory Debt Reducer

Scans 50_EXTERNAL_RESEARCH/INGESTION_QUEUE/ for machine-generated compression
artifacts (BRIDGE-*, DISCOVERY-*) and INTAKE test notes, registers them in an
append-only secondary reduction registry so they are excluded from active memory
debt calculations.

No physical file moves. Registry is the formal isolation record.
Advisory-first: apply requires --operator-approved.

Safety: NO delete. NO overwrite. Registry is append-only.
"""
from __future__ import annotations

import datetime
import json
import re
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT

SECONDARY_REDUCTION_DIR = HERMES / "outputs" / "secondary_memory_debt_reducer"
INGESTION_QUEUE_REL = "50_EXTERNAL_RESEARCH/INGESTION_QUEUE"

SECONDARY_REGISTRY_FILE = "secondary_reduction_registry.json"
SECONDARY_STATUS_FILE   = "secondary_reduction_status.json"
SECONDARY_PLAN_FILE     = "secondary_reduction_plan.json"

# Reduction type labels
RTYPE_INGESTION_ARTIFACT = "INGESTION_QUEUE_ARTIFACT"
RTYPE_INTAKE_TEST        = "INTAKE_TEST_ARTIFACT"

# Stem patterns for machine artifacts
_BRIDGE_DISCO_RE  = re.compile(r"^(BRIDGE|DISCOVERY)-", re.IGNORECASE)
# Matches INTAKE-*_TEST- / INTAKE-*_TEST_ / INTAKE-*-TEST- / INTAKE-*-TEST$
_INTAKE_TEST_RE   = re.compile(r"^INTAKE-.*[_-]TEST(?:[_-]|$)", re.IGNORECASE)

# Folders whose contents are NEVER isolation targets
PROTECTED_FOLDERS = frozenset({
    "55_QUANT_LEARNING_OS",
    "56_QUANT_REASONING_LAYER",
    "05_ACTIVE_FRONTIERS",
    "17_CANONICAL_ENTITIES",
    "18_COGNITION_PROPOSALS",
    "57_DECISION_MEMORY",
    "09_OPERATOR",
    "00_DASHBOARD",
    "90_MASTER_INDEX",
    "12_CONTRADICTIONS",
    "11_EVIDENCE_PROMOTION",
    "06_MICROSTRUCTURE",
})

# Real-source subdirs inside 50_EXTERNAL_RESEARCH — protected regardless of stem
PROTECTED_SOURCE_SUBDIRS = frozenset({
    "GITHUB",
    "POLYMARKET",
    "YOUTUBE",
    "BLOGS",
    "WATCHLISTS",
    "X_THREADS",
    "LEARNING_QUEUE",
})

# Prior-phase registries — stems already isolated elsewhere are excluded (dedup)
_COMPRESSION_ARCHIVE_REG = (
    HERMES / "outputs" / "compression_archive_lifecycle" / "archive_registry.json"
)
_DECISION_ORPHAN_REG = (
    HERMES / "outputs" / "decision_orphan_isolation" / "isolated_decisions.json"
)

# Debt thresholds (mirrors memory_debt_observatory)
DEBT_WARN     = 400
DEBT_HIGH     = 600
DEBT_CRITICAL = 800


def _now_iso() -> str:
    return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def _safety() -> dict[str, bool]:
    return {
        "files_moved":       False,
        "files_deleted":     False,
        "vault_mutated":     False,
        "notes_overwritten": False,
        "runtime_modified":  False,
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

def assign_debt_health(note_count: int) -> str:
    if note_count >= DEBT_CRITICAL:
        return "CRITICAL"
    if note_count >= DEBT_HIGH:
        return "HIGH"
    if note_count >= DEBT_WARN:
        return "WARNING"
    return "NORMAL"


def is_bridge_discovery_artifact(stem: str) -> bool:
    return bool(_BRIDGE_DISCO_RE.match(stem))


def is_intake_test_artifact(stem: str) -> bool:
    return bool(_INTAKE_TEST_RE.match(stem))


def is_protected_source_subdir(rel_to_queue: Path) -> bool:
    """Return True if the note is nested under a protected source subdirectory."""
    parts = rel_to_queue.parts
    if len(parts) >= 2:
        return parts[0] in PROTECTED_SOURCE_SUBDIRS
    return False


def classify_reduction_candidate(
    stem: str,
    rel_to_queue: Path,
) -> tuple[bool, str]:
    """
    Return (eligible, reduction_type).
    Eligibility False if in a protected source subdir.
    """
    if is_protected_source_subdir(rel_to_queue):
        return False, ""
    if is_bridge_discovery_artifact(stem):
        return True, RTYPE_INGESTION_ARTIFACT
    if is_intake_test_artifact(stem):
        return True, RTYPE_INTAKE_TEST
    return False, ""


# ---------------------------------------------------------------------------
# Prior-registry cross-dedup
# ---------------------------------------------------------------------------

def load_prior_registry_stems(
    compression_reg_path: Path | None = None,
    orphan_reg_path:      Path | None = None,
) -> frozenset[str]:
    """Load stems already registered in Phase 61B and Phase 60J registries."""
    stems: set[str] = set()
    for path in [
        compression_reg_path or _COMPRESSION_ARCHIVE_REG,
        orphan_reg_path      or _DECISION_ORPHAN_REG,
    ]:
        data = _load_json(path)
        if isinstance(data, dict):
            stems.update(data.keys())
    return frozenset(stems)


# ---------------------------------------------------------------------------
# Scan
# ---------------------------------------------------------------------------

def scan_reduction_candidates(
    vault_dir: Path | None = None,
    ingestion_queue_rel: str = INGESTION_QUEUE_REL,
) -> list[dict[str, Any]]:
    """Scan INGESTION_QUEUE and return eligible reduction candidate records."""
    vault = vault_dir or OBSIDIAN_VAULT
    queue_root = vault / ingestion_queue_rel

    if not queue_root.exists():
        return []

    candidates: list[dict[str, Any]] = []

    for note in sorted(queue_root.rglob("*.md")):
        stem     = note.stem
        rel_path = str(note.relative_to(vault))

        try:
            rel_to_queue = note.relative_to(queue_root)
        except ValueError:
            continue

        eligible, rtype = classify_reduction_candidate(stem, rel_to_queue)
        if not eligible:
            continue

        subdir = rel_to_queue.parts[0] if len(rel_to_queue.parts) >= 2 else ""
        candidates.append({
            "stem":           stem,
            "source_path":    rel_path,
            "reduction_type": rtype,
            "subdir":         subdir,
        })

    return candidates


def count_total_vault_notes(vault_dir: Path | None = None) -> int:
    vault = vault_dir or OBSIDIAN_VAULT
    if not vault.exists():
        return 0
    return sum(1 for _ in vault.rglob("*.md"))


# ---------------------------------------------------------------------------
# Plan
# ---------------------------------------------------------------------------

def build_reduction_plan(
    candidates:          list[dict[str, Any]],
    registry:            dict[str, Any],
    prior_stems:         frozenset[str] | None = None,
) -> list[dict[str, Any]]:
    """
    Return candidates not yet in this registry and not in prior registries.
    Registry is keyed by source_path; prior_stems is keyed by stem.
    """
    if prior_stems is None:
        prior_stems = frozenset()
    return [
        c for c in candidates
        if c["source_path"] not in registry
        and c["stem"] not in prior_stems
    ]


# ---------------------------------------------------------------------------
# Apply
# ---------------------------------------------------------------------------

def apply_reduction_registry(
    plan:               list[dict[str, Any]],
    output_dir:         Path,
    operator_approved:  bool = False,
) -> dict[str, Any]:
    """Register pending candidates. Append-only — keyed by source_path."""
    if not operator_approved:
        return {
            "status":            "DRY_RUN",
            "message":           "Pass --operator-approved to apply reduction registration.",
            "newly_registered":  0,
            "safety":            _safety(),
        }

    registry_path = output_dir / SECONDARY_REGISTRY_FILE
    registry: dict[str, Any] = _load_json(registry_path)
    if not isinstance(registry, dict):
        registry = {}

    ts = _now_iso()
    newly_registered = 0

    for entry in plan:
        key = entry["source_path"]   # append-only: keyed by source_path
        if key not in registry:
            registry[key] = {
                "registered_at":   ts,
                "stem":            entry["stem"],
                "source_path":     entry["source_path"],
                "reduction_type":  entry["reduction_type"],
                "subdir":          entry["subdir"],
                "operator_approved": True,
            }
            newly_registered += 1

    _write_json(registry_path, registry)

    return {
        "status":            "APPLIED",
        "total_registered":  len(registry),
        "newly_registered":  newly_registered,
        "safety":            _safety(),
    }


# ---------------------------------------------------------------------------
# Full build
# ---------------------------------------------------------------------------

def build_secondary_memory_status(
    vault_dir:          Path | None = None,
    output_dir:         Path | None = None,
    operator_approved:  bool = False,
) -> dict[str, Any]:
    """
    Scan INGESTION_QUEUE, build plan, compute health projections, write 3 outputs.
    If operator_approved=True, applies pending candidates to the registry.
    """
    vault   = vault_dir  or OBSIDIAN_VAULT
    out_dir = output_dir or SECONDARY_REDUCTION_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = _now_iso()

    candidates   = scan_reduction_candidates(vault)
    total_vault  = count_total_vault_notes(vault)
    prior_stems  = load_prior_registry_stems()

    registry_path = out_dir / SECONDARY_REGISTRY_FILE
    registry: dict[str, Any] = _load_json(registry_path)
    if not isinstance(registry, dict):
        registry = {}

    plan = build_reduction_plan(candidates, registry, prior_stems)

    # Type breakdown
    type_counts: dict[str, int] = {}
    for c in candidates:
        t = c["reduction_type"]
        type_counts[t] = type_counts.get(t, 0) + 1

    already_registered = len(candidates) - len(plan)
    total_candidates   = len(candidates)

    # 61B registered count for combined active projection
    comp_reg = _load_json(_COMPRESSION_ARCHIVE_REG)
    total_61b = len(comp_reg) if isinstance(comp_reg, dict) else 0

    active_before = max(0, total_vault - total_61b)
    active_after_projected = max(0, active_before - total_candidates)

    health_before   = assign_debt_health(active_before)
    health_projected = assign_debt_health(active_after_projected)

    # --- secondary_reduction_plan.json ---
    plan_out: dict[str, Any] = {
        "generated_at":      ts,
        "total_candidates":  total_candidates,
        "already_registered": already_registered,
        "pending_count":     len(plan),
        "pending":           plan[:500],
        "advisory": "Advisory only — apply with --operator-approved to register.",
        "safety":   _safety(),
    }
    _write_json(out_dir / SECONDARY_PLAN_FILE, plan_out)

    # Apply if approved
    apply_result: dict[str, Any] = {}
    if operator_approved and plan:
        apply_result = apply_reduction_registry(plan, out_dir, operator_approved=True)
        registry = _load_json(registry_path)
        if not isinstance(registry, dict):
            registry = {}

    total_registered = len(registry)

    if not (out_dir / SECONDARY_REGISTRY_FILE).exists():
        _write_json(out_dir / SECONDARY_REGISTRY_FILE, registry)

    active_after_applied = max(0, total_vault - total_61b - total_registered)

    # --- secondary_reduction_status.json ---
    status: dict[str, Any] = {
        "generated_at":           ts,
        "total_vault_notes":      total_vault,
        "total_61b_registered":   total_61b,
        "total_candidates":       total_candidates,
        "total_registered":       total_registered,
        "pending_count":          len(plan) if not operator_approved else 0,
        "active_before_reduction": active_before,
        "active_after_reduction":  active_after_applied,
        "health_before":          health_before,
        "health_projected":       assign_debt_health(active_after_applied),
        "reduction_type_counts":  type_counts,
        "operator_approved":      operator_approved,
        "safety":                 _safety(),
    }
    _write_json(out_dir / SECONDARY_STATUS_FILE, status)

    return status


# ---------------------------------------------------------------------------
# Read-only checks
# ---------------------------------------------------------------------------

def secondary_memory_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only: last saved secondary reduction status."""
    out_dir = output_dir or SECONDARY_REDUCTION_DIR
    path    = out_dir / SECONDARY_STATUS_FILE
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False,
                "message": "Run --secondary-memory-status first."}
    data = _load_json(path)
    return {
        "status":               "READY",
        "total_vault_notes":    data.get("total_vault_notes", 0),
        "total_candidates":     data.get("total_candidates", 0),
        "total_registered":     data.get("total_registered", 0),
        "active_before":        data.get("active_before_reduction", 0),
        "active_after":         data.get("active_after_reduction", 0),
        "health_before":        data.get("health_before", "UNKNOWN"),
        "health_projected":     data.get("health_projected", "UNKNOWN"),
        "reduction_type_counts": data.get("reduction_type_counts", {}),
        "vault_mutated":        False,
    }


def secondary_memory_plan_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only: last saved secondary reduction plan."""
    out_dir = output_dir or SECONDARY_REDUCTION_DIR
    path    = out_dir / SECONDARY_PLAN_FILE
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False,
                "message": "Run --secondary-memory-status first."}
    data = _load_json(path)
    return {
        "status":             "READY",
        "total_candidates":   data.get("total_candidates", 0),
        "already_registered": data.get("already_registered", 0),
        "pending_count":      data.get("pending_count", 0),
        "top_pending":        data.get("pending", [])[:10],
        "vault_mutated":      False,
    }


def secondary_memory_registry_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only: current secondary reduction registry state."""
    out_dir = output_dir or SECONDARY_REDUCTION_DIR
    path    = out_dir / SECONDARY_REGISTRY_FILE
    if not path.exists():
        return {"status": "NOT_APPLIED", "total_registered": 0, "vault_mutated": False}
    registry = _load_json(path)
    if not isinstance(registry, dict):
        registry = {}
    type_counts: dict[str, int] = {}
    for entry in registry.values():
        t = entry.get("reduction_type", "UNKNOWN")
        type_counts[t] = type_counts.get(t, 0) + 1
    return {
        "status":           "APPLIED" if registry else "EMPTY",
        "total_registered": len(registry),
        "type_counts":      type_counts,
        "vault_mutated":    False,
    }
