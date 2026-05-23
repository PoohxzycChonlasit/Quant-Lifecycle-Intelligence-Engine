"""
memory_decay_engine.py — Phase 59C: Memory Decay + Stale Suppression Foundation.

Offline-only. No runtime integration. No replay authority. No trading authority.
No fact promotion. No autonomous governance mutation. No vault rewrites.
No automatic archive movement. Advisory only.

Scores vault notes using a decay model from:
    last_review_days, link_frequency, frontier_links, decision_links,
    attention_pressure, contradiction_count, operator_touch_count, review_age

Classifies notes into four memory states:
    ACTIVE, COOLING, STALE, ARCHIVED

Writes advisory outputs to outputs/memory_decay/:
    memory_decay_status.json
    stale_memory_report.json
    archive_candidates.json
    attention_decay_pressure.json
"""

from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

MEMORY_DECAY_DIR = HERMES / "outputs" / "memory_decay"

MEMORY_DECAY_STATUS_JSON   = MEMORY_DECAY_DIR / "memory_decay_status.json"
STALE_MEMORY_REPORT_JSON   = MEMORY_DECAY_DIR / "stale_memory_report.json"
ARCHIVE_CANDIDATES_JSON    = MEMORY_DECAY_DIR / "archive_candidates.json"
ATTENTION_DECAY_PRESSURE_JSON = MEMORY_DECAY_DIR / "attention_decay_pressure.json"

# Memory decay states
MEMORY_STATES = ("ACTIVE", "COOLING", "STALE", "ARCHIVED")

# State score thresholds (score >= threshold → that state)
STATE_THRESHOLDS: dict[str, float] = {
    "ACTIVE":   70.0,
    "COOLING":  40.0,
    "STALE":    15.0,
    "ARCHIVED":  0.0,
}

# Scoring coefficients
BASE_SCORE             = 60.0
AGE_DECAY_PER_DAY      = 0.5
MAX_AGE_DECAY          = 40.0
LINK_BONUS_PER_LINK    = 2.5
MAX_LINK_BONUS         = 20.0
FRONTIER_LINK_BONUS    = 5.0
MAX_FRONTIER_BONUS     = 15.0
DECISION_LINK_BONUS    = 4.0
MAX_DECISION_BONUS     = 10.0
ATTENTION_BONUSES: dict[str, float] = {
    "ACTIVE": 10.0, "HOT": 7.0, "WARM": 3.0, "COLD": 0.0, "ARCHIVED": 0.0,
}
CONTRA_PENALTY         = 5.0
MAX_CONTRA_PENALTY     = 20.0
NEVER_REVISITED_PENALTY = 10.0
OPERATOR_TOUCH_BONUS   = 5.0
MAX_OPERATOR_BONUS     = 15.0

# Folders to score (relative to vault root)
SCORED_FOLDERS: dict[str, dict[str, Any]] = {
    "05_ACTIVE_FRONTIERS":          {"layer": "frontier",   "priority": "HIGH",   "glob": "*.md"},
    "12_CONTRADICTIONS":            {"layer": "governance", "priority": "HIGH",   "glob": "*.md"},
    "18_COGNITION_PROPOSALS":       {"layer": "proposals",  "priority": "MEDIUM", "glob": "*.md"},
    "19_FRONTIER_PRESSURE":         {"layer": "frontier",   "priority": "HIGH",   "glob": "*.md"},
    "23_COGNITION_MEMORY":          {"layer": "memory",     "priority": "MEDIUM", "glob": "*.md"},
    "52_NOVEL_SYNTHESIS":           {"layer": "synthesis",  "priority": "MEDIUM", "glob": "*.md"},
    "53_EMERGENT_FRONTIERS":        {"layer": "synthesis",  "priority": "MEDIUM", "glob": "*.md"},
    "55_QUANT_LEARNING_OS":         {"layer": "learning",   "priority": "MEDIUM", "glob": "*.md"},
    "56_QUANT_REASONING_LAYER":     {"layer": "reasoning",  "priority": "MEDIUM", "glob": "*.md"},
    "57_DECISION_MEMORY/ACCEPTED":  {"layer": "decisions",  "priority": "HIGH",   "glob": "DM-*.md"},
    "57_DECISION_MEMORY/REJECTED":  {"layer": "decisions",  "priority": "LOW",    "glob": "DM-*.md"},
    "57_DECISION_MEMORY/INVALIDATED": {"layer": "decisions","priority": "LOW",    "glob": "DM-*.md"},
}

# Wikilink patterns
_WIKILINK_RE     = re.compile(r"\[\[([^\]|#]+)(?:[|\#][^\]]*)?\]\]")
_FRONTIER_RE     = re.compile(r"\[\[FRONTIER_[^\]]*\]\]")
_DECISION_RE     = re.compile(r"\[\[DM-[^\]]*\]\]")
_CONTRADICTION_RE = re.compile(r"\[\[CONTRA[^\]]*\]\]|contradiction", re.IGNORECASE)
_OPERATOR_REVIEW_RE = re.compile(r"operator_review_status:\s*REVIEWED", re.IGNORECASE)
_OPERATOR_NOTES_RE  = re.compile(r"##\s+Operator Notes", re.IGNORECASE)
_AUTHOR_OPERATOR_RE = re.compile(r"author:\s*operator", re.IGNORECASE)


# ---------------------------------------------------------------------------
# Pure scoring functions
# ---------------------------------------------------------------------------

def assign_decay_state(score: float) -> str:
    """Map a decay score [0–100] to a memory state."""
    if score >= STATE_THRESHOLDS["ACTIVE"]:
        return "ACTIVE"
    if score >= STATE_THRESHOLDS["COOLING"]:
        return "COOLING"
    if score >= STATE_THRESHOLDS["STALE"]:
        return "STALE"
    return "ARCHIVED"


def count_wikilinks(content: str) -> int:
    """Count all [[wikilink]] occurrences in note content."""
    return len(_WIKILINK_RE.findall(content))


def count_frontier_links(content: str) -> int:
    """Count [[FRONTIER_*]] wikilinks."""
    return len(_FRONTIER_RE.findall(content))


def count_decision_links(content: str) -> int:
    """Count [[DM-*]] wikilinks."""
    return len(_DECISION_RE.findall(content))


def count_contradiction_refs(content: str) -> int:
    """Count contradiction-related references."""
    return len(_CONTRADICTION_RE.findall(content))


def count_operator_touches(content: str) -> int:
    """Count operator interaction markers in note content."""
    touches = 0
    if _OPERATOR_REVIEW_RE.search(content):
        touches += 1
    if _OPERATOR_NOTES_RE.search(content):
        touches += 1
    if _AUTHOR_OPERATOR_RE.search(content):
        touches += 1
    return touches


def compute_decay_score(
    last_review_days: float,
    link_frequency: int,
    frontier_links: int,
    decision_links: int,
    attention_pressure: str,
    contradiction_count: int,
    operator_touch_count: int,
    review_age: float,
) -> float:
    """Compute a decay score [0–100] for a note.

    Higher score = more active/relevant (lower decay).
    Lower score = staler (higher decay, candidate for suppression).
    """
    score = BASE_SCORE

    # Age decay: -0.5/day, capped at -40
    score -= min(last_review_days * AGE_DECAY_PER_DAY, MAX_AGE_DECAY)

    # Link frequency bonus: +2.5/link, capped at +20
    score += min(link_frequency * LINK_BONUS_PER_LINK, MAX_LINK_BONUS)

    # Frontier link bonus: +5/link, capped at +15
    score += min(frontier_links * FRONTIER_LINK_BONUS, MAX_FRONTIER_BONUS)

    # Decision link bonus: +4/link, capped at +10
    score += min(decision_links * DECISION_LINK_BONUS, MAX_DECISION_BONUS)

    # Attention pressure bonus
    score += ATTENTION_BONUSES.get(attention_pressure, 0.0)

    # Contradiction penalty: -5/ref, capped at -20
    score -= min(contradiction_count * CONTRA_PENALTY, MAX_CONTRA_PENALTY)

    # Never revisited penalty: creation ≈ last modified → one-shot note
    if review_age < 0.5:
        score -= NEVER_REVISITED_PENALTY

    # Operator touch bonus: +5/touch, capped at +15
    score += min(operator_touch_count * OPERATOR_TOUCH_BONUS, MAX_OPERATOR_BONUS)

    return round(max(0.0, min(100.0, score)), 2)


# ---------------------------------------------------------------------------
# Note inspection
# ---------------------------------------------------------------------------

def _folder_attention_tier(folder: Path) -> str:
    """Derive attention tier for a folder from most-recent .md mtime."""
    notes = list(folder.glob("*.md"))
    if not notes:
        return "COLD"
    newest_mtime = max(f.stat().st_mtime for f in notes)
    now = time.time()
    age_days = (now - newest_mtime) / 86400.0
    if age_days <= 1:
        return "ACTIVE"
    if age_days <= 7:
        return "HOT"
    if age_days <= 30:
        return "WARM"
    if age_days <= 90:
        return "COLD"
    return "ARCHIVED"


def score_note(note_path: Path, folder_tier: str) -> dict[str, Any]:
    """Score a single note file and return its decay record."""
    stat = note_path.stat()
    now = time.time()
    last_review_days = (now - stat.st_mtime) / 86400.0
    review_age = max(0.0, (stat.st_mtime - stat.st_ctime) / 86400.0)

    try:
        content = note_path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        content = ""

    link_freq   = count_wikilinks(content)
    front_links = count_frontier_links(content)
    dec_links   = count_decision_links(content)
    contra      = count_contradiction_refs(content)
    op_touch    = count_operator_touches(content)

    score = compute_decay_score(
        last_review_days=last_review_days,
        link_frequency=link_freq,
        frontier_links=front_links,
        decision_links=dec_links,
        attention_pressure=folder_tier,
        contradiction_count=contra,
        operator_touch_count=op_touch,
        review_age=review_age,
    )
    state = assign_decay_state(score)

    return {
        "note_path": str(note_path),
        "note_name": note_path.stem,
        "decay_score": score,
        "memory_state": state,
        "last_review_days": round(last_review_days, 1),
        "review_age_days": round(review_age, 1),
        "link_frequency": link_freq,
        "frontier_links": front_links,
        "decision_links": dec_links,
        "contradiction_count": contra,
        "operator_touch_count": op_touch,
        "folder_tier": folder_tier,
    }


# ---------------------------------------------------------------------------
# Aggregate build
# ---------------------------------------------------------------------------

def build_memory_decay_status(
    output_dir: Path | None = None,
    vault_dir: Path | None = None,
) -> dict[str, Any]:
    """Scan scored vault folders, compute decay scores, write 4 JSON outputs.

    Advisory only. No vault writes. No note movement.
    """
    import datetime
    out_dir = output_dir or MEMORY_DECAY_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    vault = vault_dir or OBSIDIAN_VAULT
    ts = datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")

    scored_notes: list[dict[str, Any]] = []
    state_counts: dict[str, int] = {s: 0 for s in MEMORY_STATES}
    folder_summaries: list[dict[str, Any]] = []

    for folder_rel, meta in SCORED_FOLDERS.items():
        folder_abs = vault / folder_rel
        if not folder_abs.exists():
            continue

        folder_tier = _folder_attention_tier(folder_abs)
        glob_pattern = meta.get("glob", "*.md")
        notes = list(folder_abs.glob(glob_pattern))

        folder_state_counts: dict[str, int] = {s: 0 for s in MEMORY_STATES}
        folder_scores: list[float] = []

        for note_path in notes:
            record = score_note(note_path, folder_tier)
            scored_notes.append(record)
            state = record["memory_state"]
            state_counts[state] = state_counts.get(state, 0) + 1
            folder_state_counts[state] = folder_state_counts.get(state, 0) + 1
            folder_scores.append(record["decay_score"])

        avg_score = round(sum(folder_scores) / len(folder_scores), 2) if folder_scores else 0.0
        folder_summaries.append({
            "folder": folder_rel,
            "layer": meta["layer"],
            "priority": meta["priority"],
            "folder_tier": folder_tier,
            "note_count": len(notes),
            "avg_decay_score": avg_score,
            "state_counts": folder_state_counts,
        })

    total = len(scored_notes)
    stale_notes = [n for n in scored_notes if n["memory_state"] in ("STALE", "ARCHIVED")]
    archive_candidates = [n for n in scored_notes if n["memory_state"] == "ARCHIVED"]
    cooling_notes = [n for n in scored_notes if n["memory_state"] == "COOLING"]
    active_notes = [n for n in scored_notes if n["memory_state"] == "ACTIVE"]

    stale_pct = round(len(stale_notes) / max(total, 1) * 100, 1)
    avg_decay = round(sum(n["decay_score"] for n in scored_notes) / max(total, 1), 2)

    overall_health: str
    if stale_pct >= 60 or len(archive_candidates) >= 20:
        overall_health = "CRITICAL"
    elif stale_pct >= 30 or len(archive_candidates) >= 5:
        overall_health = "WARNING"
    else:
        overall_health = "OK"

    # --- memory_decay_status.json ---
    decay_status: dict[str, Any] = {
        "generated_at": ts,
        "overall_health": overall_health,
        "total_scored_notes": total,
        "avg_decay_score": avg_decay,
        "state_counts": state_counts,
        "stale_pct": stale_pct,
        "archive_candidate_count": len(archive_candidates),
        "folder_summaries": folder_summaries,
        "safety": {
            "runtime_behavior_changed": False,
            "trading_runtime_modified": False,
            "replay_logic_modified": False,
            "runtime_repo_modified": False,
            "protected_runtime_repo_scanned": False,
            "truth_promoted": False,
            "vault_notes_moved": False,
            "autonomous_governance_mutation": False,
        },
    }

    # --- stale_memory_report.json ---
    stale_report: dict[str, Any] = {
        "generated_at": ts,
        "stale_count": len(stale_notes),
        "stale_pct": stale_pct,
        "stale_notes": sorted(stale_notes, key=lambda x: x["decay_score"])[:50],
    }

    # --- archive_candidates.json ---
    archive_out: dict[str, Any] = {
        "generated_at": ts,
        "archive_candidate_count": len(archive_candidates),
        "advisory": "These notes are candidates for operator-reviewed archival. No automatic action.",
        "candidates": sorted(archive_candidates, key=lambda x: x["decay_score"])[:30],
    }

    # --- attention_decay_pressure.json ---
    pressure_out: dict[str, Any] = {
        "generated_at": ts,
        "total_notes": total,
        "active_count": state_counts.get("ACTIVE", 0),
        "cooling_count": state_counts.get("COOLING", 0),
        "stale_count": state_counts.get("STALE", 0),
        "archived_count": state_counts.get("ARCHIVED", 0),
        "stale_pct": stale_pct,
        "avg_decay_score": avg_decay,
        "overall_health": overall_health,
        "folder_tier_distribution": {
            fs["folder"]: fs["folder_tier"] for fs in folder_summaries
        },
    }

    (out_dir / "memory_decay_status.json").write_text(
        json.dumps(decay_status, indent=2, default=str), encoding="utf-8"
    )
    (out_dir / "stale_memory_report.json").write_text(
        json.dumps(stale_report, indent=2, default=str), encoding="utf-8"
    )
    (out_dir / "archive_candidates.json").write_text(
        json.dumps(archive_out, indent=2, default=str), encoding="utf-8"
    )
    (out_dir / "attention_decay_pressure.json").write_text(
        json.dumps(pressure_out, indent=2, default=str), encoding="utf-8"
    )

    return decay_status


# ---------------------------------------------------------------------------
# Read-only status check
# ---------------------------------------------------------------------------

def memory_decay_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only status. Returns last saved memory_decay_status.json if present."""
    out_dir = output_dir or MEMORY_DECAY_DIR
    path = out_dir / "memory_decay_status.json"
    if not path.exists():
        return {
            "status": "NOT_RUN",
            "overall_health": "UNKNOWN",
            "message": "Run --memory-stale-report to generate.",
        }
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {
            "status": "READY",
            "overall_health": data.get("overall_health", "UNKNOWN"),
            "generated_at": data.get("generated_at", ""),
            "total_scored_notes": data.get("total_scored_notes", 0),
            "avg_decay_score": data.get("avg_decay_score", 0),
            "state_counts": data.get("state_counts", {}),
            "stale_pct": data.get("stale_pct", 0),
            "archive_candidate_count": data.get("archive_candidate_count", 0),
        }
    except (json.JSONDecodeError, OSError):
        return {"status": "ERROR", "overall_health": "UNKNOWN", "message": "Could not read memory_decay_status.json"}


def stale_report_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only stale report. Returns last saved stale_memory_report.json."""
    out_dir = output_dir or MEMORY_DECAY_DIR
    path = out_dir / "stale_memory_report.json"
    if not path.exists():
        return {"status": "NOT_RUN", "stale_count": 0, "stale_pct": 0.0}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {
            "status": "READY",
            "stale_count": data.get("stale_count", 0),
            "stale_pct": data.get("stale_pct", 0),
            "generated_at": data.get("generated_at", ""),
            "stale_notes": data.get("stale_notes", [])[:10],
        }
    except (json.JSONDecodeError, OSError):
        return {"status": "ERROR", "stale_count": 0, "stale_pct": 0.0}


def archive_candidates_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only archive candidates. Returns last saved archive_candidates.json."""
    out_dir = output_dir or MEMORY_DECAY_DIR
    path = out_dir / "archive_candidates.json"
    if not path.exists():
        return {"status": "NOT_RUN", "archive_candidate_count": 0}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {
            "status": "READY",
            "archive_candidate_count": data.get("archive_candidate_count", 0),
            "generated_at": data.get("generated_at", ""),
            "candidates": data.get("candidates", [])[:5],
        }
    except (json.JSONDecodeError, OSError):
        return {"status": "ERROR", "archive_candidate_count": 0}


def memory_pressure_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only attention+decay pressure. Returns last saved attention_decay_pressure.json."""
    out_dir = output_dir or MEMORY_DECAY_DIR
    path = out_dir / "attention_decay_pressure.json"
    if not path.exists():
        return {"status": "NOT_RUN", "overall_health": "UNKNOWN"}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {
            "status": "READY",
            "overall_health": data.get("overall_health", "UNKNOWN"),
            "generated_at": data.get("generated_at", ""),
            "total_notes": data.get("total_notes", 0),
            "active_count": data.get("active_count", 0),
            "cooling_count": data.get("cooling_count", 0),
            "stale_count": data.get("stale_count", 0),
            "archived_count": data.get("archived_count", 0),
            "stale_pct": data.get("stale_pct", 0),
            "avg_decay_score": data.get("avg_decay_score", 0),
        }
    except (json.JSONDecodeError, OSError):
        return {"status": "ERROR", "overall_health": "UNKNOWN"}
