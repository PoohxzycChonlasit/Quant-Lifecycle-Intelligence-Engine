"""Novel Synthesis Engine — Phase 52.

Generates emergent hypotheses from multi-source cognition overlap.

Discovery candidates + bridge syntheses + entity relationships + contradictions
+ frontiers + pressure notes → multi-source merge → novel synthesis →
emergent frontier (DRAFT only).

Authority: advisory only. No truth promotion. No trading. No replay.
Every synthesis output:
  truth_status: unverified
  confidence: weak_signal
  operator_review: required
  source_count: >= 2
  no_truth_promotion: true
  emergent_only: true
"""

from __future__ import annotations

import datetime
import hashlib
import json
import re
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT


OUTPUT_DIR = HERMES / "outputs" / "novel_synthesis"
COGNITION_INDEX_DIR = HERMES / "outputs" / "cognition_index"
WATCHLIST_OUTPUT_DIR = HERMES / "outputs" / "external_watchlist"
NOVEL_SYNTHESIS_OBSIDIAN_DIR = OBSIDIAN_VAULT / "52_NOVEL_SYNTHESIS"
EMERGENT_FRONTIERS_OBSIDIAN_DIR = OBSIDIAN_VAULT / "53_EMERGENT_FRONTIERS"
GENERATED_PROPOSAL_DIR = OBSIDIAN_VAULT / "18_COGNITION_PROPOSALS" / "generated"

MAX_FRONTIERS_PER_RUN = 3
MIN_SOURCE_COUNT = 2

STOPWORDS = {
    "and", "the", "for", "from", "with", "candidate", "discovery", "status",
    "draft", "truth", "trust", "source", "operator", "review", "required",
    "weak", "signal", "confidence", "provider", "query", "category",
    "bridge", "mock", "frontier", "entity", "contradiction", "pressure",
    "note", "based", "analysis", "market", "trading", "gen", "novel",
    "synthesis", "emergent", "cognition", "research", "data", "this",
    "that", "has", "was", "are", "not", "but", "its", "our",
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


def _read_json_list(path: Path) -> list:
    result = _read_json(path)
    if isinstance(result, list):
        return result
    return []


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, indent=2, sort_keys=True, default=str),
        encoding="utf-8",
    )


def _slug(text: str, limit: int = 80) -> str:
    slug = re.sub(r"[^A-Za-z0-9]+", "_", text.strip()).strip("_").upper()
    return slug[:limit] or "UNTITLED"


def _hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def _tokens(text: str) -> frozenset[str]:
    return frozenset(
        token
        for token in re.findall(r"[a-z0-9]+", text.lower())
        if len(token) > 2 and token not in STOPWORDS
    )


def _ensure_obsidian_dirs(vault_root: Path) -> dict[str, str]:
    novel_synthesis_dir = vault_root / "52_NOVEL_SYNTHESIS"
    emergent_frontiers_dir = vault_root / "53_EMERGENT_FRONTIERS"
    novel_synthesis_dir.mkdir(parents=True, exist_ok=True)
    emergent_frontiers_dir.mkdir(parents=True, exist_ok=True)
    return {
        "novel_synthesis_dir": str(novel_synthesis_dir),
        "emergent_frontiers_dir": str(emergent_frontiers_dir),
    }


# ---------------------------------------------------------------------------
# Source loaders — reads from existing JSON outputs only, no vault scan
# ---------------------------------------------------------------------------

class _SynthesisSource:
    __slots__ = ("source_type", "title", "path", "tokens", "priority", "category")

    def __init__(
        self,
        source_type: str,
        title: str,
        path: str,
        tokens: frozenset[str],
        priority: str = "P1",
        category: str = "unknown",
    ) -> None:
        self.source_type = source_type
        self.title = title
        self.path = path
        self.tokens = tokens
        self.priority = priority
        self.category = category

    def to_dict(self) -> dict[str, Any]:
        return {
            "source_type": self.source_type,
            "title": self.title,
            "path": self.path,
            "priority": self.priority,
            "category": self.category,
        }


def _load_discovery_candidates() -> list[_SynthesisSource]:
    data = _read_json(WATCHLIST_OUTPUT_DIR / "latest_discovery_candidates.json")
    if not isinstance(data, dict):
        return []
    sources = []
    for item in data.get("candidates", []):
        if not isinstance(item, dict):
            continue
        title = str(item.get("title", ""))
        token_text = title + " " + str(item.get("category", "")) + " " + str(item.get("query", ""))
        tokens = _tokens(token_text)
        if tokens:
            sources.append(_SynthesisSource(
                source_type="discovery_candidate",
                title=title,
                path=str(item.get("note_path", "")),
                tokens=tokens,
                priority=str(item.get("priority", "P1")),
                category=str(item.get("category", "unknown")),
            ))
    return sources


def _load_bridge_syntheses() -> list[_SynthesisSource]:
    data = _read_json(WATCHLIST_OUTPUT_DIR / "latest_discovery_bridge.json")
    if not isinstance(data, dict):
        return []
    sources = []
    for item in data.get("bridge_syntheses", []):
        if not isinstance(item, dict):
            continue
        title = str(item.get("title", ""))
        token_parts = [title]
        for entity in item.get("matched_entities", []):
            token_parts.append(str(entity).replace("ENTITY_", "").replace("_", " "))
        for frontier in item.get("matched_frontiers", []):
            token_parts.append(str(frontier).replace("FRONTIER_", "").replace("_", " "))
        tokens = _tokens(" ".join(token_parts))
        if tokens:
            sources.append(_SynthesisSource(
                source_type="bridge_synthesis",
                title=title,
                path=str(item.get("note_path", "")),
                tokens=tokens,
                priority=str(item.get("priority", "P1")),
                category="bridge",
            ))
    return sources


def _load_frontier_index_items(source_type: str, key: str) -> list[_SynthesisSource]:
    data = _read_json(COGNITION_INDEX_DIR / "frontier_candidate_index.json")
    if not isinstance(data, dict):
        return []
    sources = []
    for item in data.get(key, []):
        if not isinstance(item, dict):
            continue
        title = str(item.get("title", ""))
        token_text = title.replace("ENTITY_", " ").replace("FRONTIER_", " ").replace("_", " ")
        tokens = _tokens(token_text)
        if tokens:
            sources.append(_SynthesisSource(
                source_type=source_type,
                title=title,
                path=str(item.get("file_path", "")),
                tokens=tokens,
                priority="P1",
                category=source_type,
            ))
    return sources


def _load_all_sources() -> list[_SynthesisSource]:
    all_sources: list[_SynthesisSource] = []
    all_sources.extend(_load_discovery_candidates())
    all_sources.extend(_load_bridge_syntheses())
    all_sources.extend(_load_frontier_index_items("frontier", "frontiers"))
    all_sources.extend(_load_frontier_index_items("contradiction", "contradictions"))
    all_sources.extend(_load_frontier_index_items("pressure_note", "pressure_notes"))
    all_sources.extend(_load_frontier_index_items("entity", "canonical_entities"))
    return all_sources


# ---------------------------------------------------------------------------
# Multi-source merge algorithm
# ---------------------------------------------------------------------------

def _multi_source_merge(all_sources: list[_SynthesisSource]) -> list[dict[str, Any]]:
    """Find thematic overlaps across different source types.

    Requires source_count >= 2 (items from at least 2 different source types
    share a common theme token). Returns DRAFT synthesis candidates ranked by
    source diversity and theme coverage.
    """
    if not all_sources:
        return []

    # Build token → list-of-sources index
    token_index: dict[str, list[_SynthesisSource]] = {}
    for src in all_sources:
        for tok in src.tokens:
            token_index.setdefault(tok, []).append(src)

    # Identify tokens that appear across >=2 source types (cross-stream signals)
    cross_stream_tokens: set[str] = set()
    for tok, srcs in token_index.items():
        if len({s.source_type for s in srcs}) >= MIN_SOURCE_COUNT:
            cross_stream_tokens.add(tok)

    if not cross_stream_tokens:
        return []

    # For each anchor source that has cross-stream tokens, cluster with peers
    seen_keys: set[str] = set()
    candidates: list[dict[str, Any]] = []

    for anchor in all_sources:
        qualifying = anchor.tokens & cross_stream_tokens
        if not qualifying:
            continue

        # Collect best peer from each other source type sharing qualifying tokens
        peer_by_type: dict[str, _SynthesisSource] = {}
        for tok in qualifying:
            for peer in token_index[tok]:
                stype = peer.source_type
                if stype == anchor.source_type:
                    continue
                shared_with_anchor = len(peer.tokens & qualifying)
                if stype not in peer_by_type:
                    peer_by_type[stype] = peer
                else:
                    if shared_with_anchor > len(peer_by_type[stype].tokens & qualifying):
                        peer_by_type[stype] = peer

        if not peer_by_type:
            continue

        cluster: list[_SynthesisSource] = [anchor] + list(peer_by_type.values())
        source_type_set = {s.source_type for s in cluster}
        if len(source_type_set) < MIN_SOURCE_COUNT:
            continue

        # Shared themes across the whole cluster
        shared = qualifying
        for s in cluster[1:]:
            shared = shared & (s.tokens | qualifying)
        shared_themes = sorted(shared)[:5]
        if not shared_themes:
            shared_themes = sorted(qualifying)[:3]

        synth_key = _hash("|".join(sorted(shared_themes) + sorted(source_type_set)))
        if synth_key in seen_keys:
            continue
        seen_keys.add(synth_key)

        synthesis = _build_synthesis_record(cluster, shared_themes, synth_key)
        candidates.append(synthesis)

    # Rank by source diversity then theme count
    candidates.sort(
        key=lambda s: (s["source_count"], len(s["shared_themes"])),
        reverse=True,
    )
    return candidates


def _build_synthesis_record(
    cluster: list[_SynthesisSource],
    shared_themes: list[str],
    synth_key: str,
) -> dict[str, Any]:
    """Build a synthesis record from a cluster of overlapping sources."""
    synthesis_id = f"SYNTHESIS-{synth_key}"

    # Per-source distinctive themes for hypothesis text
    per_source_labels: list[str] = []
    for src in cluster[:3]:
        distinctive = sorted(src.tokens - set(shared_themes))[:2]
        label = distinctive[0].replace("_", " ") if distinctive else src.source_type.replace("_", " ")
        per_source_labels.append(label.strip())

    theme_label = " + ".join(t.replace("_", " ") for t in shared_themes[:3])

    if len(per_source_labels) >= 2:
        source_combo = " + ".join(per_source_labels[:3])
        hypothesis = f"{source_combo} -> {theme_label} frontier"
    else:
        hypothesis = f"{theme_label} -> emergent frontier"

    title = f"Novel Synthesis: {_slug(theme_label, 60)}"

    return {
        "synthesis_id": synthesis_id,
        "title": title,
        "hypothesis": hypothesis,
        "shared_themes": shared_themes,
        "source_count": len({s.source_type for s in cluster}),
        "source_types": sorted({s.source_type for s in cluster}),
        "contributing_sources": [s.to_dict() for s in cluster],
        "truth_status": "unverified",
        "confidence": "weak_signal",
        "operator_review": "required",
        "no_truth_promotion": True,
        "emergent_only": True,
        "status": "DRAFT",
        "generated_at": _now_iso(),
    }


# ---------------------------------------------------------------------------
# Graph builder
# ---------------------------------------------------------------------------

def _build_synthesis_graph(
    all_sources: list[_SynthesisSource],
    synthesis_candidates: list[dict[str, Any]],
) -> dict[str, Any]:
    """Build a synthesis graph showing source → synthesis edges."""
    nodes: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []
    seen_node_ids: set[str] = set()

    for synth in synthesis_candidates:
        synth_node_id = synth["synthesis_id"]
        if synth_node_id not in seen_node_ids:
            nodes.append({
                "id": synth_node_id,
                "type": "synthesis",
                "title": synth["title"],
                "status": "DRAFT",
                "source_count": synth["source_count"],
            })
            seen_node_ids.add(synth_node_id)

        for src in synth.get("contributing_sources", []):
            src_id = _hash(src.get("path", src.get("title", "")))
            src_node_id = f"{src['source_type']}-{src_id}"
            if src_node_id not in seen_node_ids:
                nodes.append({
                    "id": src_node_id,
                    "type": src["source_type"],
                    "title": src["title"],
                })
                seen_node_ids.add(src_node_id)
            edges.append({
                "from": src_node_id,
                "to": synth_node_id,
                "shared_themes": synth.get("shared_themes", []),
            })

    return {
        "generated_at": _now_iso(),
        "node_count": len(nodes),
        "edge_count": len(edges),
        "synthesis_node_count": sum(1 for n in nodes if n["type"] == "synthesis"),
        "nodes": nodes,
        "edges": edges,
        "safety": _safety(),
    }


# ---------------------------------------------------------------------------
# Note writers
# ---------------------------------------------------------------------------

def _load_registry(output_dir: Path) -> set[str]:
    data = _read_json(output_dir / "synthesis_registry.json")
    return set(data.get("synthesis_ids", []))


def _save_registry(output_dir: Path, synthesis_ids: set[str]) -> None:
    _write_json(output_dir / "synthesis_registry.json", {
        "generated_at": _now_iso(),
        "synthesis_ids": sorted(synthesis_ids),
        "count": len(synthesis_ids),
    })


def _write_synthesis_note(synthesis_dir: Path, synthesis: dict[str, Any]) -> str:
    """Write a synthesis note to 52_NOVEL_SYNTHESIS/."""
    theme = "_".join(t.upper() for t in synthesis["shared_themes"][:3])
    synth_hash = _hash(synthesis["synthesis_id"])
    filename = f"NOVEL-SYNTH-{_slug(theme, 55)}-{synth_hash}.md"
    note_path = synthesis_dir / filename
    synthesis_dir.mkdir(parents=True, exist_ok=True)

    lines = [
        f"# {synthesis['title']}",
        "",
        f"synthesis_id: {synthesis['synthesis_id']}",
        f"status: {synthesis['status']}",
        f"truth_status: {synthesis['truth_status']}",
        f"confidence: {synthesis['confidence']}",
        f"operator_review: {synthesis['operator_review']}",
        f"source_count: {synthesis['source_count']}",
        f"source_types: {', '.join(synthesis['source_types'])}",
        f"no_truth_promotion: {synthesis['no_truth_promotion']}",
        f"emergent_only: {synthesis['emergent_only']}",
        f"generated_at: {synthesis['generated_at']}",
        "",
        "## Emergent Hypothesis",
        "",
        synthesis["hypothesis"],
        "",
        "## Shared Themes",
        "",
        *[f"- {t}" for t in synthesis["shared_themes"]],
        "",
        "## Contributing Sources",
        "",
        *[
            f"- [{s['source_type']}] {s['title']}"
            for s in synthesis.get("contributing_sources", [])
        ],
        "",
        "## Synthesis Rationale",
        "",
        (
            "Independent cognition streams from "
            + ", ".join(synthesis["source_types"])
            + " converge on shared themes: "
            + ", ".join(synthesis["shared_themes"][:3])
            + ". This convergence may indicate an emergent pattern."
        ),
        "",
        "## Prohibited Actions",
        "",
        "- No autonomous trading",
        "- No autonomous replay execution",
        "- No fact promotion from this note",
        "- Advisory only · No trading · No replay execution",
        "",
    ]
    note_path.write_text("\n".join(lines), encoding="utf-8")
    return str(note_path)


def _write_frontier_note(frontier_dir: Path, synthesis: dict[str, Any]) -> dict[str, Any]:
    """Write a DRAFT emergent frontier note to 53_EMERGENT_FRONTIERS/."""
    theme = "_".join(t.upper() for t in synthesis["shared_themes"][:3])
    synth_hash = _hash(synthesis["synthesis_id"])
    filename = f"EMERGENT-FRONTIER-{_slug(theme, 55)}-{synth_hash}.md"
    note_path = frontier_dir / filename
    frontier_dir.mkdir(parents=True, exist_ok=True)

    lines = [
        f"# Emergent Frontier: {synthesis['title']}",
        "",
        f"status: {synthesis['status']}",
        f"truth_status: {synthesis['truth_status']}",
        f"confidence: {synthesis['confidence']}",
        f"operator_review: {synthesis['operator_review']}",
        f"source_count: {synthesis['source_count']}",
        f"synthesis_id: {synthesis['synthesis_id']}",
        f"no_truth_promotion: {synthesis['no_truth_promotion']}",
        f"emergent_only: {synthesis['emergent_only']}",
        f"generated_at: {synthesis['generated_at']}",
        "",
        "## Emergent Hypothesis",
        "",
        synthesis["hypothesis"],
        "",
        "## Shared Themes",
        "",
        *[f"- {t}" for t in synthesis["shared_themes"]],
        "",
        "## Contributing Sources",
        "",
        *[
            f"- [{s['source_type']}] {s['title']}"
            for s in synthesis.get("contributing_sources", [])
        ],
        "",
        "## Why It Might Matter",
        "",
        (
            "Multiple independent cognition sources from different research streams "
            "converge on shared themes: "
            + ", ".join(synthesis["shared_themes"][:3])
            + ". This convergence may signal an emergent pattern worth investigating. "
            "Operator review required before any action."
        ),
        "",
        "## Prohibited Actions",
        "",
        "- No autonomous trading",
        "- No autonomous replay execution",
        "- No autonomous truth promotion",
        "- No fact creation from this note",
        "- Operator review required for any action",
        "",
        "## Safety",
        "",
        "- truth_status: unverified",
        "- confidence: weak_signal",
        "- status: DRAFT",
        "- no_truth_promotion: true",
        "- operator_review: required",
        "",
    ]
    note_path.write_text("\n".join(lines), encoding="utf-8")

    return {
        "title": synthesis["title"],
        "note_path": str(note_path),
        "synthesis_id": synthesis["synthesis_id"],
        "status": "DRAFT",
        "truth_status": "unverified",
        "confidence": "weak_signal",
    }


def _write_synthesis_proposal(
    proposal_dir: Path,
    synthesis: dict[str, Any],
) -> dict[str, Any]:
    """Write a DRAFT synthesis proposal to 18_COGNITION_PROPOSALS/generated/."""
    theme = "_".join(t.upper() for t in synthesis["shared_themes"][:3])
    synth_hash = _hash(synthesis["synthesis_id"])
    filename = f"GEN-SYNTHESIS-{_slug(theme, 55)}-{synth_hash}.md"
    note_path = proposal_dir / filename
    proposal_dir.mkdir(parents=True, exist_ok=True)

    lines = [
        f"# Synthesis Proposal: {synthesis['title']}",
        "",
        f"status: {synthesis['status']}",
        f"truth_status: {synthesis['truth_status']}",
        f"confidence: {synthesis['confidence']}",
        f"operator_review: {synthesis['operator_review']}",
        f"synthesis_id: {synthesis['synthesis_id']}",
        f"source_count: {synthesis['source_count']}",
        f"generated_at: {synthesis['generated_at']}",
        "",
        "## Emergent Hypothesis",
        "",
        synthesis["hypothesis"],
        "",
        "## Source Streams",
        "",
        *[
            f"- [{s['source_type']}] {s['title']}"
            for s in synthesis.get("contributing_sources", [])
        ],
        "",
        "## Shared Themes",
        "",
        *[f"- {t}" for t in synthesis["shared_themes"]],
        "",
        "## Research Direction",
        "",
        (
            "Investigate whether the convergence of these signals implies a testable "
            "market microstructure hypothesis. No trading authority granted by this note."
        ),
        "",
        "## Prohibited Actions",
        "",
        "- No autonomous trading",
        "- No autonomous replay execution",
        "- No fact promotion from this proposal",
        "- Advisory only · No trading · No replay execution",
        "",
    ]
    note_path.write_text("\n".join(lines), encoding="utf-8")

    return {
        "title": synthesis["title"],
        "note_path": str(note_path),
        "synthesis_id": synthesis["synthesis_id"],
        "status": "DRAFT",
    }


# ---------------------------------------------------------------------------
# Telegram digest
# ---------------------------------------------------------------------------

def format_synthesis_telegram_digest(result: dict[str, Any]) -> str:
    """Format novel synthesis result as a Telegram digest card."""
    lines = [
        "Novel Synthesis",
        "-" * 16,
        f"Sources merged: {result.get('total_sources_merged', 0)}",
        f"Emergent frontiers: {result.get('frontier_count', 0)}",
        f"Proposals: {result.get('proposal_count', 0)}",
        "",
    ]

    top = result.get("top_syntheses", [])
    if top:
        lines.append("Top syntheses:")
        for synth in top[:3]:
            themes = synth.get("shared_themes", [])
            hypothesis = synth.get("hypothesis", "")
            theme_str = " + ".join(themes[:2]) if themes else "unknown themes"
            lines.append(f"* {theme_str}")
            if hypothesis:
                arrow = hypothesis.split("->")[-1].strip() if "->" in hypothesis else hypothesis[:60]
                lines.append(f"  -> {arrow[:70]}")
        lines.append("")

    lines += [
        "Operator review required",
        "Advisory only - No trading - No replay execution",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def novel_synthesis_status(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
) -> dict[str, Any]:
    """Check novel synthesis engine structure and output status."""
    dirs = _ensure_obsidian_dirs(vault_root)
    output_dir.mkdir(parents=True, exist_ok=True)

    novel_synthesis_dir = vault_root / "52_NOVEL_SYNTHESIS"
    emergent_frontiers_dir = vault_root / "53_EMERGENT_FRONTIERS"

    synthesis_candidates = _read_json(output_dir / "latest_synthesis_candidates.json")
    emergent_frontiers = _read_json(output_dir / "emergent_frontiers.json")
    synthesis_graph = _read_json(output_dir / "synthesis_graph.json")
    registry = _load_registry(output_dir)

    novel_synthesis_notes = list(novel_synthesis_dir.glob("*.md")) if novel_synthesis_dir.exists() else []
    emergent_frontier_notes = list(emergent_frontiers_dir.glob("*.md")) if emergent_frontiers_dir.exists() else []

    payload: dict[str, Any] = {
        "status": "READY",
        "generated_at": _now_iso(),
        "novel_synthesis_dir": dirs["novel_synthesis_dir"],
        "emergent_frontiers_dir": dirs["emergent_frontiers_dir"],
        "output_dir": str(output_dir),
        "novel_synthesis_note_count": len(novel_synthesis_notes),
        "emergent_frontier_note_count": len(emergent_frontier_notes),
        "latest_synthesis_count": len(
            synthesis_candidates.get("synthesis_candidates", [])
            if isinstance(synthesis_candidates, dict) else []
        ),
        "latest_frontier_count": len(
            emergent_frontiers.get("frontiers_created", [])
            if isinstance(emergent_frontiers, dict) else []
        ),
        "synthesis_graph_node_count": len(
            synthesis_graph.get("nodes", [])
            if isinstance(synthesis_graph, dict) else []
        ),
        "registry_size": len(registry),
        "governance": {
            "truth_status": "unverified",
            "confidence": "weak_signal",
            "operator_review": "required",
            "min_source_count": MIN_SOURCE_COUNT,
            "max_frontiers_per_run": MAX_FRONTIERS_PER_RUN,
            "no_truth_promotion": True,
            "emergent_only": True,
            "duplicate_prevention": True,
        },
        "safety": _safety(),
    }
    _write_json(output_dir / "synthesis_status.json", payload)
    return payload


def build_novel_synthesis(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
    create_frontiers: bool = False,
    create_proposals: bool = False,
) -> dict[str, Any]:
    """Run the full multi-source novel synthesis pipeline.

    Loads cognition sources, finds thematic overlaps across source types,
    generates emergent synthesis hypotheses. All outputs are DRAFT/unverified.

    Args:
        vault_root: Obsidian vault root.
        output_dir: Directory for JSON outputs.
        create_frontiers: If True, write DRAFT frontier notes (max 3).
        create_proposals: If True, write DRAFT proposal notes (max 3).

    Returns:
        Summary dict with synthesis counts and safety confirmation.
    """
    _ensure_obsidian_dirs(vault_root)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Load and merge sources
    all_sources = _load_all_sources()
    total_sources_loaded = len(all_sources)
    source_type_counts: dict[str, int] = {}
    for s in all_sources:
        source_type_counts[s.source_type] = source_type_counts.get(s.source_type, 0) + 1

    synthesis_candidates = _multi_source_merge(all_sources)

    # Write synthesis candidates
    candidates_payload: dict[str, Any] = {
        "generated_at": _now_iso(),
        "total_sources_merged": total_sources_loaded,
        "source_type_counts": source_type_counts,
        "synthesis_count": len(synthesis_candidates),
        "synthesis_candidates": synthesis_candidates,
        "governance": {
            "truth_status": "unverified",
            "confidence": "weak_signal",
            "operator_review": "required",
            "min_source_count": MIN_SOURCE_COUNT,
            "no_truth_promotion": True,
            "emergent_only": True,
        },
        "safety": _safety(),
    }
    _write_json(output_dir / "latest_synthesis_candidates.json", candidates_payload)

    # Build and write synthesis graph
    graph = _build_synthesis_graph(all_sources, synthesis_candidates)
    _write_json(output_dir / "synthesis_graph.json", graph)

    # Load registry for duplicate prevention
    registry = _load_registry(output_dir)

    # Deduplicate candidates against registry
    new_candidates = [
        s for s in synthesis_candidates
        if s["synthesis_id"] not in registry
    ]
    duplicates_skipped = len(synthesis_candidates) - len(new_candidates)

    # Create DRAFT frontier notes (max 3, new only)
    frontiers_created: list[dict[str, Any]] = []
    if create_frontiers and new_candidates:
        frontier_dir = vault_root / "53_EMERGENT_FRONTIERS"
        synthesis_dir = vault_root / "52_NOVEL_SYNTHESIS"
        for synth in new_candidates[:MAX_FRONTIERS_PER_RUN]:
            frontier_result = _write_frontier_note(frontier_dir, synth)
            _write_synthesis_note(synthesis_dir, synth)
            frontiers_created.append(frontier_result)
            registry.add(synth["synthesis_id"])
        _save_registry(output_dir, registry)

    # Create DRAFT proposals (max 3, new only, requires create_proposals flag)
    proposals_created: list[dict[str, Any]] = []
    if create_proposals and new_candidates:
        proposal_dir = GENERATED_PROPOSAL_DIR
        for synth in new_candidates[:MAX_FRONTIERS_PER_RUN]:
            proposal_result = _write_synthesis_proposal(proposal_dir, synth)
            proposals_created.append(proposal_result)

    # Write emergent frontiers output
    frontiers_payload: dict[str, Any] = {
        "generated_at": _now_iso(),
        "frontiers_created": frontiers_created,
        "frontier_count": len(frontiers_created),
        "max_frontiers_per_run": MAX_FRONTIERS_PER_RUN,
        "duplicate_prevention": True,
        "duplicates_skipped": duplicates_skipped,
        "governance": {
            "status": "DRAFT",
            "truth_status": "unverified",
            "confidence": "weak_signal",
            "operator_review": "required",
        },
        "safety": _safety(),
    }
    _write_json(output_dir / "emergent_frontiers.json", frontiers_payload)

    result: dict[str, Any] = {
        "generated_at": _now_iso(),
        "total_sources_merged": total_sources_loaded,
        "source_type_counts": source_type_counts,
        "synthesis_count": len(synthesis_candidates),
        "new_synthesis_count": len(new_candidates),
        "duplicates_skipped": duplicates_skipped,
        "frontier_count": len(frontiers_created),
        "proposal_count": len(proposals_created),
        "top_syntheses": synthesis_candidates[:3],
        "frontiers_created": frontiers_created,
        "proposals_created": proposals_created,
        "governance": {
            "truth_status": "unverified",
            "confidence": "weak_signal",
            "operator_review": "required",
            "no_truth_promotion": True,
            "emergent_only": True,
            "duplicate_prevention": True,
        },
        "safety": _safety(),
    }
    _write_json(output_dir / "synthesis_status.json", {
        "status": "COMPLETE",
        "generated_at": result["generated_at"],
        "synthesis_count": result["synthesis_count"],
        "frontier_count": result["frontier_count"],
        "proposal_count": result["proposal_count"],
        "duplicates_skipped": duplicates_skipped,
        "safety": _safety(),
    })
    return result
