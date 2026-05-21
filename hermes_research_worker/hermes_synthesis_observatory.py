"""Novel Synthesis Observatory — Phase 52A.

Reads every emergent synthesis/frontier from Phase 52 outputs and builds
per-frontier explainability records: source graph, reason chain, lineage,
matched entity/frontier/contradiction/pressure nodes, and confidence summary.

Authority: read-only over Phase 52 outputs. Advisory only.
No truth promotion. No trading. No replay execution. No protected repo scan.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import re
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT


OUTPUT_DIR = HERMES / "outputs" / "novel_synthesis_observatory"
SYNTHESIS_OUTPUT_DIR = HERMES / "outputs" / "novel_synthesis"

SYNTHESIS_CANDIDATES_FILE = SYNTHESIS_OUTPUT_DIR / "latest_synthesis_candidates.json"
SYNTHESIS_GRAPH_FILE = SYNTHESIS_OUTPUT_DIR / "synthesis_graph.json"
EMERGENT_FRONTIERS_FILE = SYNTHESIS_OUTPUT_DIR / "emergent_frontiers.json"

SOURCE_TYPE_LABELS: dict[str, str] = {
    "discovery_candidate": "Discovery",
    "bridge_synthesis": "Bridge Synthesis",
    "frontier": "Frontier",
    "contradiction": "Contradiction",
    "pressure_note": "Pressure Note",
    "entity": "Entity",
}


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
        "autonomous_browsing_enabled": False,
        "autonomous_trading_enabled": False,
        "autonomous_replay_execution_enabled": False,
        "autonomous_truth_mutation_enabled": False,
        "secrets_exposed": False,
        "replay_trading_runtime_executed": False,
    }


def _read_json(path: Path) -> Any:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, indent=2, sort_keys=True, default=str),
        encoding="utf-8",
    )


def _hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def _clean_title(title: str) -> str:
    return re.sub(r"[_]+", " ", title).strip()


# ---------------------------------------------------------------------------
# Explanation builders
# ---------------------------------------------------------------------------

def _group_sources_by_type(
    contributing_sources: list[dict[str, Any]],
) -> dict[str, list[dict[str, Any]]]:
    """Group contributing sources by source_type."""
    grouped: dict[str, list[dict[str, Any]]] = {}
    for src in contributing_sources:
        stype = src.get("source_type", "unknown")
        grouped.setdefault(stype, []).append(src)
    return grouped


def _build_reason_summary(synthesis: dict[str, Any]) -> str:
    """Build a human-readable reason summary for why this synthesis is interesting."""
    source_count = synthesis.get("source_count", 0)
    source_types = synthesis.get("source_types", [])
    shared_themes = synthesis.get("shared_themes", [])
    grouped = _group_sources_by_type(synthesis.get("contributing_sources", []))

    pressure_count = len(grouped.get("pressure_note", []))
    contradiction_count = len(grouped.get("contradiction", []))
    entity_count = len(grouped.get("entity", []))
    frontier_count = len(grouped.get("frontier", []))
    discovery_count = len(grouped.get("discovery_candidate", []))
    bridge_count = len(grouped.get("bridge_synthesis", []))

    parts: list[str] = []

    parts.append(
        f"{source_count} source type{'s' if source_count != 1 else ''} overlap "
        f"({', '.join(SOURCE_TYPE_LABELS.get(t, t) for t in source_types[:4])})"
    )

    if shared_themes:
        theme_str = ", ".join(shared_themes[:4])
        parts.append(f"Shared themes: {theme_str}")

    if pressure_count:
        parts.append(f"{pressure_count} pressure match{'es' if pressure_count != 1 else ''}")

    if contradiction_count:
        parts.append(f"{contradiction_count} contradiction overlap{'s' if contradiction_count != 1 else ''}")

    if entity_count:
        parts.append(f"{entity_count} canonical entity reference{'s' if entity_count != 1 else ''}")

    if frontier_count:
        parts.append(f"{frontier_count} existing frontier reference{'s' if frontier_count != 1 else ''}")

    if discovery_count + bridge_count:
        parts.append(
            f"{discovery_count + bridge_count} external discovery signal{'s' if (discovery_count + bridge_count) != 1 else ''}"
        )

    return " | ".join(parts)


def _build_lineage_chain(synthesis: dict[str, Any]) -> list[dict[str, Any]]:
    """Build a step-by-step lineage chain from sources through to emergent frontier."""
    grouped = _group_sources_by_type(synthesis.get("contributing_sources", []))
    chain: list[dict[str, Any]] = []

    # Step 1: External signals (discovery + bridge)
    external_items = grouped.get("discovery_candidate", []) + grouped.get("bridge_synthesis", [])
    if external_items:
        chain.append({
            "step": 1,
            "layer": "external_signal_ingestion",
            "label": "External Research Signals",
            "items": [
                {
                    "source_type": s["source_type"],
                    "title": _clean_title(s.get("title", "")),
                    "priority": s.get("priority", "P1"),
                }
                for s in external_items
            ],
            "item_count": len(external_items),
        })

    # Step 2: Cognition index signals (entities, frontiers, contradictions, pressure)
    cognition_types = ["entity", "frontier", "contradiction", "pressure_note"]
    cognition_items: list[dict[str, Any]] = []
    for ctype in cognition_types:
        cognition_items.extend(grouped.get(ctype, []))
    if cognition_items:
        chain.append({
            "step": len(chain) + 1,
            "layer": "cognition_index_overlap",
            "label": "Cognition Index Matches",
            "items": [
                {
                    "source_type": s["source_type"],
                    "title": _clean_title(s.get("title", "")),
                }
                for s in cognition_items
            ],
            "item_count": len(cognition_items),
        })

    # Step 3: Multi-source merge
    chain.append({
        "step": len(chain) + 1,
        "layer": "multi_source_merge",
        "label": "Multi-Source Merge",
        "shared_themes": synthesis.get("shared_themes", []),
        "source_count": synthesis.get("source_count", 0),
        "synthesis_id": synthesis.get("synthesis_id", ""),
    })

    # Step 4: Emergent synthesis
    chain.append({
        "step": len(chain) + 1,
        "layer": "emergent_synthesis",
        "label": "Emergent Synthesis (DRAFT)",
        "synthesis_id": synthesis.get("synthesis_id", ""),
        "title": synthesis.get("title", ""),
        "hypothesis": synthesis.get("hypothesis", ""),
        "status": "DRAFT",
        "truth_status": "unverified",
        "confidence": synthesis.get("confidence", "weak_signal"),
    })

    # Step 5: Frontier (DRAFT) — only if this synthesis was promoted to frontier
    chain.append({
        "step": len(chain) + 1,
        "layer": "emergent_frontier",
        "label": "Emergent Frontier (DRAFT)",
        "status": "DRAFT",
        "truth_status": "unverified",
        "confidence": synthesis.get("confidence", "weak_signal"),
        "operator_review": "required",
        "note": "Operator review required before any action",
    })

    return chain


def _build_display_summary(synthesis: dict[str, Any]) -> dict[str, Any]:
    """Build a dashboard-friendly display block: Frontier -> Source Graph -> Reason Chain -> Confidence."""
    grouped = _group_sources_by_type(synthesis.get("contributing_sources", []))
    shared_themes = synthesis.get("shared_themes", [])

    source_graph: list[str] = []
    for stype in ["discovery_candidate", "bridge_synthesis", "entity", "frontier", "contradiction", "pressure_note"]:
        for src in grouped.get(stype, []):
            label = SOURCE_TYPE_LABELS.get(stype, stype)
            source_graph.append(f"{label}: {_clean_title(src.get('title', ''))[:60]}")

    pressure_count = len(grouped.get("pressure_note", []))
    contradiction_count = len(grouped.get("contradiction", []))

    reason_chain: list[str] = [
        f"{synthesis.get('source_count', 0)} source type overlaps",
    ]
    if shared_themes:
        reason_chain.append(f"Shared themes: {', '.join(shared_themes[:3])}")
    if pressure_count:
        reason_chain.append(f"{pressure_count} pressure match{'es' if pressure_count != 1 else ''}")
    if contradiction_count:
        reason_chain.append(f"{contradiction_count} contradiction overlap{'s' if contradiction_count != 1 else ''}")
    reason_chain.append("Operator review required before action")

    return {
        "frontier": synthesis.get("title", ""),
        "source_graph": source_graph,
        "reason_chain": reason_chain,
        "confidence": synthesis.get("confidence", "weak_signal"),
    }


def _build_frontier_explanation(synthesis: dict[str, Any]) -> dict[str, Any]:
    """Build a complete per-frontier explanation record."""
    grouped = _group_sources_by_type(synthesis.get("contributing_sources", []))
    reason_summary = _build_reason_summary(synthesis)
    lineage_chain = _build_lineage_chain(synthesis)
    display = _build_display_summary(synthesis)

    return {
        "synthesis_id": synthesis.get("synthesis_id", ""),
        "frontier_title": synthesis.get("title", ""),
        "hypothesis": synthesis.get("hypothesis", ""),
        "source_nodes": synthesis.get("contributing_sources", []),
        "source_count": synthesis.get("source_count", 0),
        "source_types": synthesis.get("source_types", []),
        "matched_entities": [
            {"title": _clean_title(s.get("title", "")), "path": s.get("path", "")}
            for s in grouped.get("entity", [])
        ],
        "matched_frontiers": [
            {"title": _clean_title(s.get("title", "")), "path": s.get("path", "")}
            for s in grouped.get("frontier", [])
        ],
        "matched_contradictions": [
            {"title": _clean_title(s.get("title", "")), "path": s.get("path", "")}
            for s in grouped.get("contradiction", [])
        ],
        "pressure_matches": [
            {"title": _clean_title(s.get("title", "")), "path": s.get("path", "")}
            for s in grouped.get("pressure_note", [])
        ],
        "shared_themes": synthesis.get("shared_themes", []),
        "reason_summary": reason_summary,
        "lineage_chain": lineage_chain,
        "display": display,
        "confidence": synthesis.get("confidence", "weak_signal"),
        "truth_status": synthesis.get("truth_status", "unverified"),
        "operator_review": synthesis.get("operator_review", "required"),
        "no_truth_promotion": True,
        "status": "DRAFT",
        "generated_at": _now_iso(),
    }


# ---------------------------------------------------------------------------
# Reason graph builder
# ---------------------------------------------------------------------------

def _build_frontier_reason_graph(
    explanations: list[dict[str, Any]],
) -> dict[str, Any]:
    """Build a visualisable reason graph across all frontier explanations.

    Nodes: synthesis, source items, theme nodes.
    Edges: source -> theme -> synthesis.
    """
    nodes: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []
    seen_node_ids: set[str] = set()

    def _add_node(node_id: str, node_type: str, label: str, **extra: Any) -> None:
        if node_id not in seen_node_ids:
            nodes.append({"id": node_id, "type": node_type, "label": label, **extra})
            seen_node_ids.add(node_id)

    def _add_edge(from_id: str, to_id: str, relation: str, **extra: Any) -> None:
        edges.append({"from": from_id, "to": to_id, "relation": relation, **extra})

    for exp in explanations:
        synth_id = exp.get("synthesis_id", "")
        _add_node(
            synth_id,
            "synthesis",
            exp.get("frontier_title", synth_id),
            source_count=exp.get("source_count", 0),
            status="DRAFT",
        )

        # Theme nodes
        for theme in exp.get("shared_themes", []):
            theme_id = f"THEME-{_hash(theme)}"
            _add_node(theme_id, "theme", theme)
            _add_edge(theme_id, synth_id, "contributes_to", weight=1)

        # Source nodes
        for src in exp.get("source_nodes", []):
            src_path = src.get("path", src.get("title", ""))
            src_id = f"{src['source_type']}-{_hash(src_path)}"
            src_label = SOURCE_TYPE_LABELS.get(src["source_type"], src["source_type"])
            _add_node(
                src_id,
                src["source_type"],
                f"{src_label}: {_clean_title(src.get('title', ''))[:50]}",
                priority=src.get("priority", "P1"),
            )
            _add_edge(src_id, synth_id, "merges_into", shared_themes=exp.get("shared_themes", [])[:3])

        # Lineage edges (chain steps)
        prev_step_id: str | None = None
        for step in exp.get("lineage_chain", []):
            step_id = f"STEP-{synth_id}-{step['step']}"
            _add_node(step_id, "lineage_step", step.get("label", ""), layer=step.get("layer", ""))
            if prev_step_id:
                _add_edge(prev_step_id, step_id, "leads_to")
            prev_step_id = step_id

    return {
        "generated_at": _now_iso(),
        "node_count": len(nodes),
        "edge_count": len(edges),
        "synthesis_node_count": sum(1 for n in nodes if n["type"] == "synthesis"),
        "theme_node_count": sum(1 for n in nodes if n["type"] == "theme"),
        "source_node_count": sum(1 for n in nodes if n["type"] not in ("synthesis", "theme", "lineage_step")),
        "nodes": nodes,
        "edges": edges,
        "safety": _safety(),
    }


# ---------------------------------------------------------------------------
# Lineage builder
# ---------------------------------------------------------------------------

def _build_synthesis_lineage(
    synthesis_candidates: list[dict[str, Any]],
    explanations: list[dict[str, Any]],
) -> dict[str, Any]:
    """Build a synthesis lineage index: maps synthesis_id -> full lineage chain."""
    exp_by_id = {e["synthesis_id"]: e for e in explanations}
    lineage_entries: list[dict[str, Any]] = []

    for synth in synthesis_candidates:
        sid = synth.get("synthesis_id", "")
        exp = exp_by_id.get(sid, {})
        lineage_entries.append({
            "synthesis_id": sid,
            "title": synth.get("title", ""),
            "source_count": synth.get("source_count", 0),
            "source_types": synth.get("source_types", []),
            "shared_themes": synth.get("shared_themes", []),
            "lineage_chain": exp.get("lineage_chain", []),
            "reason_summary": exp.get("reason_summary", ""),
            "status": "DRAFT",
            "confidence": synth.get("confidence", "weak_signal"),
            "truth_status": synth.get("truth_status", "unverified"),
            "operator_review": synth.get("operator_review", "required"),
        })

    return {
        "generated_at": _now_iso(),
        "synthesis_count": len(lineage_entries),
        "lineage_entries": lineage_entries,
        "governance": {
            "truth_status": "unverified",
            "confidence": "weak_signal",
            "operator_review": "required",
            "no_truth_promotion": True,
        },
        "safety": _safety(),
    }


# ---------------------------------------------------------------------------
# Telegram digest
# ---------------------------------------------------------------------------

def format_observatory_telegram_digest(
    explanations: list[dict[str, Any]],
    top_n: int = 3,
) -> str:
    """Format observatory results as a Telegram digest card."""
    lines: list[str] = [
        "Frontier Observatory",
        "-" * 16,
        f"Frontiers explained: {len(explanations)}",
        "",
    ]

    for exp in explanations[:top_n]:
        title = exp.get("frontier_title", "Unknown Frontier")
        # Shorten title
        short_title = title.replace("Novel Synthesis: ", "").replace("_", " ").title()[:60]
        lines.append(f"Frontier: {short_title}")
        lines.append("")

        # Sources
        source_nodes = exp.get("source_nodes", [])
        if source_nodes:
            lines.append("Sources:")
            shown = set()
            for src in source_nodes[:5]:
                clean = _clean_title(src.get("title", ""))[:50]
                if clean not in shown:
                    lines.append(f"  {clean}")
                    shown.add(clean)
        lines.append("")

        # Reason
        reason_summary = exp.get("reason_summary", "")
        if reason_summary:
            lines.append("Reason:")
            for part in reason_summary.split(" | ")[:3]:
                lines.append(f"  {part}")
        lines.append("")

        lines.append("Operator review required")
        if exp is not explanations[min(top_n, len(explanations)) - 1]:
            lines.append("-" * 12)
        lines.append("")

    lines.extend([
        "Advisory only - No trading - No replay execution",
        "truth_status: unverified - confidence: weak_signal",
    ])
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def observatory_status(
    *,
    output_dir: Path = OUTPUT_DIR,
) -> dict[str, Any]:
    """Check observatory output status. Reads Phase 52 outputs. No writes to synthesis."""
    output_dir.mkdir(parents=True, exist_ok=True)

    synthesis_data = _read_json(SYNTHESIS_CANDIDATES_FILE)
    existing_explanations = _read_json(output_dir / "frontier_explanations.json")
    existing_graph = _read_json(output_dir / "frontier_reason_graph.json")
    existing_lineage = _read_json(output_dir / "synthesis_lineage.json")

    synthesis_count = (
        len(synthesis_data.get("synthesis_candidates", []))
        if isinstance(synthesis_data, dict)
        else 0
    )
    explanation_count = (
        len(existing_explanations.get("explanations", []))
        if isinstance(existing_explanations, dict)
        else 0
    )

    payload: dict[str, Any] = {
        "status": "READY",
        "generated_at": _now_iso(),
        "synthesis_candidates_available": synthesis_count,
        "explanations_built": explanation_count,
        "reason_graph_nodes": (
            existing_graph.get("node_count", 0)
            if isinstance(existing_graph, dict)
            else 0
        ),
        "lineage_entries": (
            existing_lineage.get("synthesis_count", 0)
            if isinstance(existing_lineage, dict)
            else 0
        ),
        "source_files": {
            "synthesis_candidates": str(SYNTHESIS_CANDIDATES_FILE),
            "synthesis_graph": str(SYNTHESIS_GRAPH_FILE),
            "emergent_frontiers": str(EMERGENT_FRONTIERS_FILE),
        },
        "output_dir": str(output_dir),
        "governance": {
            "truth_status": "unverified",
            "confidence": "weak_signal",
            "operator_review": "required",
            "no_truth_promotion": True,
        },
        "safety": _safety(),
    }
    _write_json(output_dir / "explanation_status.json", payload)
    return payload


def build_frontier_explanations(
    *,
    output_dir: Path = OUTPUT_DIR,
    max_explanations: int | None = None,
) -> dict[str, Any]:
    """Read Phase 52 synthesis candidates and build per-frontier explainability records.

    For every synthesis: extracts source_nodes, matched entities/frontiers/
    contradictions/pressure, builds reason_summary, lineage_chain, and
    a dashboard display block.

    Args:
        output_dir: Directory for observatory JSON outputs.
        max_explanations: Cap on explanations to process (None = all).

    Returns:
        Summary dict with explanation counts and safety confirmation.
    """
    output_dir.mkdir(parents=True, exist_ok=True)

    synthesis_data = _read_json(SYNTHESIS_CANDIDATES_FILE)
    if not isinstance(synthesis_data, dict):
        synthesis_data = {}

    synthesis_candidates: list[dict[str, Any]] = synthesis_data.get("synthesis_candidates", [])
    if max_explanations is not None:
        synthesis_candidates = synthesis_candidates[:max_explanations]

    # Build per-frontier explanations
    explanations: list[dict[str, Any]] = []
    for synth in synthesis_candidates:
        explanation = _build_frontier_explanation(synth)
        explanations.append(explanation)

    # Write frontier_explanations.json
    explanations_payload: dict[str, Any] = {
        "generated_at": _now_iso(),
        "explanation_count": len(explanations),
        "explanations": explanations,
        "governance": {
            "truth_status": "unverified",
            "confidence": "weak_signal",
            "operator_review": "required",
            "no_truth_promotion": True,
        },
        "safety": _safety(),
    }
    _write_json(output_dir / "frontier_explanations.json", explanations_payload)

    # Build and write reason graph
    reason_graph = _build_frontier_reason_graph(explanations)
    _write_json(output_dir / "frontier_reason_graph.json", reason_graph)

    # Build and write synthesis lineage
    lineage = _build_synthesis_lineage(synthesis_candidates, explanations)
    _write_json(output_dir / "synthesis_lineage.json", lineage)

    # Write status
    status_payload: dict[str, Any] = {
        "status": "COMPLETE",
        "generated_at": _now_iso(),
        "explanation_count": len(explanations),
        "reason_graph_nodes": reason_graph["node_count"],
        "reason_graph_edges": reason_graph["edge_count"],
        "lineage_entries": lineage["synthesis_count"],
        "safety": _safety(),
    }
    _write_json(output_dir / "explanation_status.json", status_payload)

    return {
        "generated_at": _now_iso(),
        "explanation_count": len(explanations),
        "reason_graph_nodes": reason_graph["node_count"],
        "reason_graph_edges": reason_graph["edge_count"],
        "lineage_entries": lineage["synthesis_count"],
        "top_explanations": explanations[:3],
        "governance": {
            "truth_status": "unverified",
            "confidence": "weak_signal",
            "operator_review": "required",
            "no_truth_promotion": True,
        },
        "safety": _safety(),
    }
