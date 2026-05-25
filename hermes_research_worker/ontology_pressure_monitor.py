"""
ontology_pressure_monitor.py - Phase 59D: Ontology Pressure Monitor Foundation.

Offline-only. No runtime integration. No replay authority. No trading authority.
No fact promotion. No autonomous governance mutation. No entity creation.
No ontology expansion. No archive mutation. Advisory only.

Computes ontology pressure across 7 dimensions:
    ENTITY_CAPACITY, ENTITY_MEMORY_DEBT, ENTITY_PRESSURE,
    FRONTIER_PRESSURE, QUEUE_PRESSURE, GRAPH_PRESSURE,
    EXTERNAL_RESEARCH_PRESSURE

Pressure states: NORMAL, WARNING, HIGH, CRITICAL

Writes advisory outputs to outputs/ontology_pressure/:
    ontology_pressure_status.json
    entity_capacity.json
    memory_debt.json
    pressure_breakdown.json
    growth_pressure.json
"""

from __future__ import annotations

import datetime
import json
import time
from pathlib import Path
from typing import Any

from active_note_registry import load_active_note_registry, split_active_notes
from hermes_paths import HERMES, OBSIDIAN_VAULT

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

ONTOLOGY_PRESSURE_DIR = HERMES / "outputs" / "ontology_pressure"

ONTOLOGY_STATUS_JSON     = ONTOLOGY_PRESSURE_DIR / "ontology_pressure_status.json"
ENTITY_CAPACITY_JSON     = ONTOLOGY_PRESSURE_DIR / "entity_capacity.json"
MEMORY_DEBT_JSON         = ONTOLOGY_PRESSURE_DIR / "memory_debt.json"
PRESSURE_BREAKDOWN_JSON  = ONTOLOGY_PRESSURE_DIR / "pressure_breakdown.json"
GROWTH_PRESSURE_JSON     = ONTOLOGY_PRESSURE_DIR / "growth_pressure.json"

PRESSURE_STATES = ("NORMAL", "WARNING", "HIGH", "CRITICAL")

# Vault subfolder names (relative to vault root)
ENTITY_FOLDER            = "17_CANONICAL_ENTITIES"
FRONTIER_FOLDER          = "05_ACTIVE_FRONTIERS"
EXTERNAL_QUEUE_FOLDER    = "50_EXTERNAL_RESEARCH"
CONTRADICTION_FOLDER     = "12_CONTRADICTIONS"
PROPOSAL_FOLDER          = "18_COGNITION_PROPOSALS"
FRONTIER_PRESSURE_FOLDER = "19_FRONTIER_PRESSURE"
DECISION_MEMORY_FOLDER   = "57_DECISION_MEMORY"

# Graph link summary (read-only reference)
GRAPH_LINK_SUMMARY = HERMES / "outputs" / "graph_intelligence" / "graph_link_summary.json"

# Decision orphan isolation registry (Phase 60J)
ISOLATION_REGISTRY_PATH = HERMES / "outputs" / "decision_orphan_isolation" / "isolated_decisions.json"

# Active folder recency window
ACTIVE_WINDOW_DAYS = 7.0

# Thresholds: (warn, high, critical) per metric
THRESHOLDS: dict[str, tuple[float, float, float]] = {
    "entity_capacity":          (20.0,  35.0,  50.0),
    "entity_memory_debt":       (400.0, 600.0, 800.0),
    "entity_pressure":          (40.0,  70.0,  100.0),
    "frontier_pressure":        (4.0,   7.0,   10.0),
    "queue_pressure":           (150.0, 250.0, 350.0),
    "graph_pressure_orphan":    (0.40,  0.50,  0.60),
    "external_research_pct":    (0.20,  0.35,  0.50),
}

_SEVERITY: dict[str, int] = {"NORMAL": 0, "WARNING": 1, "HIGH": 2, "CRITICAL": 3}


# ---------------------------------------------------------------------------
# Pure helpers
# ---------------------------------------------------------------------------

def _now_iso() -> str:
    return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def assign_pressure_state(value: float, warn: float, high: float, critical: float) -> str:
    """Map a numeric value to a pressure state using three thresholds."""
    if value >= critical:
        return "CRITICAL"
    if value >= high:
        return "HIGH"
    if value >= warn:
        return "WARNING"
    return "NORMAL"


def _read_isolation_count(registry_path: Path | None = None) -> int:
    """Return count of decision-memory stems in the orphan isolation registry."""
    path = registry_path or ISOLATION_REGISTRY_PATH
    if not path.exists():
        return 0
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return len(data) if isinstance(data, dict) else 0
    except (json.JSONDecodeError, OSError):
        return 0


def pressure_state_severity(state: str) -> int:
    """Return numeric severity (0=NORMAL, 1=WARNING, 2=HIGH, 3=CRITICAL)."""
    return _SEVERITY.get(state, 0)


def max_pressure_state(*states: str) -> str:
    """Return the most severe pressure state among the given states."""
    return max(states, key=pressure_state_severity, default="NORMAL")


# ---------------------------------------------------------------------------
# Vault metric collection
# ---------------------------------------------------------------------------

def _vault_note_counts(vault: Path, output_dir: Path | None = None) -> dict[str, int]:
    registry = load_active_note_registry(output_dir)
    notes = [
        f
        for d in vault.iterdir()
        if d.is_dir() and not d.name.startswith(".")
        for f in d.rglob("*.md")
    ]
    active, isolated = split_active_notes(notes, vault, registry)
    return {
        "raw_note_count": len(notes),
        "active_note_count": len(active),
        "isolated_note_count": len(isolated),
    }


def _total_vault_notes(vault: Path, output_dir: Path | None = None) -> int:
    return _vault_note_counts(vault, output_dir)["active_note_count"]


def _active_notes_in_folder(folder: Path, vault: Path, output_dir: Path | None = None) -> list[Path]:
    if not folder.exists():
        return []
    registry = load_active_note_registry(output_dir)
    active, _ = split_active_notes(folder.rglob("*.md"), vault, registry)
    return active


def _entity_names(entity_folder: Path) -> list[str]:
    if not entity_folder.exists():
        return []
    return sorted(f.stem for f in entity_folder.glob("*.md"))


def _frontier_count(vault: Path) -> int:
    folder = vault / FRONTIER_FOLDER
    if not folder.exists():
        return 0
    return len(list(folder.glob("FRONTIER_*.md")))


def _external_queue_size(vault: Path, output_dir: Path | None = None) -> int:
    folder = vault / EXTERNAL_QUEUE_FOLDER
    return len(_active_notes_in_folder(folder, vault, output_dir))


def _decision_volume(vault: Path, output_dir: Path | None = None) -> int:
    dm = vault / DECISION_MEMORY_FOLDER
    return len([f for f in _active_notes_in_folder(dm, vault, output_dir) if f.name.startswith("DM-")])


def _contradiction_volume(vault: Path) -> int:
    contra = vault / CONTRADICTION_FOLDER
    if not contra.exists():
        return 0
    return len([f for f in contra.glob("*.md") if not f.name.startswith("CONTRADICTION_INDEX")])


def _proposal_count(vault: Path) -> int:
    folder = vault / PROPOSAL_FOLDER
    if not folder.exists():
        return 0
    return len(list(folder.glob("*.md")))


def _frontier_pressure_count(vault: Path) -> int:
    folder = vault / FRONTIER_PRESSURE_FOLDER
    if not folder.exists():
        return 0
    return len(list(folder.glob("*.md")))


def _active_folder_count(vault: Path) -> int:
    """Count vault subdirectories containing a note modified within ACTIVE_WINDOW_DAYS."""
    cutoff = time.time() - ACTIVE_WINDOW_DAYS * 86400.0
    count = 0
    for d in vault.iterdir():
        if not d.is_dir() or d.name.startswith("."):
            continue
        try:
            if any(f.stat().st_mtime >= cutoff for f in d.rglob("*.md")):
                count += 1
        except (OSError, PermissionError):
            pass
    return count


def _read_graph_metrics(
    graph_path: Path | None = None,
    registry_path: Path | None = None,
) -> dict[str, Any]:
    """Read orphan ratio and density from graph_link_summary.json if available.

    Also reads the decision orphan isolation registry (Phase 60J) to compute
    active_orphan_ratio — the orphan ratio excluding archived/test isolated stems.
    """
    path = graph_path or GRAPH_LINK_SUMMARY
    isolated_count = _read_isolation_count(registry_path)
    if not path.exists():
        return {
            "graph_density": None,
            "orphan_notes": None,
            "total_notes_scanned": None,
            "orphan_ratio": None,
            "active_orphan_ratio": None,
            "isolated_orphan_count": isolated_count,
            "total_entity_links": None,
            "total_frontier_links": None,
            "source": "unavailable",
        }
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        orphan = data.get("orphan_notes", 0) or 0
        total = data.get("total_notes_scanned", 1) or 1
        orphan_ratio = round(orphan / max(total, 1), 4)
        active_orphan = max(0, orphan - isolated_count)
        active_orphan_ratio = round(active_orphan / max(total, 1), 4)
        return {
            "graph_density": data.get("graph_density"),
            "orphan_notes": orphan,
            "total_notes_scanned": total,
            "orphan_ratio": orphan_ratio,
            "active_orphan_ratio": active_orphan_ratio,
            "isolated_orphan_count": isolated_count,
            "total_entity_links": data.get("total_entity_links"),
            "total_frontier_links": data.get("total_frontier_links"),
            "source": "graph_link_summary.json",
        }
    except (json.JSONDecodeError, OSError):
        return {
            "graph_density": None,
            "orphan_notes": None,
            "total_notes_scanned": None,
            "orphan_ratio": None,
            "active_orphan_ratio": None,
            "isolated_orphan_count": isolated_count,
            "total_entity_links": None,
            "total_frontier_links": None,
            "source": "read_error",
        }


# ---------------------------------------------------------------------------
# Core collection + computation
# ---------------------------------------------------------------------------

def collect_vault_metrics(
    vault_dir: Path | None = None,
    graph_path: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    """Scan vault and return all tracked raw metrics."""
    vault = vault_dir or OBSIDIAN_VAULT

    note_counts = _vault_note_counts(vault, output_dir)
    note_count = note_counts["active_note_count"]
    entity_names = _entity_names(vault / ENTITY_FOLDER)
    entity_count = len(entity_names)
    frontier_count = _frontier_count(vault)
    ext_queue_size = _external_queue_size(vault, output_dir)
    decision_vol = _decision_volume(vault, output_dir)
    contra_vol = _contradiction_volume(vault)
    proposal_count = _proposal_count(vault)
    fp_count = _frontier_pressure_count(vault)
    active_folders = _active_folder_count(vault)
    graph = _read_graph_metrics(graph_path)

    return {
        "note_count": note_count,
        "raw_note_count": note_counts["raw_note_count"],
        "active_note_count": note_counts["active_note_count"],
        "isolated_note_count": note_counts["isolated_note_count"],
        "entity_count": entity_count,
        "entity_names": entity_names,
        "frontier_count": frontier_count,
        "external_queue_size": ext_queue_size,
        "queue_size": ext_queue_size,
        "decision_volume": decision_vol,
        "contradiction_volume": contra_vol,
        "proposal_count": proposal_count,
        "frontier_pressure_count": fp_count,
        "active_folder_count": active_folders,
        "graph_density": graph["graph_density"],
        "orphan_ratio": graph["orphan_ratio"],
        "active_orphan_ratio": graph["active_orphan_ratio"],
        "isolated_orphan_count": graph["isolated_orphan_count"],
        "orphan_notes": graph["orphan_notes"],
        "total_notes_scanned": graph["total_notes_scanned"],
        "total_entity_links": graph["total_entity_links"],
        "total_frontier_links": graph["total_frontier_links"],
        "graph_source": graph["source"],
    }


def compute_pressure_breakdown(metrics: dict[str, Any]) -> dict[str, Any]:
    """Compute pressure states for all 7 pressure dimensions."""
    note_count        = metrics["note_count"]
    entity_count      = metrics["entity_count"]
    frontier_count    = metrics["frontier_count"]
    ext_queue_size    = metrics["external_queue_size"]
    decision_vol      = metrics["decision_volume"]
    orphan_ratio      = metrics.get("orphan_ratio")
    active_orphan_ratio = metrics.get("active_orphan_ratio")

    # ENTITY_CAPACITY
    w, h, c = THRESHOLDS["entity_capacity"]
    ec_state = assign_pressure_state(entity_count, w, h, c)
    ec_pct = round(entity_count / max(c, 1) * 100, 1)

    # ENTITY_MEMORY_DEBT
    w, h, c = THRESHOLDS["entity_memory_debt"]
    emd_state = assign_pressure_state(note_count, w, h, c)
    emd_pct = round(note_count / max(c, 1) * 100, 1)

    # ENTITY_PRESSURE (proxy: decision volume)
    w, h, c = THRESHOLDS["entity_pressure"]
    ep_state = assign_pressure_state(decision_vol, w, h, c)
    ep_pct = round(decision_vol / max(c, 1) * 100, 1)

    # FRONTIER_PRESSURE
    w, h, c = THRESHOLDS["frontier_pressure"]
    fp_state = assign_pressure_state(frontier_count, w, h, c)
    fp_pct = round(frontier_count / max(c, 1) * 100, 1)

    # QUEUE_PRESSURE
    w, h, c = THRESHOLDS["queue_pressure"]
    qp_state = assign_pressure_state(ext_queue_size, w, h, c)
    qp_pct = round(ext_queue_size / max(c, 1) * 100, 1)

    # GRAPH_PRESSURE — use active_orphan_ratio (excludes isolated archived/test records)
    # Fall back to raw orphan_ratio if no isolation registry exists yet.
    gw, gh, gc = THRESHOLDS["graph_pressure_orphan"]
    _ratio_for_pressure = active_orphan_ratio if active_orphan_ratio is not None else orphan_ratio
    if _ratio_for_pressure is not None:
        gp_state = assign_pressure_state(_ratio_for_pressure, gw, gh, gc)
        gp_pct = round(_ratio_for_pressure * 100, 1)
    else:
        gp_state = "NORMAL"
        gp_pct = 0.0

    # EXTERNAL_RESEARCH_PRESSURE (queue share of total vault)
    ext_ratio = round(ext_queue_size / max(note_count, 1), 4)
    ew, eh, erc = THRESHOLDS["external_research_pct"]
    er_state = assign_pressure_state(ext_ratio, ew, eh, erc)
    er_pct = round(ext_ratio * 100, 1)

    return {
        "ENTITY_CAPACITY": {
            "state": ec_state,
            "value": entity_count,
            "capacity_pct": ec_pct,
            "thresholds": {"warn": THRESHOLDS["entity_capacity"][0], "high": THRESHOLDS["entity_capacity"][1], "critical": THRESHOLDS["entity_capacity"][2]},
        },
        "ENTITY_MEMORY_DEBT": {
            "state": emd_state,
            "value": note_count,
            "capacity_pct": emd_pct,
            "thresholds": {"warn": THRESHOLDS["entity_memory_debt"][0], "high": THRESHOLDS["entity_memory_debt"][1], "critical": THRESHOLDS["entity_memory_debt"][2]},
        },
        "ENTITY_PRESSURE": {
            "state": ep_state,
            "value": decision_vol,
            "capacity_pct": ep_pct,
            "note": "Proxy: decision memory volume",
            "thresholds": {"warn": THRESHOLDS["entity_pressure"][0], "high": THRESHOLDS["entity_pressure"][1], "critical": THRESHOLDS["entity_pressure"][2]},
        },
        "FRONTIER_PRESSURE": {
            "state": fp_state,
            "value": frontier_count,
            "capacity_pct": fp_pct,
            "thresholds": {"warn": THRESHOLDS["frontier_pressure"][0], "high": THRESHOLDS["frontier_pressure"][1], "critical": THRESHOLDS["frontier_pressure"][2]},
        },
        "QUEUE_PRESSURE": {
            "state": qp_state,
            "value": ext_queue_size,
            "capacity_pct": qp_pct,
            "thresholds": {"warn": THRESHOLDS["queue_pressure"][0], "high": THRESHOLDS["queue_pressure"][1], "critical": THRESHOLDS["queue_pressure"][2]},
        },
        "GRAPH_PRESSURE": {
            "state": gp_state,
            "value": _ratio_for_pressure,
            "raw_orphan_ratio": orphan_ratio,
            "active_orphan_ratio": active_orphan_ratio,
            "isolated_orphan_count": metrics.get("isolated_orphan_count", 0),
            "capacity_pct": gp_pct,
            "note": "Uses active_orphan_ratio (excludes isolated archived/test records) if available.",
            "thresholds": {"warn": gw, "high": gh, "critical": gc},
        },
        "EXTERNAL_RESEARCH_PRESSURE": {
            "state": er_state,
            "value": ext_ratio,
            "capacity_pct": er_pct,
            "note": "External research queue as fraction of total vault",
            "thresholds": {"warn": ew, "high": eh, "critical": erc},
        },
    }


# ---------------------------------------------------------------------------
# Build full status + write outputs
# ---------------------------------------------------------------------------

def build_ontology_pressure_status(
    output_dir: Path | None = None,
    vault_dir: Path | None = None,
    graph_path: Path | None = None,
) -> dict[str, Any]:
    """Scan vault, compute all pressure metrics, and write 5 JSON outputs."""
    out_dir = output_dir or ONTOLOGY_PRESSURE_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    ts = _now_iso()
    metrics = collect_vault_metrics(vault_dir, graph_path, out_dir)
    breakdown = compute_pressure_breakdown(metrics)

    # Overall health = most severe pressure state
    overall_health = max_pressure_state(*(v["state"] for v in breakdown.values()))

    # --- ontology_pressure_status.json ---
    status: dict[str, Any] = {
        "generated_at": ts,
        "overall_health": overall_health,
        "pressure_states": {k: v["state"] for k, v in breakdown.items()},
        "tracked_metrics": {
            "note_count": metrics["note_count"],
            "raw_note_count": metrics["raw_note_count"],
            "active_note_count": metrics["active_note_count"],
            "isolated_note_count": metrics["isolated_note_count"],
            "entity_count": metrics["entity_count"],
            "frontier_count": metrics["frontier_count"],
            "queue_size": metrics["queue_size"],
            "external_queue_size": metrics["external_queue_size"],
            "decision_volume": metrics["decision_volume"],
            "contradiction_volume": metrics["contradiction_volume"],
            "active_folder_count": metrics["active_folder_count"],
            "graph_density": metrics["graph_density"],
            "orphan_ratio": metrics["orphan_ratio"],
            "active_orphan_ratio": metrics.get("active_orphan_ratio"),
            "isolated_orphan_count": metrics.get("isolated_orphan_count", 0),
        },
        "safety": {
            "runtime_behavior_changed": False,
            "trading_runtime_modified": False,
            "replay_logic_modified": False,
            "runtime_repo_modified": False,
            "protected_runtime_repo_scanned": False,
            "truth_promoted": False,
            "entity_created": False,
            "ontology_expanded": False,
            "vault_notes_moved": False,
            "autonomous_governance_mutation": False,
        },
    }

    # --- entity_capacity.json ---
    ec = breakdown["ENTITY_CAPACITY"]
    entity_capacity_out: dict[str, Any] = {
        "generated_at": ts,
        "pressure_state": ec["state"],
        "entity_count": metrics["entity_count"],
        "entity_names": metrics["entity_names"],
        "capacity_pct": ec["capacity_pct"],
        "thresholds": ec["thresholds"],
        "advisory": "Entity count is advisory. No entity creation occurs automatically.",
    }

    # --- memory_debt.json ---
    emd = breakdown["ENTITY_MEMORY_DEBT"]
    memory_debt_out: dict[str, Any] = {
        "generated_at": ts,
        "pressure_state": emd["state"],
        "note_count": metrics["note_count"],
        "raw_note_count": metrics["raw_note_count"],
        "active_note_count": metrics["active_note_count"],
        "isolated_note_count": metrics["isolated_note_count"],
        "capacity_pct": emd["capacity_pct"],
        "external_queue_size": metrics["external_queue_size"],
        "external_queue_share_pct": breakdown["EXTERNAL_RESEARCH_PRESSURE"]["capacity_pct"],
        "decision_volume": metrics["decision_volume"],
        "contradiction_volume": metrics["contradiction_volume"],
        "thresholds": emd["thresholds"],
        "advisory": "Memory debt is advisory. No vault mutations occur.",
    }

    # --- pressure_breakdown.json ---
    pressure_breakdown_out: dict[str, Any] = {
        "generated_at": ts,
        "overall_health": overall_health,
        "breakdown": breakdown,
        "advisory": "All pressure values are advisory. No runtime or vault mutations occur.",
    }

    # --- growth_pressure.json ---
    growth_states = [
        breakdown["ENTITY_MEMORY_DEBT"]["state"],
        breakdown["QUEUE_PRESSURE"]["state"],
        breakdown["EXTERNAL_RESEARCH_PRESSURE"]["state"],
        breakdown["ENTITY_PRESSURE"]["state"],
    ]
    growth_label = max_pressure_state(*growth_states)
    growth_pressure_out: dict[str, Any] = {
        "generated_at": ts,
        "growth_pressure_label": growth_label,
        "note_count": metrics["note_count"],
        "raw_note_count": metrics["raw_note_count"],
        "active_note_count": metrics["active_note_count"],
        "isolated_note_count": metrics["isolated_note_count"],
        "external_queue_size": metrics["external_queue_size"],
        "external_queue_pct": breakdown["EXTERNAL_RESEARCH_PRESSURE"]["capacity_pct"],
        "decision_volume": metrics["decision_volume"],
        "contradiction_volume": metrics["contradiction_volume"],
        "frontier_count": metrics["frontier_count"],
        "frontier_pressure_count": metrics["frontier_pressure_count"],
        "proposal_count": metrics["proposal_count"],
        "active_folder_count": metrics["active_folder_count"],
        "entity_count": metrics["entity_count"],
        "advisory": "Growth pressure is advisory only.",
    }

    (out_dir / "ontology_pressure_status.json").write_text(
        json.dumps(status, indent=2, default=str), encoding="utf-8"
    )
    (out_dir / "entity_capacity.json").write_text(
        json.dumps(entity_capacity_out, indent=2, default=str), encoding="utf-8"
    )
    (out_dir / "memory_debt.json").write_text(
        json.dumps(memory_debt_out, indent=2, default=str), encoding="utf-8"
    )
    (out_dir / "pressure_breakdown.json").write_text(
        json.dumps(pressure_breakdown_out, indent=2, default=str), encoding="utf-8"
    )
    (out_dir / "growth_pressure.json").write_text(
        json.dumps(growth_pressure_out, indent=2, default=str), encoding="utf-8"
    )

    return status


# ---------------------------------------------------------------------------
# Read-only status checks
# ---------------------------------------------------------------------------

def ontology_pressure_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only status from last saved ontology_pressure_status.json."""
    out_dir = output_dir or ONTOLOGY_PRESSURE_DIR
    path = out_dir / "ontology_pressure_status.json"
    if not path.exists():
        return {
            "status": "NOT_RUN",
            "overall_health": "UNKNOWN",
            "message": "Run --ontology-pressure to generate.",
        }
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {
            "status": "READY",
            "overall_health": data.get("overall_health", "UNKNOWN"),
            "generated_at": data.get("generated_at", ""),
            "pressure_states": data.get("pressure_states", {}),
            "tracked_metrics": data.get("tracked_metrics", {}),
        }
    except (json.JSONDecodeError, OSError):
        return {"status": "ERROR", "overall_health": "UNKNOWN", "message": "Could not read ontology_pressure_status.json"}


def entity_capacity_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only entity capacity from last saved entity_capacity.json."""
    out_dir = output_dir or ONTOLOGY_PRESSURE_DIR
    path = out_dir / "entity_capacity.json"
    if not path.exists():
        return {"status": "NOT_RUN", "pressure_state": "UNKNOWN"}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {
            "status": "READY",
            "pressure_state": data.get("pressure_state", "UNKNOWN"),
            "entity_count": data.get("entity_count", 0),
            "entity_names": data.get("entity_names", []),
            "capacity_pct": data.get("capacity_pct", 0),
            "generated_at": data.get("generated_at", ""),
        }
    except (json.JSONDecodeError, OSError):
        return {"status": "ERROR", "pressure_state": "UNKNOWN"}


def memory_debt_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only memory debt from last saved memory_debt.json."""
    out_dir = output_dir or ONTOLOGY_PRESSURE_DIR
    path = out_dir / "memory_debt.json"
    if not path.exists():
        return {"status": "NOT_RUN", "pressure_state": "UNKNOWN"}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {
            "status": "READY",
            "pressure_state": data.get("pressure_state", "UNKNOWN"),
            "note_count": data.get("note_count", 0),
            "raw_note_count": data.get("raw_note_count", data.get("note_count", 0)),
            "active_note_count": data.get("active_note_count", data.get("note_count", 0)),
            "isolated_note_count": data.get("isolated_note_count", 0),
            "external_queue_size": data.get("external_queue_size", 0),
            "external_queue_share_pct": data.get("external_queue_share_pct", 0),
            "decision_volume": data.get("decision_volume", 0),
            "generated_at": data.get("generated_at", ""),
        }
    except (json.JSONDecodeError, OSError):
        return {"status": "ERROR", "pressure_state": "UNKNOWN"}


def growth_pressure_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only growth pressure from last saved growth_pressure.json."""
    out_dir = output_dir or ONTOLOGY_PRESSURE_DIR
    path = out_dir / "growth_pressure.json"
    if not path.exists():
        return {"status": "NOT_RUN", "growth_pressure_label": "UNKNOWN"}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {
            "status": "READY",
            "growth_pressure_label": data.get("growth_pressure_label", "UNKNOWN"),
            "note_count": data.get("note_count", 0),
            "raw_note_count": data.get("raw_note_count", data.get("note_count", 0)),
            "active_note_count": data.get("active_note_count", data.get("note_count", 0)),
            "isolated_note_count": data.get("isolated_note_count", 0),
            "external_queue_size": data.get("external_queue_size", 0),
            "external_queue_pct": data.get("external_queue_pct", 0),
            "decision_volume": data.get("decision_volume", 0),
            "frontier_count": data.get("frontier_count", 0),
            "active_folder_count": data.get("active_folder_count", 0),
            "generated_at": data.get("generated_at", ""),
        }
    except (json.JSONDecodeError, OSError):
        return {"status": "ERROR", "growth_pressure_label": "UNKNOWN"}
