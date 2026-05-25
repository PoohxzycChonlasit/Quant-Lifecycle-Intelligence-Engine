"""
Phase 61A: Memory Debt Observatory.

Read-only scanner that ranks vault folders by note count, classifies them by
debt tier, identifies debt concentration hot-spots, and proposes advisory archive
candidates.

No files moved. No notes deleted. No vault mutation. Advisory only.
"""
from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from active_note_registry import load_active_note_registry, split_active_notes
from hermes_paths import HERMES, OBSIDIAN_VAULT

MEMORY_DEBT_DIR = HERMES / "outputs" / "memory_debt_observatory"

# Debt tier thresholds (note count per folder)
TIER_HOT_MIN  = 50   # HOT:  ≥ 50 notes
TIER_WARM_MIN = 10   # WARM: 10–49 notes
                     # COLD: < 10 notes

# Folders considered structurally ACTIVE regardless of note count
# (governance-critical, always in use)
ALWAYS_ACTIVE: frozenset[str] = frozenset({
    "05_ACTIVE_FRONTIERS",
    "17_CANONICAL_ENTITIES",
    "18_COGNITION_PROPOSALS",
    "57_DECISION_MEMORY",
    "09_OPERATOR",
    "00_DASHBOARD",
    "90_MASTER_INDEX",
    "12_CONTRADICTIONS",
    "11_EVIDENCE_PROMOTION",
})

TIER_ACTIVE = "ACTIVE"
TIER_HOT    = "HOT"
TIER_WARM   = "WARM"
TIER_COLD   = "COLD"

# Debt health levels (total vault note count)
DEBT_WARN     = 400
DEBT_HIGH     = 600
DEBT_CRITICAL = 800


def _now_iso() -> str:
    return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def _safety() -> dict[str, bool]:
    return {
        "files_moved": False,
        "files_deleted": False,
        "vault_mutated": False,
        "notes_archived": False,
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
# Core scan
# ---------------------------------------------------------------------------

def count_folder_note_metrics(vault: Path, output_dir: Path | None = None) -> list[dict[str, Any]]:
    """Return per-folder raw/active note counts sorted by active count."""
    registry = load_active_note_registry(output_dir)
    results: list[dict[str, Any]] = []
    for folder in vault.iterdir():
        if not folder.is_dir() or folder.name.startswith("."):
            continue
        notes = list(folder.rglob("*.md"))
        active, isolated = split_active_notes(notes, vault, registry)
        results.append({
            "folder": folder.name,
            "note_count": len(active),
            "active_note_count": len(active),
            "isolated_note_count": len(isolated),
            "raw_note_count": len(notes),
        })
    results.sort(key=lambda x: x["note_count"], reverse=True)
    return results


def count_folder_notes(vault: Path, output_dir: Path | None = None) -> list[tuple[str, int]]:
    """Return (folder_name, active_note_count) sorted descending by count."""
    results: list[tuple[str, int]] = []
    for metric in count_folder_note_metrics(vault, output_dir):
        results.append((metric["folder"], metric["note_count"]))
    return results


def classify_folder(name: str, note_count: int) -> str:
    """Assign debt tier to a folder."""
    if name in ALWAYS_ACTIVE:
        return TIER_ACTIVE
    if note_count >= TIER_HOT_MIN:
        return TIER_HOT
    if note_count >= TIER_WARM_MIN:
        return TIER_WARM
    return TIER_COLD


def assign_debt_health(total_notes: int) -> str:
    if total_notes >= DEBT_CRITICAL:
        return "CRITICAL"
    if total_notes >= DEBT_HIGH:
        return "HIGH"
    if total_notes >= DEBT_WARN:
        return "WARNING"
    return "NORMAL"


# ---------------------------------------------------------------------------
# Analysis
# ---------------------------------------------------------------------------

def build_folder_records(
    folder_counts: list[tuple[str, int]],
    total_notes: int,
) -> list[dict[str, Any]]:
    """Build classified records for every vault folder."""
    records: list[dict[str, Any]] = []
    for rank, (name, count) in enumerate(folder_counts, start=1):
        tier = classify_folder(name, count)
        share = round(count / max(total_notes, 1), 4)
        records.append({
            "rank": rank,
            "folder": name,
            "note_count": count,
            "tier": tier,
            "debt_share": share,
            "debt_share_pct": round(share * 100, 1),
        })
    return records


def compute_debt_concentration(
    records: list[dict[str, Any]],
    total_notes: int,
    top_n: int = 5,
) -> dict[str, Any]:
    """Compute how much debt is concentrated in the top N folders."""
    top = records[:top_n]
    top_count = sum(r["note_count"] for r in top)
    top_share = round(top_count / max(total_notes, 1), 4)

    tier_counts: dict[str, int] = {TIER_ACTIVE: 0, TIER_HOT: 0, TIER_WARM: 0, TIER_COLD: 0}
    tier_notes:  dict[str, int] = {TIER_ACTIVE: 0, TIER_HOT: 0, TIER_WARM: 0, TIER_COLD: 0}
    for r in records:
        t = r["tier"]
        tier_counts[t] = tier_counts.get(t, 0) + 1
        tier_notes[t]  = tier_notes.get(t, 0) + r["note_count"]

    return {
        f"top_{top_n}_folders": [r["folder"] for r in top],
        f"top_{top_n}_note_count": top_count,
        f"top_{top_n}_share_pct": round(top_share * 100, 1),
        "tier_folder_counts": tier_counts,
        "tier_note_totals": tier_notes,
    }


def identify_archive_candidates(
    records: list[dict[str, Any]],
    max_candidates: int = 20,
) -> list[dict[str, Any]]:
    """Identify non-ACTIVE folders as advisory archive candidates.

    HOT folders first (highest debt reduction potential), then WARM, then COLD.
    ACTIVE folders are never candidates.
    """
    priority_order = {TIER_HOT: 0, TIER_WARM: 1, TIER_COLD: 2, TIER_ACTIVE: 99}
    candidates = [r for r in records if r["tier"] != TIER_ACTIVE]
    candidates.sort(key=lambda r: (priority_order[r["tier"]], -r["note_count"]))

    results: list[dict[str, Any]] = []
    for r in candidates[:max_candidates]:
        tier = r["tier"]
        if tier == TIER_HOT:
            action = "archive_or_compress"
            rationale = f"HOT folder with {r['note_count']} notes ({r['debt_share_pct']}% of vault). Primary debt reduction target."
        elif tier == TIER_WARM:
            action = "review_and_prune"
            rationale = f"WARM folder with {r['note_count']} notes. Moderate debt contributor — review for stale content."
        else:
            action = "low_priority_review"
            rationale = f"COLD folder with {r['note_count']} notes. Low debt impact but may contain stale content."

        results.append({
            "folder": r["folder"],
            "tier": tier,
            "note_count": r["note_count"],
            "debt_share_pct": r["debt_share_pct"],
            "recommended_action": action,
            "rationale": rationale,
            "advisory": True,
        })
    return results


# ---------------------------------------------------------------------------
# Build entry point
# ---------------------------------------------------------------------------

def build_memory_debt_status(
    vault_dir: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    """Scan vault, classify folders, compute debt metrics. Writes 3 JSON outputs."""
    vault   = vault_dir  or OBSIDIAN_VAULT
    out_dir = output_dir or MEMORY_DEBT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = _now_iso()

    folder_metrics = count_folder_note_metrics(vault, out_dir)
    folder_counts = [(m["folder"], m["note_count"]) for m in folder_metrics]
    raw_note_count = sum(m["raw_note_count"] for m in folder_metrics)
    isolated_note_count = sum(m["isolated_note_count"] for m in folder_metrics)
    total_notes   = sum(c for _, c in folder_counts)
    records       = build_folder_records(folder_counts, total_notes)
    raw_by_folder = {m["folder"]: m for m in folder_metrics}
    for record in records:
        metric = raw_by_folder.get(record["folder"], {})
        record["active_note_count"] = record["note_count"]
        record["isolated_note_count"] = metric.get("isolated_note_count", 0)
        record["raw_note_count"] = metric.get("raw_note_count", record["note_count"])
    concentration = compute_debt_concentration(records, total_notes)
    candidates    = identify_archive_candidates(records)
    debt_health   = assign_debt_health(total_notes)

    hot_folders  = [r for r in records if r["tier"] == TIER_HOT]
    warm_folders = [r for r in records if r["tier"] == TIER_WARM]
    cold_folders = [r for r in records if r["tier"] == TIER_COLD]

    # --- memory_debt_status.json ---
    status: dict[str, Any] = {
        "generated_at": ts,
        "debt_health": debt_health,
        "total_notes": total_notes,
        "raw_note_count": raw_note_count,
        "active_note_count": total_notes,
        "isolated_note_count": isolated_note_count,
        "total_folders": len(records),
        "hot_folder_count": len(hot_folders),
        "warm_folder_count": len(warm_folders),
        "cold_folder_count": len(cold_folders),
        "active_folder_count": len([r for r in records if r["tier"] == TIER_ACTIVE]),
        "top_5_share_pct": concentration["top_5_share_pct"],
        "debt_thresholds": {
            "warn": DEBT_WARN,
            "high": DEBT_HIGH,
            "critical": DEBT_CRITICAL,
        },
        "archive_candidate_count": len(candidates),
        "safety": _safety(),
    }

    # --- memory_hotspots.json ---
    hotspots: dict[str, Any] = {
        "generated_at": ts,
        "total_notes": total_notes,
        "raw_note_count": raw_note_count,
        "active_note_count": total_notes,
        "isolated_note_count": isolated_note_count,
        "total_folders": len(records),
        "concentration": concentration,
        "folders": records,
        "advisory": "Advisory only — no vault mutations.",
        "safety": _safety(),
    }

    # --- memory_archive_plan.json ---
    archive_plan: dict[str, Any] = {
        "generated_at": ts,
        "total_candidates": len(candidates),
        "candidates": candidates,
        "advisory": "Advisory only — operator must apply any archival manually.",
        "safety": _safety(),
    }

    _write_json(out_dir / "memory_debt_status.json",  status)
    _write_json(out_dir / "memory_hotspots.json",      hotspots)
    _write_json(out_dir / "memory_archive_plan.json",  archive_plan)

    return status


# ---------------------------------------------------------------------------
# Read-only status checks
# ---------------------------------------------------------------------------

def memory_debt_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only: last saved debt status summary."""
    out_dir = output_dir or MEMORY_DEBT_DIR
    path = out_dir / "memory_debt_status.json"
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False,
                "message": "Run --memory-debt-status first."}
    data = _load_json(path)
    return {
        "status": "READY",
        "debt_health": data.get("debt_health", "UNKNOWN"),
        "total_notes": data.get("total_notes", 0),
        "raw_note_count": data.get("raw_note_count", data.get("total_notes", 0)),
        "active_note_count": data.get("active_note_count", data.get("total_notes", 0)),
        "isolated_note_count": data.get("isolated_note_count", 0),
        "hot_folder_count": data.get("hot_folder_count", 0),
        "warm_folder_count": data.get("warm_folder_count", 0),
        "top_5_share_pct": data.get("top_5_share_pct", 0.0),
        "archive_candidate_count": data.get("archive_candidate_count", 0),
        "vault_mutated": False,
    }


def memory_hotspots_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only: hotspot folder list from last scan."""
    out_dir = output_dir or MEMORY_DEBT_DIR
    path = out_dir / "memory_hotspots.json"
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False,
                "message": "Run --memory-debt-status first."}
    data = _load_json(path)
    folders = data.get("folders", [])
    return {
        "status": "READY",
        "total_notes": data.get("total_notes", 0),
        "raw_note_count": data.get("raw_note_count", data.get("total_notes", 0)),
        "active_note_count": data.get("active_note_count", data.get("total_notes", 0)),
        "isolated_note_count": data.get("isolated_note_count", 0),
        "total_folders": data.get("total_folders", 0),
        "top_folders": folders[:10],
        "concentration": data.get("concentration", {}),
        "vault_mutated": False,
    }


def memory_archive_plan_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only: advisory archive plan from last scan."""
    out_dir = output_dir or MEMORY_DEBT_DIR
    path = out_dir / "memory_archive_plan.json"
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False,
                "message": "Run --memory-debt-status first."}
    data = _load_json(path)
    return {
        "status": "READY",
        "total_candidates": data.get("total_candidates", 0),
        "top_candidates": data.get("candidates", [])[:10],
        "vault_mutated": False,
    }
