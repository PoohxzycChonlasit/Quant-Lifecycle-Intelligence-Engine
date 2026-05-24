"""
graph_repair_monitor.py - Phase 59E: Graph Repair Monitor Foundation.

Read-only. No vault mutation. No link creation. No note movement.
No automatic repair. Advisory only.

Detects:
- Orphan notes (no inlinks AND no outlinks within core folders)
- Orphan clusters (folder-level groups of >= 2 orphan notes)
- Broken entity chains (canonical entities with no inlinks from research)
- Isolated frontier notes (frontiers unreferenced by synthesis/reasoning)
- Governance link gaps (synthesis notes missing DM-* or ENTITY_* links)
- Weak bidirectional link density

Graph health states: HEALTHY, WARNING, HIGH_FRAGMENTATION, CRITICAL

Outputs to outputs/graph_repair/:
    graph_repair_status.json
    orphan_clusters.json
    entity_chain_report.json
    governance_link_gaps.json
"""

from __future__ import annotations

import datetime
import json
import re
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

GRAPH_REPAIR_DIR = HERMES / "outputs" / "graph_repair"
ISOLATION_REGISTRY_PATH = HERMES / "outputs" / "decision_orphan_isolation" / "isolated_decisions.json"

GRAPH_REPAIR_STATUS_JSON  = GRAPH_REPAIR_DIR / "graph_repair_status.json"
ORPHAN_CLUSTERS_JSON      = GRAPH_REPAIR_DIR / "orphan_clusters.json"
ENTITY_CHAIN_REPORT_JSON  = GRAPH_REPAIR_DIR / "entity_chain_report.json"
GOVERNANCE_LINK_GAPS_JSON = GRAPH_REPAIR_DIR / "governance_link_gaps.json"

GRAPH_HEALTH_STATES = ("HEALTHY", "WARNING", "HIGH_FRAGMENTATION", "CRITICAL")

# Core vault folders to scan for the link graph
GRAPH_SCAN_FOLDERS: list[str] = [
    "05_ACTIVE_FRONTIERS",
    "17_CANONICAL_ENTITIES",
    "18_COGNITION_PROPOSALS",
    "19_FRONTIER_PRESSURE",
    "23_COGNITION_MEMORY",
    "52_NOVEL_SYNTHESIS",
    "53_EMERGENT_FRONTIERS",
    "55_QUANT_LEARNING_OS",
    "56_QUANT_REASONING_LAYER",
    "57_DECISION_MEMORY",
    "12_CONTRADICTIONS",
]

# Folders that should maintain governance links (DM-* or ENTITY_*)
SYNTHESIS_FOLDERS: frozenset[str] = frozenset({
    "52_NOVEL_SYNTHESIS",
    "53_EMERGENT_FRONTIERS",
    "55_QUANT_LEARNING_OS",
    "56_QUANT_REASONING_LAYER",
    "23_COGNITION_MEMORY",
})

THRESHOLDS: dict[str, float] = {
    "orphan_ratio_warn":          0.30,
    "orphan_ratio_fragmented":    0.50,
    "orphan_ratio_critical":      0.65,
    "broken_entity_chains_warn":  2.0,
    "isolated_frontiers_warn":    2.0,
    "governance_gap_warn":        10.0,
    "bidir_density_warn":         0.20,
}

_WIKILINK_RE    = re.compile(r"\[\[([^\]|#]+)(?:[|#][^\]]*)?\]\]")
_DM_STEM_RE     = re.compile(r"^DM-")
_ENTITY_STEM_RE = re.compile(r"^ENTITY_")
_FRONTIER_FOLDER = "05_ACTIVE_FRONTIERS"
_ENTITY_FOLDER   = "17_CANONICAL_ENTITIES"

MAX_ORPHANS_IN_REPORT    = 100
MAX_CLUSTERS_IN_REPORT   = 50
MAX_GAPS_IN_REPORT       = 100
MAX_NOTES_PER_CLUSTER    = 20


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _now_iso() -> str:
    return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def load_isolation_registry(registry_path: Path | None = None) -> frozenset[str]:
    """Return the set of stems recorded in the decision orphan isolation registry."""
    path = registry_path or ISOLATION_REGISTRY_PATH
    if not path.exists():
        return frozenset()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return frozenset(data.keys())
    except (json.JSONDecodeError, OSError):
        pass
    return frozenset()


def extract_link_stems(content: str) -> set[str]:
    """Extract normalized wikilink target stems from note content."""
    stems: set[str] = set()
    for m in _WIKILINK_RE.finditer(content):
        raw = m.group(1).strip()
        normalized = re.sub(r"\s+", "_", raw)
        if normalized:
            stems.add(normalized)
    return stems


# ---------------------------------------------------------------------------
# Link graph construction
# ---------------------------------------------------------------------------

def build_link_graph(
    vault: Path,
    folders: list[str] | None = None,
) -> tuple[dict[str, set[str]], dict[str, set[str]], dict[str, str]]:
    """Build outlink/inlink maps for notes in the specified vault folders.

    Returns:
        outlinks:       stem -> set of target stems (restricted to scanned set)
        inlinks:        stem -> set of source stems
        stem_to_folder: stem -> folder_rel
    """
    scan = folders if folders is not None else GRAPH_SCAN_FOLDERS

    all_notes: dict[str, Path] = {}
    stem_to_folder: dict[str, str] = {}

    for folder_rel in scan:
        folder = vault / folder_rel
        if not folder.exists():
            continue
        for note in folder.rglob("*.md"):
            stem = note.stem
            # Last write wins on stem collision (acceptable for advisory use)
            all_notes[stem] = note
            stem_to_folder[stem] = folder_rel

    outlinks: dict[str, set[str]] = {s: set() for s in all_notes}
    for stem, path in all_notes.items():
        try:
            content = path.read_text(encoding="utf-8", errors="ignore")
            targets = extract_link_stems(content)
            outlinks[stem] = targets & set(all_notes)
        except OSError:
            pass

    inlinks: dict[str, set[str]] = {s: set() for s in all_notes}
    for source, targets in outlinks.items():
        for target in targets:
            inlinks[target].add(source)

    return outlinks, inlinks, stem_to_folder


# ---------------------------------------------------------------------------
# Analysis functions
# ---------------------------------------------------------------------------

def assign_graph_health(
    orphan_ratio: float,
    broken_entity_chains: int,
    isolated_frontiers: int,
) -> str:
    """Assign graph health state from key repair metrics."""
    if (orphan_ratio >= THRESHOLDS["orphan_ratio_critical"]
            or broken_entity_chains >= 5
            or isolated_frontiers >= 5):
        return "CRITICAL"
    if (orphan_ratio >= THRESHOLDS["orphan_ratio_fragmented"]
            or broken_entity_chains >= 3
            or isolated_frontiers >= 3):
        return "HIGH_FRAGMENTATION"
    if (orphan_ratio >= THRESHOLDS["orphan_ratio_warn"]
            or broken_entity_chains >= THRESHOLDS["broken_entity_chains_warn"]
            or isolated_frontiers >= THRESHOLDS["isolated_frontiers_warn"]):
        return "WARNING"
    return "HEALTHY"


def find_orphan_notes(
    outlinks: dict[str, set[str]],
    inlinks: dict[str, set[str]],
    stem_to_folder: dict[str, str],
) -> list[dict[str, Any]]:
    """Return notes with no outlinks AND no inlinks (true orphans)."""
    orphans = []
    for stem in outlinks:
        if not outlinks[stem] and not inlinks[stem]:
            orphans.append({
                "note_name": stem,
                "folder": stem_to_folder.get(stem, "?"),
                "outlink_count": 0,
                "inlink_count": 0,
            })
    return sorted(orphans, key=lambda x: (x["folder"], x["note_name"]))


def find_orphan_clusters(orphans: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Group orphan notes by folder; return clusters with >= 2 notes."""
    folder_groups: dict[str, list[str]] = {}
    for o in orphans:
        folder_groups.setdefault(o["folder"], []).append(o["note_name"])

    clusters = []
    for folder, notes in sorted(folder_groups.items()):
        if len(notes) >= 2:
            clusters.append({
                "folder": folder,
                "size": len(notes),
                "notes": sorted(notes)[:MAX_NOTES_PER_CLUSTER],
            })
    return sorted(clusters, key=lambda x: x["size"], reverse=True)[:MAX_CLUSTERS_IN_REPORT]


def find_broken_entity_chains(
    vault: Path,
    inlinks: dict[str, set[str]],
    stem_to_folder: dict[str, str],
) -> list[dict[str, Any]]:
    """Find canonical entities with no inlinks from outside the entity folder."""
    entity_folder = vault / _ENTITY_FOLDER
    if not entity_folder.exists():
        return []

    broken = []
    for entity_file in sorted(entity_folder.glob("*.md")):
        stem = entity_file.stem
        if not _ENTITY_STEM_RE.match(stem):
            continue
        inlink_stems = inlinks.get(stem, set())
        cross_links = [
            s for s in inlink_stems
            if stem_to_folder.get(s, "") != _ENTITY_FOLDER
        ]
        if not cross_links:
            broken.append({
                "entity": stem,
                "inlink_count": len(inlink_stems),
                "cross_folder_inlinks": 0,
                "status": "no_inlinks_from_research",
            })
    return broken


def find_isolated_frontiers(
    vault: Path,
    inlinks: dict[str, set[str]],
    stem_to_folder: dict[str, str],
) -> list[dict[str, Any]]:
    """Find FRONTIER_*.md notes with no inlinks from outside the frontier folder."""
    frontier_folder = vault / _FRONTIER_FOLDER
    if not frontier_folder.exists():
        return []

    isolated = []
    for f in sorted(frontier_folder.glob("FRONTIER_*.md")):
        stem = f.stem
        inlink_stems = inlinks.get(stem, set())
        cross_links = [
            s for s in inlink_stems
            if stem_to_folder.get(s, "") != _FRONTIER_FOLDER
        ]
        if not cross_links:
            isolated.append({
                "frontier": stem,
                "inlink_count": len(inlink_stems),
                "cross_folder_inlinks": 0,
                "status": "isolated",
            })
    return isolated


def find_governance_gaps(
    outlinks: dict[str, set[str]],
    stem_to_folder: dict[str, str],
) -> list[dict[str, Any]]:
    """Find synthesis-layer notes missing DM-* or ENTITY_* outlinks."""
    gaps = []
    for stem, targets in outlinks.items():
        folder = stem_to_folder.get(stem, "")
        if folder not in SYNTHESIS_FOLDERS:
            continue
        has_dm_link     = any(_DM_STEM_RE.match(t) for t in targets)
        has_entity_link = any(_ENTITY_STEM_RE.match(t) for t in targets)
        if not has_dm_link and not has_entity_link:
            gaps.append({
                "note_name": stem,
                "folder": folder,
                "outlink_count": len(targets),
                "missing": "DM-* or ENTITY_* link",
            })
    return sorted(gaps, key=lambda x: (x["folder"], x["note_name"]))[:MAX_GAPS_IN_REPORT]


def compute_bidirectional_density(
    outlinks: dict[str, set[str]],
    inlinks: dict[str, set[str]],
) -> float:
    """Compute ratio of bidirectional link pairs to total directed links."""
    total_links = sum(len(v) for v in outlinks.values())
    if total_links == 0:
        return 0.0
    bidir = sum(
        1
        for stem, targets in outlinks.items()
        for target in targets
        if stem in outlinks.get(target, set())
    )
    return round(bidir / total_links, 4)


# ---------------------------------------------------------------------------
# Build + read-only checks
# ---------------------------------------------------------------------------

def build_graph_repair_status(
    output_dir: Path | None = None,
    vault_dir: Path | None = None,
    isolation_registry_path: Path | None = None,
) -> dict[str, Any]:
    """Scan vault link graph and compute repair metrics. Writes 4 JSON outputs."""
    out_dir = output_dir or GRAPH_REPAIR_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    vault = vault_dir or OBSIDIAN_VAULT
    ts = _now_iso()

    outlinks, inlinks, stem_to_folder = build_link_graph(vault)

    total_scanned = len(outlinks)
    orphan_notes = find_orphan_notes(outlinks, inlinks, stem_to_folder)
    raw_orphan_count = len(orphan_notes)
    orphan_ratio = round(raw_orphan_count / max(total_scanned, 1), 4)

    isolated_stems = load_isolation_registry(isolation_registry_path)
    isolated_orphan_count = sum(
        1 for o in orphan_notes if o["note_name"] in isolated_stems
    )
    active_orphan_count = raw_orphan_count - isolated_orphan_count
    active_orphan_ratio = round(active_orphan_count / max(total_scanned, 1), 4)

    orphan_clusters = find_orphan_clusters(orphan_notes)
    broken_chains = find_broken_entity_chains(vault, inlinks, stem_to_folder)
    isolated_frontiers = find_isolated_frontiers(vault, inlinks, stem_to_folder)
    governance_gaps = find_governance_gaps(outlinks, stem_to_folder)
    bidir_density = compute_bidirectional_density(outlinks, inlinks)

    graph_health = assign_graph_health(
        active_orphan_ratio, len(broken_chains), len(isolated_frontiers)
    )

    entity_stems = [s for s, f in stem_to_folder.items() if f == _ENTITY_FOLDER]

    # graph_repair_status.json
    status: dict[str, Any] = {
        "generated_at": ts,
        "graph_health": graph_health,
        "total_scanned": total_scanned,
        "orphan_count": raw_orphan_count,
        "raw_orphan_count": raw_orphan_count,
        "isolated_orphan_count": isolated_orphan_count,
        "active_orphan_count": active_orphan_count,
        "orphan_ratio": orphan_ratio,
        "active_orphan_ratio": active_orphan_ratio,
        "orphan_cluster_count": len(orphan_clusters),
        "broken_entity_chain_count": len(broken_chains),
        "isolated_frontier_count": len(isolated_frontiers),
        "governance_gap_count": len(governance_gaps),
        "bidirectional_density": bidir_density,
        "safety": {
            "links_created": False,
            "notes_moved": False,
            "notes_deleted": False,
            "vault_mutated": False,
            "runtime_modified": False,
            "trading_modified": False,
            "autonomous_repair": False,
        },
    }

    # orphan_clusters.json
    orphan_out: dict[str, Any] = {
        "generated_at": ts,
        "orphan_count": raw_orphan_count,
        "active_orphan_count": active_orphan_count,
        "isolated_orphan_count": isolated_orphan_count,
        "orphan_ratio": orphan_ratio,
        "active_orphan_ratio": active_orphan_ratio,
        "cluster_count": len(orphan_clusters),
        "clusters": orphan_clusters,
        "all_orphans": orphan_notes[:MAX_ORPHANS_IN_REPORT],
        "advisory": "Orphan notes have no links to/from any scanned note. Advisory only.",
    }

    # entity_chain_report.json
    entity_chain_out: dict[str, Any] = {
        "generated_at": ts,
        "entity_count": len(entity_stems),
        "broken_count": len(broken_chains),
        "broken_chains": broken_chains,
        "advisory": "Broken entity chains have no inlinks from research folders. Advisory only.",
    }

    # governance_link_gaps.json
    gov_out: dict[str, Any] = {
        "generated_at": ts,
        "gap_count": len(governance_gaps),
        "gaps": governance_gaps,
        "advisory": "Governance gaps: synthesis notes missing DM-* or ENTITY_* links. Advisory only.",
    }

    (out_dir / "graph_repair_status.json").write_text(
        json.dumps(status, indent=2, default=str), encoding="utf-8"
    )
    (out_dir / "orphan_clusters.json").write_text(
        json.dumps(orphan_out, indent=2, default=str), encoding="utf-8"
    )
    (out_dir / "entity_chain_report.json").write_text(
        json.dumps(entity_chain_out, indent=2, default=str), encoding="utf-8"
    )
    (out_dir / "governance_link_gaps.json").write_text(
        json.dumps(gov_out, indent=2, default=str), encoding="utf-8"
    )

    return status


def graph_repair_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only check from last saved graph_repair_status.json."""
    out_dir = output_dir or GRAPH_REPAIR_DIR
    path = out_dir / "graph_repair_status.json"
    if not path.exists():
        return {
            "status": "NOT_RUN",
            "graph_health": "UNKNOWN",
            "message": "Run --graph-repair-status to generate.",
        }
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {
            "status": "READY",
            "graph_health": data.get("graph_health", "UNKNOWN"),
            "generated_at": data.get("generated_at", ""),
            "total_scanned": data.get("total_scanned", 0),
            "orphan_count": data.get("orphan_count", 0),
            "raw_orphan_count": data.get("raw_orphan_count", data.get("orphan_count", 0)),
            "isolated_orphan_count": data.get("isolated_orphan_count", 0),
            "active_orphan_count": data.get("active_orphan_count", data.get("orphan_count", 0)),
            "orphan_ratio": data.get("orphan_ratio", 0.0),
            "active_orphan_ratio": data.get("active_orphan_ratio", data.get("orphan_ratio", 0.0)),
            "orphan_cluster_count": data.get("orphan_cluster_count", 0),
            "broken_entity_chain_count": data.get("broken_entity_chain_count", 0),
            "isolated_frontier_count": data.get("isolated_frontier_count", 0),
            "governance_gap_count": data.get("governance_gap_count", 0),
            "bidirectional_density": data.get("bidirectional_density", 0.0),
        }
    except (json.JSONDecodeError, OSError):
        return {"status": "ERROR", "graph_health": "UNKNOWN"}


def orphan_clusters_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only check from last saved orphan_clusters.json."""
    out_dir = output_dir or GRAPH_REPAIR_DIR
    path = out_dir / "orphan_clusters.json"
    if not path.exists():
        return {"status": "NOT_RUN", "cluster_count": 0}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {
            "status": "READY",
            "orphan_count": data.get("orphan_count", 0),
            "cluster_count": data.get("cluster_count", 0),
            "clusters": data.get("clusters", [])[:5],
            "generated_at": data.get("generated_at", ""),
        }
    except (json.JSONDecodeError, OSError):
        return {"status": "ERROR", "cluster_count": 0}
