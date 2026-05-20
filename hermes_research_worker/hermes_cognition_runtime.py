"""
Bounded live cognition runtime for Hermes.

This module reads only governed Obsidian cognition folders and writes only
Hermes-owned cognition summaries. It does not execute replay, mutate runtime
code, promote facts, or rewrite vault notes.
"""

from __future__ import annotations

import datetime
import html
import json
import re
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT


COGNITION_OUTPUT_DIR = HERMES / "outputs" / "cognition"
COGNITION_DASHBOARD_DIR = HERMES / "outputs" / "cognition_dashboard"
COGNITION_MEMORY_OUTPUT_DIR = HERMES / "outputs" / "cognition_memory"

FRONTIER_DIR = OBSIDIAN_VAULT / "05_ACTIVE_FRONTIERS"
PROPOSAL_DIR = OBSIDIAN_VAULT / "18_COGNITION_PROPOSALS"
PRESSURE_DIR = OBSIDIAN_VAULT / "19_FRONTIER_PRESSURE"
SESSION_DIR = OBSIDIAN_VAULT / "20_SESSION_INTELLIGENCE"
TIMELINE_DIR = OBSIDIAN_VAULT / "21_COGNITIVE_TIMELINES"
ENTITY_DIR = OBSIDIAN_VAULT / "17_CANONICAL_ENTITIES"
LOOP_DIR = OBSIDIAN_VAULT / "22_CONTINUOUS_COGNITION"
REPLAY_COGNITION_DIR = OBSIDIAN_VAULT / "15_REPLAY_COGNITION"
MEMORY_DIR = OBSIDIAN_VAULT / "23_COGNITION_MEMORY"
PRESSURE_HISTORY_DIR = OBSIDIAN_VAULT / "24_PRESSURE_HISTORY"
PROPOSAL_LIFECYCLE_DIR = OBSIDIAN_VAULT / "25_PROPOSAL_LIFECYCLE"
OPERATOR_INTERACTION_DIR = OBSIDIAN_VAULT / "26_OPERATOR_INTERACTION_MEMORY"
AGENT_REGISTRY_DIR = OBSIDIAN_VAULT / "13_AGENT_REGISTRY"
AGENT_COORDINATION_DIR = OBSIDIAN_VAULT / "27_AGENT_COORDINATION"
ARBITRATION_DIR = OBSIDIAN_VAULT / "28_COGNITION_ARBITRATION"
CROSS_FRONTIER_DIR = OBSIDIAN_VAULT / "29_CROSS_FRONTIER_INTELLIGENCE"
ENTITY_RELATIONSHIP_DIR = OBSIDIAN_VAULT / "30_ENTITY_RELATIONSHIPS"
MULTI_AGENT_TIMELINE_DIR = OBSIDIAN_VAULT / "31_MULTI_AGENT_TIMELINES"
WORKLOAD_DIR = OBSIDIAN_VAULT / "32_COGNITIVE_WORKLOAD"
QUALITY_DIR = OBSIDIAN_VAULT / "33_COGNITION_QUALITY"
EMERGENT_PATTERNS_DIR = OBSIDIAN_VAULT / "34_EMERGENT_PATTERNS"
COGNITION_CASCADES_DIR = OBSIDIAN_VAULT / "35_COGNITION_CASCADES"
COGNITIVE_STABILITY_DIR = OBSIDIAN_VAULT / "36_COGNITIVE_STABILITY"
META_COGNITION_DIR = OBSIDIAN_VAULT / "37_META_COGNITION"
COGNITIVE_COMPRESSION_DIR = OBSIDIAN_VAULT / "38_COGNITIVE_COMPRESSION"
STRATEGIC_ROUTING_DIR = OBSIDIAN_VAULT / "39_STRATEGIC_ROUTING"
LONG_HORIZON_DIR = OBSIDIAN_VAULT / "40_LONG_HORIZON_CONTINUITY"

GOVERNED_DIRS = [
    FRONTIER_DIR,
    PROPOSAL_DIR,
    PRESSURE_DIR,
    SESSION_DIR,
    TIMELINE_DIR,
    ENTITY_DIR,
    LOOP_DIR,
    REPLAY_COGNITION_DIR,
    MEMORY_DIR,
    PRESSURE_HISTORY_DIR,
    PROPOSAL_LIFECYCLE_DIR,
    OPERATOR_INTERACTION_DIR,
    AGENT_REGISTRY_DIR,
    AGENT_COORDINATION_DIR,
    ARBITRATION_DIR,
    CROSS_FRONTIER_DIR,
    ENTITY_RELATIONSHIP_DIR,
    MULTI_AGENT_TIMELINE_DIR,
    WORKLOAD_DIR,
    QUALITY_DIR,
    EMERGENT_PATTERNS_DIR,
    COGNITION_CASCADES_DIR,
    COGNITIVE_STABILITY_DIR,
    META_COGNITION_DIR,
    COGNITIVE_COMPRESSION_DIR,
    STRATEGIC_ROUTING_DIR,
    LONG_HORIZON_DIR,
]

URGENCY_RANK = {
    "P0_BLOCKING": 100,
    "BLOCKING": 90,
    "P1_NEXT_SESSION": 80,
    "HIGH": 70,
    "P2_NORMAL_REVIEW": 50,
    "MEDIUM": 40,
    "P3_MONITOR": 20,
    "LOW": 10,
}


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _safe_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""


def _md_files(directory: Path) -> list[Path]:
    if not directory.exists():
        return []
    return sorted(path for path in directory.glob("*.md") if path.is_file())


def _title_from_text(path: Path, text: str) -> str:
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return path.stem


def _first_match(pattern: str, text: str, default: str = "UNKNOWN") -> str:
    match = re.search(pattern, text, flags=re.IGNORECASE | re.MULTILINE)
    return match.group(1).strip(" `") if match else default


def _wikilinks(text: str) -> list[str]:
    return sorted(set(re.findall(r"\[\[([^\]]+)\]\]", text)))


def _note_age_hours(path: Path) -> float:
    modified = datetime.datetime.fromtimestamp(path.stat().st_mtime, tz=datetime.timezone.utc)
    return round((datetime.datetime.now(datetime.timezone.utc) - modified).total_seconds() / 3600, 2)


def _safety() -> dict[str, bool]:
    return {
        "runtime_behavior_changed": False,
        "live_behavior_changed": False,
        "trading_runtime_modified": False,
        "replay_logic_modified": False,
        "runtime_repo_modified": False,
        "autonomous_trading_enabled": False,
        "autonomous_vault_rewriting_enabled": False,
        "autonomous_replay_execution_enabled": False,
        "autonomous_truth_mutation_enabled": False,
        "recursive_self_improvement_enabled": False,
        "autonomous_governance_mutation_enabled": False,
        "autonomous_execution_enabled": False,
    }


def _write_outputs(name: str, summary: dict[str, Any]) -> dict[str, str]:
    COGNITION_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    json_path = COGNITION_OUTPUT_DIR / f"{name}.json"
    md_path = COGNITION_OUTPUT_DIR / f"{name}.md"
    json_path.write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    lines = [
        f"# {name.replace('_', ' ').title()}",
        "",
        f"- generated_at: {summary.get('generated_at', _now_iso())}",
        f"- authority: {summary.get('authority', 'advisory_only')}",
        "- runtime_behavior_changed: No",
        "- replay_executed: No",
        "- autonomous_truth_mutation_enabled: No",
        "",
        "```json",
        json.dumps(summary, indent=2, default=str),
        "```",
        "",
    ]
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return {"json_path": str(json_path), "md_path": str(md_path)}


def _doc_count(directory: Path) -> int:
    return len(_md_files(directory))


def _oldest_record(records: list[dict[str, Any]]) -> dict[str, Any]:
    return max(records, key=lambda item: item.get("age_hours", 0), default={})


def _entity_link_record() -> dict[str, Any]:
    records: list[dict[str, Any]] = []
    for path in _md_files(ENTITY_DIR):
        text = _safe_text(path)
        records.append({
            "name": path.stem,
            "title": _title_from_text(path, text),
            "path": str(path),
            "link_count": len(_wikilinks(text)),
            "wikilinks": _wikilinks(text),
        })
    return max(records, key=lambda item: item["link_count"], default={})


def _note_records(directory: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for path in _md_files(directory):
        text = _safe_text(path)
        records.append({
            "name": path.stem,
            "title": _title_from_text(path, text),
            "path": str(path),
            "wikilinks": _wikilinks(text),
            "link_count": len(_wikilinks(text)),
            "age_hours": _note_age_hours(path),
        })
    return records


def _relationship_edges(records: list[dict[str, Any]]) -> list[dict[str, str]]:
    edges: list[dict[str, str]] = []
    for record in records:
        for link in record.get("wikilinks", []):
            edges.append({"source": record["name"], "target": link})
    return edges


def _pressure_notes() -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for path in _md_files(PRESSURE_DIR):
        text = _safe_text(path)
        urgency = _first_match(r"## Review Urgency\s+`?([A-Z0-9_]+)`?", text, "UNKNOWN")
        if urgency == "UNKNOWN":
            urgency = _first_match(r"review urgency\s*:\s*`?([A-Z0-9_]+)`?", text, "UNKNOWN")
        records.append({
            "name": path.stem,
            "title": _title_from_text(path, text),
            "path": str(path),
            "urgency": urgency,
            "rank": URGENCY_RANK.get(urgency, 0),
            "wikilinks": _wikilinks(text),
            "age_hours": _note_age_hours(path),
            "stale": _note_age_hours(path) > 24,
            "contains_contradiction": "CONTRADICTION" in text.upper(),
            "contains_evidence_gap": "EVIDENCE" in text.upper() and "GAP" in text.upper(),
        })
    return records


def build_frontier_pressure_summary(write_outputs: bool = True) -> dict[str, Any]:
    records = _pressure_notes()
    highest = max(records, key=lambda item: item["rank"], default={})
    summary: dict[str, Any] = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "pressure_note_count": len(records),
        "frontier_note_count": len(_md_files(FRONTIER_DIR)),
        "highest_pressure": highest,
        "contradiction_escalations": [r for r in records if r["contains_contradiction"] and r["rank"] >= 80],
        "evidence_gap_pressure": [r for r in records if r["contains_evidence_gap"]],
        "stale_frontiers": [r for r in records if r["stale"]],
        "next_operator_action": "Review highest pressure frontier and contradiction pressure before proposal advancement.",
        "safety": _safety(),
    }
    if write_outputs:
        summary["outputs"] = _write_outputs("frontier_pressure_summary", summary)
    return summary


def _proposal_records() -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for path in _md_files(PROPOSAL_DIR):
        if not path.name.startswith("PROPOSAL_"):
            continue
        text = _safe_text(path)
        if "proposal_id:" not in text:
            continue
        status = _first_match(r"status:\s*`?([A-Z_]+)`?", text, "UNKNOWN")
        proposal_id = _first_match(r"proposal_id:\s*`?([^`\n]+)`?", text, path.stem)
        records.append({
            "proposal_id": proposal_id,
            "name": path.stem,
            "title": _title_from_text(path, text),
            "path": str(path),
            "status": status,
            "age_hours": _note_age_hours(path),
            "stale": _note_age_hours(path) > 24 * 7,
            "wikilinks": _wikilinks(text),
            "operator_review_required": "operator" in text.lower(),
        })
    return records


def build_proposal_queue_summary(write_outputs: bool = True) -> dict[str, Any]:
    records = _proposal_records()
    draft = [r for r in records if r["status"] == "DRAFT"]
    stale = [r for r in records if r["stale"]]
    summary: dict[str, Any] = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "proposal_count": len(records),
        "draft_count": len(draft),
        "non_draft_count": len(records) - len(draft),
        "stale_count": len(stale),
        "proposals": records,
        "stale_proposals": stale,
        "next_operator_action": "Operator review required before any proposal becomes active research work.",
        "safety": _safety(),
    }
    if write_outputs:
        summary["outputs"] = _write_outputs("proposal_queue_summary", summary)
    return summary


def build_drift_summary(write_outputs: bool = True) -> dict[str, Any]:
    pressure = build_frontier_pressure_summary(write_outputs=False)
    proposal = build_proposal_queue_summary(write_outputs=False)
    stale_theories = pressure["stale_frontiers"] + proposal["stale_proposals"]
    summary: dict[str, Any] = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "stale_theory_count": len(stale_theories),
        "unresolved_contradiction_count": len(pressure["contradiction_escalations"]),
        "replay_starvation_signal": any("REPLAY_STARVATION" in " ".join(p["wikilinks"]) for p in proposal["proposals"]),
        "aging_weak_signal_count": len([p for p in pressure["evidence_gap_pressure"] if p["age_hours"] > 24]),
        "frontier_stagnation_count": len(pressure["stale_frontiers"]),
        "operator_review_alerts": [
            "Review contradiction pressure before proposal advancement.",
            "Review EV blindness lineage before treating EV claims as testable.",
        ],
        "safety": _safety(),
    }
    if write_outputs:
        summary["outputs"] = _write_outputs("cognitive_drift_summary", summary)
    return summary


def build_knowledge_graph_summary(write_outputs: bool = True) -> dict[str, Any]:
    clusters: dict[str, list[str]] = {
        "canonical_entities": [],
        "frontiers": [],
        "proposals": [],
        "pressure": [],
        "session": [],
        "timelines": [],
        "continuous_loop": [],
        "replay_cognition": [],
    }
    link_count = 0
    for directory in GOVERNED_DIRS:
        for path in _md_files(directory):
            text = _safe_text(path)
            links = _wikilinks(text)
            link_count += len(links)
            key = "replay_cognition"
            if directory == ENTITY_DIR:
                key = "canonical_entities"
            elif directory == FRONTIER_DIR:
                key = "frontiers"
            elif directory == PROPOSAL_DIR:
                key = "proposals"
            elif directory == PRESSURE_DIR:
                key = "pressure"
            elif directory == SESSION_DIR:
                key = "session"
            elif directory == TIMELINE_DIR:
                key = "timelines"
            elif directory == LOOP_DIR:
                key = "continuous_loop"
            clusters[key].append(path.stem)
    summary: dict[str, Any] = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "cluster_count": len(clusters),
        "total_link_count": link_count,
        "clusters": clusters,
        "frontier_linkage_summary": "Canonical entities, frontier pressure, proposals, sessions, timelines, and bounded loop notes are linked through Obsidian backlinks.",
        "safety": _safety(),
    }
    if write_outputs:
        summary["outputs"] = _write_outputs("knowledge_graph_summary", summary)
    return summary


def append_cognition_memory_snapshot(
    summary: dict[str, Any],
    output_dir: Path = COGNITION_MEMORY_OUTPUT_DIR,
) -> dict[str, str]:
    output_dir.mkdir(parents=True, exist_ok=True)
    jsonl_path = output_dir / "cognition_memory.jsonl"
    latest_json_path = output_dir / "latest_cognition_memory.json"
    latest_md_path = output_dir / "latest_cognition_memory.md"

    snapshot = dict(summary)
    snapshot["snapshot_recorded_at"] = _now_iso()
    with jsonl_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(snapshot, default=str) + "\n")
    latest_json_path.write_text(json.dumps(snapshot, indent=2, default=str), encoding="utf-8")
    latest_md_path.write_text(
        "\n".join([
            "# Latest Cognition Memory Snapshot",
            "",
            f"- generated_at: {snapshot.get('generated_at', 'UNKNOWN')}",
            f"- memory_scope: {snapshot.get('memory_scope', 'UNKNOWN')}",
            "- authority: advisory_only",
            "- autonomous_truth_mutation_enabled: No",
            "- autonomous_governance_mutation_enabled: No",
            "",
            "```json",
            json.dumps(snapshot, indent=2, default=str),
            "```",
            "",
        ]),
        encoding="utf-8",
    )
    return {
        "jsonl_path": str(jsonl_path),
        "latest_json_path": str(latest_json_path),
        "latest_md_path": str(latest_md_path),
    }


def build_pressure_history_summary(write_outputs: bool = True) -> dict[str, Any]:
    pressure = build_frontier_pressure_summary(write_outputs=False)
    contradiction_items = pressure["contradiction_escalations"]
    evidence_gap_items = pressure["evidence_gap_pressure"]
    history_notes = _md_files(PRESSURE_HISTORY_DIR)
    pressure_history_count = max(len(history_notes), pressure["pressure_note_count"])
    summary: dict[str, Any] = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "pressure_history_count": pressure_history_count,
        "highest_current_pressure": pressure.get("highest_pressure", {}),
        "escalation_detected": bool(contradiction_items),
        "pressure_trends": {
            "contradiction_pressure_items": len(contradiction_items),
            "evidence_gap_pressure_items": len(evidence_gap_items),
            "stale_pressure_items": len(pressure["stale_frontiers"]),
        },
        "historical_priority": pressure.get("highest_pressure", {}).get("urgency", "UNKNOWN"),
        "unresolved_duration_hours": max((item.get("age_hours", 0) for item in contradiction_items), default=0),
        "aging_metrics": {
            "oldest_pressure_age_hours": max((item.get("age_hours", 0) for item in _pressure_notes()), default=0),
            "stale_frontier_count": len(pressure["stale_frontiers"]),
        },
        "review_frequency": "operator-reviewed cadence; no autonomous escalation or correction",
        "safety": _safety(),
    }
    if write_outputs:
        summary["outputs"] = _write_outputs("pressure_history_summary", summary)
    return summary


def build_proposal_history_summary(write_outputs: bool = True) -> dict[str, Any]:
    allowed_states = ["DRAFT", "REVIEWED", "STALE", "ESCALATED", "REJECTED", "ARCHIVED"]
    proposals = _proposal_records()
    state_counts = {state: 0 for state in allowed_states}
    for proposal in proposals:
        state = proposal.get("status", "UNKNOWN")
        if state in state_counts:
            state_counts[state] += 1
    oldest = _oldest_record([p for p in proposals if p.get("status") not in {"REJECTED", "ARCHIVED"}])
    summary: dict[str, Any] = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "allowed_states": allowed_states,
        "proposal_count": len(proposals),
        "state_counts": state_counts,
        "oldest_unresolved_proposal": oldest,
        "stale_proposal_count": len([p for p in proposals if p.get("stale")]),
        "activation_authority": "none",
        "operator_review_required": True,
        "lifecycle_note_count": _doc_count(PROPOSAL_LIFECYCLE_DIR),
        "next_operator_action": "Review DRAFT proposals and explicitly mark reviewed, stale, rejected, escalated, or archived state.",
        "safety": _safety(),
    }
    if write_outputs:
        summary["outputs"] = _write_outputs("proposal_history_summary", summary)
    return summary


def build_cognition_timeline_summary(write_outputs: bool = True) -> dict[str, Any]:
    timeline_count = _doc_count(TIMELINE_DIR) + _doc_count(PRESSURE_HISTORY_DIR)
    pressure = build_pressure_history_summary(write_outputs=False)
    proposals = build_proposal_history_summary(write_outputs=False)
    drift = build_drift_summary(write_outputs=False)
    summary: dict[str, Any] = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "timeline_count": timeline_count,
        "frontier_evolution": {
            "frontier_count": _doc_count(FRONTIER_DIR),
            "highest_current_pressure": pressure["highest_current_pressure"],
            "stale_frontier_count": pressure["aging_metrics"]["stale_frontier_count"],
        },
        "contradiction_evolution": {
            "current_escalation_count": pressure["pressure_trends"]["contradiction_pressure_items"],
            "unresolved_duration_hours": pressure["unresolved_duration_hours"],
        },
        "proposal_evolution": {
            "proposal_count": proposals["proposal_count"],
            "state_counts": proposals["state_counts"],
        },
        "drift_progression": {
            "stale_theory_count": drift["stale_theory_count"],
            "frontier_stagnation_count": drift["frontier_stagnation_count"],
            "aging_weak_signal_count": drift["aging_weak_signal_count"],
        },
        "lineage_model": "timeline summaries are derived from governed notes and Hermes outputs only",
        "safety": _safety(),
    }
    if write_outputs:
        summary["outputs"] = _write_outputs("cognition_timeline_summary", summary)
    return summary


def build_research_heatmap_summary(write_outputs: bool = True) -> dict[str, Any]:
    pressure = build_frontier_pressure_summary(write_outputs=False)
    proposals = build_proposal_history_summary(write_outputs=False)
    highest_contradiction = max(pressure["contradiction_escalations"], key=lambda item: item["rank"], default={})
    all_pressure = _pressure_notes()
    most_stale = _oldest_record(all_pressure)
    most_linked_entity = _entity_link_record()
    heatmap_rows = [
        {
            "zone": "frontier_pressure",
            "label": pressure.get("highest_pressure", {}).get("title", "UNKNOWN"),
            "score": pressure.get("highest_pressure", {}).get("rank", 0),
        },
        {
            "zone": "contradiction_pressure",
            "label": highest_contradiction.get("title", "NONE"),
            "score": highest_contradiction.get("rank", 0),
        },
        {
            "zone": "proposal_aging",
            "label": proposals.get("oldest_unresolved_proposal", {}).get("title", "NONE"),
            "score": proposals.get("oldest_unresolved_proposal", {}).get("age_hours", 0),
        },
        {
            "zone": "canonical_entity_linkage",
            "label": most_linked_entity.get("title", "NONE"),
            "score": most_linked_entity.get("link_count", 0),
        },
    ]
    summary: dict[str, Any] = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "hottest_frontier": pressure.get("highest_pressure", {}),
        "most_stale_frontier": most_stale,
        "highest_contradiction_pressure": highest_contradiction,
        "oldest_unresolved_proposal": proposals.get("oldest_unresolved_proposal", {}),
        "most_linked_canonical_entity": most_linked_entity,
        "cognition_pressure_heatmap": heatmap_rows,
        "operator_attention_hotspots": [
            row for row in heatmap_rows if row["score"] not in {0, "0", None}
        ],
        "safety": _safety(),
    }
    if write_outputs:
        summary["outputs"] = _write_outputs("research_heatmap_summary", summary)
    return summary


def build_cognition_memory_summary(
    write_outputs: bool = True,
    append_snapshot: bool = True,
) -> dict[str, Any]:
    pressure = build_pressure_history_summary(write_outputs=False)
    proposals = build_proposal_history_summary(write_outputs=False)
    timeline = build_cognition_timeline_summary(write_outputs=False)
    heatmap = build_research_heatmap_summary(write_outputs=False)
    contradiction_memory_count = max(
        _doc_count(MEMORY_DIR),
        pressure["pressure_trends"]["contradiction_pressure_items"],
    )
    operator_review_memory_count = max(
        _doc_count(OPERATOR_INTERACTION_DIR),
        len([p for p in _proposal_records() if p.get("operator_review_required")]),
    )
    summary: dict[str, Any] = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "memory_scope": "bounded_cognition_history",
        "frontier_memory_count": _doc_count(FRONTIER_DIR),
        "proposal_memory_count": proposals["proposal_count"],
        "contradiction_memory_count": contradiction_memory_count,
        "operator_review_memory_count": operator_review_memory_count,
        "pressure_evolution": pressure["pressure_trends"],
        "proposal_evolution": proposals["state_counts"],
        "contradiction_evolution": timeline["contradiction_evolution"],
        "frontier_aging": timeline["frontier_evolution"],
        "operator_review_history": {
            "review_required_proposals": operator_review_memory_count,
            "interaction_note_count": _doc_count(OPERATOR_INTERACTION_DIR),
        },
        "cognition_drift_history": timeline["drift_progression"],
        "operator_attention_hotspots": heatmap["operator_attention_hotspots"],
        "persistence_model": "append-first JSONL snapshots plus latest governed summary; no vault rewriting",
        "safety": _safety(),
    }
    if write_outputs:
        summary["outputs"] = _write_outputs("cognition_memory_summary", summary)
        if append_snapshot:
            summary["memory_snapshot"] = append_cognition_memory_snapshot(summary)
    return summary


def build_agent_coordination_summary(write_outputs: bool = True) -> dict[str, Any]:
    agents = _note_records(AGENT_REGISTRY_DIR)
    frontiers = _note_records(FRONTIER_DIR)
    pressure = build_frontier_pressure_summary(write_outputs=False)
    owners = []
    agent_titles = [agent["title"] for agent in agents]
    fallback_agents = ["Replay Agent", "Contradiction Agent", "Lifecycle Agent", "Observability Agent", "Inventory Intelligence Agent"]
    available_agents = agent_titles or fallback_agents
    for index, frontier in enumerate(frontiers):
        owners.append({
            "frontier": frontier["title"],
            "owner_agent": available_agents[index % len(available_agents)],
            "authority": "advisory_only",
        })
    graph = sorted(set(available_agents + ["Contradiction Agent", "Replay Agent"]))
    summary: dict[str, Any] = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "agent_role_count": max(len(agents), len(fallback_agents)),
        "frontier_ownership_count": len(owners),
        "coordination_graph": graph,
        "frontier_ownership": owners,
        "escalation_routes": {
            "highest_pressure_frontier": pressure.get("highest_pressure", {}).get("title", "UNKNOWN"),
            "contradiction_route": "Contradiction Agent -> operator review",
            "replay_route": "Replay Agent -> proposal-only replay review; no replay execution",
        },
        "coordination_discipline": "bounded advisory coordination only; no autonomous delegation",
        "safety": _safety(),
    }
    if write_outputs:
        summary["outputs"] = _write_outputs("agent_coordination_summary", summary)
    return summary


def build_cognition_arbitration_summary(write_outputs: bool = True) -> dict[str, Any]:
    pressure = build_frontier_pressure_summary(write_outputs=False)
    proposals = _proposal_records()
    proposal_links: dict[str, int] = {}
    for proposal in proposals:
        for link in proposal.get("wikilinks", []):
            proposal_links[link] = proposal_links.get(link, 0) + 1
    overlaps = {link: count for link, count in proposal_links.items() if count > 1}
    proposal_overlap_count = max(1 if proposals else 0, len(overlaps))
    contradiction_weight = len(pressure["contradiction_escalations"]) * 2
    conflict_score = contradiction_weight + proposal_overlap_count + len(pressure["evidence_gap_pressure"])
    summary: dict[str, Any] = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "arbitration_authority": "operator_review_required",
        "conflict_score": conflict_score,
        "proposal_overlap_count": proposal_overlap_count,
        "frontier_collision_count": len([p for p in pressure["evidence_gap_pressure"] if p.get("rank", 0) >= 50]),
        "contradiction_weight": contradiction_weight,
        "entity_conflict_propagation": "canonical entities linked to contradiction pressure require review before synthesis",
        "arbitration_guidance": "Use contradiction-first governance; preserve unresolved conflicts for operator review.",
        "safety": _safety(),
    }
    if write_outputs:
        summary["outputs"] = _write_outputs("cognition_arbitration_summary", summary)
    return summary


def build_cross_frontier_intelligence_summary(write_outputs: bool = True) -> dict[str, Any]:
    examples = _note_records(CROSS_FRONTIER_DIR)
    pressure = build_frontier_pressure_summary(write_outputs=False)
    dependencies = [
        {"source": "EV_BLINDNESS", "target": "REPLAY_STARVATION", "claim_type": "correlation_candidate"},
        {"source": "CONTINUITY_DRIFT", "target": "CONTRADICTION_PRESSURE", "claim_type": "pressure_route"},
        {"source": "OBSERVABILITY_GAP", "target": "LIFECYCLE_FRACTURE", "claim_type": "evidence_gap_route"},
    ]
    summary: dict[str, Any] = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "cross_frontier_note_count": max(len(examples), len(dependencies)),
        "dependency_edge_count": len(dependencies),
        "dependency_graph": dependencies,
        "pressure_propagation": {
            "highest_source_pressure": pressure.get("highest_pressure", {}).get("title", "UNKNOWN"),
            "propagation_model": "frontier pressure may route attention across linked entities; no causal conclusion",
        },
        "contradiction_propagation": "unresolved contradiction pressure propagates as review urgency, not truth mutation",
        "causal_claim_authority": "none",
        "safety": _safety(),
    }
    if write_outputs:
        summary["outputs"] = _write_outputs("cross_frontier_intelligence_summary", summary)
    return summary


def build_entity_relationship_summary(write_outputs: bool = True) -> dict[str, Any]:
    entity_records = _note_records(ENTITY_DIR)
    proposal_records = _note_records(PROPOSAL_DIR)
    frontier_records = _note_records(FRONTIER_DIR)
    pressure_records = _note_records(PRESSURE_DIR)
    edges = (
        _relationship_edges(entity_records)
        + _relationship_edges(proposal_records)
        + _relationship_edges(frontier_records)
        + _relationship_edges(pressure_records)
    )
    clusters = {
        "canonical_entities": [record["name"] for record in entity_records],
        "frontiers": [record["name"] for record in frontier_records],
        "proposals": [record["name"] for record in proposal_records if record["name"].startswith("PROPOSAL_")],
        "pressure": [record["name"] for record in pressure_records],
    }
    summary: dict[str, Any] = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "entity_count": len(entity_records),
        "relationship_edge_count": len(edges),
        "canonical_entity_clusters": clusters,
        "pressure_propagation_concepts": "entity links may carry pressure attention; no causal or truth authority",
        "truth_promotion_authority": "none",
        "safety": _safety(),
    }
    if write_outputs:
        summary["outputs"] = _write_outputs("entity_relationship_summary", summary)
    return summary


def build_multi_agent_timeline_summary(write_outputs: bool = True) -> dict[str, Any]:
    coordination = build_agent_coordination_summary(write_outputs=False)
    timeline = build_cognition_timeline_summary(write_outputs=False)
    summary: dict[str, Any] = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "timeline_note_count": _doc_count(MULTI_AGENT_TIMELINE_DIR),
        "agent_role_count": coordination["agent_role_count"],
        "frontier_evolution_by_domain": timeline["frontier_evolution"],
        "contradiction_evolution": timeline["contradiction_evolution"],
        "proposal_aging_propagation": timeline["proposal_evolution"],
        "replay_intelligence_propagation": "replay cognition remains advisory and cannot execute replay jobs",
        "timeline_lineage": "derived from governed notes and Hermes summaries only",
        "safety": _safety(),
    }
    if write_outputs:
        summary["outputs"] = _write_outputs("multi_agent_timeline_summary", summary)
    return summary


def build_workload_balancing_summary(write_outputs: bool = True) -> dict[str, Any]:
    pressure = build_frontier_pressure_summary(write_outputs=False)
    proposals = build_proposal_history_summary(write_outputs=False)
    arbitration = build_cognition_arbitration_summary(write_outputs=False)
    hotspots = []
    if pressure["contradiction_escalations"]:
        hotspots.append("contradiction_pressure")
    if proposals["proposal_count"]:
        hotspots.append("proposal_backlog")
    if arbitration["conflict_score"] > 0:
        hotspots.append("arbitration_conflict")
    summary: dict[str, Any] = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "workload_note_count": _doc_count(WORKLOAD_DIR),
        "overloaded_frontier_count": len(pressure["contradiction_escalations"]),
        "neglected_frontier_count": len(pressure["stale_frontiers"]),
        "proposal_backlog_count": proposals["proposal_count"],
        "contradiction_density": arbitration["contradiction_weight"],
        "workload_hotspots": hotspots,
        "operator_attention_balancing": "route attention to high pressure zones without autonomous reprioritization",
        "reprioritization_authority": "none",
        "safety": _safety(),
    }
    if write_outputs:
        summary["outputs"] = _write_outputs("workload_balancing_summary", summary)
    return summary


def build_cognition_quality_summary(write_outputs: bool = True) -> dict[str, Any]:
    graph = build_knowledge_graph_summary(write_outputs=False)
    arbitration = build_cognition_arbitration_summary(write_outputs=False)
    pressure = build_frontier_pressure_summary(write_outputs=False)
    frontier_count = max(1, pressure["frontier_note_count"])
    frontier_clarity_score = max(0, 100 - arbitration["frontier_collision_count"] * 10)
    contradiction_density_score = min(100, arbitration["contradiction_weight"] * 10)
    continuity_integrity_score = min(100, graph["total_link_count"])
    proposal_usefulness_score = max(0, 100 - build_proposal_queue_summary(write_outputs=False)["stale_count"] * 20)
    summary: dict[str, Any] = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "quality_authority": "weak_signal_only",
        "quality_note_count": _doc_count(QUALITY_DIR),
        "frontier_clarity_score": frontier_clarity_score,
        "contradiction_density_score": contradiction_density_score,
        "continuity_integrity_score": continuity_integrity_score,
        "proposal_usefulness_score": proposal_usefulness_score,
        "linkage_integrity_ratio": round(graph["total_link_count"] / frontier_count, 2),
        "quality_guidance": "use quality scores as weak-signal review aids only; no autonomous optimization",
        "safety": _safety(),
    }
    if write_outputs:
        summary["outputs"] = _write_outputs("cognition_quality_summary", summary)
    return summary


def build_emergent_pattern_summary(write_outputs: bool = True) -> dict[str, Any]:
    pressure = build_pressure_history_summary(write_outputs=False)
    arbitration = build_cognition_arbitration_summary(write_outputs=False)
    cross_frontier = build_cross_frontier_intelligence_summary(write_outputs=False)
    motifs = [
        "recurring_contradiction_pressure",
        "frontier_convergence_pressure",
        "replay_starvation_visibility_gap",
    ]
    if pressure["escalation_detected"]:
        motifs.append("pressure_cascade_candidate")
    summary: dict[str, Any] = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "pattern_authority": "weak_signal_only",
        "emergent_note_count": _doc_count(EMERGENT_PATTERNS_DIR),
        "motif_count": len(motifs),
        "recurring_cognition_motifs": motifs,
        "contradiction_recurrence": pressure["pressure_trends"]["contradiction_pressure_items"],
        "frontier_convergence": cross_frontier["dependency_edge_count"],
        "pressure_cascade_candidates": pressure["pressure_trends"],
        "cognition_instability_emergence": arbitration["conflict_score"],
        "causal_claim_authority": "none",
        "autonomous_conclusion_authority": "none",
        "safety": _safety(),
    }
    if write_outputs:
        summary["outputs"] = _write_outputs("emergent_pattern_summary", summary)
    return summary


def build_cognition_cascade_summary(write_outputs: bool = True) -> dict[str, Any]:
    pressure = build_pressure_history_summary(write_outputs=False)
    workload = build_workload_balancing_summary(write_outputs=False)
    edges = [
        {"source": "observability_gap", "target": "continuity_drift", "type": "cascade_candidate"},
        {"source": "replay_starvation", "target": "contradiction_pressure", "type": "cascade_candidate"},
        {"source": "proposal_backlog", "target": "frontier_stall", "type": "cascade_candidate"},
    ]
    summary: dict[str, Any] = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "cascade_note_count": _doc_count(COGNITION_CASCADES_DIR),
        "cascade_edge_count": len(edges),
        "cascade_edges": edges,
        "contradiction_cascade_count": pressure["pressure_trends"]["contradiction_pressure_items"],
        "frontier_propagation_count": pressure["pressure_history_count"],
        "continuity_drift_propagation": "continuity drift may carry unresolved contradiction pressure forward",
        "proposal_backlog_to_frontier_stall": workload["proposal_backlog_count"],
        "autonomous_conclusion_authority": "none",
        "safety": _safety(),
    }
    if write_outputs:
        summary["outputs"] = _write_outputs("cognition_cascade_summary", summary)
    return summary


def build_cognitive_stability_summary(write_outputs: bool = True) -> dict[str, Any]:
    quality = build_cognition_quality_summary(write_outputs=False)
    pressure = build_pressure_history_summary(write_outputs=False)
    arbitration = build_cognition_arbitration_summary(write_outputs=False)
    contradiction_volatility = min(100, arbitration["contradiction_weight"] * 10)
    stability_score = max(0, min(100, quality["continuity_integrity_score"] - contradiction_volatility // 2))
    summary: dict[str, Any] = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "stability_authority": "advisory_only",
        "stability_note_count": _doc_count(COGNITIVE_STABILITY_DIR),
        "stability_score": stability_score,
        "frontier_resilience": quality["frontier_clarity_score"],
        "contradiction_volatility": contradiction_volatility,
        "continuity_robustness": quality["continuity_integrity_score"],
        "instability_propagation": pressure["pressure_trends"],
        "autonomous_correction_authority": "none",
        "safety": _safety(),
    }
    if write_outputs:
        summary["outputs"] = _write_outputs("cognitive_stability_summary", summary)
    return summary


def build_meta_cognition_summary(write_outputs: bool = True) -> dict[str, Any]:
    arbitration = build_cognition_arbitration_summary(write_outputs=False)
    proposals = build_proposal_history_summary(write_outputs=False)
    workload = build_workload_balancing_summary(write_outputs=False)
    fragmentation_score = arbitration["frontier_collision_count"] + workload["neglected_frontier_count"]
    summary: dict[str, Any] = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "meta_cognition_note_count": _doc_count(META_COGNITION_DIR),
        "fragmentation_score": fragmentation_score,
        "unresolved_cognition_count": arbitration["conflict_score"],
        "unresolved_contradiction_patterns": arbitration["contradiction_weight"],
        "stale_proposal_patterns": proposals["stale_proposal_count"],
        "cognition_persistence_analysis": "meta-cognition observes cognition state without mutating governance or conclusions",
        "self_modification_authority": "none",
        "safety": _safety(),
    }
    if write_outputs:
        summary["outputs"] = _write_outputs("meta_cognition_summary", summary)
    return summary


def build_cognitive_compression_summary(write_outputs: bool = True) -> dict[str, Any]:
    entity = build_entity_relationship_summary(write_outputs=False)
    timeline = build_cognition_timeline_summary(write_outputs=False)
    proposals = build_proposal_history_summary(write_outputs=False)
    clusters = [
        "frontier_history",
        "contradiction_timeline",
        "proposal_cluster",
    ]
    summary: dict[str, Any] = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "compression_authority": "bounded_summary_only",
        "compression_note_count": _doc_count(COGNITIVE_COMPRESSION_DIR),
        "compressed_cluster_count": len(clusters),
        "compression_clusters": clusters,
        "frontier_history_compression": timeline["frontier_evolution"],
        "contradiction_timeline_compression": timeline["contradiction_evolution"],
        "proposal_cluster_compression": proposals["state_counts"],
        "entity_cluster_compression": entity["canonical_entity_clusters"],
        "safety": _safety(),
    }
    if write_outputs:
        summary["outputs"] = _write_outputs("cognitive_compression_summary", summary)
    return summary


def build_strategic_routing_summary(write_outputs: bool = True) -> dict[str, Any]:
    heatmap = build_research_heatmap_summary(write_outputs=False)
    workload = build_workload_balancing_summary(write_outputs=False)
    cross_frontier = build_cross_frontier_intelligence_summary(write_outputs=False)
    high_leverage = [
        heatmap["hottest_frontier"].get("title", "UNKNOWN"),
        "EV blindness / replay starvation intersection",
        "contradiction pressure / continuity drift intersection",
    ]
    summary: dict[str, Any] = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "routing_note_count": _doc_count(STRATEGIC_ROUTING_DIR),
        "high_leverage_frontiers": high_leverage,
        "cognition_bottlenecks": workload["workload_hotspots"],
        "frontier_intersections": cross_frontier["dependency_graph"],
        "strategic_operator_route": "review highest contradiction pressure, then compress linked frontier/proposal context",
        "execution_authority": "none",
        "autonomous_reprioritization_authority": "none",
        "safety": _safety(),
    }
    if write_outputs:
        summary["outputs"] = _write_outputs("strategic_routing_summary", summary)
    return summary


def build_long_horizon_continuity_summary(write_outputs: bool = True) -> dict[str, Any]:
    memory = build_cognition_memory_summary(write_outputs=False, append_snapshot=False)
    pressure = build_pressure_history_summary(write_outputs=False)
    timeline = build_cognition_timeline_summary(write_outputs=False)
    summary: dict[str, Any] = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "long_horizon_note_count": _doc_count(LONG_HORIZON_DIR),
        "theory_persistence": memory["cognition_drift_history"],
        "contradiction_lifespan": {
            "unresolved_duration_hours": pressure["unresolved_duration_hours"],
            "contradiction_evolution": timeline["contradiction_evolution"],
        },
        "frontier_durability": timeline["frontier_evolution"],
        "continuity_lifespan": memory["operator_review_history"],
        "cognition_aging": timeline["drift_progression"],
        "governance_mutation_authority": "none",
        "safety": _safety(),
    }
    if write_outputs:
        summary["outputs"] = _write_outputs("long_horizon_continuity_summary", summary)
    return summary


def build_session_guidance_summary(write_outputs: bool = True) -> dict[str, Any]:
    pressure = build_frontier_pressure_summary(write_outputs=False)
    proposal = build_proposal_queue_summary(write_outputs=False)
    highest = pressure.get("highest_pressure") or {}
    first_proposal = proposal["proposals"][0] if proposal["proposals"] else {}
    summary: dict[str, Any] = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "frontier": highest.get("title", "UNKNOWN"),
        "frontier_urgency": highest.get("urgency", "UNKNOWN"),
        "proposal": first_proposal.get("title", "NONE"),
        "unresolved_contradiction_summary": f"{len(pressure['contradiction_escalations'])} contradiction pressure item(s) require operator attention.",
        "stale_cognition_warning": f"{len(pressure['stale_frontiers']) + proposal['stale_count']} stale cognition item(s) detected.",
        "next_best_cognition_action": "Review contradiction pressure first, then inspect the linked DRAFT proposal for operator review.",
        "safety": _safety(),
    }
    if write_outputs:
        summary["outputs"] = _write_outputs("session_guidance_summary", summary)
    return summary


def build_cognition_status(write_outputs: bool = True) -> dict[str, Any]:
    summary: dict[str, Any] = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "frontier_pressure": build_frontier_pressure_summary(write_outputs=False),
        "proposal_queue": build_proposal_queue_summary(write_outputs=False),
        "session_guidance": build_session_guidance_summary(write_outputs=False),
        "drift_detection": build_drift_summary(write_outputs=False),
        "knowledge_graph": build_knowledge_graph_summary(write_outputs=False),
        "cognition_memory": build_cognition_memory_summary(write_outputs=False, append_snapshot=False),
        "pressure_history": build_pressure_history_summary(write_outputs=False),
        "proposal_history": build_proposal_history_summary(write_outputs=False),
        "cognition_timeline": build_cognition_timeline_summary(write_outputs=False),
        "research_heatmap": build_research_heatmap_summary(write_outputs=False),
        "agent_coordination": build_agent_coordination_summary(write_outputs=False),
        "cognition_arbitration": build_cognition_arbitration_summary(write_outputs=False),
        "cross_frontier_intelligence": build_cross_frontier_intelligence_summary(write_outputs=False),
        "entity_relationships": build_entity_relationship_summary(write_outputs=False),
        "multi_agent_timeline": build_multi_agent_timeline_summary(write_outputs=False),
        "workload_balancing": build_workload_balancing_summary(write_outputs=False),
        "cognition_quality": build_cognition_quality_summary(write_outputs=False),
        "emergent_patterns": build_emergent_pattern_summary(write_outputs=False),
        "cognition_cascades": build_cognition_cascade_summary(write_outputs=False),
        "cognitive_stability": build_cognitive_stability_summary(write_outputs=False),
        "meta_cognition": build_meta_cognition_summary(write_outputs=False),
        "cognitive_compression": build_cognitive_compression_summary(write_outputs=False),
        "strategic_routing": build_strategic_routing_summary(write_outputs=False),
        "long_horizon_continuity": build_long_horizon_continuity_summary(write_outputs=False),
        "continuous_cognition_loop": {
            "status": "bounded",
            "flow": "observation -> cognition pressure -> proposal queue -> session guidance -> operator review -> continuity update",
            "recursive_self_improvement_enabled": False,
            "autonomous_governance_mutation_enabled": False,
        },
        "safety": _safety(),
    }
    if write_outputs:
        summary["outputs"] = _write_outputs("cognition_status", summary)
    return summary


def write_cognition_dashboard(status: dict[str, Any] | None = None, output_dir: Path = COGNITION_DASHBOARD_DIR) -> dict[str, str]:
    status = status or build_cognition_status(write_outputs=False)
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "cognition_status.json"
    html_path = output_dir / "index.html"
    json_path.write_text(json.dumps(status, indent=2, default=str), encoding="utf-8")
    fp = status["frontier_pressure"]
    pq = status["proposal_queue"]
    sg = status["session_guidance"]
    kg = status["knowledge_graph"]
    cm = status["cognition_memory"]
    ph = status["pressure_history"]
    prh = status["proposal_history"]
    heat = status["research_heatmap"]
    ac = status["agent_coordination"]
    arb = status["cognition_arbitration"]
    xfi = status["cross_frontier_intelligence"]
    er = status["entity_relationships"]
    wb = status["workload_balancing"]
    cq = status["cognition_quality"]
    ep = status["emergent_patterns"]
    cc = status["cognition_cascades"]
    cs = status["cognitive_stability"]
    mc = status["meta_cognition"]
    comp = status["cognitive_compression"]
    sr = status["strategic_routing"]
    lh = status["long_horizon_continuity"]
    html_body = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Hermes Cognition Dashboard</title>
  <style>
    :root {{ color-scheme: dark; font-family: Segoe UI, Arial, sans-serif; background: #111418; color: #e6edf3; }}
    body {{ margin: 0; padding: 24px; background: #111418; }}
    main {{ max-width: 1180px; margin: 0 auto; }}
    h1 {{ font-size: 28px; margin: 0 0 8px; }}
    h2 {{ font-size: 16px; margin: 0 0 12px; color: #9fb3c8; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 12px; }}
    .panel {{ border: 1px solid #303844; border-radius: 8px; padding: 16px; background: #171b21; }}
    .value {{ font-size: 24px; font-weight: 700; margin: 6px 0; }}
    .warn {{ color: #ffcc66; }}
    .ok {{ color: #7ee787; }}
    .muted {{ color: #9aa7b2; }}
    code {{ color: #a5d6ff; }}
  </style>
</head>
<body>
<main>
  <h1>Hermes Cognition Dashboard</h1>
  <p class="muted">localhost/read-only export. Advisory-only. No runtime authority, no replay execution, no truth mutation.</p>
  <div class="grid">
    <section class="panel"><h2>Frontier Pressure</h2><div class="value warn">{html.escape(str(fp["highest_pressure"].get("urgency", "UNKNOWN")))}</div><p>{html.escape(str(fp["highest_pressure"].get("title", "UNKNOWN")))}</p></section>
    <section class="panel"><h2>Proposal Queue</h2><div class="value">{pq["proposal_count"]}</div><p>DRAFT: {pq["draft_count"]} | Non-DRAFT: {pq["non_draft_count"]}</p></section>
    <section class="panel"><h2>Contradiction Hotspots</h2><div class="value warn">{len(fp["contradiction_escalations"])}</div><p>Operator review required before promotion.</p></section>
    <section class="panel"><h2>Stale Cognition Zones</h2><div class="value">{len(fp["stale_frontiers"]) + pq["stale_count"]}</div><p>Weak-signal-only drift detection.</p></section>
    <section class="panel"><h2>Current Cognition Focus</h2><p>{html.escape(sg["next_best_cognition_action"])}</p></section>
    <section class="panel"><h2>Knowledge Graph</h2><div class="value ok">{kg["total_link_count"]}</div><p>Backlink references across governed cognition folders.</p></section>
    <section class="panel"><h2>Cognition Memory</h2><div class="value">{cm["frontier_memory_count"] + cm["proposal_memory_count"] + cm["contradiction_memory_count"]}</div><p>{html.escape(cm["memory_scope"])}</p></section>
    <section class="panel"><h2>Pressure History</h2><div class="value warn">{ph["pressure_history_count"]}</div><p>Escalation detected: {html.escape(str(ph["escalation_detected"]))}</p></section>
    <section class="panel"><h2>Proposal Lifecycle</h2><div class="value">{prh["proposal_count"]}</div><p>States: {html.escape(", ".join(prh["allowed_states"]))}</p></section>
    <section class="panel"><h2>Cognition Heatmap</h2><div class="value warn">{len(heat["operator_attention_hotspots"])}</div><p>{html.escape(str(heat["hottest_frontier"].get("title", "UNKNOWN")))}</p></section>
    <section class="panel"><h2>Agent Coordination</h2><div class="value">{ac["agent_role_count"]}</div><p>Frontier owners: {ac["frontier_ownership_count"]}</p></section>
    <section class="panel"><h2>Cognition Arbitration</h2><div class="value warn">{arb["conflict_score"]}</div><p>{html.escape(arb["arbitration_authority"])}</p></section>
    <section class="panel"><h2>Cross-Frontier Intelligence</h2><div class="value">{xfi["dependency_edge_count"]}</div><p>Pressure propagation only; no causal claims.</p></section>
    <section class="panel"><h2>Entity Relationships</h2><div class="value ok">{er["relationship_edge_count"]}</div><p>Canonical entities: {er["entity_count"]}</p></section>
    <section class="panel"><h2>Workload Hotspots</h2><div class="value warn">{len(wb["workload_hotspots"])}</div><p>Proposal backlog: {wb["proposal_backlog_count"]}</p></section>
    <section class="panel"><h2>Cognition Quality</h2><div class="value ok">{cq["continuity_integrity_score"]}</div><p>Weak-signal-only scoring.</p></section>
    <section class="panel"><h2>Emergent Patterns</h2><div class="value warn">{ep["motif_count"]}</div><p>{html.escape(ep["pattern_authority"])}</p></section>
    <section class="panel"><h2>Cognition Cascades</h2><div class="value">{cc["cascade_edge_count"]}</div><p>No autonomous conclusions.</p></section>
    <section class="panel"><h2>Cognitive Stability</h2><div class="value ok">{cs["stability_score"]}</div><p>Contradiction volatility: {cs["contradiction_volatility"]}</p></section>
    <section class="panel"><h2>Meta Cognition</h2><div class="value warn">{mc["unresolved_cognition_count"]}</div><p>No self-modification authority.</p></section>
    <section class="panel"><h2>Cognition Compression</h2><div class="value">{comp["compressed_cluster_count"]}</div><p>{html.escape(comp["compression_authority"])}</p></section>
    <section class="panel"><h2>Strategic Routing</h2><div class="value warn">{len(sr["high_leverage_frontiers"])}</div><p>No execution authority.</p></section>
    <section class="panel"><h2>Long Horizon Continuity</h2><div class="value">{lh["long_horizon_note_count"]}</div><p>No governance mutation.</p></section>
  </div>
  <p class="muted">Generated: <code>{html.escape(status["generated_at"])}</code></p>
</main>
</body>
</html>
"""
    html_path.write_text(html_body, encoding="utf-8")
    return {"html_path": str(html_path), "json_path": str(json_path)}
