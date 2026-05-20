"""
Research Scoring + Frontier Priority Engine for Hermes — Phase 40.

Scores research signals on four dimensions:
  - Signal strength  (0-40 pts)
  - Freshness        (0-30 pts)
  - Pressure         (0-20 pts)
  - Operator attention (0-10 pts)

Maps total score to priority level:
  P0 (70-100): Blocking / critical
  P1 (50-69):  High pressure
  P2 (30-49):  Normal research
  P3 (0-29):   Watchlist / monitor

Data sources: cognition index files (no vault broad scan).
Safety hard-codes: no trading, no replay, no FACT promotion.
"""

from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT


# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

SCORING_DIR = HERMES / "outputs" / "research_scoring"
LATEST_SCORES_FILE = SCORING_DIR / "latest_scores.json"
FRONTIER_PRIORITY_FILE = SCORING_DIR / "frontier_priority.json"
ATTENTION_QUEUE_FILE = SCORING_DIR / "operator_attention_queue.json"
SCORING_HISTORY_FILE = SCORING_DIR / "scoring_history.json"

INDEX_DIR = HERMES / "outputs" / "cognition_index"
FRONTIER_INDEX_FILE = INDEX_DIR / "frontier_candidate_index.json"
PROPOSAL_INDEX_FILE = INDEX_DIR / "proposal_candidate_index.json"
EXTERNAL_INTAKE_STATUS = HERMES / "outputs" / "external_ingestion" / "manual_intake_status.json"
EXTERNAL_BRIDGE_STATUS = HERMES / "outputs" / "external_ingestion" / "external_bridge_status.json"
COGNITION_FRONTIER_PRESSURE = HERMES / "outputs" / "cognition" / "frontier_pressure_summary.json"

# ---------------------------------------------------------------------------
# Bounds
# ---------------------------------------------------------------------------

MAX_QUEUE_SIZE = 20
MAX_SCORED_ITEMS = 100
MAX_HISTORY_ENTRIES = 50

# ---------------------------------------------------------------------------
# Score dimension weights
# ---------------------------------------------------------------------------

# Signal strength (0-40)
SIG_WEAK_SIGNAL = 5
SIG_REPEATED = 10
SIG_CROSS_SOURCE = 15
SIG_CONTRADICTION = 20
SIG_FRONTIER_OVERLAP = 15
SIG_ENTITY_OVERLAP = 10

# Freshness (0-30)
FRESH_NEW = 30        # < 24h
FRESH_RECENT = 20     # 24-72h
FRESH_STALE = 10      # 72-168h
FRESH_DORMANT = 0     # > 168h

# Pressure (0-20)
PRESS_CONTRADICTION = 20
PRESS_FRONTIER = 15
PRESS_PROPOSAL_BACKLOG = 10
PRESS_EXTERNAL = 5

# Operator attention (0-10)
ATTN_REVIEW_REQUIRED = 10
ATTN_BLOCKING = 10
ATTN_HIGH_LEVERAGE = 5
ATTN_WATCHLIST = 2

# Priority thresholds
P0_THRESHOLD = 70
P1_THRESHOLD = 50
P2_THRESHOLD = 30

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _utcnow() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _ensure_dirs() -> None:
    SCORING_DIR.mkdir(parents=True, exist_ok=True)


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")


def _read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _safety_block() -> dict[str, bool]:
    return {
        "runtime_behavior_changed": False,
        "trading_runtime_modified": False,
        "replay_logic_modified": False,
        "runtime_repo_modified": False,
        "protected_runtime_repo_scanned": False,
        "autonomous_browsing_enabled": False,
        "autonomous_trading_enabled": False,
        "autonomous_replay_execution_enabled": False,
        "autonomous_truth_mutation_enabled": False,
        "replay_trading_runtime_executed": False,
        "fact_auto_promoted": False,
        "secrets_exposed": False,
        "broad_vault_scan": False,
    }


def _age_hours(item: dict) -> float:
    """Compute age in hours from modified_time or created_at field."""
    ts = item.get("modified_time") or item.get("created_at") or item.get("generated_at")
    if not ts:
        return 999.0
    try:
        if isinstance(ts, (int, float)):
            dt = datetime.datetime.fromtimestamp(ts, tz=datetime.timezone.utc)
        else:
            ts_str = str(ts).replace("Z", "+00:00")
            dt = datetime.datetime.fromisoformat(ts_str)
        now = datetime.datetime.now(datetime.timezone.utc)
        return (now - dt).total_seconds() / 3600.0
    except Exception:
        return 999.0


def _has_contradiction(item: dict) -> bool:
    text = " ".join([
        item.get("title", ""),
        item.get("short_summary", ""),
        " ".join(item.get("tags", [])),
        " ".join(item.get("wiki_links", [])),
    ]).lower()
    return "contradiction" in text or "contradict" in text


def _has_external_signal(item: dict) -> bool:
    text = " ".join([
        item.get("title", ""),
        item.get("short_summary", ""),
        " ".join(item.get("tags", [])),
    ]).lower()
    return "external" in text or "intake" in text or "ingestion" in text


def _frontier_link_count(item: dict) -> int:
    links = item.get("wiki_links", [])
    return sum(1 for l in links if "FRONTIER" in l.upper())


def _entity_link_count(item: dict) -> int:
    links = item.get("wiki_links", [])
    return sum(1 for l in links if "ENTITY" in l.upper())


def _is_blocking(item: dict) -> bool:
    text = " ".join([
        item.get("title", ""),
        item.get("short_summary", ""),
        " ".join(item.get("tags", [])),
    ]).lower()
    return "p0" in text or "blocking" in text or "blocker" in text


def _is_review_required(item: dict) -> bool:
    text = " ".join([
        item.get("title", ""),
        item.get("short_summary", ""),
        " ".join(item.get("frontmatter_keys", [])),
    ]).lower()
    return "operator_review" in text or "review_required" in text or "operator review" in text


# ---------------------------------------------------------------------------
# Core scoring
# ---------------------------------------------------------------------------


def _priority_label(score: int) -> str:
    if score >= P0_THRESHOLD:
        return "P0"
    if score >= P1_THRESHOLD:
        return "P1"
    if score >= P2_THRESHOLD:
        return "P2"
    return "P3"


def _score_item(item: dict, proposal_backlog: int = 0, external_queued: int = 0) -> dict:
    """Score a single research item across four dimensions."""
    dims: dict[str, int] = {
        "signal_strength": 0,
        "freshness": 0,
        "pressure": 0,
        "operator_attention": 0,
    }
    flags: list[str] = []

    category = item.get("cognition_category", "cognition_note")

    # --- Signal Strength ---
    # Base: every item is at least a weak signal
    dims["signal_strength"] += SIG_WEAK_SIGNAL
    flags.append("weak_signal")

    if _has_contradiction(item):
        dims["signal_strength"] = min(40, dims["signal_strength"] + SIG_CONTRADICTION)
        flags.append("contradiction")

    frontier_count = _frontier_link_count(item)
    if frontier_count >= 2:
        dims["signal_strength"] = min(40, dims["signal_strength"] + SIG_FRONTIER_OVERLAP)
        flags.append("frontier_overlap")

    entity_count = _entity_link_count(item)
    if entity_count >= 2:
        dims["signal_strength"] = min(40, dims["signal_strength"] + SIG_ENTITY_OVERLAP)
        flags.append("entity_overlap")

    if _has_external_signal(item) or category in ("external_signal", "bridge_synthesis"):
        dims["signal_strength"] = min(40, dims["signal_strength"] + SIG_CROSS_SOURCE)
        flags.append("cross_source")

    # Repeated signal: multiple wiki links suggest cross-referencing
    if len(item.get("wiki_links", [])) >= 3:
        dims["signal_strength"] = min(40, dims["signal_strength"] + SIG_REPEATED)
        flags.append("repeated_signal")

    # --- Freshness ---
    age = _age_hours(item)
    if age < 24:
        dims["freshness"] = FRESH_NEW
        flags.append("new")
    elif age < 72:
        dims["freshness"] = FRESH_RECENT
        flags.append("recent")
    elif age < 168:
        dims["freshness"] = FRESH_STALE
        flags.append("stale")
    else:
        dims["freshness"] = FRESH_DORMANT
        flags.append("dormant")

    # --- Pressure ---
    if _has_contradiction(item):
        dims["pressure"] = min(20, dims["pressure"] + PRESS_CONTRADICTION)

    if frontier_count >= 1:
        dims["pressure"] = min(20, dims["pressure"] + PRESS_FRONTIER)

    if proposal_backlog >= 3:
        dims["pressure"] = min(20, dims["pressure"] + PRESS_PROPOSAL_BACKLOG)

    if external_queued >= 1:
        dims["pressure"] = min(20, dims["pressure"] + PRESS_EXTERNAL)

    # --- Operator Attention ---
    if _is_blocking(item):
        dims["operator_attention"] = min(10, dims["operator_attention"] + ATTN_BLOCKING)
        flags.append("blocking")

    if _is_review_required(item):
        dims["operator_attention"] = min(10, dims["operator_attention"] + ATTN_REVIEW_REQUIRED)
        flags.append("review_required")

    if frontier_count >= 1 and entity_count >= 1:
        dims["operator_attention"] = min(10, dims["operator_attention"] + ATTN_HIGH_LEVERAGE)
        flags.append("high_leverage")

    if category in ("active_frontier", "pressure"):
        dims["operator_attention"] = min(10, dims["operator_attention"] + ATTN_WATCHLIST)
        flags.append("watchlist")

    total = sum(dims.values())
    total = min(100, total)
    priority = _priority_label(total)

    return {
        "id": item.get("content_hash", item.get("title", "unknown"))[:16],
        "title": item.get("title", item.get("name", "Untitled")),
        "category": category,
        "path": item.get("relative_path", item.get("file_path", "")),
        "score": total,
        "priority": priority,
        "dimensions": dims,
        "flags": sorted(set(flags)),
        "age_hours": round(_age_hours(item), 1),
    }


# ---------------------------------------------------------------------------
# Load items from index files
# ---------------------------------------------------------------------------


def _load_items_from_index() -> list[dict]:
    """Load research items from cognition index files (no vault scan)."""
    items: list[dict] = []

    # Frontier + contradiction + entity candidates
    frontier_data = _read_json(FRONTIER_INDEX_FILE)
    for key in ("frontiers", "contradictions", "canonical_entities", "pressure_notes"):
        for rec in frontier_data.get(key, []):
            if rec not in items:
                items.append(rec)

    # Proposal candidates
    proposal_data = _read_json(PROPOSAL_INDEX_FILE)
    for key in ("proposals", "generated_proposals"):
        for rec in proposal_data.get(key, []):
            if rec not in items:
                items.append(rec)

    # Deduplicate by file_path
    seen: set[str] = set()
    unique: list[dict] = []
    for item in items:
        fp = item.get("file_path", item.get("title", ""))
        if fp and fp not in seen:
            seen.add(fp)
            unique.append(item)

    return unique[:MAX_SCORED_ITEMS]


def _get_context_stats() -> dict[str, int]:
    """Collect context metrics for pressure calculation."""
    proposal_data = _read_json(PROPOSAL_INDEX_FILE)
    proposal_backlog = len(proposal_data.get("proposals", [])) + len(proposal_data.get("generated_proposals", []))

    intake = _read_json(EXTERNAL_INTAKE_STATUS)
    external_queued = intake.get("total_queued_notes", 0)

    return {
        "proposal_backlog": proposal_backlog,
        "external_queued": external_queued,
    }


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def score_research_items() -> dict[str, Any]:
    """Score all known research items and write latest_scores.json."""
    _ensure_dirs()
    items = _load_items_from_index()
    ctx = _get_context_stats()

    scored: list[dict] = []
    for item in items:
        scored.append(_score_item(
            item,
            proposal_backlog=ctx["proposal_backlog"],
            external_queued=ctx["external_queued"],
        ))

    # Sort by score descending
    scored.sort(key=lambda x: x["score"], reverse=True)

    counts = {"P0": 0, "P1": 0, "P2": 0, "P3": 0}
    for s in scored:
        counts[s["priority"]] += 1

    payload = {
        "authority": "advisory_only",
        "generated_at": _utcnow(),
        "score_count": len(scored),
        "p0_count": counts["P0"],
        "p1_count": counts["P1"],
        "p2_count": counts["P2"],
        "p3_count": counts["P3"],
        "scored_items": scored,
        "context": ctx,
        "safety": _safety_block(),
    }
    _write_json(LATEST_SCORES_FILE, payload)
    _append_history({
        "scored_at": payload["generated_at"],
        "score_count": len(scored),
        "p0_count": counts["P0"],
        "p1_count": counts["P1"],
        "p2_count": counts["P2"],
        "p3_count": counts["P3"],
    })
    return payload


def build_frontier_priority() -> dict[str, Any]:
    """Build priority-ordered frontier list and write frontier_priority.json."""
    _ensure_dirs()
    scores = _read_json(LATEST_SCORES_FILE)

    if not scores.get("scored_items"):
        scores = score_research_items()

    scored = scores.get("scored_items", [])
    frontier_items = [
        s for s in scored
        if s.get("category") in (
            "active_frontier", "pressure", "contradiction", "cognition_note"
        )
    ]

    buckets: dict[str, list] = {"P0": [], "P1": [], "P2": [], "P3": []}
    for item in frontier_items:
        p = item.get("priority", "P3")
        buckets.setdefault(p, []).append(item)

    payload = {
        "authority": "advisory_only",
        "generated_at": _utcnow(),
        "frontier_count": len(frontier_items),
        "priority_order": frontier_items,  # sorted by score
        "p0_blocking": buckets["P0"],
        "p1_high_pressure": buckets["P1"],
        "p2_research": buckets["P2"],
        "p3_watchlist": buckets["P3"],
        "p0_count": len(buckets["P0"]),
        "p1_count": len(buckets["P1"]),
        "p2_count": len(buckets["P2"]),
        "p3_count": len(buckets["P3"]),
        "safety": _safety_block(),
    }
    _write_json(FRONTIER_PRIORITY_FILE, payload)
    return payload


def build_attention_queue() -> dict[str, Any]:
    """Build bounded operator attention queue and write operator_attention_queue.json."""
    _ensure_dirs()
    scores = _read_json(LATEST_SCORES_FILE)

    if not scores.get("scored_items"):
        scores = score_research_items()

    scored = scores.get("scored_items", [])

    # Attention queue: P0 first, then P1 with review_required, bounded
    queue = [
        s for s in scored
        if s["priority"] in ("P0", "P1") or "review_required" in s.get("flags", [])
        or "blocking" in s.get("flags", [])
    ]
    queue = queue[:MAX_QUEUE_SIZE]

    payload = {
        "authority": "advisory_only",
        "generated_at": _utcnow(),
        "queue_size": len(queue),
        "max_queue_size": MAX_QUEUE_SIZE,
        "queue": queue,
        "summary": {
            "p0_items": sum(1 for q in queue if q["priority"] == "P0"),
            "p1_items": sum(1 for q in queue if q["priority"] == "P1"),
            "review_required": sum(1 for q in queue if "review_required" in q.get("flags", [])),
            "blocking": sum(1 for q in queue if "blocking" in q.get("flags", [])),
        },
        "next_operator_action": (
            queue[0]["title"] if queue else "No high-priority items — review cognition state"
        ),
        "safety": _safety_block(),
    }
    _write_json(ATTENTION_QUEUE_FILE, payload)
    return payload


def research_score_status() -> dict[str, Any]:
    """Status overview of the scoring engine."""
    _ensure_dirs()
    scores = _read_json(LATEST_SCORES_FILE)
    priority = _read_json(FRONTIER_PRIORITY_FILE)
    queue = _read_json(ATTENTION_QUEUE_FILE)
    history = _read_json(SCORING_HISTORY_FILE)

    return {
        "authority": "advisory_only",
        "scores_generated_at": scores.get("generated_at"),
        "score_count": scores.get("score_count", 0),
        "p0_count": scores.get("p0_count", 0),
        "p1_count": scores.get("p1_count", 0),
        "p2_count": scores.get("p2_count", 0),
        "p3_count": scores.get("p3_count", 0),
        "frontier_priority_count": priority.get("frontier_count", 0),
        "attention_queue_size": queue.get("queue_size", 0),
        "total_scoring_runs": history.get("total_runs", 0),
        "latest_scores_file": str(LATEST_SCORES_FILE),
        "frontier_priority_file": str(FRONTIER_PRIORITY_FILE),
        "attention_queue_file": str(ATTENTION_QUEUE_FILE),
        "safety": _safety_block(),
    }


def _append_history(entry: dict) -> None:
    history = _read_json(SCORING_HISTORY_FILE)
    entries: list = history.get("entries", [])
    entries.append(entry)
    if len(entries) > MAX_HISTORY_ENTRIES:
        entries = entries[-MAX_HISTORY_ENTRIES:]
    _write_json(SCORING_HISTORY_FILE, {
        "authority": "advisory_only",
        "total_runs": len(entries),
        "entries": entries,
    })


# ---------------------------------------------------------------------------
# Digest integration — priority-ordered format
# ---------------------------------------------------------------------------


def format_priority_digest(scores: dict | None = None) -> str:
    """Format a priority-bucketed Telegram digest string."""
    if scores is None:
        scores = _read_json(LATEST_SCORES_FILE)

    scored = scores.get("scored_items", [])
    p0 = [s for s in scored if s["priority"] == "P0"][:3]
    p1 = [s for s in scored if s["priority"] == "P1"][:3]
    p2 = [s for s in scored if s["priority"] == "P2"][:3]
    p3 = [s for s in scored if s["priority"] == "P3"][:2]

    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "🧠 *Hermes Research Priority Digest*",
        f"📅 {now}",
        f"Scored: {scores.get('score_count', 0)} items",
        "",
    ]

    if p0:
        lines.append("🔥 *P0 Blocking*")
        for item in p0:
            lines.append(f"  • {item['title']} \\[score: {item['score']}\\]")
        lines.append("")

    if p1:
        lines.append("⚠️ *P1 High Pressure*")
        for item in p1:
            lines.append(f"  • {item['title']} \\[score: {item['score']}\\]")
        lines.append("")

    if p2:
        lines.append("🧠 *P2 Research*")
        for item in p2:
            lines.append(f"  • {item['title']} \\[score: {item['score']}\\]")
        lines.append("")

    if p3:
        lines.append("📌 *P3 Watchlist*")
        for item in p3:
            lines.append(f"  • {item['title']} \\[score: {item['score']}\\]")
        lines.append("")

    lines.append("_Research\\-only \\| No trading \\| Advisory_")
    return "\n".join(lines)
