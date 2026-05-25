"""
research_attention_engine.py — Phase 59A: Research Attention Engine.

Offline-only. No runtime integration. No replay authority. No trading authority.
No fact promotion. No autonomous governance mutation.

Scans the vault and computes cognition attention allocation across five tiers:
ACTIVE, HOT, WARM, COLD, ARCHIVED.

Tracks: attention_budget, memory_pressure, frontier_pressure, operator_load,
stale_memory, contradiction_load.

Writes outputs to outputs/governance/:
- attention_status.json
- attention_budget.json
- memory_pressure.json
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

GOVERNANCE_DIR = HERMES / "outputs" / "governance"

ATTENTION_STATUS_JSON = GOVERNANCE_DIR / "attention_status.json"
ATTENTION_BUDGET_JSON = GOVERNANCE_DIR / "attention_budget.json"
MEMORY_PRESSURE_JSON = GOVERNANCE_DIR / "memory_pressure.json"

# Tier names (ordered most to least active)
ATTENTION_TIERS = ("ACTIVE", "HOT", "WARM", "COLD", "ARCHIVED")

# Capacity thresholds — read-only advisory limits, not enforcement
THRESHOLDS: dict[str, int] = {
    "max_active_folders": 5,
    "max_hot_folders": 15,
    "memory_pressure_warn": 300,
    "memory_pressure_critical": 600,
    "frontier_capacity": 10,
    "operator_load_warn": 3,
    "operator_load_critical": 8,
    "contradiction_capacity": 15,
    "stale_memory_warn_pct": 40,
    "stale_memory_critical_pct": 70,
}

# Recency windows (days)
ACTIVE_DAYS = 1
HOT_DAYS = 7
WARM_DAYS = 30
COLD_DAYS = 90

# Vault folders and their attention metadata
TRACKED_FOLDERS: dict[str, dict[str, Any]] = {
    "05_ACTIVE_FRONTIERS":    {"layer": "frontier",    "priority": "HIGH"},
    "12_CONTRADICTIONS":      {"layer": "governance",  "priority": "HIGH"},
    "57_DECISION_MEMORY":     {"layer": "governance",  "priority": "HIGH"},
    "19_FRONTIER_PRESSURE":   {"layer": "frontier",    "priority": "HIGH"},
    "18_COGNITION_PROPOSALS": {"layer": "proposals",   "priority": "MEDIUM"},
    "56_QUANT_REASONING_LAYER": {"layer": "reasoning", "priority": "MEDIUM"},
    "55_QUANT_LEARNING_OS":   {"layer": "learning",    "priority": "MEDIUM"},
    "52_NOVEL_SYNTHESIS":     {"layer": "synthesis",   "priority": "MEDIUM"},
    "53_EMERGENT_FRONTIERS":  {"layer": "synthesis",   "priority": "MEDIUM"},
    "23_COGNITION_MEMORY":    {"layer": "memory",      "priority": "MEDIUM"},
    "50_EXTERNAL_RESEARCH":   {"layer": "ingestion",   "priority": "LOW"},
    "06_MICROSTRUCTURE":      {"layer": "microstructure", "priority": "LOW"},
    "09_OPERATOR":            {"layer": "operator",    "priority": "HIGH"},
}


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _now_iso() -> str:
    return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def _folder_stats(folder: Path, vault: Path | None = None, output_dir: Path | None = None) -> dict[str, Any]:
    """Compute file count and most-recent modification time for a folder."""
    if not folder.exists():
        return {"exists": False, "note_count": 0, "raw_note_count": 0, "active_note_count": 0, "isolated_note_count": 0, "newest_mtime": None}

    raw_notes = list(folder.rglob("*.md"))
    if vault is not None:
        registry = load_active_note_registry(output_dir)
        notes, isolated = split_active_notes(raw_notes, vault, registry)
    else:
        notes, isolated = raw_notes, []
    if not notes:
        return {"exists": True, "note_count": 0, "raw_note_count": len(raw_notes), "active_note_count": 0, "isolated_note_count": len(isolated), "newest_mtime": None}

    newest = max(f.stat().st_mtime for f in notes)
    return {
        "exists": True,
        "note_count": len(notes),
        "raw_note_count": len(raw_notes),
        "active_note_count": len(notes),
        "isolated_note_count": len(isolated),
        "newest_mtime": newest,
    }


def _assign_tier(newest_mtime: float | None) -> str:
    """Assign attention tier based on most-recent modification time."""
    if newest_mtime is None:
        return "COLD"
    now = time.time()
    age_days = (now - newest_mtime) / 86400.0
    if age_days <= ACTIVE_DAYS:
        return "ACTIVE"
    if age_days <= HOT_DAYS:
        return "HOT"
    if age_days <= WARM_DAYS:
        return "WARM"
    if age_days <= COLD_DAYS:
        return "COLD"
    return "ARCHIVED"


def _pressure_label(value: float, warn: float, critical: float) -> str:
    if value >= critical:
        return "CRITICAL"
    if value >= warn:
        return "WARNING"
    return "OK"


# ---------------------------------------------------------------------------
# Core functions
# ---------------------------------------------------------------------------

def _scan_vault(vault_dir: Path | None = None, output_dir: Path | None = None) -> dict[str, Any]:
    """Scan tracked vault folders and return per-folder stats."""
    vault = vault_dir or OBSIDIAN_VAULT
    folder_data: dict[str, Any] = {}
    for name, meta in TRACKED_FOLDERS.items():
        stats = _folder_stats(vault / name, vault, output_dir)
        tier = _assign_tier(stats.get("newest_mtime"))
        folder_data[name] = {
            "folder": name,
            "layer": meta["layer"],
            "priority": meta["priority"],
            "exists": stats["exists"],
            "note_count": stats["note_count"],
            "raw_note_count": stats["raw_note_count"],
            "active_note_count": stats["active_note_count"],
            "isolated_note_count": stats["isolated_note_count"],
            "newest_mtime": stats["newest_mtime"],
            "tier": tier,
        }
    return folder_data


def _compute_pressure_metrics(
    folder_data: dict[str, Any],
    vault_dir: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    """Compute memory_pressure, frontier_pressure, stale_memory."""
    vault = vault_dir or OBSIDIAN_VAULT

    # Total vault note count
    registry = load_active_note_registry(output_dir)
    raw_notes = [
        f
        for p in vault.iterdir()
        if p.is_dir() and not p.name.startswith(".")
        for f in p.rglob("*.md")
    ]
    active_notes, isolated_notes = split_active_notes(raw_notes, vault, registry)
    total_notes = len(active_notes)
    memory_pressure_pct = round(total_notes / max(THRESHOLDS["memory_pressure_critical"], 1) * 100, 1)
    memory_pressure_label = _pressure_label(
        total_notes,
        THRESHOLDS["memory_pressure_warn"],
        THRESHOLDS["memory_pressure_critical"],
    )

    # Frontier pressure
    frontier_folder = vault / "05_ACTIVE_FRONTIERS"
    frontier_count = len(list(frontier_folder.glob("FRONTIER_*.md"))) if frontier_folder.exists() else 0
    frontier_pressure_pct = round(frontier_count / max(THRESHOLDS["frontier_capacity"], 1) * 100, 1)
    frontier_label = _pressure_label(
        frontier_count,
        THRESHOLDS["frontier_capacity"] * 0.7,
        THRESHOLDS["frontier_capacity"],
    )

    # Contradiction load
    contra_folder = vault / "12_CONTRADICTIONS"
    contra_notes = list(contra_folder.glob("*.md")) if contra_folder.exists() else []
    # Exclude index files
    contra_count = len([f for f in contra_notes if not f.name.startswith("CONTRADICTION_INDEX")])
    contra_label = _pressure_label(
        contra_count,
        THRESHOLDS["contradiction_capacity"] * 0.5,
        THRESHOLDS["contradiction_capacity"],
    )

    # Stale memory (COLD + ARCHIVED tiers across tracked folders)
    stale_notes = sum(
        d["note_count"] for d in folder_data.values()
        if d["tier"] in ("COLD", "ARCHIVED")
    )
    stale_pct = round(stale_notes / max(total_notes, 1) * 100, 1)
    stale_label = _pressure_label(
        stale_pct,
        THRESHOLDS["stale_memory_warn_pct"],
        THRESHOLDS["stale_memory_critical_pct"],
    )

    return {
        "total_notes": total_notes,
        "raw_note_count": len(raw_notes),
        "active_note_count": total_notes,
        "isolated_note_count": len(isolated_notes),
        "memory_pressure_pct": memory_pressure_pct,
        "memory_pressure_label": memory_pressure_label,
        "frontier_count": frontier_count,
        "frontier_pressure_pct": frontier_pressure_pct,
        "frontier_pressure_label": frontier_label,
        "contradiction_count": contra_count,
        "contradiction_load_label": contra_label,
        "stale_notes": stale_notes,
        "stale_memory_pct": stale_pct,
        "stale_memory_label": stale_label,
    }


def _compute_operator_load(vault_dir: Path | None = None) -> dict[str, Any]:
    """Compute operator_load from decision memory PROPOSED/UNDER_REVIEW count."""
    vault = vault_dir or OBSIDIAN_VAULT
    dm_dir = vault / "57_DECISION_MEMORY"
    captured = dm_dir / "CAPTURED_PROPOSALS"

    if not captured.exists():
        return {"operator_load": 0, "operator_load_label": "OK", "proposed_count": 0, "under_review_count": 0}

    notes = list(captured.glob("DM-*.md"))
    proposed = 0
    under_review = 0
    for note in notes:
        content = note.read_text(encoding="utf-8", errors="ignore")
        if "state: PROPOSED" in content:
            proposed += 1
        elif "state: UNDER_REVIEW" in content:
            under_review += 1

    total_load = proposed + under_review
    load_label = _pressure_label(
        total_load,
        THRESHOLDS["operator_load_warn"],
        THRESHOLDS["operator_load_critical"],
    )
    return {
        "operator_load": total_load,
        "operator_load_label": load_label,
        "proposed_count": proposed,
        "under_review_count": under_review,
    }


def _compute_attention_budget(
    folder_data: dict[str, Any],
) -> dict[str, Any]:
    """Compute remaining attention budget across tiers."""
    tier_counts: dict[str, int] = {t: 0 for t in ATTENTION_TIERS}
    tier_notes: dict[str, int] = {t: 0 for t in ATTENTION_TIERS}

    for folder_name, data in folder_data.items():
        tier = data["tier"]
        tier_counts[tier] = tier_counts.get(tier, 0) + 1
        tier_notes[tier] = tier_notes.get(tier, 0) + data["note_count"]

    active_folders = tier_counts["ACTIVE"] + tier_counts["HOT"]
    active_budget_remaining = max(0, THRESHOLDS["max_hot_folders"] - active_folders)
    active_budget_used_pct = round(active_folders / max(THRESHOLDS["max_hot_folders"], 1) * 100, 1)

    return {
        "tier_folder_counts": tier_counts,
        "tier_note_counts": tier_notes,
        "active_folders": active_folders,
        "active_budget_remaining": active_budget_remaining,
        "active_budget_used_pct": active_budget_used_pct,
        "budget_label": _pressure_label(
            active_folders,
            THRESHOLDS["max_hot_folders"] * 0.7,
            THRESHOLDS["max_hot_folders"],
        ),
    }


def build_attention_status(
    output_dir: Path | None = None,
    vault_dir: Path | None = None,
) -> dict[str, Any]:
    """Scan vault and compute full attention status. Writes three JSON outputs."""
    out_dir = output_dir or GOVERNANCE_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    ts = _now_iso()
    folder_data = _scan_vault(vault_dir, out_dir)
    pressure = _compute_pressure_metrics(folder_data, vault_dir, out_dir)
    operator = _compute_operator_load(vault_dir)
    budget = _compute_attention_budget(folder_data)

    # Determine overall health
    labels = [
        pressure["memory_pressure_label"],
        pressure["frontier_pressure_label"],
        pressure["contradiction_load_label"],
        pressure["stale_memory_label"],
        operator["operator_load_label"],
        budget["budget_label"],
    ]
    if "CRITICAL" in labels:
        overall_health = "CRITICAL"
    elif "WARNING" in labels:
        overall_health = "WARNING"
    else:
        overall_health = "OK"

    attention_status: dict[str, Any] = {
        "generated_at": ts,
        "overall_health": overall_health,
        "folder_tiers": folder_data,
        "pressure": pressure,
        "operator": operator,
        "budget": budget,
        "thresholds": THRESHOLDS,
        "safety": {
            "runtime_behavior_changed": False,
            "trading_runtime_modified": False,
            "replay_logic_modified": False,
            "runtime_repo_modified": False,
            "protected_runtime_repo_scanned": False,
            "truth_promoted": False,
            "autonomous_governance_mutation": False,
            "secrets_exposed": False,
        },
    }

    attention_budget_out: dict[str, Any] = {
        "generated_at": ts,
        "tier_folder_counts": budget["tier_folder_counts"],
        "tier_note_counts": budget["tier_note_counts"],
        "active_folders": budget["active_folders"],
        "active_budget_remaining": budget["active_budget_remaining"],
        "active_budget_used_pct": budget["active_budget_used_pct"],
        "budget_label": budget["budget_label"],
        "thresholds": {
            "max_hot_folders": THRESHOLDS["max_hot_folders"],
            "max_active_folders": THRESHOLDS["max_active_folders"],
        },
    }

    memory_pressure_out: dict[str, Any] = {
        "generated_at": ts,
        "total_notes": pressure["total_notes"],
        "raw_note_count": pressure["raw_note_count"],
        "active_note_count": pressure["active_note_count"],
        "isolated_note_count": pressure["isolated_note_count"],
        "memory_pressure_pct": pressure["memory_pressure_pct"],
        "memory_pressure_label": pressure["memory_pressure_label"],
        "frontier_count": pressure["frontier_count"],
        "frontier_pressure_pct": pressure["frontier_pressure_pct"],
        "frontier_pressure_label": pressure["frontier_pressure_label"],
        "contradiction_count": pressure["contradiction_count"],
        "contradiction_load_label": pressure["contradiction_load_label"],
        "stale_notes": pressure["stale_notes"],
        "stale_memory_pct": pressure["stale_memory_pct"],
        "stale_memory_label": pressure["stale_memory_label"],
        "operator_load": operator["operator_load"],
        "operator_load_label": operator["operator_load_label"],
        "thresholds": THRESHOLDS,
    }

    # Write outputs to out_dir (may differ from global GOVERNANCE_DIR in tests)
    (out_dir / "attention_status.json").write_text(json.dumps(attention_status, indent=2, default=str), encoding="utf-8")
    (out_dir / "attention_budget.json").write_text(json.dumps(attention_budget_out, indent=2), encoding="utf-8")
    (out_dir / "memory_pressure.json").write_text(json.dumps(memory_pressure_out, indent=2), encoding="utf-8")

    return attention_status


def attention_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only status check. Returns last saved attention_status.json if present.
    No vault scan — reads persisted outputs only."""
    out_dir = output_dir or GOVERNANCE_DIR
    path = out_dir / "attention_status.json"
    if not path.exists():
        return {
            "status": "NOT_RUN",
            "overall_health": "UNKNOWN",
            "message": "Run --attention-summary to generate.",
        }
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {
            "status": "READY",
            "overall_health": data.get("overall_health", "UNKNOWN"),
            "generated_at": data.get("generated_at", ""),
            "memory_pressure_label": data.get("pressure", {}).get("memory_pressure_label", ""),
            "raw_note_count": data.get("pressure", {}).get("raw_note_count", data.get("pressure", {}).get("total_notes", 0)),
            "active_note_count": data.get("pressure", {}).get("active_note_count", data.get("pressure", {}).get("total_notes", 0)),
            "isolated_note_count": data.get("pressure", {}).get("isolated_note_count", 0),
            "frontier_pressure_label": data.get("pressure", {}).get("frontier_pressure_label", ""),
            "stale_memory_label": data.get("pressure", {}).get("stale_memory_label", ""),
            "operator_load_label": data.get("operator", {}).get("operator_load_label", ""),
            "budget_label": data.get("budget", {}).get("budget_label", ""),
            "tier_folder_counts": data.get("budget", {}).get("tier_folder_counts", {}),
        }
    except (json.JSONDecodeError, OSError):
        return {"status": "ERROR", "overall_health": "UNKNOWN", "message": "Could not read attention_status.json"}
