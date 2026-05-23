"""Phase 53A Part B: Graph Intelligence.

Scans refactored notes, extracts wikilinks, builds entity/frontier/note graphs,
measures coverage, and writes JSON outputs.

Creates:
  obsidian_quant_research_os/53_GRAPH_INTELLIGENCE/     (index folder)
  hermes_research_worker/outputs/graph_intelligence/
    graph_entity_index.json
    graph_link_summary.json
    graph_clusters.json
    orphan_note_report.json

Safety:
  - Read-only on note content.
  - Writes only to 53_GRAPH_INTELLIGENCE/ (new notes folder) and outputs/.
  - Does not delete notes or modify runtime.
  - No truth promotion.
"""

from __future__ import annotations

import datetime
import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT


# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

GRAPH_INTELLIGENCE_OBSIDIAN_DIR = OBSIDIAN_VAULT / "53_GRAPH_INTELLIGENCE"
OUTPUT_DIR = HERMES / "outputs" / "graph_intelligence"

# Scan scope — same 4 folders as the refactor
_SCAN_DIRS: list[tuple[Path, str, str]] = [
    (
        OBSIDIAN_VAULT / "50_EXTERNAL_RESEARCH" / "INGESTION_QUEUE" / "bridge_syntheses",
        "BRIDGE-*.md",
        "bridge_synthesis",
    ),
    (
        OBSIDIAN_VAULT / "50_EXTERNAL_RESEARCH" / "INGESTION_QUEUE" / "discovery_candidates",
        "DISCOVERY-*.md",
        "discovery_candidate",
    ),
    (OBSIDIAN_VAULT / "52_NOVEL_SYNTHESIS", "NOVEL-*.md", "novel_synthesis"),
    (OBSIDIAN_VAULT / "53_EMERGENT_FRONTIERS", "EMERGENT-*.md", "emergent_frontier"),
    (OBSIDIAN_VAULT / "55_QUANT_LEARNING_OS", "**/*.md", "quant_learning"),
    (OBSIDIAN_VAULT / "56_QUANT_REASONING_LAYER", "*.md", "quant_reasoning"),
    # Phase 58C — decision memory notes scanned as note_type: decision_memory
    (OBSIDIAN_VAULT / "57_DECISION_MEMORY", "**/*.md", "decision_memory"),
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _safety() -> dict[str, bool]:
    return {
        "runtime_behavior_changed": False,
        "trading_runtime_modified": False,
        "replay_logic_modified": False,
        "runtime_repo_modified": False,
        "protected_runtime_repo_scanned": False,
        "secrets_exposed": False,
        "files_deleted": False,
        "truth_promoted": False,
    }


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, indent=2, sort_keys=True, default=str),
        encoding="utf-8",
    )


def _extract_wikilinks(text: str) -> list[str]:
    """Extract all [[Target]] links from a note."""
    return re.findall(r"\[\[([^\[\]|#]+?)(?:[|#][^\]]+)?\]\]", text)


def _classify_link(link: str) -> str:
    if link.startswith("ENTITY_"):
        return "entity"
    if link.startswith("FRONTIER_"):
        return "frontier"
    if link.startswith("CONTRADICTION_") or link.startswith("BRIDGE-"):
        return "contradiction"
    if link.startswith("GEN-"):
        return "proposal"
    return "note"


# ---------------------------------------------------------------------------
# Graph builder
# ---------------------------------------------------------------------------

class _NoteRecord:
    __slots__ = ("stem", "path", "note_type", "wikilinks", "entity_links", "frontier_links")

    def __init__(self, stem: str, path: Path, note_type: str, wikilinks: list[str]) -> None:
        self.stem = stem
        self.path = path
        self.note_type = note_type
        self.wikilinks = wikilinks
        self.entity_links = [w for w in wikilinks if w.startswith("ENTITY_")]
        self.frontier_links = [w for w in wikilinks if w.startswith("FRONTIER_")]


def _load_notes() -> list[_NoteRecord]:
    records: list[_NoteRecord] = []
    for directory, pattern, note_type in _SCAN_DIRS:
        if not directory.exists():
            continue
        for path in sorted(directory.glob(pattern)):
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
                wikilinks = _extract_wikilinks(text)
                records.append(_NoteRecord(path.stem, path, note_type, wikilinks))
            except Exception:
                pass
    return records


# ---------------------------------------------------------------------------
# Output builders
# ---------------------------------------------------------------------------

def _build_entity_index(notes: list[_NoteRecord]) -> dict[str, Any]:
    """Map each ENTITY_* → list of notes that reference it."""
    entity_to_notes: dict[str, list[dict[str, str]]] = defaultdict(list)
    frontier_to_notes: dict[str, list[dict[str, str]]] = defaultdict(list)

    for note in notes:
        for entity in note.entity_links:
            entity_to_notes[entity].append({
                "note_stem": note.stem,
                "note_type": note.note_type,
            })
        for frontier in note.frontier_links:
            frontier_to_notes[frontier].append({
                "note_stem": note.stem,
                "note_type": note.note_type,
            })

    all_entities = sorted(entity_to_notes.keys())
    all_frontiers = sorted(frontier_to_notes.keys())

    return {
        "generated_at": _now_iso(),
        "entity_count": len(all_entities),
        "frontier_count": len(all_frontiers),
        "entities": {
            e: {
                "reference_count": len(entity_to_notes[e]),
                "referencing_notes": entity_to_notes[e],
            }
            for e in all_entities
        },
        "frontiers": {
            f: {
                "reference_count": len(frontier_to_notes[f]),
                "referencing_notes": frontier_to_notes[f],
            }
            for f in all_frontiers
        },
        "safety": _safety(),
    }


def _build_link_summary(notes: list[_NoteRecord]) -> dict[str, Any]:
    """Per-note wikilink count and global totals."""
    total_links = sum(len(n.wikilinks) for n in notes)
    total_entity_links = sum(len(n.entity_links) for n in notes)
    total_frontier_links = sum(len(n.frontier_links) for n in notes)
    linked_notes = [n for n in notes if n.wikilinks]
    orphan_notes = [n for n in notes if not n.wikilinks]

    # Graph density = linked_notes / total_notes
    total = len(notes)
    density = round(len(linked_notes) / total, 4) if total else 0.0

    note_details = [
        {
            "stem": n.stem,
            "note_type": n.note_type,
            "total_wikilinks": len(n.wikilinks),
            "entity_links": len(n.entity_links),
            "frontier_links": len(n.frontier_links),
            "is_orphan": len(n.wikilinks) == 0,
        }
        for n in notes
    ]

    # Count unique wikilink targets
    all_targets = set()
    for n in notes:
        all_targets.update(n.wikilinks)

    notes_by_type: dict[str, int] = defaultdict(int)
    for n in notes:
        notes_by_type[n.note_type] += 1

    return {
        "generated_at": _now_iso(),
        "total_notes_scanned": total,
        "linked_notes": len(linked_notes),
        "orphan_notes": len(orphan_notes),
        "graph_density": density,
        "total_wikilinks": total_links,
        "total_entity_links": total_entity_links,
        "total_frontier_links": total_frontier_links,
        "unique_link_targets": len(all_targets),
        "notes_by_type": dict(notes_by_type),
        "notes": note_details,
        "safety": _safety(),
    }


def _build_clusters(notes: list[_NoteRecord]) -> dict[str, Any]:
    """Group notes by shared entity/frontier references (simple co-reference clusters)."""
    # Cluster by shared ENTITY_ or FRONTIER_ targets
    entity_clusters: dict[str, list[str]] = defaultdict(list)
    frontier_clusters: dict[str, list[str]] = defaultdict(list)

    for note in notes:
        for entity in note.entity_links:
            entity_clusters[entity].append(note.stem)
        for frontier in note.frontier_links:
            frontier_clusters[frontier].append(note.stem)

    # Build unified cluster list
    clusters: list[dict[str, Any]] = []

    for entity, members in sorted(entity_clusters.items(), key=lambda x: -len(x[1])):
        clusters.append({
            "cluster_id": f"ENTITY_CLUSTER_{entity}",
            "anchor": entity,
            "anchor_type": "entity",
            "member_count": len(members),
            "members": sorted(set(members))[:20],
        })

    for frontier, members in sorted(frontier_clusters.items(), key=lambda x: -len(x[1])):
        clusters.append({
            "cluster_id": f"FRONTIER_CLUSTER_{frontier}",
            "anchor": frontier,
            "anchor_type": "frontier",
            "member_count": len(members),
            "members": sorted(set(members))[:20],
        })

    # Sort by member_count desc
    clusters.sort(key=lambda c: -c["member_count"])

    return {
        "generated_at": _now_iso(),
        "total_clusters": len(clusters),
        "entity_clusters": sum(1 for c in clusters if c["anchor_type"] == "entity"),
        "frontier_clusters": sum(1 for c in clusters if c["anchor_type"] == "frontier"),
        "top_cluster": clusters[0] if clusters else None,
        "clusters": clusters[:50],
        "safety": _safety(),
    }


def _build_orphan_report(notes: list[_NoteRecord]) -> dict[str, Any]:
    """Report notes with no wikilinks (orphans) vs. linked notes."""
    orphans = [n for n in notes if not n.wikilinks]
    linked = [n for n in notes if n.wikilinks]

    orphan_by_type: dict[str, int] = defaultdict(int)
    for n in orphans:
        orphan_by_type[n.note_type] += 1

    linked_by_type: dict[str, int] = defaultdict(int)
    for n in linked:
        linked_by_type[n.note_type] += 1

    total = len(notes)

    return {
        "generated_at": _now_iso(),
        "total_notes": total,
        "orphan_count": len(orphans),
        "linked_count": len(linked),
        "orphan_rate": round(len(orphans) / total, 4) if total else 0.0,
        "coverage_rate": round(len(linked) / total, 4) if total else 0.0,
        "orphan_by_type": dict(orphan_by_type),
        "linked_by_type": dict(linked_by_type),
        "orphan_notes": [
            {
                "stem": n.stem,
                "note_type": n.note_type,
                "path": str(n.path),
            }
            for n in orphans[:100]
        ],
        "safety": _safety(),
    }


# ---------------------------------------------------------------------------
# Obsidian index note writer
# ---------------------------------------------------------------------------

def _write_obsidian_index(
    entity_index: dict[str, Any],
    link_summary: dict[str, Any],
    clusters: dict[str, Any],
    orphan_report: dict[str, Any],
) -> str:
    """Write a human-readable index note to 53_GRAPH_INTELLIGENCE/."""
    GRAPH_INTELLIGENCE_OBSIDIAN_DIR.mkdir(parents=True, exist_ok=True)
    path = GRAPH_INTELLIGENCE_OBSIDIAN_DIR / "GRAPH_INTELLIGENCE_INDEX.md"

    top_entities = sorted(
        entity_index.get("entities", {}).items(),
        key=lambda x: -x[1]["reference_count"],
    )[:5]
    top_frontiers = sorted(
        entity_index.get("frontiers", {}).items(),
        key=lambda x: -x[1]["reference_count"],
    )[:5]

    lines = [
        "# Graph Intelligence Index",
        "",
        "## Summary",
        "",
        f"Graph intelligence snapshot generated at: {_now_iso()}",
        "",
        f"- Total notes scanned: {link_summary.get('total_notes_scanned', 0)}",
        f"- Linked notes: {link_summary.get('linked_notes', 0)}",
        f"- Orphan notes: {link_summary.get('orphan_notes', 0)}",
        f"- Graph density: {link_summary.get('graph_density', 0):.1%}",
        f"- Total wikilinks: {link_summary.get('total_wikilinks', 0)}",
        f"- Unique link targets: {link_summary.get('unique_link_targets', 0)}",
        "",
        "## Graph Domains",
        "",
    ]
    notes_by_type = link_summary.get("notes_by_type", {}) or {}
    if notes_by_type:
        for note_type, count in sorted(notes_by_type.items()):
            label = note_type.upper()
            lines.append(f"* {label}: {count} notes")
    else:
        lines.append("* None found")

    lines += [
        "",
        "## Top Entities",
        "",
    ]
    for entity, data in top_entities:
        lines.append(f"* [[{entity}]] — {data['reference_count']} references")
    if not top_entities:
        lines.append("* None found")

    lines += ["", "## Top Frontiers", ""]
    for frontier, data in top_frontiers:
        lines.append(f"* [[{frontier}]] — {data['reference_count']} references")
    if not top_frontiers:
        lines.append("* None found")

    lines += [
        "",
        "## Top Clusters",
        "",
    ]
    for cluster in (clusters.get("clusters") or [])[:5]:
        anchor = cluster["anchor"]
        lines.append(f"* [[{anchor}]] — {cluster['member_count']} notes")

    lines += [
        "",
        "## Orphan Notes",
        "",
        f"- {orphan_report.get('orphan_count', 0)} orphan notes "
        f"({orphan_report.get('orphan_rate', 0):.1%} of total)",
        "",
        "## Governance",
        "",
        "- truth_status: unverified",
        "- advisory_only: true",
        "- no_trading: true",
        "- no_replay_execution: true",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")
    return str(path)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def graph_intelligence_status() -> dict[str, Any]:
    """Check graph intelligence output status without modifying anything."""
    outputs = {
        "graph_entity_index": OUTPUT_DIR / "graph_entity_index.json",
        "graph_link_summary": OUTPUT_DIR / "graph_link_summary.json",
        "graph_clusters": OUTPUT_DIR / "graph_clusters.json",
        "orphan_note_report": OUTPUT_DIR / "orphan_note_report.json",
    }
    return {
        "status": "READY",
        "generated_at": _now_iso(),
        "output_dir": str(OUTPUT_DIR),
        "obsidian_dir": str(GRAPH_INTELLIGENCE_OBSIDIAN_DIR),
        "outputs": {
            name: {"exists": path.exists(), "path": str(path)}
            for name, path in outputs.items()
        },
        "safety": _safety(),
    }


def build_graph_intelligence() -> dict[str, Any]:
    """Scan refactored notes, build graph outputs, write JSON and Obsidian index.

    Returns:
        Summary dict with entity_count, frontier_count, link counts, orphan stats.
    """
    notes = _load_notes()

    entity_index = _build_entity_index(notes)
    link_summary = _build_link_summary(notes)
    clusters = _build_clusters(notes)
    orphan_report = _build_orphan_report(notes)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    _write_json(OUTPUT_DIR / "graph_entity_index.json", entity_index)
    _write_json(OUTPUT_DIR / "graph_link_summary.json", link_summary)
    _write_json(OUTPUT_DIR / "graph_clusters.json", clusters)
    _write_json(OUTPUT_DIR / "orphan_note_report.json", orphan_report)

    obsidian_index_path = _write_obsidian_index(
        entity_index, link_summary, clusters, orphan_report
    )

    payload = {
        "generated_at": _now_iso(),
        "notes_scanned": link_summary["total_notes_scanned"],
        "entity_count": entity_index["entity_count"],
        "frontier_count": entity_index["frontier_count"],
        "linked_notes": link_summary["linked_notes"],
        "orphan_notes": link_summary["orphan_notes"],
        "graph_density": link_summary["graph_density"],
        "total_wikilinks": link_summary["total_wikilinks"],
        "unique_link_targets": link_summary["unique_link_targets"],
        "notes_by_type": link_summary.get("notes_by_type", {}),
        "cluster_count": clusters["total_clusters"],
        "top_cluster": clusters.get("top_cluster"),
        "obsidian_index": obsidian_index_path,
        "output_dir": str(OUTPUT_DIR),
        "outputs": {
            "graph_entity_index": str(OUTPUT_DIR / "graph_entity_index.json"),
            "graph_link_summary": str(OUTPUT_DIR / "graph_link_summary.json"),
            "graph_clusters": str(OUTPUT_DIR / "graph_clusters.json"),
            "orphan_note_report": str(OUTPUT_DIR / "orphan_note_report.json"),
        },
        "safety": _safety(),
    }

    return payload


def format_graph_intelligence_digest(result: dict[str, Any]) -> str:
    """Format graph intelligence result as a Telegram summary."""
    sep = "━━━━━━━━━━━━━━━━"
    density_pct = f"{result.get('graph_density', 0):.1%}"
    top = result.get("top_cluster") or {}
    top_anchor = top.get("anchor", "unknown")
    top_count = top.get("member_count", 0)

    lines = [
        "🔗 Graph Intelligence",
        sep,
        f"Notes scanned: {result.get('notes_scanned', 0)}",
        f"Linked notes: {result.get('linked_notes', 0)}",
        f"Orphan notes: {result.get('orphan_notes', 0)}",
        f"Graph density: {density_pct}",
        f"Total wikilinks: {result.get('total_wikilinks', 0)}",
        f"Unique targets: {result.get('unique_link_targets', 0)}",
        "",
        f"Entities indexed: {result.get('entity_count', 0)}",
        f"Frontiers indexed: {result.get('frontier_count', 0)}",
        f"Clusters found: {result.get('cluster_count', 0)}",
    ]
    if top_anchor:
        lines += [
            "",
            f"Top cluster: [[{top_anchor}]] — {top_count} notes",
        ]
    lines += [
        "",
        "Advisory only · No trading · No replay execution",
    ]
    return "\n".join(lines)
