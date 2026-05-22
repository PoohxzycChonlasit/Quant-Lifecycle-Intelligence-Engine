"""Phase 53B: Graph Visual Taxonomy — color groups, filter presets, and cluster counts.

Generates JSON outputs for Obsidian Graph View configuration:
  graph_groups.json           — semantic color group definitions
  graph_color_mapping.json    — color hex values per group
  graph_filter_presets.json   — named filter preset configurations

Also counts notes in each group from the current vault.

Safety:
  - Read-only vault scan (only counts files, no modification).
  - Writes only to outputs/graph_intelligence/.
  - No runtime modification. No truth promotion.
"""

from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT


OUTPUT_DIR = HERMES / "outputs" / "graph_intelligence"
TAXONOMY_OBSIDIAN_DIR = OBSIDIAN_VAULT / "54_GRAPH_VISUAL_TAXONOMY"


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


def _count_notes(vault: Path, paths: list[str]) -> int:
    total = 0
    for rel in paths:
        folder = vault / rel
        if folder.exists():
            total += len(list(folder.rglob("*.md")))
    return total


# ---------------------------------------------------------------------------
# Group definitions
# ---------------------------------------------------------------------------

_GROUPS: list[dict[str, Any]] = [
    {
        "id": "novel_synthesis",
        "label": "Novel Synthesis",
        "emoji": "🟣",
        "color": "#a855f7",
        "color_name": "purple-500",
        "paths": ["52_NOVEL_SYNTHESIS"],
        "show_by_default": True,
        "purpose": "Emergent synthesis notes. Multi-source cognition convergence. High-level patterns.",
        "hide_in_presets": [],
    },
    {
        "id": "emergent_frontiers",
        "label": "Emergent Frontiers",
        "emoji": "🔴",
        "color": "#ef4444",
        "color_name": "red-500",
        "paths": ["53_EMERGENT_FRONTIERS"],
        "show_by_default": True,
        "purpose": "Future research frontiers. Weak-signal frontier candidates. Proposal pressure.",
        "hide_in_presets": [],
    },
    {
        "id": "proposals",
        "label": "Proposals",
        "emoji": "🟠",
        "color": "#f97316",
        "color_name": "orange-500",
        "paths": ["18_COGNITION_PROPOSALS"],
        "show_by_default": True,
        "purpose": "Draft proposals awaiting operator review. No auto-approval.",
        "hide_in_presets": ["MARKET_MICROSTRUCTURE", "EXTERNAL_RESEARCH"],
    },
    {
        "id": "lifecycle_replay",
        "label": "Lifecycle / Replay",
        "emoji": "🟡",
        "color": "#eab308",
        "color_name": "yellow-500",
        "paths": [
            "04_REPLAY",
            "05_LIFECYCLE",
            "15_REPLAY_COGNITION",
            "40_LONG_HORIZON_CONTINUITY",
        ],
        "path_keywords": ["LIFECYCLE", "REPLAY", "CONTINUITY", "OBSERVABILITY"],
        "show_by_default": True,
        "purpose": "Core quant cognition. Lifecycle phase tracking. Replay quality. Observability.",
        "hide_in_presets": ["EXTERNAL_RESEARCH"],
    },
    {
        "id": "external_research",
        "label": "External Research",
        "emoji": "🟢",
        "color": "#22c55e",
        "color_name": "green-500",
        "paths": ["50_EXTERNAL_RESEARCH"],
        "show_by_default": True,
        "purpose": "External learning: YouTube, GitHub, X/Twitter, blogs, papers, market archetypes.",
        "hide_in_presets": [],
    },
    {
        "id": "microstructure",
        "label": "Microstructure / Inventory",
        "emoji": "🔵",
        "color": "#06b6d4",
        "color_name": "cyan-500",
        "paths": ["06_MICROSTRUCTURE"],
        "path_keywords": ["INVENTORY", "GLFT", "STOIKOV", "QUEUE", "MICROSTRUCTURE"],
        "show_by_default": True,
        "purpose": "Execution research. Inventory management. Quote pricing. Queue fill dynamics.",
        "hide_in_presets": ["REPLAY_INTELLIGENCE", "EXTERNAL_RESEARCH"],
    },
    {
        "id": "machine_artifacts",
        "label": "Machine Artifacts",
        "emoji": "⚫",
        "color": "#6b7280",
        "color_name": "gray-500",
        "paths": [
            "50_EXTERNAL_RESEARCH/INGESTION_QUEUE/bridge_syntheses",
            "50_EXTERNAL_RESEARCH/INGESTION_QUEUE/discovery_candidates",
            "50_EXTERNAL_RESEARCH/INGESTION_QUEUE/manual_intake",
        ],
        "show_by_default": False,
        "purpose": "Generated intermediate artifacts. High volume. Noisy in global graph. Hide by default.",
        "hide_in_presets": ["GLOBAL_COGNITION", "REPLAY_INTELLIGENCE", "MARKET_MICROSTRUCTURE"],
    },
    {
        "id": "canonical_entities",
        "label": "Canonical Entities",
        "emoji": "🔵",
        "color": "#3b82f6",
        "color_name": "blue-500",
        "paths": ["17_CANONICAL_ENTITIES"],
        "show_by_default": True,
        "purpose": "Canonical knowledge anchors. Entity definitions. Graph hubs.",
        "hide_in_presets": [],
    },
    {
        "id": "contradictions",
        "label": "Contradictions / Pressure",
        "emoji": "🔴",
        "color": "#b91c1c",
        "color_name": "red-800",
        "paths": ["12_CONTRADICTIONS", "19_FRONTIER_PRESSURE"],
        "show_by_default": True,
        "purpose": "Research tension zones. Contradiction tracking. Frontier pressure notes.",
        "hide_in_presets": ["EXTERNAL_RESEARCH"],
    },
    {
        "id": "facts_hypotheses",
        "label": "Facts / Hypotheses",
        "emoji": "🩵",
        "color": "#14b8a6",
        "color_name": "teal-500",
        "paths": ["01_FACTS", "02_HYPOTHESES"],
        "show_by_default": True,
        "purpose": "Verified knowledge and working theories. Core research state.",
        "hide_in_presets": ["EXTERNAL_RESEARCH"],
    },
]


# ---------------------------------------------------------------------------
# Filter preset definitions
# ---------------------------------------------------------------------------

_PRESETS: list[dict[str, Any]] = [
    {
        "id": "GLOBAL_COGNITION",
        "label": "Global Cognition",
        "description": "Full research graph with machine artifacts hidden. Default daily view.",
        "show_groups": [
            "novel_synthesis", "emergent_frontiers", "proposals", "lifecycle_replay",
            "external_research", "microstructure", "canonical_entities",
            "contradictions", "facts_hypotheses",
        ],
        "hide_groups": ["machine_artifacts"],
        "depth": 4,
        "obsidian_filter": (
            "-path:bridge_syntheses -path:discovery_candidates -path:manual_intake"
        ),
        "recommended_root": None,
    },
    {
        "id": "REPLAY_INTELLIGENCE",
        "label": "Replay Intelligence",
        "description": "Focus on lifecycle, replay continuity, and observability research.",
        "show_groups": [
            "lifecycle_replay", "canonical_entities", "contradictions",
            "novel_synthesis", "emergent_frontiers",
        ],
        "hide_groups": ["machine_artifacts", "external_research", "microstructure", "proposals"],
        "depth": 3,
        "obsidian_filter": (
            "path:04_REPLAY OR path:05_LIFECYCLE OR path:15_REPLAY_COGNITION "
            "OR path:40_LONG_HORIZON_CONTINUITY OR path:17_CANONICAL_ENTITIES "
            "OR path:12_CONTRADICTIONS OR path:52_NOVEL_SYNTHESIS OR path:53_EMERGENT_FRONTIERS"
        ),
        "recommended_root": "[[ENTITY_REPLAY_STARVATION]]",
    },
    {
        "id": "MARKET_MICROSTRUCTURE",
        "label": "Market Microstructure",
        "description": "Focus on inventory, queue dynamics, execution, and market-making research.",
        "show_groups": [
            "microstructure", "canonical_entities", "external_research",
            "novel_synthesis",
        ],
        "hide_groups": ["machine_artifacts", "lifecycle_replay", "proposals", "contradictions"],
        "depth": 3,
        "obsidian_filter": (
            "path:06_MICROSTRUCTURE OR path:17_CANONICAL_ENTITIES "
            "OR path:50_EXTERNAL_RESEARCH/GITHUB OR path:50_EXTERNAL_RESEARCH/PAPERS "
            "OR path:52_NOVEL_SYNTHESIS"
        ),
        "recommended_root": "[[ENTITY_EV_BLINDNESS]]",
    },
    {
        "id": "EXTERNAL_RESEARCH",
        "label": "External Research",
        "description": "View external knowledge ingestion pipeline and outputs.",
        "show_groups": [
            "external_research", "machine_artifacts", "novel_synthesis",
        ],
        "hide_groups": [
            "lifecycle_replay", "microstructure", "proposals",
            "facts_hypotheses", "contradictions",
        ],
        "depth": 2,
        "obsidian_filter": (
            "path:50_EXTERNAL_RESEARCH OR path:52_NOVEL_SYNTHESIS OR path:53_EMERGENT_FRONTIERS"
        ),
        "recommended_root": None,
    },
]


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def build_graph_visual_taxonomy() -> dict[str, Any]:
    """Build graph color groups, mapping, and filter presets. Write JSON outputs.

    Returns:
        Summary dict with group counts, colors, and preset definitions.
    """
    # Count notes per group
    groups_with_counts: list[dict[str, Any]] = []
    total_artifact_notes = 0

    for group in _GROUPS:
        count = _count_notes(OBSIDIAN_VAULT, group["paths"])
        entry = {
            **{k: v for k, v in group.items() if k != "paths"},
            "paths": group["paths"],
            "note_count": count,
        }
        groups_with_counts.append(entry)
        if group["id"] == "machine_artifacts":
            total_artifact_notes = count

    # graph_groups.json — full group definitions with counts
    _write_json(
        OUTPUT_DIR / "graph_groups.json",
        {
            "generated_at": _now_iso(),
            "total_groups": len(groups_with_counts),
            "groups": groups_with_counts,
            "safety": _safety(),
        },
    )

    # graph_color_mapping.json — just id → color for quick lookup
    color_mapping = {g["id"]: g["color"] for g in groups_with_counts}
    label_mapping = {g["id"]: {"label": g["label"], "color": g["color"], "emoji": g["emoji"]} for g in groups_with_counts}
    _write_json(
        OUTPUT_DIR / "graph_color_mapping.json",
        {
            "generated_at": _now_iso(),
            "color_by_id": color_mapping,
            "groups": label_mapping,
            "safety": _safety(),
        },
    )

    # graph_filter_presets.json — named presets
    _write_json(
        OUTPUT_DIR / "graph_filter_presets.json",
        {
            "generated_at": _now_iso(),
            "total_presets": len(_PRESETS),
            "presets": _PRESETS,
            "safety": _safety(),
        },
    )

    # Summary payload
    payload = {
        "generated_at": _now_iso(),
        "total_groups": len(groups_with_counts),
        "total_presets": len(_PRESETS),
        "hidden_artifact_notes": total_artifact_notes,
        "group_summary": [
            {
                "id": g["id"],
                "label": g["label"],
                "color": g["color"],
                "note_count": g["note_count"],
                "show_by_default": g["show_by_default"],
            }
            for g in groups_with_counts
        ],
        "preset_ids": [p["id"] for p in _PRESETS],
        "recommended_local_graph_roots": [
            p["recommended_root"]
            for p in _PRESETS
            if p.get("recommended_root")
        ],
        "outputs": {
            "graph_groups": str(OUTPUT_DIR / "graph_groups.json"),
            "graph_color_mapping": str(OUTPUT_DIR / "graph_color_mapping.json"),
            "graph_filter_presets": str(OUTPUT_DIR / "graph_filter_presets.json"),
        },
        "obsidian_taxonomy_dir": str(TAXONOMY_OBSIDIAN_DIR),
        "safety": _safety(),
    }

    return payload


def graph_visual_taxonomy_status() -> dict[str, Any]:
    """Check status of taxonomy outputs without modifying anything."""
    outputs = [
        OUTPUT_DIR / "graph_groups.json",
        OUTPUT_DIR / "graph_color_mapping.json",
        OUTPUT_DIR / "graph_filter_presets.json",
    ]
    return {
        "status": "READY",
        "generated_at": _now_iso(),
        "outputs": {
            path.name: {"exists": path.exists(), "path": str(path)}
            for path in outputs
        },
        "taxonomy_dir": str(TAXONOMY_OBSIDIAN_DIR),
        "safety": _safety(),
    }
