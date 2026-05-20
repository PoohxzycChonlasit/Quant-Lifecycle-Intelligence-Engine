"""
Research Scoring Calibration + Noise Reduction for Hermes — Phase 41.

Problems with Phase 40 uncalibrated scoring:
- modified_time reflects recent vault scan → nearly all items appear "new" (+30)
- Any item mentioning "blocking" gets ATTN_BLOCKING (+10)
- Any item with 1 frontier link gets PRESS_FRONTIER (+15)
- Result: 63/86 items at P0, completely noisy

Calibration approach:
1. Raise P0 threshold to 85 + require explicit gate condition
2. Raise P1 threshold to 65
3. Apply P0 cap (5) and P1 cap (15) with downgrade tracking
4. Treat freshness as tiebreaker only (not primary driver)
5. Deduplicate near-identical titles (keep highest-scored)
6. Add per-item explanations (triggered_rules, why_this_priority, downgrade_reason)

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
    _read_json,
    _safety_block,
    _utcnow,
    _write_json,
    _load_items_from_index,
    _get_context_stats,
    _has_contradiction,
    _is_blocking,
    _is_review_required,
    _frontier_link_count,
    _entity_link_count,
    _has_external_signal,
    _age_hours,
    score_research_items,
    LATEST_SCORES_FILE,
    SCORING_DIR,
    MAX_HISTORY_ENTRIES,
    # Weight constants (for reference)
    SIG_WEAK_SIGNAL,
    SIG_CONTRADICTION,
    SIG_FRONTIER_OVERLAP,
    SIG_ENTITY_OVERLAP,
    SIG_CROSS_SOURCE,
    SIG_REPEATED,
    FRESH_NEW,
    FRESH_RECENT,
    FRESH_STALE,
    FRESH_DORMANT,
    PRESS_CONTRADICTION,
    PRESS_FRONTIER,
    PRESS_PROPOSAL_BACKLOG,
    PRESS_EXTERNAL,
    ATTN_REVIEW_REQUIRED,
    ATTN_BLOCKING,
    ATTN_HIGH_LEVERAGE,
    ATTN_WATCHLIST,
)


# ---------------------------------------------------------------------------
# Calibration-specific paths
# ---------------------------------------------------------------------------

CALIBRATED_SCORES_FILE = SCORING_DIR / "calibrated_scores.json"
CALIBRATION_SUMMARY_FILE = SCORING_DIR / "calibration_summary.json"
PRIORITY_DISTRIBUTION_FILE = SCORING_DIR / "priority_distribution.json"
SCORING_EXPLANATIONS_FILE = SCORING_DIR / "scoring_explanations.json"
CALIBRATED_QUEUE_FILE = SCORING_DIR / "calibrated_attention_queue.json"

# ---------------------------------------------------------------------------
# Calibrated thresholds (raised from Phase 40)
# ---------------------------------------------------------------------------

CAL_P0_THRESHOLD = 85   # was 70 — now requires strong signals + gate
CAL_P1_THRESHOLD = 65   # was 50 — high pressure only
CAL_P2_THRESHOLD = 40   # was 30 — normal active research
# P3: below 40

# ---------------------------------------------------------------------------
# Caps
# ---------------------------------------------------------------------------

MAX_P0_ITEMS = 5
MAX_P1_ITEMS = 15
MAX_CALIBRATED_QUEUE = 20

# ---------------------------------------------------------------------------
# Freshness calibration
#
# The Phase 40 problem: modified_time from the index reflects when the vault
# was last scanned, not when the note was authored. Items built in the same
# scan session all appear "new". Fix: only award FRESH_NEW if age < 6h and
# the modified_time_ns field exists (indicates a real file-system modification).
# Otherwise treat files as "recent" at most.
# ---------------------------------------------------------------------------

CAL_FRESH_NEW_MAX_HOURS = 6        # only truly new if modified < 6h ago
CAL_FRESH_NEW = 15                  # reduced from 30 — freshness is a tiebreaker
CAL_FRESH_RECENT = 10               # reduced from 20
CAL_FRESH_STALE = 5                 # reduced from 10
CAL_FRESH_DORMANT = 0


# ---------------------------------------------------------------------------
# P0 gate conditions
#
# An item reaches P0 only if at least ONE gate condition is satisfied.
# Without a gate, it is capped at P1 regardless of raw score.
# ---------------------------------------------------------------------------

def _p0_gate(item: dict, flags: list[str]) -> tuple[bool, str]:
    """
    Returns (gate_passed, gate_reason).
    P0 gates require convergence of multiple strong signals.
    """
    has_block = "blocking" in flags
    has_contra = "contradiction" in flags
    has_frontier_ov = "frontier_overlap" in flags
    has_entity_ov = "entity_overlap" in flags
    has_review = "review_required" in flags
    frontier_count = _frontier_link_count(item)

    # Gate 1: blocking + contradiction
    if has_block and has_contra:
        return True, "blocking + contradiction convergence"

    # Gate 2: blocking + frontier_overlap (3+ frontiers)
    if has_block and frontier_count >= 3:
        return True, "blocking + high frontier overlap (3+)"

    # Gate 3: contradiction + frontier_overlap + entity_overlap
    if has_contra and has_frontier_ov and has_entity_ov:
        return True, "contradiction + frontier + entity convergence"

    # Gate 4: blocking + review_required (explicit operator action needed)
    if has_block and has_review:
        return True, "blocking + operator review required"

    return False, "no gate condition met"


# ---------------------------------------------------------------------------
# Calibrated score computation
# ---------------------------------------------------------------------------

def _calibrated_score_item(
    item: dict,
    proposal_backlog: int = 0,
    external_queued: int = 0,
) -> dict:
    """Score item with calibrated weights and produce explanation."""
    dims: dict[str, int] = {
        "signal_strength": 0,
        "freshness": 0,
        "pressure": 0,
        "operator_attention": 0,
    }
    flags: list[str] = []
    triggered_rules: list[str] = []

    category = item.get("cognition_category", "cognition_note")

    # --- Signal Strength (same weights, same logic) ---
    dims["signal_strength"] += SIG_WEAK_SIGNAL
    flags.append("weak_signal")
    triggered_rules.append("base:weak_signal(+5)")

    if _has_contradiction(item):
        dims["signal_strength"] = min(40, dims["signal_strength"] + SIG_CONTRADICTION)
        flags.append("contradiction")
        triggered_rules.append("sig:contradiction(+20)")

    frontier_count = _frontier_link_count(item)
    if frontier_count >= 2:
        dims["signal_strength"] = min(40, dims["signal_strength"] + SIG_FRONTIER_OVERLAP)
        flags.append("frontier_overlap")
        triggered_rules.append(f"sig:frontier_overlap({frontier_count})(+15)")

    entity_count = _entity_link_count(item)
    if entity_count >= 2:
        dims["signal_strength"] = min(40, dims["signal_strength"] + SIG_ENTITY_OVERLAP)
        flags.append("entity_overlap")
        triggered_rules.append(f"sig:entity_overlap({entity_count})(+10)")

    if _has_external_signal(item) or category in ("external_signal", "bridge_synthesis"):
        dims["signal_strength"] = min(40, dims["signal_strength"] + SIG_CROSS_SOURCE)
        flags.append("cross_source")
        triggered_rules.append("sig:cross_source(+15)")

    if len(item.get("wiki_links", [])) >= 3:
        dims["signal_strength"] = min(40, dims["signal_strength"] + SIG_REPEATED)
        flags.append("repeated_signal")
        triggered_rules.append("sig:repeated_signal(+10)")

    # --- Freshness (calibrated — tiebreaker, not primary driver) ---
    age = _age_hours(item)
    has_ns = "modified_time_ns" in item  # genuine file-system modification record

    if age < CAL_FRESH_NEW_MAX_HOURS and has_ns:
        dims["freshness"] = CAL_FRESH_NEW
        flags.append("new")
        triggered_rules.append(f"fresh:new_verified(+{CAL_FRESH_NEW})")
    elif age < 24:
        # Recent index scan — treat as "recent" not "new" unless ns confirmed
        dims["freshness"] = CAL_FRESH_RECENT
        flags.append("recent")
        triggered_rules.append(f"fresh:recent_unconfirmed(+{CAL_FRESH_RECENT})")
    elif age < 72:
        dims["freshness"] = CAL_FRESH_RECENT
        flags.append("recent")
        triggered_rules.append(f"fresh:recent(+{CAL_FRESH_RECENT})")
    elif age < 168:
        dims["freshness"] = CAL_FRESH_STALE
        flags.append("stale")
        triggered_rules.append(f"fresh:stale(+{CAL_FRESH_STALE})")
    else:
        dims["freshness"] = CAL_FRESH_DORMANT
        flags.append("dormant")
        triggered_rules.append("fresh:dormant(+0)")

    # --- Pressure (more selective) ---
    if _has_contradiction(item):
        dims["pressure"] = min(20, dims["pressure"] + PRESS_CONTRADICTION)
        triggered_rules.append("press:contradiction(+20)")

    # Calibration: only award PRESS_FRONTIER for 2+ frontier links (was 1)
    if frontier_count >= 2:
        dims["pressure"] = min(20, dims["pressure"] + PRESS_FRONTIER)
        triggered_rules.append("press:frontier_overlap(+15)")
    elif frontier_count == 1:
        # Single frontier link → half pressure
        dims["pressure"] = min(20, dims["pressure"] + 7)
        triggered_rules.append("press:single_frontier(+7)")

    if proposal_backlog >= 5:
        dims["pressure"] = min(20, dims["pressure"] + PRESS_PROPOSAL_BACKLOG)
        triggered_rules.append(f"press:proposal_backlog({proposal_backlog})(+10)")

    if external_queued >= 3:
        dims["pressure"] = min(20, dims["pressure"] + PRESS_EXTERNAL)
        triggered_rules.append(f"press:external_queued({external_queued})(+5)")

    # --- Operator Attention (more selective) ---
    if _is_blocking(item):
        dims["operator_attention"] = min(10, dims["operator_attention"] + ATTN_BLOCKING)
        flags.append("blocking")
        triggered_rules.append("attn:blocking(+10)")

    if _is_review_required(item):
        dims["operator_attention"] = min(10, dims["operator_attention"] + ATTN_REVIEW_REQUIRED)
        flags.append("review_required")
        triggered_rules.append("attn:review_required(+10)")

    # Calibration: high_leverage requires BOTH frontier AND entity (was just 1+1)
    if frontier_count >= 2 and entity_count >= 2:
        dims["operator_attention"] = min(10, dims["operator_attention"] + ATTN_HIGH_LEVERAGE)
        flags.append("high_leverage")
        triggered_rules.append("attn:high_leverage(+5)")

    if category in ("active_frontier", "pressure"):
        dims["operator_attention"] = min(10, dims["operator_attention"] + ATTN_WATCHLIST)
        flags.append("watchlist")
        triggered_rules.append("attn:watchlist(+2)")

    raw_score = min(100, sum(dims.values()))

    # --- Apply calibrated thresholds ---
    gate_passed, gate_reason = _p0_gate(item, flags)

    if raw_score >= CAL_P0_THRESHOLD and gate_passed:
        cal_priority = "P0"
    elif raw_score >= CAL_P1_THRESHOLD:
        cal_priority = "P1"
    elif raw_score >= CAL_P2_THRESHOLD:
        cal_priority = "P2"
    else:
        cal_priority = "P3"

    # Downgrade from P0 if gate not passed
    downgraded_from: str | None = None
    downgrade_reason: str | None = None
    if raw_score >= CAL_P0_THRESHOLD and not gate_passed:
        downgraded_from = "P0"
        downgrade_reason = f"P0 gate not met ({gate_reason})"
        cal_priority = "P1" if raw_score >= CAL_P1_THRESHOLD else "P2"

    why = _explain_priority(cal_priority, flags, raw_score, gate_passed, gate_reason)

    return {
        "id": item.get("content_hash", item.get("title", "unknown"))[:16],
        "title": item.get("title", item.get("name", "Untitled")),
        "category": category,
        "path": item.get("relative_path", item.get("file_path", "")),
        "raw_score": raw_score,
        "calibrated_priority": cal_priority,
        "dimensions": dims,
        "flags": sorted(set(flags)),
        "age_hours": round(age, 1),
        "triggered_rules": triggered_rules,
        "why_this_priority": why,
        "gate_passed": gate_passed,
        "gate_reason": gate_reason,
        "downgraded_from": downgraded_from,
        "downgrade_reason": downgrade_reason,
    }


def _explain_priority(
    priority: str,
    flags: list[str],
    score: int,
    gate_passed: bool,
    gate_reason: str,
) -> str:
    """Generate a human-readable explanation for the priority assignment."""
    if priority == "P0":
        return f"P0 (score {score}): {gate_reason}. Requires immediate operator attention."
    if priority == "P1":
        active = [f for f in flags if f not in ("weak_signal", "watchlist", "dormant")]
        return (
            f"P1 (score {score}): High pressure signals: {', '.join(active[:4]) or 'none'}. "
            f"{'P0 gate not met: ' + gate_reason if not gate_passed and score >= CAL_P0_THRESHOLD else 'Review recommended.'}"
        )
    if priority == "P2":
        return f"P2 (score {score}): Normal active research. No blocking signals detected."
    return f"P3 (score {score}): Watchlist / low urgency. Monitor only."


# ---------------------------------------------------------------------------
# Deduplication
# ---------------------------------------------------------------------------

_SLUG_RE = re.compile(r"[^a-z0-9]+")


def _title_key(title: str) -> str:
    """Normalise title to a short slug for similarity comparison."""
    return _SLUG_RE.sub("_", title.lower())[:35]


def _deduplicate_scored(items: list[dict]) -> tuple[list[dict], int]:
    """
    Collapse items with near-identical titles, keeping the highest-scored.
    Returns (deduplicated_list, collapsed_count).
    """
    seen_keys: dict[str, dict] = {}
    for item in items:
        key = _title_key(item.get("title", ""))
        if key not in seen_keys:
            seen_keys[key] = item
        else:
            # Keep higher raw_score
            existing = seen_keys[key]
            if item.get("raw_score", 0) > existing.get("raw_score", 0):
                seen_keys[key] = item

    deduped = list(seen_keys.values())
    deduped.sort(key=lambda x: x.get("raw_score", 0), reverse=True)
    collapsed = len(items) - len(deduped)
    return deduped, collapsed


# ---------------------------------------------------------------------------
# Cap enforcement with downgrade tracking
# ---------------------------------------------------------------------------

def _apply_caps(items: list[dict]) -> tuple[list[dict], list[dict]]:
    """
    Enforce P0 cap (MAX_P0_ITEMS) and P1 cap (MAX_P1_ITEMS).
    Items exceeding the cap are downgraded one level.
    Returns (capped_items, downgrade_log).
    """
    downgrade_log: list[dict] = []
    p0_count = 0
    p1_count = 0

    result: list[dict] = []
    for item in items:
        pri = item.get("calibrated_priority", "P3")
        if pri == "P0":
            if p0_count < MAX_P0_ITEMS:
                p0_count += 1
                result.append(item)
            else:
                # Downgrade P0 → P1
                d = dict(item)
                d["downgraded_from"] = d.get("downgraded_from") or "P0"
                d["downgrade_reason"] = f"P0 cap ({MAX_P0_ITEMS}) reached"
                # Check if it still qualifies for P1
                if d["raw_score"] >= CAL_P1_THRESHOLD and p1_count < MAX_P1_ITEMS:
                    d["calibrated_priority"] = "P1"
                    d["why_this_priority"] = (
                        f"P1 (cap-downgraded from P0, score {d['raw_score']}): "
                        f"P0 cap of {MAX_P0_ITEMS} reached."
                    )
                    p1_count += 1
                else:
                    d["calibrated_priority"] = "P2"
                    d["why_this_priority"] = (
                        f"P2 (cap-downgraded from P0, score {d['raw_score']}): "
                        f"P0 and P1 caps reached."
                    )
                result.append(d)
                downgrade_log.append({
                    "title": item["title"],
                    "from": "P0",
                    "to": d["calibrated_priority"],
                    "reason": d["downgrade_reason"],
                })
        elif pri == "P1":
            if p1_count < MAX_P1_ITEMS:
                p1_count += 1
                result.append(item)
            else:
                d = dict(item)
                d["downgraded_from"] = d.get("downgraded_from") or "P1"
                d["downgrade_reason"] = f"P1 cap ({MAX_P1_ITEMS}) reached"
                d["calibrated_priority"] = "P2"
                d["why_this_priority"] = (
                    f"P2 (cap-downgraded from P1, score {d['raw_score']}): "
                    f"P1 cap of {MAX_P1_ITEMS} reached."
                )
                result.append(d)
                downgrade_log.append({
                    "title": item["title"],
                    "from": "P1",
                    "to": "P2",
                    "reason": d["downgrade_reason"],
                })
        else:
            result.append(item)

    return result, downgrade_log


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def calibrate_research_scores(
    force_rescore: bool = False,
) -> dict[str, Any]:
    """
    Run calibrated scoring:
    1. Score items with calibrated weights + gate conditions
    2. Deduplicate near-identical titles
    3. Apply P0/P1 caps with downgrade tracking
    4. Write calibrated_scores.json + calibration_summary.json
    """
    SCORING_DIR.mkdir(parents=True, exist_ok=True)

    raw_scores = _read_json(LATEST_SCORES_FILE)
    if force_rescore or not raw_scores.get("scored_items"):
        raw_scores = score_research_items()

    # Get context for pressure scoring
    ctx = _get_context_stats()
    items = _load_items_from_index()

    # Score with calibrated weights
    cal_scored: list[dict] = []
    for item in items:
        cal_scored.append(_calibrated_score_item(
            item,
            proposal_backlog=ctx["proposal_backlog"],
            external_queued=ctx["external_queued"],
        ))

    # Sort by raw_score descending before dedup + cap
    cal_scored.sort(key=lambda x: x["raw_score"], reverse=True)

    # Deduplicate
    cal_scored, collapsed_count = _deduplicate_scored(cal_scored)

    # Apply caps
    cal_scored, downgrade_log = _apply_caps(cal_scored)

    # Count by calibrated priority
    counts = {"P0": 0, "P1": 0, "P2": 0, "P3": 0}
    for s in cal_scored:
        counts[s["calibrated_priority"]] += 1

    # Before/after comparison
    raw_counts = {
        "P0": raw_scores.get("p0_count", 0),
        "P1": raw_scores.get("p1_count", 0),
        "P2": raw_scores.get("p2_count", 0),
        "P3": raw_scores.get("p3_count", 0),
    }

    payload = {
        "authority": "advisory_only",
        "generated_at": _utcnow(),
        "score_count": len(cal_scored),
        "p0_count": counts["P0"],
        "p1_count": counts["P1"],
        "p2_count": counts["P2"],
        "p3_count": counts["P3"],
        "collapsed_duplicates": collapsed_count,
        "downgraded_items": len(downgrade_log),
        "calibrated_items": cal_scored,
        "context": ctx,
        "safety": _safety_block(),
    }
    _write_json(CALIBRATED_SCORES_FILE, payload)

    # Write calibration summary (before/after)
    summary = {
        "authority": "advisory_only",
        "generated_at": _utcnow(),
        "before_calibration": raw_counts,
        "after_calibration": counts,
        "noise_reduction": {
            "p0_reduced_by": raw_counts["P0"] - counts["P0"],
            "p1_reduced_by": raw_counts["P1"] - counts["P1"],
            "p2_increased_by": counts["P2"] - raw_counts["P2"],
            "p3_increased_by": counts["P3"] - raw_counts["P3"],
        },
        "deduplication": {
            "collapsed_count": collapsed_count,
            "items_before": len(items),
            "items_after": len(cal_scored),
        },
        "cap_enforcement": {
            "max_p0": MAX_P0_ITEMS,
            "max_p1": MAX_P1_ITEMS,
            "downgraded_count": len(downgrade_log),
            "downgrade_log": downgrade_log,
        },
        "thresholds_used": {
            "p0": CAL_P0_THRESHOLD,
            "p1": CAL_P1_THRESHOLD,
            "p2": CAL_P2_THRESHOLD,
        },
        "safety": _safety_block(),
    }
    _write_json(CALIBRATION_SUMMARY_FILE, summary)

    # Write scoring explanations
    explanations = {
        "authority": "advisory_only",
        "generated_at": _utcnow(),
        "explanations": [
            {
                "title": s["title"],
                "raw_score": s["raw_score"],
                "calibrated_priority": s["calibrated_priority"],
                "triggered_rules": s["triggered_rules"],
                "why_this_priority": s["why_this_priority"],
                "downgraded_from": s.get("downgraded_from"),
                "downgrade_reason": s.get("downgrade_reason"),
                "gate_passed": s.get("gate_passed"),
                "gate_reason": s.get("gate_reason"),
            }
            for s in cal_scored
        ],
        "safety": _safety_block(),
    }
    _write_json(SCORING_EXPLANATIONS_FILE, explanations)

    return payload


def build_priority_distribution() -> dict[str, Any]:
    """Build priority distribution stats and write priority_distribution.json."""
    SCORING_DIR.mkdir(parents=True, exist_ok=True)

    raw = _read_json(LATEST_SCORES_FILE)
    cal = _read_json(CALIBRATED_SCORES_FILE)
    summary = _read_json(CALIBRATION_SUMMARY_FILE)

    def _dist(scored_items: list[dict], priority_key: str = "priority") -> dict:
        counts = {"P0": 0, "P1": 0, "P2": 0, "P3": 0}
        score_ranges = {"P0": [], "P1": [], "P2": [], "P3": []}
        for s in scored_items:
            p = s.get(priority_key, "P3")
            counts[p] = counts.get(p, 0) + 1
            sc = s.get("raw_score", s.get("score", 0))
            score_ranges.setdefault(p, []).append(sc)
        return {
            "counts": counts,
            "score_ranges": {
                p: {"min": min(v), "max": max(v), "avg": round(sum(v) / len(v), 1)}
                for p, v in score_ranges.items() if v
            },
        }

    raw_items = raw.get("scored_items", [])
    cal_items = cal.get("calibrated_items", [])

    payload = {
        "authority": "advisory_only",
        "generated_at": _utcnow(),
        "raw_distribution": _dist(raw_items, "priority"),
        "calibrated_distribution": _dist(cal_items, "calibrated_priority"),
        "noise_reduction": summary.get("noise_reduction", {}),
        "thresholds": {
            "raw": {"p0": 70, "p1": 50, "p2": 30},
            "calibrated": {
                "p0": CAL_P0_THRESHOLD,
                "p1": CAL_P1_THRESHOLD,
                "p2": CAL_P2_THRESHOLD,
            },
        },
        "caps": {"max_p0": MAX_P0_ITEMS, "max_p1": MAX_P1_ITEMS},
        "safety": _safety_block(),
    }
    _write_json(PRIORITY_DISTRIBUTION_FILE, payload)
    return payload


def build_calibrated_attention_queue() -> dict[str, Any]:
    """Build bounded attention queue from calibrated scores."""
    SCORING_DIR.mkdir(parents=True, exist_ok=True)
    cal = _read_json(CALIBRATED_SCORES_FILE)

    if not cal.get("calibrated_items"):
        cal = calibrate_research_scores()

    items = cal.get("calibrated_items", [])
    queue = [
        s for s in items
        if s["calibrated_priority"] in ("P0", "P1")
        or "review_required" in s.get("flags", [])
        or "blocking" in s.get("flags", [])
    ]
    queue = queue[:MAX_CALIBRATED_QUEUE]

    payload = {
        "authority": "advisory_only",
        "generated_at": _utcnow(),
        "queue_size": len(queue),
        "max_queue_size": MAX_CALIBRATED_QUEUE,
        "queue": queue,
        "summary": {
            "p0_items": sum(1 for q in queue if q["calibrated_priority"] == "P0"),
            "p1_items": sum(1 for q in queue if q["calibrated_priority"] == "P1"),
            "review_required": sum(1 for q in queue if "review_required" in q.get("flags", [])),
            "blocking": sum(1 for q in queue if "blocking" in q.get("flags", [])),
        },
        "next_operator_action": (
            queue[0]["title"] if queue
            else "No high-priority items after calibration — check P2/P3 items"
        ),
        "calibrated": True,
        "safety": _safety_block(),
    }
    _write_json(CALIBRATED_QUEUE_FILE, payload)
    return payload


def calibration_status() -> dict[str, Any]:
    """Status overview for the calibration engine."""
    SCORING_DIR.mkdir(parents=True, exist_ok=True)
    summary = _read_json(CALIBRATION_SUMMARY_FILE)
    cal = _read_json(CALIBRATED_SCORES_FILE)
    dist = _read_json(PRIORITY_DISTRIBUTION_FILE)

    return {
        "authority": "advisory_only",
        "calibrated_at": cal.get("generated_at"),
        "score_count": cal.get("score_count", 0),
        "p0_count": cal.get("p0_count", 0),
        "p1_count": cal.get("p1_count", 0),
        "p2_count": cal.get("p2_count", 0),
        "p3_count": cal.get("p3_count", 0),
        "collapsed_duplicates": cal.get("collapsed_duplicates", 0),
        "downgraded_items": cal.get("downgraded_items", 0),
        "noise_reduction": summary.get("noise_reduction", {}),
        "calibrated_scores_file": str(CALIBRATED_SCORES_FILE),
        "calibration_summary_file": str(CALIBRATION_SUMMARY_FILE),
        "priority_distribution_file": str(PRIORITY_DISTRIBUTION_FILE),
        "safety": _safety_block(),
    }
