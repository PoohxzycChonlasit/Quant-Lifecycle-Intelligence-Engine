"""
Phase 60I: Post-Compression Graph Repair
Advisory-only scanner for decision-memory orphans after external compression.

Identifies orphan decision-memory notes, classifies them, and proposes
link targets or archive isolation. Does NOT auto-write links or move files.
"""
from __future__ import annotations

import datetime
import json
import re
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT

POST_COMPRESSION_DIR = HERMES / "outputs" / "post_compression_graph_repair"
DECISION_OUTPUT_DIR  = HERMES / "outputs" / "decision_memory"

DECISION_MEMORY_FOLDER = "57_DECISION_MEMORY"
FRONTIER_FOLDER        = "05_ACTIVE_FRONTIERS"
ENTITY_FOLDER          = "17_CANONICAL_ENTITIES"

# Classification labels
CLS_ARCHIVED        = "ARCHIVED_STATE"
CLS_DRAFT_STUB      = "DRAFT_STUB"
CLS_TRUE_ORPHAN     = "TRUE_ORPHAN"
CLS_NEAR_MISS       = "NEAR_MISS"
CLS_ACTIVE_ISOLATED = "ACTIVE_ISOLATED"

ORPHAN_CLASSES = (CLS_ARCHIVED, CLS_DRAFT_STUB, CLS_TRUE_ORPHAN, CLS_NEAR_MISS, CLS_ACTIVE_ISOLATED)

DRAFT_STUB_MAX_CHARS = 200

_WIKILINK_RE = re.compile(r"\[\[([^\]\|#]+)(?:[|#][^\]]*)?\]\]")


def _now_iso() -> str:
    return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def _safety() -> dict[str, bool]:
    return {
        "links_created": False,
        "notes_moved": False,
        "notes_deleted": False,
        "vault_mutated": False,
        "runtime_modified": False,
        "trading_modified": False,
        "autonomous_repair": False,
    }


def _load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


# ---------------------------------------------------------------------------
# Vault helpers
# ---------------------------------------------------------------------------

def scan_folder_stems(vault: Path, folder: str, prefix: str = "") -> frozenset[str]:
    """Return note stems from a vault folder, optionally filtered by prefix."""
    folder_path = vault / folder
    if not folder_path.exists():
        return frozenset()
    stems: set[str] = set()
    for f in folder_path.glob("*.md"):
        if not prefix or f.stem.startswith(prefix):
            stems.add(f.stem)
    return frozenset(stems)


def extract_outlink_stems(content: str) -> set[str]:
    """Extract wikilink targets from note content."""
    return {m.group(1).strip() for m in _WIKILINK_RE.finditer(content) if m.group(1).strip()}


def build_decision_link_graph(
    vault: Path,
) -> tuple[dict[str, set[str]], dict[str, set[str]]]:
    """Build outlink/inlink maps for 57_DECISION_MEMORY and connected folders.

    Returns (outlinks, inlinks) keyed by note stem.
    """
    scan_folders = [
        DECISION_MEMORY_FOLDER,
        FRONTIER_FOLDER,
        ENTITY_FOLDER,
        "52_NOVEL_SYNTHESIS",
        "53_EMERGENT_FRONTIERS",
        "56_QUANT_REASONING_LAYER",
        "18_COGNITION_PROPOSALS",
    ]

    all_notes: dict[str, Path] = {}
    for folder_rel in scan_folders:
        folder = vault / folder_rel
        if not folder.exists():
            continue
        for note in folder.rglob("*.md"):
            all_notes.setdefault(note.stem, note)

    outlinks: dict[str, set[str]] = {s: set() for s in all_notes}
    for stem, path in all_notes.items():
        try:
            content = path.read_text(encoding="utf-8", errors="ignore")
            outlinks[stem] = extract_outlink_stems(content) & set(all_notes)
        except OSError:
            pass

    inlinks: dict[str, set[str]] = {s: set() for s in all_notes}
    for source, targets in outlinks.items():
        for target in targets:
            inlinks[target].add(source)

    return outlinks, inlinks


def load_stem_state_map(decision_output_dir: Path) -> dict[str, str]:
    """Build stem → state mapping from decision capture map."""
    capture_map = _load_json(decision_output_dir / "decision_capture_map.json")
    result: dict[str, str] = {}
    for entry in capture_map.values():
        note_path = entry.get("note_path", "")
        if note_path:
            stem = Path(note_path).stem
            result[stem] = entry.get("state", "DRAFT")
    return result


# ---------------------------------------------------------------------------
# Classification
# ---------------------------------------------------------------------------

def classify_decision_note(
    stem: str,
    outlink_count: int,
    inlink_count: int,
    capture_state: str | None,
    content_length: int,
) -> str:
    """Classify a decision-memory note by its graph connectivity and capture state."""
    if capture_state == "ARCHIVED":
        return CLS_ARCHIVED
    if outlink_count == 0 and inlink_count == 0:
        if content_length < DRAFT_STUB_MAX_CHARS:
            return CLS_DRAFT_STUB
        return CLS_TRUE_ORPHAN
    if inlink_count == 0 and outlink_count > 0:
        return CLS_NEAR_MISS
    return CLS_ACTIVE_ISOLATED


# ---------------------------------------------------------------------------
# Link proposal
# ---------------------------------------------------------------------------

def propose_link_candidates(
    content: str,
    frontier_stems: frozenset[str],
    entity_stems: frozenset[str],
    max_candidates: int = 3,
) -> list[dict[str, str]]:
    """Propose wikilink targets based on content analysis. Advisory only."""
    candidates: list[dict[str, str]] = []
    content_lower = content.lower()

    for stem in sorted(frontier_stems):
        clean = stem.replace("FRONTIER_", "").replace("_", " ").lower()
        if stem in content or (clean and clean in content_lower):
            candidates.append({"target": stem, "confidence": "HIGH", "type": "frontier"})

    for stem in sorted(entity_stems):
        clean = stem.replace("ENTITY_", "").replace("_", " ").lower()
        if stem in content or (clean and clean in content_lower):
            candidates.append({"target": stem, "confidence": "MEDIUM", "type": "entity"})

    candidates.sort(key=lambda x: 0 if x["confidence"] == "HIGH" else 1)
    return candidates[:max_candidates]


# ---------------------------------------------------------------------------
# Orphan scan
# ---------------------------------------------------------------------------

def scan_decision_orphans(
    vault: Path,
    outlinks: dict[str, set[str]],
    inlinks: dict[str, set[str]],
    stem_state_map: dict[str, str],
    frontier_stems: frozenset[str],
    entity_stems: frozenset[str],
) -> list[dict[str, Any]]:
    """Scan 57_DECISION_MEMORY for orphan notes and classify each one."""
    dm_folder = vault / DECISION_MEMORY_FOLDER
    if not dm_folder.exists():
        return []

    results: list[dict[str, Any]] = []

    for note_path in sorted(dm_folder.rglob("*.md")):
        stem = note_path.stem
        if stem.upper() in ("DECISION_GRAPH_INDEX",):
            continue  # skip index files

        ol_count = len(outlinks.get(stem, set()))
        il_count = len(inlinks.get(stem, set()))

        # Only include notes that are true orphans or near-misses
        if ol_count > 0 and il_count > 0:
            continue  # connected — skip

        try:
            content = note_path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            content = ""

        capture_state = stem_state_map.get(stem)
        classification = classify_decision_note(
            stem, ol_count, il_count, capture_state, len(content)
        )

        proposed = propose_link_candidates(content, frontier_stems, entity_stems)

        results.append({
            "note_stem": stem,
            "folder": DECISION_MEMORY_FOLDER,
            "classification": classification,
            "outlink_count": ol_count,
            "inlink_count": il_count,
            "capture_state": capture_state or "UNKNOWN",
            "content_length": len(content),
            "proposed_links": proposed,
        })

    return results


# ---------------------------------------------------------------------------
# Repair plan
# ---------------------------------------------------------------------------

_PRIORITY_ORDER = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}


def build_graph_repair_plan(orphans: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Build advisory repair plan from classified orphan list."""
    plan: list[dict[str, Any]] = []

    for orphan in orphans:
        cls = orphan.get("classification", CLS_TRUE_ORPHAN)
        stem = orphan.get("note_stem", "")
        proposed = orphan.get("proposed_links", [])

        if cls == CLS_ARCHIVED:
            action = "archive_isolation"
            description = "ARCHIVED state — no links needed. Candidate for archive folder isolation."
            priority = "LOW"
        elif cls == CLS_DRAFT_STUB:
            action = "fill_or_archive"
            description = "Short content with no connections. Fill with meaningful content or archive."
            priority = "MEDIUM"
        elif cls == CLS_TRUE_ORPHAN:
            if proposed:
                action = "add_wikilink"
                description = f"Add [[{proposed[0]['target']}]] link to connect to frontier/entity."
            else:
                action = "manual_review"
                description = "No link candidates found in content — operator manual review required."
            priority = "HIGH"
        elif cls == CLS_NEAR_MISS:
            action = "add_inbound_reference"
            description = "Has outlinks but no inlinks. Add a reference from a synthesis or frontier note."
            priority = "MEDIUM"
        else:  # ACTIVE_ISOLATED
            if proposed:
                action = "add_frontier_link"
                description = f"Missing frontier/entity connection. Connect to [[{proposed[0]['target']}]]."
            else:
                action = "review_connections"
                description = "Partially connected but missing key governance links."
            priority = "LOW"

        plan.append({
            "note_stem": stem,
            "classification": cls,
            "action": action,
            "description": description,
            "priority": priority,
            "proposed_links": proposed,
            "advisory": True,
        })

    plan.sort(key=lambda x: _PRIORITY_ORDER.get(x["priority"], 3))
    return plan


def _assign_repair_health(orphan_count: int, total: int) -> str:
    if total == 0 or orphan_count == 0:
        return "NORMAL"
    ratio = orphan_count / total
    if ratio >= 0.6:
        return "CRITICAL"
    if ratio >= 0.3:
        return "HIGH"
    if ratio >= 0.1:
        return "WARNING"
    return "NORMAL"


# ---------------------------------------------------------------------------
# Build + read-only checks
# ---------------------------------------------------------------------------

def build_post_compression_status(
    vault_dir: Path | None = None,
    output_dir: Path | None = None,
    decision_output_dir: Path | None = None,
) -> dict[str, Any]:
    """
    Full post-compression graph repair scan.
    Identifies and classifies orphan decision-memory notes.
    Writes 3 JSON outputs. Advisory only — no vault mutation.
    """
    vault = vault_dir or OBSIDIAN_VAULT
    out_dir = output_dir or POST_COMPRESSION_DIR
    dm_out_dir = decision_output_dir or DECISION_OUTPUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    outlinks, inlinks = build_decision_link_graph(vault)
    stem_state_map = load_stem_state_map(dm_out_dir)

    frontier_stems = scan_folder_stems(vault, FRONTIER_FOLDER, prefix="FRONTIER_")
    entity_stems   = scan_folder_stems(vault, ENTITY_FOLDER, prefix="ENTITY_")

    orphans = scan_decision_orphans(
        vault, outlinks, inlinks, stem_state_map, frontier_stems, entity_stems
    )

    dm_folder = vault / DECISION_MEMORY_FOLDER
    total_dm = len(list(dm_folder.rglob("*.md"))) if dm_folder.exists() else 0

    plan = build_graph_repair_plan(orphans)

    classification_counts: dict[str, int] = {cls: 0 for cls in ORPHAN_CLASSES}
    for o in orphans:
        classification_counts[o.get("classification", CLS_TRUE_ORPHAN)] += 1

    high_priority = sum(1 for p in plan if p["priority"] == "HIGH")
    medium_priority = sum(1 for p in plan if p["priority"] == "MEDIUM")
    low_priority = sum(1 for p in plan if p["priority"] == "LOW")

    repair_health = _assign_repair_health(len(orphans), total_dm)
    ts = _now_iso()

    # decision_orphan_report.json
    orphan_report = {
        "generated_at": ts,
        "total_decision_notes": total_dm,
        "orphan_count": len(orphans),
        "orphan_ratio": round(len(orphans) / max(total_dm, 1), 4),
        "classified_orphans": orphans[:200],
        "classification_counts": classification_counts,
        "advisory": "Advisory only — no links created, no notes moved.",
        "safety": _safety(),
    }

    # graph_repair_plan.json
    repair_plan = {
        "generated_at": ts,
        "total_actions": len(plan),
        "high_priority": high_priority,
        "medium_priority": medium_priority,
        "low_priority": low_priority,
        "plan": plan[:200],
        "advisory": "Advisory only — no vault mutations. Operator must apply changes manually.",
        "safety": _safety(),
    }

    # post_compression_status.json
    status = {
        "generated_at": ts,
        "repair_health": repair_health,
        "total_decision_notes": total_dm,
        "orphan_count": len(orphans),
        "orphan_ratio": round(len(orphans) / max(total_dm, 1), 4),
        "classification_counts": classification_counts,
        "high_priority_repairs": high_priority,
        "medium_priority_repairs": medium_priority,
        "low_priority_repairs": low_priority,
        "frontier_stems_available": len(frontier_stems),
        "entity_stems_available": len(entity_stems),
        "safety": _safety(),
    }

    _write_json(out_dir / "decision_orphan_report.json", orphan_report)
    _write_json(out_dir / "graph_repair_plan.json", repair_plan)
    _write_json(out_dir / "post_compression_status.json", status)

    return status


def post_compression_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only: post-compression graph repair status."""
    out_dir = output_dir or POST_COMPRESSION_DIR
    path = out_dir / "post_compression_status.json"
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False,
                "message": "Run --post-compression-graph-status first."}
    data = _load_json(path)
    return {
        "status": "READY",
        "repair_health": data.get("repair_health", "UNKNOWN"),
        "total_decision_notes": data.get("total_decision_notes", 0),
        "orphan_count": data.get("orphan_count", 0),
        "orphan_ratio": data.get("orphan_ratio", 0.0),
        "high_priority_repairs": data.get("high_priority_repairs", 0),
        "classification_counts": data.get("classification_counts", {}),
        "vault_mutated": False,
    }


def decision_orphan_report_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only: classified orphan list."""
    out_dir = output_dir or POST_COMPRESSION_DIR
    path = out_dir / "decision_orphan_report.json"
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False,
                "message": "Run --post-compression-graph-status first."}
    data = _load_json(path)
    return {
        "status": "READY",
        "orphan_count": data.get("orphan_count", 0),
        "classification_counts": data.get("classification_counts", {}),
        "top_orphans": data.get("classified_orphans", [])[:10],
        "vault_mutated": False,
    }


def graph_repair_plan_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only: graph repair plan."""
    out_dir = output_dir or POST_COMPRESSION_DIR
    path = out_dir / "graph_repair_plan.json"
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False,
                "message": "Run --post-compression-graph-status first."}
    data = _load_json(path)
    return {
        "status": "READY",
        "total_actions": data.get("total_actions", 0),
        "high_priority": data.get("high_priority", 0),
        "medium_priority": data.get("medium_priority", 0),
        "low_priority": data.get("low_priority", 0),
        "top_actions": data.get("plan", [])[:10],
        "vault_mutated": False,
    }
