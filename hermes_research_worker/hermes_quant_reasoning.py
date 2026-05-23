"""Quant Reasoning Layer - Phase 56.

Links formula -> concept -> replay -> lifecycle -> frontier -> novel synthesis.

Authority: advisory only. No truth promotion. No trading. No replay execution.
Reads only bounded Obsidian source folders and writes Phase 56 reasoning outputs.
"""

from __future__ import annotations

import datetime
import json
import re
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT


OUTPUT_DIR = HERMES / "outputs" / "quant_reasoning"
GRAPH_OUTPUT_DIR = HERMES / "outputs" / "graph_intelligence"
QUANT_REASONING_OBSIDIAN_DIR = OBSIDIAN_VAULT / "56_QUANT_REASONING_LAYER"

SOURCE_FOLDERS = (
    "55_QUANT_LEARNING_OS",
    "04_REPLAY",
    "05_LIFECYCLE",
    "52_NOVEL_SYNTHESIS",
    "53_EMERGENT_FRONTIERS",
    "53_GRAPH_INTELLIGENCE",
)


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _governance() -> dict[str, Any]:
    return {
        "truth_status": "unverified",
        "confidence": "educational",
        "operator_review": "required",
        "advisory_only": True,
        "no_trading": True,
        "no_replay_execution": True,
    }


def _safety() -> dict[str, bool]:
    return {
        "runtime_behavior_changed": False,
        "trading_runtime_modified": False,
        "replay_logic_modified": False,
        "runtime_repo_modified": False,
        "protected_runtime_repo_scanned": False,
        "replay_trading_runtime_executed": False,
        "truth_promoted": False,
        "files_deleted": False,
        "secrets_touched": False,
    }


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, indent=2, sort_keys=True, default=str),
        encoding="utf-8",
    )


def _read_json(path: Path) -> Any:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def _slug(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", text.strip()).strip("_").upper() or "UNTITLED"


def _source_manifest(vault_root: Path) -> dict[str, Any]:
    folders: dict[str, dict[str, Any]] = {}
    total_files = 0
    for folder in SOURCE_FOLDERS:
        folder_path = vault_root / folder
        files = sorted(folder_path.rglob("*.md")) if folder_path.exists() else []
        total_files += len(files)
        folders[folder] = {
            "exists": folder_path.exists(),
            "path": str(folder_path),
            "markdown_files": len(files),
        }
    return {
        "source_scope": list(SOURCE_FOLDERS),
        "total_markdown_files": total_files,
        "folders": folders,
        "protected_runtime_repo_scanned": False,
    }


def _ensure_dirs(vault_root: Path, output_dir: Path, graph_output_dir: Path) -> dict[str, str]:
    reasoning_dir = vault_root / "56_QUANT_REASONING_LAYER"
    reasoning_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)
    graph_output_dir.mkdir(parents=True, exist_ok=True)
    return {
        "quant_reasoning_dir": str(reasoning_dir),
        "output_dir": str(output_dir),
        "graph_output_dir": str(graph_output_dir),
    }


def _reasoning_chains(vault_root: Path) -> list[dict[str, Any]]:
    synthesis_link = _first_note_link(
        vault_root / "52_NOVEL_SYNTHESIS",
        "NOVEL-*.md",
        "Novel Synthesis",
    )
    emergent_link = _first_note_link(
        vault_root / "53_EMERGENT_FRONTIERS",
        "EMERGENT-*.md",
        "Emergent Frontier",
    )

    return [
        {
            "chain_id": "QR-AVELLANEDA-STOIKOV-INVENTORY-SKEW",
            "formula": "Avellaneda Stoikov",
            "formula_link": "[[55_QUANT_LEARNING_OS/11_FORMULAS/avellaneda_stoikov|Avellaneda Stoikov]]",
            "concept": "Inventory Skew",
            "concept_link": "[[55_QUANT_LEARNING_OS/02_INVENTORY_MODELS/inventory_skew|Inventory Skew]]",
            "replay_link": "Replay Starvation",
            "replay_wikilink": "[[55_QUANT_LEARNING_OS/03_REPLAY_INTELLIGENCE/replay_starvation|Replay Starvation]]",
            "lifecycle_link": "Timing Pressure",
            "lifecycle_wikilink": "[[05_LIFECYCLE/LIFECYCLE_INTELLIGENCE|Timing Pressure]]",
            "frontier_link": "Lifecycle Timing",
            "frontier_wikilink": "[[FRONTIER_LIFECYCLE_TIMING|Lifecycle Timing]]",
            "novel_synthesis_link": synthesis_link or emergent_link,
            "why_it_matters": (
                "Inventory imbalance may contribute to replay starvation pressure when "
                "skewed quoting changes which candidates survive into lifecycle review."
            ),
            "open_questions": [
                "Which inventory skew thresholds precede replay starvation in offline evidence?",
                "Can lifecycle timing pressure be measured without changing runtime behavior?",
            ],
            "cluster": "inventory_lifecycle",
        },
        {
            "chain_id": "QR-MICROPRICE-ORDER-BOOK-IMBALANCE",
            "formula": "Microprice",
            "formula_link": "[[55_QUANT_LEARNING_OS/11_FORMULAS/microprice|Microprice]]",
            "concept": "Order Book Imbalance",
            "concept_link": "[[55_QUANT_LEARNING_OS/01_MARKET_MICROSTRUCTURE/order_book_imbalance|Order Book Imbalance]]",
            "replay_link": "Fill Quality",
            "replay_wikilink": "[[55_QUANT_LEARNING_OS/07_EXECUTION/fill_quality|Fill Quality]]",
            "lifecycle_link": "Execution Timing",
            "lifecycle_wikilink": "[[05_LIFECYCLE/LIFECYCLE_INTELLIGENCE|Execution Timing]]",
            "frontier_link": "Execution Timing Frontier",
            "frontier_wikilink": "[[FRONTIER_EXECUTION_TIMING|Execution Timing Frontier]]",
            "novel_synthesis_link": synthesis_link or emergent_link,
            "why_it_matters": (
                "Order book imbalance can change microprice estimates and may explain "
                "fill-quality variance near lifecycle execution boundaries."
            ),
            "open_questions": [
                "Does microprice divergence predict low-quality fills in replay summaries?",
                "Which order book imbalance regimes deserve operator review?",
            ],
            "cluster": "microstructure_execution",
        },
        {
            "chain_id": "QR-OU-MEAN-REVERSION-PROBABILITY-DRIFT",
            "formula": "OU Mean Reversion",
            "formula_link": "[[55_QUANT_LEARNING_OS/11_FORMULAS/ou_mean_reversion|OU Mean Reversion]]",
            "concept": "Probability Drift",
            "concept_link": "[[55_QUANT_LEARNING_OS/04_PREDICTION_MARKETS/probability_drift|Probability Drift]]",
            "replay_link": "Cross Venue Fair Value",
            "replay_wikilink": "[[55_QUANT_LEARNING_OS/08_FAIR_VALUE/cross_venue_fair_value|Cross Venue Fair Value]]",
            "lifecycle_link": "Cross Venue Fair Value",
            "lifecycle_wikilink": "[[55_QUANT_LEARNING_OS/05_CROSS_VENUE/relative_value|Cross Venue Fair Value]]",
            "frontier_link": "Relative Value Frontier",
            "frontier_wikilink": "[[FRONTIER_RELATIVE_VALUE|Relative Value Frontier]]",
            "novel_synthesis_link": synthesis_link or emergent_link,
            "why_it_matters": (
                "Mean-reverting probability drift can frame cross-venue fair value gaps "
                "without treating unverified relative-value signals as trading facts."
            ),
            "open_questions": [
                "Can OU-style drift estimates distinguish fair-value gaps from resolver lag?",
                "Which cross-venue spreads remain stable enough for educational review?",
            ],
            "cluster": "cross_venue_prediction",
        },
        {
            "chain_id": "QR-GLFT-INVENTORY-RISK",
            "formula": "GLFT",
            "formula_link": "[[55_QUANT_LEARNING_OS/11_FORMULAS/glft|GLFT]]",
            "concept": "Inventory Risk",
            "concept_link": "[[55_QUANT_LEARNING_OS/02_INVENTORY_MODELS/inventory_risk|Inventory Risk]]",
            "replay_link": "Replay Continuity",
            "replay_wikilink": "[[55_QUANT_LEARNING_OS/03_REPLAY_INTELLIGENCE/replay_continuity|Replay Continuity]]",
            "lifecycle_link": "Lifecycle Pressure",
            "lifecycle_wikilink": "[[05_LIFECYCLE/LIFECYCLE_INTELLIGENCE|Lifecycle Pressure]]",
            "frontier_link": "Lifecycle Pressure",
            "frontier_wikilink": "[[FRONTIER_LIFECYCLE_PRESSURE|Lifecycle Pressure]]",
            "novel_synthesis_link": emergent_link or synthesis_link,
            "why_it_matters": (
                "Inventory-risk controls may explain replay continuity breaks when lifecycle "
                "pressure accumulates before evidence can support a decision."
            ),
            "open_questions": [
                "Which GLFT inventory-risk assumptions are visible in replay outputs?",
                "Can replay continuity pressure be summarized without replay execution?",
            ],
            "cluster": "inventory_replay_continuity",
        },
    ]


def _first_note_link(directory: Path, pattern: str, label: str) -> str:
    if not directory.exists():
        return ""
    notes = sorted(directory.glob(pattern))
    if not notes:
        return ""
    rel = f"{directory.name}/{notes[0].name[:-3]}"
    return f"[[{rel}|{label}]]"


def _note_filename(chain: dict[str, Any]) -> str:
    return f"{chain['chain_id']}.md"


def _write_reasoning_note(reasoning_dir: Path, chain: dict[str, Any]) -> str:
    path = reasoning_dir / _note_filename(chain)
    gov = _governance()
    lines = [
        "# Quant Reasoning Chain",
        "",
        "## Formula",
        "",
        f"{chain['formula_link']}",
        "",
        "## Concept",
        "",
        f"{chain['concept_link']}",
        "",
        "## Replay Link",
        "",
        f"{chain['replay_wikilink']}",
        "",
        "## Lifecycle Link",
        "",
        f"{chain['lifecycle_wikilink']}",
        "",
        "## Frontier Link",
        "",
        f"{chain['frontier_wikilink']}",
        "",
        "## Novel Synthesis Link",
        "",
        chain.get("novel_synthesis_link") or "No existing synthesis note linked yet.",
        "",
        "## Why It Matters",
        "",
        chain["why_it_matters"],
        "",
        "This relation is educational and advisory. It connects inventory, replay, lifecycle,",
        "prediction markets, and microstructure so an operator can see where a formula might",
        "shape research questions without promoting the chain into a trading claim.",
        "",
        "## Open Questions",
        "",
    ]
    lines.extend(f"- {question}" for question in chain["open_questions"])
    lines.extend([
        "",
        "## Governance",
        "",
        f"truth_status: {gov['truth_status']}",
        f"confidence: {gov['confidence']}",
        f"operator_review: {gov['operator_review']}",
        f"advisory_only: {str(gov['advisory_only']).lower()}",
        f"no_trading: {str(gov['no_trading']).lower()}",
        f"no_replay_execution: {str(gov['no_replay_execution']).lower()}",
        "",
    ])
    path.write_text("\n".join(lines), encoding="utf-8")
    return str(path)


def _formula_to_frontier_links(chains: list[dict[str, Any]]) -> list[dict[str, str]]:
    return [
        {
            "formula": chain["formula"],
            "concept": chain["concept"],
            "frontier": chain["frontier_link"],
            "frontier_wikilink": chain["frontier_wikilink"],
            "chain_id": chain["chain_id"],
        }
        for chain in chains
    ]


def _concept_to_replay_links(chains: list[dict[str, Any]]) -> list[dict[str, str]]:
    return [
        {
            "concept": chain["concept"],
            "replay": chain["replay_link"],
            "replay_wikilink": chain["replay_wikilink"],
            "chain_id": chain["chain_id"],
        }
        for chain in chains
    ]


def _reasoning_graph(chains: list[dict[str, Any]]) -> dict[str, Any]:
    nodes: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []
    seen: set[str] = set()

    def add_node(node_id: str, node_type: str, label: str) -> None:
        if node_id in seen:
            return
        seen.add(node_id)
        nodes.append({"id": node_id, "type": node_type, "label": label})

    for chain in chains:
        formula_id = f"FORMULA_{_slug(chain['formula'])}"
        concept_id = f"CONCEPT_{_slug(chain['concept'])}"
        replay_id = f"REPLAY_{_slug(chain['replay_link'])}"
        lifecycle_id = f"LIFECYCLE_{_slug(chain['lifecycle_link'])}"
        frontier_id = f"FRONTIER_{_slug(chain['frontier_link'])}"
        synthesis_id = f"SYNTHESIS_{_slug(chain['chain_id'])}"

        add_node(formula_id, "formula", chain["formula"])
        add_node(concept_id, "concept", chain["concept"])
        add_node(replay_id, "replay", chain["replay_link"])
        add_node(lifecycle_id, "lifecycle", chain["lifecycle_link"])
        add_node(frontier_id, "frontier", chain["frontier_link"])
        add_node(synthesis_id, "novel_synthesis", chain["novel_synthesis_link"] or "Novel Synthesis")

        edges.extend([
            {"from": formula_id, "to": concept_id, "relation": "formula_to_concept"},
            {"from": concept_id, "to": replay_id, "relation": "concept_to_replay"},
            {"from": replay_id, "to": lifecycle_id, "relation": "replay_to_lifecycle"},
            {"from": lifecycle_id, "to": frontier_id, "relation": "lifecycle_to_frontier"},
            {"from": frontier_id, "to": synthesis_id, "relation": "frontier_to_novel_synthesis"},
        ])

    chain_count = len(chains)
    required_links = chain_count * 5
    reasoning_density = round(len(edges) / required_links, 4) if required_links else 0.0
    return {
        "generated_at": _now_iso(),
        "formula_count": len({chain["formula"] for chain in chains}),
        "concept_count": len({chain["concept"] for chain in chains}),
        "frontier_links": len(_formula_to_frontier_links(chains)),
        "replay_links": len(_concept_to_replay_links(chains)),
        "reasoning_density": reasoning_density,
        "node_count": len(nodes),
        "edge_count": len(edges),
        "nodes": nodes,
        "edges": edges,
        "governance": _governance(),
        "safety": _safety(),
    }


def _reasoning_clusters(chains: list[dict[str, Any]]) -> dict[str, Any]:
    clusters: dict[str, list[dict[str, str]]] = {}
    for chain in chains:
        clusters.setdefault(chain["cluster"], []).append({
            "chain_id": chain["chain_id"],
            "formula": chain["formula"],
            "concept": chain["concept"],
            "frontier": chain["frontier_link"],
        })
    cluster_list = [
        {
            "cluster_id": f"QUANT_REASONING_{_slug(name)}",
            "anchor_type": "QUANT_REASONING",
            "anchor": name,
            "member_count": len(members),
            "members": members,
        }
        for name, members in sorted(clusters.items())
    ]
    return {
        "generated_at": _now_iso(),
        "total_clusters": len(cluster_list),
        "reasoning_chain_count": len(chains),
        "clusters": cluster_list,
        "governance": _governance(),
        "safety": _safety(),
    }


def _reasoning_frontier_links(chains: list[dict[str, Any]]) -> dict[str, Any]:
    links = _formula_to_frontier_links(chains)
    return {
        "generated_at": _now_iso(),
        "frontier_links": len(links),
        "links": links,
        "governance": _governance(),
        "safety": _safety(),
    }


def quant_reasoning_status(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
    graph_output_dir: Path = GRAPH_OUTPUT_DIR,
) -> dict[str, Any]:
    """Check Phase 56 quant reasoning structure and write status JSON."""
    dirs = _ensure_dirs(vault_root, output_dir, graph_output_dir)
    existing_notes = list((vault_root / "56_QUANT_REASONING_LAYER").glob("*.md"))
    output_files = {
        "quant_reasoning_map": output_dir / "quant_reasoning_map.json",
        "formula_to_frontier_links": output_dir / "formula_to_frontier_links.json",
        "concept_to_replay_links": output_dir / "concept_to_replay_links.json",
        "quant_reasoning_status": output_dir / "quant_reasoning_status.json",
        "reasoning_graph": output_dir / "reasoning_graph.json",
        "reasoning_clusters": graph_output_dir / "reasoning_clusters.json",
        "reasoning_frontier_links": graph_output_dir / "reasoning_frontier_links.json",
    }
    payload = {
        "status": "READY",
        "generated_at": _now_iso(),
        **dirs,
        "reasoning_note_count": len(existing_notes),
        "source_manifest": _source_manifest(vault_root),
        "outputs": {
            name: {"exists": path.exists(), "path": str(path)}
            for name, path in output_files.items()
        },
        "governance": _governance(),
        "safety": _safety(),
    }
    _write_json(output_dir / "quant_reasoning_status.json", payload)
    return payload


def build_quant_reasoning(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
    graph_output_dir: Path = GRAPH_OUTPUT_DIR,
) -> dict[str, Any]:
    """Build governed quant reasoning notes, maps, and graph outputs."""
    dirs = _ensure_dirs(vault_root, output_dir, graph_output_dir)
    reasoning_dir = vault_root / "56_QUANT_REASONING_LAYER"
    chains = _reasoning_chains(vault_root)
    generated_at = _now_iso()

    notes = []
    for chain in chains:
        note_path = _write_reasoning_note(reasoning_dir, chain)
        chain["note_path"] = note_path
        notes.append(note_path)

    formula_links = _formula_to_frontier_links(chains)
    replay_links = _concept_to_replay_links(chains)
    reasoning_graph = _reasoning_graph(chains)
    clusters = _reasoning_clusters(chains)
    frontier_links = _reasoning_frontier_links(chains)

    map_payload = {
        "generated_at": generated_at,
        "reasoning_chain_count": len(chains),
        "reasoning_chains": chains,
        "source_manifest": _source_manifest(vault_root),
        "governance": _governance(),
        "safety": _safety(),
    }
    _write_json(output_dir / "quant_reasoning_map.json", map_payload)
    _write_json(output_dir / "formula_to_frontier_links.json", {
        "generated_at": generated_at,
        "frontier_links": len(formula_links),
        "links": formula_links,
        "governance": _governance(),
        "safety": _safety(),
    })
    _write_json(output_dir / "concept_to_replay_links.json", {
        "generated_at": generated_at,
        "replay_links": len(replay_links),
        "links": replay_links,
        "governance": _governance(),
        "safety": _safety(),
    })
    _write_json(output_dir / "reasoning_graph.json", reasoning_graph)
    _write_json(graph_output_dir / "reasoning_clusters.json", clusters)
    _write_json(graph_output_dir / "reasoning_frontier_links.json", frontier_links)

    result = {
        "status": "COMPLETE",
        "generated_at": generated_at,
        **dirs,
        "reasoning_chain_count": len(chains),
        "reasoning_chains": chains,
        "reasoning_notes": notes,
        "formula_count": reasoning_graph["formula_count"],
        "concept_count": reasoning_graph["concept_count"],
        "frontier_links": reasoning_graph["frontier_links"],
        "replay_links": reasoning_graph["replay_links"],
        "reasoning_density": reasoning_graph["reasoning_density"],
        "graph_node_count": reasoning_graph["node_count"],
        "graph_edge_count": reasoning_graph["edge_count"],
        "cluster_count": clusters["total_clusters"],
        "source_manifest": map_payload["source_manifest"],
        "outputs": {
            "quant_reasoning_map": str(output_dir / "quant_reasoning_map.json"),
            "formula_to_frontier_links": str(output_dir / "formula_to_frontier_links.json"),
            "concept_to_replay_links": str(output_dir / "concept_to_replay_links.json"),
            "quant_reasoning_status": str(output_dir / "quant_reasoning_status.json"),
            "reasoning_graph": str(output_dir / "reasoning_graph.json"),
            "reasoning_clusters": str(graph_output_dir / "reasoning_clusters.json"),
            "reasoning_frontier_links": str(graph_output_dir / "reasoning_frontier_links.json"),
        },
        "governance": _governance(),
        "safety": _safety(),
    }
    _write_json(output_dir / "quant_reasoning_status.json", result)
    return result


def format_quant_reasoning_telegram_digest(result: dict[str, Any]) -> str:
    """Format a Phase 56 quant reasoning Telegram card."""
    chains = result.get("reasoning_chains") or []
    chain = chains[0] if chains else {}
    sep = "━━━━━━━━━━━━━━━━"
    return "\n".join([
        "📐 Quant Reasoning",
        sep,
        "",
        "Formula:",
        str(chain.get("formula", "None")),
        "",
        "Concept:",
        str(chain.get("concept", "None")),
        "",
        "Replay:",
        str(chain.get("replay_link", "None")),
        "",
        "Lifecycle:",
        str(chain.get("lifecycle_link", "None")),
        "",
        "Frontier:",
        str(chain.get("frontier_link", "None")),
        "",
        "Why it matters:",
        str(chain.get("why_it_matters", "No reasoning chain generated.")),
        "",
        "Advisory only",
        "No trading",
        "Operator review required",
    ]).strip()
