"""
decision_memory_graph.py — Phase 58C: Decision Memory Graph + Synthesis Integration.

Offline-only. No runtime integration. No trading. No replay.
No truth promotion. No autonomous governance mutation.

Loads decision records from decision_capture_map.json, extracts typed wikilinks
from each vault note, and builds graph edges:
  Decision -> Frontier
  Decision -> Proposal
  Decision -> Quant Reasoning
  Decision -> Novel Synthesis
  Decision -> Source Note

Writes 5 JSON outputs and DECISION_GRAPH_INDEX.md.
Provides load_decision_advisory_context() as advisory-only read for
synthesis/reasoning layers (never promotes truth, never auto-changes state).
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

DECISION_MEMORY_DIR = OBSIDIAN_VAULT / "57_DECISION_MEMORY"
OUTPUT_DIR = HERMES / "outputs" / "decision_memory"

# ---------------------------------------------------------------------------
# State classification
# ---------------------------------------------------------------------------

STATE_CLASSIFICATION: dict[str, str] = {
    "DRAFT":        "weak_signal",
    "PROPOSED":     "pending_review",
    "UNDER_REVIEW": "active_attention",
    "ACCEPTED":     "durable_decision",
    "REJECTED":     "rejected_path",
    "INVALIDATED":  "invalidated_reasoning",
    "ARCHIVED":     "inactive_memory",
}

STATES_NEEDING_ATTENTION = frozenset({"PROPOSED", "UNDER_REVIEW"})


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _now_iso() -> str:
    return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def _safety() -> dict[str, bool]:
    return {
        "runtime_behavior_changed": False,
        "trading_runtime_modified": False,
        "replay_logic_modified": False,
        "runtime_repo_modified": False,
        "protected_runtime_repo_scanned": False,
        "truth_promoted": False,
        "accepted_decisions_promote_truth": False,
        "rejected_paths_auto_suppressed": False,
        "autonomous_governance_mutation": False,
        "secrets_exposed": False,
    }


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, indent=2, sort_keys=True, default=str),
        encoding="utf-8",
    )


def _load_capture_map(output_dir: Path) -> dict[str, Any]:
    path = output_dir / "decision_capture_map.json"
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def _read_note(note_path: str) -> str:
    path = Path(note_path)
    if not path.exists():
        return ""
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _extract_wikilinks(text: str) -> list[str]:
    """Extract all [[Target]] or [[Target|Alias]] link targets."""
    return re.findall(r"\[\[([^\[\]|#]+?)(?:[|#][^\]]+)?\]\]", text)


def _classify_link(link: str) -> str:
    """Classify a wikilink target into a typed graph edge category."""
    lu = link.upper()
    if "FRONTIER_" in lu:
        return "frontier"
    if lu.startswith("GEN-") or "18_COGNITION_PROPOSALS" in lu:
        return "proposal"
    if lu.startswith("QR-") or "56_QUANT_REASONING" in lu or lu.startswith("QUANT_REASONING"):
        return "reasoning"
    if any(x in lu for x in ("52_NOVEL_SYNTHESIS", "NOVEL-", "53_EMERGENT_FRONTIERS", "EMERGENT-")):
        return "synthesis"
    return "source_note"


# ---------------------------------------------------------------------------
# Per-record edge extractor
# ---------------------------------------------------------------------------

def _build_edges_for_entry(entry: dict[str, Any]) -> dict[str, Any]:
    """Read a decision note and extract typed wikilinks into graph edge lists."""
    decision_id = entry.get("decision_id", "")
    state = entry.get("state", "DRAFT")
    title = entry.get("title", "")
    note_path = entry.get("note_path", "")
    phase = entry.get("phase", "")

    text = _read_note(note_path)
    wikilinks = _extract_wikilinks(text)

    frontier_links: set[str] = set()
    proposal_links: set[str] = set()
    reasoning_links: set[str] = set()
    synthesis_links: set[str] = set()
    source_links: set[str] = set()

    for link in wikilinks:
        kind = _classify_link(link)
        if kind == "frontier":
            frontier_links.add(link)
        elif kind == "proposal":
            proposal_links.add(link)
        elif kind == "reasoning":
            reasoning_links.add(link)
        elif kind == "synthesis":
            synthesis_links.add(link)
        else:
            source_links.add(link)

    total = len(frontier_links) + len(proposal_links) + len(reasoning_links) + len(synthesis_links) + len(source_links)

    return {
        "decision_id": decision_id,
        "title": title,
        "state": state,
        "state_classification": STATE_CLASSIFICATION.get(state, "unknown"),
        "phase": phase,
        "note_path": note_path,
        "frontier_links": sorted(frontier_links),
        "proposal_links": sorted(proposal_links),
        "reasoning_links": sorted(reasoning_links),
        "synthesis_links": sorted(synthesis_links),
        "source_links": sorted(source_links),
        "total_links": total,
    }


# ---------------------------------------------------------------------------
# Graph builders
# ---------------------------------------------------------------------------

def _build_full_graph(entries: list[dict[str, Any]]) -> dict[str, Any]:
    nodes: list[dict[str, Any]] = []
    frontier_index: dict[str, list[dict[str, str]]] = defaultdict(list)
    reasoning_index: dict[str, list[dict[str, str]]] = defaultdict(list)
    synthesis_index: dict[str, list[dict[str, str]]] = defaultdict(list)
    proposal_index: dict[str, list[dict[str, str]]] = defaultdict(list)
    state_counts: dict[str, int] = defaultdict(int)
    linked_count = 0
    orphan_count = 0

    for entry in entries:
        node = _build_edges_for_entry(entry)
        nodes.append(node)
        state_counts[node["state"]] += 1
        ref = {"decision_id": node["decision_id"], "state": node["state"], "title": node["title"]}
        if node["total_links"] > 0:
            linked_count += 1
        else:
            orphan_count += 1
        for f in node["frontier_links"]:
            frontier_index[f].append(ref)
        for r in node["reasoning_links"]:
            reasoning_index[r].append(ref)
        for s in node["synthesis_links"]:
            synthesis_index[s].append(ref)
        for p in node["proposal_links"]:
            proposal_index[p].append(ref)

    top_frontier = max(frontier_index, key=lambda f: len(frontier_index[f])) if frontier_index else ""

    return {
        "generated_at": _now_iso(),
        "total_records": len(nodes),
        "linked_records": linked_count,
        "orphan_records": orphan_count,
        "state_counts": dict(state_counts),
        "linked_frontier_count": len(frontier_index),
        "linked_reasoning_count": len(reasoning_index),
        "linked_synthesis_count": len(synthesis_index),
        "linked_proposal_count": len(proposal_index),
        "top_linked_frontier": top_frontier,
        "nodes": nodes,
        "advisory_note": (
            "ACCEPTED decisions are advisory context only. "
            "They do not promote truth, suppress rejected paths, or authorize trading."
        ),
        "safety": _safety(),
    }


def _build_frontier_links_index(nodes: list[dict[str, Any]]) -> dict[str, Any]:
    index: dict[str, list[dict[str, str]]] = defaultdict(list)
    for node in nodes:
        ref = {"decision_id": node["decision_id"], "state": node["state"], "title": node["title"]}
        for f in node["frontier_links"]:
            index[f].append(ref)
    sorted_index = dict(sorted(index.items(), key=lambda x: -len(x[1])))
    return {
        "generated_at": _now_iso(),
        "linked_frontier_count": len(sorted_index),
        "frontiers": {
            f: {"reference_count": len(refs), "decisions": refs}
            for f, refs in sorted_index.items()
        },
        "advisory_note": "Frontier links are advisory observability only.",
        "safety": _safety(),
    }


def _build_reasoning_links_index(nodes: list[dict[str, Any]]) -> dict[str, Any]:
    index: dict[str, list[dict[str, str]]] = defaultdict(list)
    for node in nodes:
        ref = {"decision_id": node["decision_id"], "state": node["state"], "title": node["title"]}
        for r in node["reasoning_links"]:
            index[r].append(ref)
    return {
        "generated_at": _now_iso(),
        "linked_reasoning_count": len(index),
        "reasoning_chains": {
            r: {"reference_count": len(refs), "decisions": refs}
            for r, refs in sorted(index.items())
        },
        "advisory_note": (
            "Reasoning links are advisory context only. No truth promotion."
        ),
        "safety": _safety(),
    }


def _build_synthesis_links_index(nodes: list[dict[str, Any]]) -> dict[str, Any]:
    index: dict[str, list[dict[str, str]]] = defaultdict(list)
    for node in nodes:
        ref = {"decision_id": node["decision_id"], "state": node["state"], "title": node["title"]}
        for s in node["synthesis_links"]:
            index[s].append(ref)
    return {
        "generated_at": _now_iso(),
        "linked_synthesis_count": len(index),
        "synthesis_notes": {
            s: {"reference_count": len(refs), "decisions": refs}
            for s, refs in sorted(index.items())
        },
        "advisory_note": (
            "Synthesis links are advisory context only. "
            "Accepted decisions do not authorize synthesis promotion. "
            "Rejected paths are not automatically suppressed."
        ),
        "safety": _safety(),
    }


def _write_graph_index(
    graph: dict[str, Any],
    frontier_links: dict[str, Any],
    vault_dir: Path | None = None,
) -> str:
    """Write DECISION_GRAPH_INDEX.md to vault (or vault_dir override for tests)."""
    target_dir = vault_dir or DECISION_MEMORY_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    index_path = target_dir / "DECISION_GRAPH_INDEX.md"

    ts = graph.get("generated_at", _now_iso())
    total = graph.get("total_records", 0)
    state_counts = graph.get("state_counts", {}) or {}

    top_frontiers = sorted(
        frontier_links.get("frontiers", {}).items(),
        key=lambda x: -x[1]["reference_count"],
    )[:5]

    lines = [
        "# Decision Graph Index",
        "",
        "phase: 58C",
        "scope: research_only",
        "authority: advisory_only",
        "",
        f"_Generated: {ts}_",
        "",
        "## Summary",
        "",
        f"- Total decision records: {total}",
        f"- Linked frontiers: {graph.get('linked_frontier_count', 0)}",
        f"- Linked reasoning chains: {graph.get('linked_reasoning_count', 0)}",
        f"- Linked synthesis notes: {graph.get('linked_synthesis_count', 0)}",
        f"- Linked proposals: {graph.get('linked_proposal_count', 0)}",
        "",
        "## State Breakdown",
        "",
        "| State | Count | Classification |",
        "|---|---|---|",
    ]
    for state in ("DRAFT", "PROPOSED", "UNDER_REVIEW", "ACCEPTED", "REJECTED", "INVALIDATED", "ARCHIVED"):
        count = state_counts.get(state, 0)
        cls = STATE_CLASSIFICATION.get(state, "unknown")
        lines.append(f"| {state} | {count} | {cls} |")

    lines += ["", "## Top Linked Frontiers", ""]
    if top_frontiers:
        for frontier, data in top_frontiers:
            lines.append(f"- [[{frontier}]] — {data['reference_count']} decision(s)")
    else:
        lines.append("- No frontier links found in current decision records.")

    lines += [
        "",
        "## Advisory Notes",
        "",
        "- ACCEPTED decisions are advisory context only.",
        "- No ACCEPTED decision promotes truth or authorizes trading.",
        "- REJECTED paths are not automatically suppressed — operator reviews required.",
        "- INVALIDATED decisions provide historical governance context.",
        "- All graph edges are read-only observability, not execution authority.",
        "",
        "## Synthesis / Reasoning Integration",
        "",
        "- `decision_synthesis_links.json` exposes which decisions reference synthesis notes.",
        "- `decision_reasoning_links.json` exposes which decisions reference reasoning chains.",
        "- These are advisory context only. Neither file changes synthesis or reasoning behavior.",
        "- Callers must NOT use decision state to suppress or promote synthesis candidates.",
        "",
        "## Safety",
        "",
        "- Runtime behavior changed: No",
        "- Trading runtime modified: No",
        "- Replay logic modified: No",
        "- Runtime repo modified: No",
        "- Truth promoted: No",
        "- Accepted decisions promote truth: No",
        "- Rejected paths auto-suppressed: No",
        "",
    ]

    index_path.write_text("\n".join(lines), encoding="utf-8")
    return str(index_path)


# ---------------------------------------------------------------------------
# Advisory context loader
# ---------------------------------------------------------------------------

def load_decision_advisory_context(output_dir: Path | None = None) -> dict[str, Any]:
    """Load advisory decision context for synthesis and reasoning layers.

    Provides accepted/rejected/invalidated decision summaries.
    Advisory only — callers must NOT use this to promote truth,
    suppress rejected paths, or auto-change proposal states.
    """
    out_dir = output_dir or OUTPUT_DIR
    capture_map = _load_capture_map(out_dir)

    accepted: list[dict[str, str]] = []
    rejected: list[dict[str, str]] = []
    invalidated: list[dict[str, str]] = []
    under_review: list[dict[str, str]] = []

    for entry in capture_map.values():
        state = entry.get("state", "DRAFT")
        ref = {
            "decision_id": entry.get("decision_id", ""),
            "title": entry.get("title", ""),
            "state": state,
            "phase": entry.get("phase", ""),
        }
        if state == "ACCEPTED":
            accepted.append(ref)
        elif state == "REJECTED":
            rejected.append(ref)
        elif state == "INVALIDATED":
            invalidated.append(ref)
        elif state == "UNDER_REVIEW":
            under_review.append(ref)

    needs_attention = len(under_review) + sum(
        1 for e in capture_map.values() if e.get("state") == "PROPOSED"
    )

    return {
        "advisory_context_loaded": True,
        "advisory_only": True,
        "truth_promoted": False,
        "rejected_paths_auto_suppressed": False,
        "proposal_states_auto_changed": False,
        "total_records": len(capture_map),
        "accepted_count": len(accepted),
        "rejected_count": len(rejected),
        "invalidated_count": len(invalidated),
        "under_review_count": len(under_review),
        "needs_operator_attention": needs_attention,
        "accepted_decisions": accepted,
        "rejected_decisions": rejected,
        "invalidated_decisions": invalidated,
        "under_review_decisions": under_review,
        "operator_guidance": (
            "Review UNDER_REVIEW decisions before promoting new synthesis. "
            "ACCEPTED decisions are context only — not truth. "
            "REJECTED paths may still be revisited with new evidence."
        ),
        "safety": _safety(),
    }


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def decision_graph_status(output_dir: Path | None = None) -> dict[str, Any]:
    """Check graph output status. Read-only, no build."""
    out_dir = output_dir or OUTPUT_DIR
    outputs = {
        "decision_graph": out_dir / "decision_graph.json",
        "decision_frontier_links": out_dir / "decision_frontier_links.json",
        "decision_reasoning_links": out_dir / "decision_reasoning_links.json",
        "decision_synthesis_links": out_dir / "decision_synthesis_links.json",
        "decision_graph_status": out_dir / "decision_graph_status.json",
    }
    capture_map = _load_capture_map(out_dir)
    state_counts: dict[str, int] = defaultdict(int)
    for entry in capture_map.values():
        state_counts[entry.get("state", "DRAFT")] += 1

    return {
        "status": "READY",
        "generated_at": _now_iso(),
        "output_dir": str(out_dir),
        "obsidian_index": str(DECISION_MEMORY_DIR / "DECISION_GRAPH_INDEX.md"),
        "capture_map_records": len(capture_map),
        "state_counts": dict(state_counts),
        "outputs": {
            name: {"exists": path.exists(), "path": str(path)}
            for name, path in outputs.items()
        },
        "safety": _safety(),
    }


def build_decision_graph(
    output_dir: Path | None = None,
    vault_dir: Path | None = None,
) -> dict[str, Any]:
    """Build full decision memory graph. Writes 5 JSON outputs + Obsidian index.

    Advisory only. No runtime. No trading. No truth promotion.
    No auto-state changes. No suppression of rejected paths.
    """
    out_dir = output_dir or OUTPUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    capture_map = _load_capture_map(out_dir)
    entries = list(capture_map.values())

    graph = _build_full_graph(entries)
    nodes = graph["nodes"]

    frontier_links = _build_frontier_links_index(nodes)
    reasoning_links = _build_reasoning_links_index(nodes)
    synthesis_links = _build_synthesis_links_index(nodes)

    _write_json(out_dir / "decision_graph.json", graph)
    _write_json(out_dir / "decision_frontier_links.json", frontier_links)
    _write_json(out_dir / "decision_reasoning_links.json", reasoning_links)
    _write_json(out_dir / "decision_synthesis_links.json", synthesis_links)

    ts = _now_iso()
    state_counts = graph.get("state_counts", {}) or {}
    result = {
        "generated_at": ts,
        "total_records": graph["total_records"],
        "linked_records": graph["linked_records"],
        "orphan_records": graph["orphan_records"],
        "state_counts": state_counts,
        "linked_frontier_count": graph["linked_frontier_count"],
        "linked_reasoning_count": graph["linked_reasoning_count"],
        "linked_synthesis_count": graph["linked_synthesis_count"],
        "linked_proposal_count": graph["linked_proposal_count"],
        "top_linked_frontier": graph["top_linked_frontier"],
        "needs_operator_attention": (
            state_counts.get("PROPOSED", 0) + state_counts.get("UNDER_REVIEW", 0)
        ),
        "accepted_count": state_counts.get("ACCEPTED", 0),
        "rejected_count": state_counts.get("REJECTED", 0),
        "invalidated_count": state_counts.get("INVALIDATED", 0),
        "output_dir": str(out_dir),
        "outputs": {
            "decision_graph": str(out_dir / "decision_graph.json"),
            "decision_frontier_links": str(out_dir / "decision_frontier_links.json"),
            "decision_reasoning_links": str(out_dir / "decision_reasoning_links.json"),
            "decision_synthesis_links": str(out_dir / "decision_synthesis_links.json"),
            "decision_graph_status": str(out_dir / "decision_graph_status.json"),
        },
        "safety": _safety(),
    }
    _write_json(out_dir / "decision_graph_status.json", result)

    obsidian_index_path = _write_graph_index(graph, frontier_links, vault_dir)
    result["obsidian_index"] = obsidian_index_path

    return result


if __name__ == "__main__":
    result = build_decision_graph()
    print(json.dumps(result, indent=2, default=str))
