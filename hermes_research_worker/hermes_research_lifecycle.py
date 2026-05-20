"""
Research Lifecycle Engine + Memory Decay + Archive Governance — Phase 42.

Lifecycle model:
  NEW         → recently created (<7d)
  ACTIVE      → reviewed or recently referenced
  STALE       → inactive >30d
  ARCHIVED    → inactive >90d (metadata-only — no notes deleted)
  RESURRECTED → stale/archive item referenced again

Memory decay model:
  freshness_decay  — score erodes as item ages
  pressure_decay   — frontier pressure falls when no new proposals
  proposal_decay   — proposal signal ages out
  frontier_decay   — frontier link activity decreases

Governance constraints:
  - No notes deleted or moved
  - Archive is metadata-only: status field set to ARCHIVED
  - No live trading, no replay, no vault broad scan
  - Outputs are advisory_only

Safety: no trading, no replay, no FACT promotion, no vault broad scan.
"""

from __future__ import annotations

import datetime
import json
import re
from pathlib import Path
from typing import Any

from hermes_paths import HERMES
from hermes_research_scoring import (
    _age_hours,
    _frontier_link_count,
    _entity_link_count,
    _has_contradiction,
    _is_blocking,
    _is_review_required,
    _load_items_from_index,
    _read_json,
    _safety_block,
    _utcnow,
    _write_json,
    _get_context_stats,
    SCORING_DIR,
    MAX_HISTORY_ENTRIES,
)


# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

LIFECYCLE_DIR = HERMES / "outputs" / "research_lifecycle"
LIFECYCLE_STATUS_FILE = LIFECYCLE_DIR / "lifecycle_status.json"
STALE_CANDIDATES_FILE = LIFECYCLE_DIR / "stale_candidates.json"
ARCHIVE_CANDIDATES_FILE = LIFECYCLE_DIR / "archive_candidates.json"
RESURRECTION_CANDIDATES_FILE = LIFECYCLE_DIR / "resurrection_candidates.json"
LIFECYCLE_HISTORY_FILE = LIFECYCLE_DIR / "lifecycle_history.json"

# Latest calibrated scores as input
CALIBRATED_SCORES_FILE = SCORING_DIR / "calibrated_scores.json"

# ---------------------------------------------------------------------------
# Lifecycle thresholds
# ---------------------------------------------------------------------------

NEW_MAX_DAYS = 7          # item is NEW if age < 7 days
STALE_MIN_DAYS = 30       # item is STALE if inactive > 30 days
ARCHIVE_MIN_DAYS = 90     # item is ARCHIVED if inactive > 90 days
RESURRECTION_WINDOW_DAYS = 180  # look back 180 days for resurrection candidates

# Memory decay rates (score reduction per day of inactivity)
FRESHNESS_DECAY_RATE = 2.0    # pts/day lost from freshness
PRESSURE_DECAY_RATE = 0.5     # pts/day lost from pressure
PROPOSAL_DECAY_RATE = 1.5     # pts/day lost from proposal signal
FRONTIER_DECAY_RATE = 0.3     # pts/day lost from frontier activity

# Bounds
MAX_STALE_CANDIDATES = 50
MAX_ARCHIVE_CANDIDATES = 30
MAX_RESURRECTION_CANDIDATES = 20
MAX_LIFECYCLE_HISTORY = 100


# ---------------------------------------------------------------------------
# Lifecycle classification
# ---------------------------------------------------------------------------

LIFECYCLE_STATES = ("NEW", "ACTIVE", "STALE", "ARCHIVED", "RESURRECTED")


def _lifecycle_state(item: dict) -> str:
    """
    Classify an item into its lifecycle state based on age and signals.
    Archive/Resurrection require external evidence — base classification only.
    """
    age_hours = _age_hours(item)
    age_days = age_hours / 24.0

    # ARCHIVED: inactive > 90 days
    if age_days > ARCHIVE_MIN_DAYS:
        return "ARCHIVED"

    # STALE: inactive > 30 days
    if age_days > STALE_MIN_DAYS:
        return "STALE"

    # NEW: created < 7 days ago
    if age_days < NEW_MAX_DAYS:
        return "NEW"

    # ACTIVE: everything else in 7-30 day window
    return "ACTIVE"


def _is_resurrection_candidate(item: dict) -> bool:
    """
    An item is a resurrection candidate if:
    - Its base state is STALE or ARCHIVED
    - It has wiki_links or references indicating recent activity
    """
    state = _lifecycle_state(item)
    if state not in ("STALE", "ARCHIVED"):
        return False

    # Check for signals of recent activity
    links = item.get("wiki_links", [])
    tags = item.get("tags", [])
    summary = item.get("short_summary", "").lower()

    # Recent reference indicators
    revival_signals = ["resurrected", "resurrection", "revisited", "re-evaluated", "referenced"]
    has_revival = any(sig in summary for sig in revival_signals)
    has_revival = has_revival or any(sig in " ".join(tags).lower() for sig in revival_signals)

    # High frontier/entity overlap in a stale item suggests someone is referencing it again
    frontier_count = _frontier_link_count(item)
    entity_count = _entity_link_count(item)

    return has_revival or (frontier_count >= 2 and entity_count >= 1)


# ---------------------------------------------------------------------------
# Memory decay scoring
# ---------------------------------------------------------------------------

def _memory_decay_score(item: dict) -> dict[str, Any]:
    """
    Compute memory decay across four dimensions.
    Returns decay scores and a total decay_penalty.
    """
    age_hours = _age_hours(item)
    age_days = age_hours / 24.0

    frontier_count = _frontier_link_count(item)
    entity_count = _entity_link_count(item)
    has_contra = _has_contradiction(item)
    is_block = _is_blocking(item)

    # Freshness decay: linear from day 0, zeroed at 30d
    freshness_remaining = max(0.0, 30.0 - age_days * FRESHNESS_DECAY_RATE)
    freshness_remaining = round(min(30.0, freshness_remaining), 1)

    # Pressure decay: frontier links slow the decay
    frontier_buffer = frontier_count * 3.0  # each frontier link adds 3d buffer
    effective_days_pressure = max(0.0, age_days - frontier_buffer)
    pressure_remaining = max(0.0, 20.0 - effective_days_pressure * PRESSURE_DECAY_RATE)
    pressure_remaining = round(min(20.0, pressure_remaining), 1)

    # Proposal decay: contradictions slow the decay
    contra_buffer = 10.0 if has_contra else 0.0
    effective_days_proposal = max(0.0, age_days - contra_buffer)
    proposal_remaining = max(0.0, 20.0 - effective_days_proposal * PROPOSAL_DECAY_RATE)
    proposal_remaining = round(min(20.0, proposal_remaining), 1)

    # Frontier decay: entity links slow it
    entity_buffer = entity_count * 2.0
    effective_days_frontier = max(0.0, age_days - entity_buffer)
    frontier_remaining = max(0.0, 15.0 - effective_days_frontier * FRONTIER_DECAY_RATE)
    frontier_remaining = round(min(15.0, frontier_remaining), 1)

    total_remaining = round(
        freshness_remaining + pressure_remaining + proposal_remaining + frontier_remaining, 1
    )
    total_decay_penalty = round(85.0 - total_remaining, 1)  # 85 = max total above

    return {
        "freshness_remaining": freshness_remaining,
        "pressure_remaining": pressure_remaining,
        "proposal_remaining": proposal_remaining,
        "frontier_remaining": frontier_remaining,
        "total_remaining": total_remaining,
        "total_decay_penalty": max(0.0, total_decay_penalty),
        "age_days": round(age_days, 1),
    }


# ---------------------------------------------------------------------------
# Item lifecycle enrichment
# ---------------------------------------------------------------------------

def _enrich_item(item: dict) -> dict:
    """Enrich an item with lifecycle state and decay scores."""
    state = _lifecycle_state(item)
    decay = _memory_decay_score(item)
    is_resurrected = _is_resurrection_candidate(item)
    if is_resurrected and state in ("STALE", "ARCHIVED"):
        state = "RESURRECTED"

    return {
        "id": item.get("content_hash", item.get("title", "unknown"))[:16],
        "title": item.get("title", item.get("name", "Untitled")),
        "category": item.get("cognition_category", "cognition_note"),
        "path": item.get("relative_path", item.get("file_path", "")),
        "lifecycle_state": state,
        "age_days": decay["age_days"],
        "decay": decay,
        "frontier_links": _frontier_link_count(item),
        "entity_links": _entity_link_count(item),
        "has_contradiction": _has_contradiction(item),
        "is_blocking": _is_blocking(item),
        "is_review_required": _is_review_required(item),
        "archive_by_metadata_only": True,
        "note_deletion_enabled": False,
    }


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def run_research_lifecycle() -> dict[str, Any]:
    """
    Classify all research items by lifecycle state.
    Writes lifecycle_status.json.
    Never deletes notes. Archive is metadata-only.
    """
    LIFECYCLE_DIR.mkdir(parents=True, exist_ok=True)

    items = _load_items_from_index()
    enriched = [_enrich_item(it) for it in items]

    counts: dict[str, int] = {s: 0 for s in LIFECYCLE_STATES}
    for e in enriched:
        counts[e["lifecycle_state"]] = counts.get(e["lifecycle_state"], 0) + 1

    payload = {
        "authority": "advisory_only",
        "generated_at": _utcnow(),
        "total_items": len(enriched),
        "new_count": counts["NEW"],
        "active_count": counts["ACTIVE"],
        "stale_count": counts["STALE"],
        "archived_count": counts["ARCHIVED"],
        "resurrected_count": counts["RESURRECTED"],
        "items": enriched,
        "governance": {
            "notes_deleted": False,
            "archive_method": "metadata_only",
            "autonomous_mutation_enabled": False,
        },
        "safety": _safety_block(),
    }
    _write_json(LIFECYCLE_STATUS_FILE, payload)
    _append_lifecycle_history({"generated_at": payload["generated_at"], "counts": counts})
    return payload


def get_stale_candidates() -> dict[str, Any]:
    """Return items in STALE state, bounded to MAX_STALE_CANDIDATES."""
    LIFECYCLE_DIR.mkdir(parents=True, exist_ok=True)

    existing = _read_json(LIFECYCLE_STATUS_FILE)
    if not existing.get("items"):
        existing = run_research_lifecycle()

    stale = [
        it for it in existing.get("items", [])
        if it["lifecycle_state"] == "STALE"
    ]
    stale.sort(key=lambda x: x["age_days"], reverse=True)
    stale = stale[:MAX_STALE_CANDIDATES]

    payload = {
        "authority": "advisory_only",
        "generated_at": _utcnow(),
        "stale_count": len(stale),
        "stale_threshold_days": STALE_MIN_DAYS,
        "archive_threshold_days": ARCHIVE_MIN_DAYS,
        "candidates": stale,
        "governance": {
            "notes_deleted": False,
            "archive_method": "metadata_only",
            "action_required": "operator_review",
        },
        "safety": _safety_block(),
    }
    _write_json(STALE_CANDIDATES_FILE, payload)
    return payload


def get_archive_candidates() -> dict[str, Any]:
    """Return items in ARCHIVED state, bounded to MAX_ARCHIVE_CANDIDATES."""
    LIFECYCLE_DIR.mkdir(parents=True, exist_ok=True)

    existing = _read_json(LIFECYCLE_STATUS_FILE)
    if not existing.get("items"):
        existing = run_research_lifecycle()

    archived = [
        it for it in existing.get("items", [])
        if it["lifecycle_state"] == "ARCHIVED"
    ]
    archived.sort(key=lambda x: x["age_days"], reverse=True)
    archived = archived[:MAX_ARCHIVE_CANDIDATES]

    payload = {
        "authority": "advisory_only",
        "generated_at": _utcnow(),
        "archive_count": len(archived),
        "archive_threshold_days": ARCHIVE_MIN_DAYS,
        "candidates": archived,
        "governance": {
            "notes_deleted": False,
            "archive_method": "metadata_only",
            "status_field_to_set": "ARCHIVED",
            "action_required": "operator_review",
        },
        "safety": _safety_block(),
    }
    _write_json(ARCHIVE_CANDIDATES_FILE, payload)
    return payload


def get_resurrection_candidates() -> dict[str, Any]:
    """Return items that are RESURRECTED (stale/archived but referenced again)."""
    LIFECYCLE_DIR.mkdir(parents=True, exist_ok=True)

    existing = _read_json(LIFECYCLE_STATUS_FILE)
    if not existing.get("items"):
        existing = run_research_lifecycle()

    resurrected = [
        it for it in existing.get("items", [])
        if it["lifecycle_state"] == "RESURRECTED"
    ]
    resurrected.sort(key=lambda x: x.get("frontier_links", 0), reverse=True)
    resurrected = resurrected[:MAX_RESURRECTION_CANDIDATES]

    payload = {
        "authority": "advisory_only",
        "generated_at": _utcnow(),
        "resurrection_count": len(resurrected),
        "candidates": resurrected,
        "governance": {
            "notes_deleted": False,
            "auto_promotion_enabled": False,
            "action_required": "operator_review",
        },
        "safety": _safety_block(),
    }
    _write_json(RESURRECTION_CANDIDATES_FILE, payload)
    return payload


def research_lifecycle_status() -> dict[str, Any]:
    """Status summary for the lifecycle engine."""
    LIFECYCLE_DIR.mkdir(parents=True, exist_ok=True)

    status = _read_json(LIFECYCLE_STATUS_FILE)
    stale = _read_json(STALE_CANDIDATES_FILE)
    archive = _read_json(ARCHIVE_CANDIDATES_FILE)
    resurrection = _read_json(RESURRECTION_CANDIDATES_FILE)
    history = _read_json(LIFECYCLE_HISTORY_FILE)

    return {
        "authority": "advisory_only",
        "lifecycle_run_at": status.get("generated_at"),
        "total_items": status.get("total_items", 0),
        "new_count": status.get("new_count", 0),
        "active_count": status.get("active_count", 0),
        "stale_count": status.get("stale_count", 0),
        "archived_count": status.get("archived_count", 0),
        "resurrected_count": status.get("resurrected_count", 0),
        "stale_candidates_file": str(STALE_CANDIDATES_FILE),
        "archive_candidates_file": str(ARCHIVE_CANDIDATES_FILE),
        "resurrection_candidates_file": str(RESURRECTION_CANDIDATES_FILE),
        "total_lifecycle_runs": history.get("total_runs", 0),
        "governance": {
            "notes_deleted": False,
            "archive_method": "metadata_only",
        },
        "safety": _safety_block(),
    }


def format_lifecycle_digest(lifecycle: dict | None = None) -> str:
    """Format a human-readable lifecycle digest."""
    if lifecycle is None:
        lifecycle = _read_json(LIFECYCLE_STATUS_FILE)

    lines = ["Hermes Research Lifecycle Digest", "=" * 40]
    lines.append(f"Generated: {lifecycle.get('generated_at', 'unknown')}")
    lines.append(f"Total items: {lifecycle.get('total_items', 0)}")
    lines.append("")
    lines.append(f"[New]         {lifecycle.get('new_count', 0)}")
    lines.append(f"[Active]      {lifecycle.get('active_count', 0)}")
    lines.append(f"[Stale]       {lifecycle.get('stale_count', 0)}")
    lines.append(f"[Archived]    {lifecycle.get('archived_count', 0)}")
    lines.append(f"[Resurrected] {lifecycle.get('resurrected_count', 0)}")
    lines.append("")
    lines.append("Governance: Notes NOT deleted. Archive = metadata status only.")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# History
# ---------------------------------------------------------------------------

def _append_lifecycle_history(entry: dict) -> None:
    """Append a lifecycle run summary to lifecycle_history.json."""
    LIFECYCLE_DIR.mkdir(parents=True, exist_ok=True)
    history = _read_json(LIFECYCLE_HISTORY_FILE)
    entries = history.get("entries", [])
    entries.append(entry)
    if len(entries) > MAX_LIFECYCLE_HISTORY:
        entries = entries[-MAX_LIFECYCLE_HISTORY:]
    _write_json(LIFECYCLE_HISTORY_FILE, {
        "total_runs": history.get("total_runs", 0) + 1,
        "entries": entries,
    })
