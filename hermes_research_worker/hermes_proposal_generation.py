"""
Bounded emergent proposal generation for Hermes.

This module reads governed cognition summaries and writes DRAFT-only research
proposal notes. It has no runtime authority, no replay authority, and no fact
promotion authority.
"""

from __future__ import annotations

import datetime
import json
import re
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT


GENERATED_PROPOSAL_DIR = OBSIDIAN_VAULT / "18_COGNITION_PROPOSALS" / "generated"
PROPOSAL_ROOT_DIR = OBSIDIAN_VAULT / "18_COGNITION_PROPOSALS"
PROPOSAL_OUTPUT_DIR = HERMES / "outputs" / "proposals"
LATEST_PROPOSALS_JSON = PROPOSAL_OUTPUT_DIR / "latest_generated_proposals.json"
COGNITION_INDEX_DIR = HERMES / "outputs" / "cognition_index"
LATEST_FAST_PROPOSALS_JSON = PROPOSAL_OUTPUT_DIR / "latest_fast_generated_proposals.json"
FAST_GENERATION_TRACE_JSON = PROPOSAL_OUTPUT_DIR / "fast_generation_trace.json"

PROHIBITED_ACTIONS = [
    "No autonomous trading",
    "No autonomous replay execution",
    "No autonomous truth mutation",
    "No autonomous governance mutation",
    "No automatic approval",
]

PROPOSAL_TEMPLATES: list[dict[str, Any]] = [
    {
        "title": "Replay Continuity Stress Metric",
        "required_signals": ["replay_starvation", "ev_blindness"],
        "source_signals": ["replay_starvation", "ev_blindness"],
        "synthesis_logic": "Replay starvation + EV blindness -> candidate continuity stress metric for replay review quality.",
        "linked_entities": ["ENTITY_REPLAY_STARVATION", "ENTITY_EV_BLINDNESS"],
        "linked_frontiers": ["FRONTIER_EV_BLINDNESS"],
        "linked_contradictions": ["PRESSURE_CONTRADICTION_ZONES"],
        "why_it_matters": "Replay review may remain underpowered when EV lineage is missing or discontinuous.",
        "suggested_next_review": "Review replay evidence lineage and decide whether a continuity stress metric is useful.",
    },
    {
        "title": "Continuity Contradiction Carry-Forward Audit",
        "required_signals": ["continuity_drift", "contradiction_pressure"],
        "source_signals": ["continuity_drift", "contradiction_pressure"],
        "synthesis_logic": "Continuity drift + contradiction pressure -> candidate audit for unresolved contradiction carry-forward.",
        "linked_entities": ["ENTITY_CONTINUITY_DRIFT", "ENTITY_CONTRADICTION_PRESSURE"],
        "linked_frontiers": ["FRONTIER_CONTINUITY_GAPS", "FRONTIER_CONTRADICTION_PRESSURE"],
        "linked_contradictions": ["PRESSURE_CONTRADICTION_ZONES"],
        "why_it_matters": "Long-lived contradictions can become harder to review when stale assumptions persist across sessions.",
        "suggested_next_review": "Compare contradiction memory against current compact-state continuity before promotion work.",
    },
    {
        "title": "Lifecycle Observability Fracture Review",
        "required_signals": ["observability_gap", "lifecycle_fracture"],
        "source_signals": ["observability_gap", "lifecycle_fracture"],
        "synthesis_logic": "Observability gap + lifecycle fracture -> candidate review of missing lifecycle visibility.",
        "linked_entities": ["ENTITY_OBSERVABILITY_GAP", "ENTITY_LIFECYCLE_FRACTURE"],
        "linked_frontiers": ["FRONTIER_OBSERVABILITY", "FRONTIER_LIFECYCLE_TIMING"],
        "linked_contradictions": [],
        "why_it_matters": "Lifecycle conclusions may be fragile when review artifacts do not expose state transitions.",
        "suggested_next_review": "Review lifecycle observability notes before drawing lifecycle timing conclusions.",
    },
    {
        "title": "Proposal Backlog Frontier Stall Review",
        "required_signals": ["proposal_backlog", "frontier_stall"],
        "source_signals": ["proposal_backlog", "frontier_stall"],
        "synthesis_logic": "Proposal backlog + frontier stall -> candidate review of blocked cognition throughput.",
        "linked_entities": ["ENTITY_CONTINUITY_DRIFT"],
        "linked_frontiers": ["FRONTIER_CONTINUITY_GAPS"],
        "linked_contradictions": [],
        "why_it_matters": "Unreviewed proposals may correlate with frontier stagnation and operator attention bottlenecks.",
        "suggested_next_review": "Review oldest DRAFT proposals and decide whether any should be rejected, archived, or escalated.",
    },
]


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def _slug(title: str) -> str:
    return _normalize(title).upper()


def _flatten(value: Any) -> str:
    return _normalize(json.dumps(value, sort_keys=True, default=str))


def _title_from_note(path: Path) -> str | None:
    if not path.exists():
        return None
    text = path.read_text(encoding="utf-8", errors="replace")
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
        if line.lower().startswith("title:"):
            return line.split(":", 1)[1].strip()
    return None


def collect_existing_proposal_titles(
    proposal_root: Path = PROPOSAL_ROOT_DIR,
    generated_dir: Path = GENERATED_PROPOSAL_DIR,
) -> set[str]:
    titles: set[str] = set()
    for directory in [proposal_root, generated_dir]:
        if not directory.exists():
            continue
        for path in sorted(directory.glob("*.md")):
            title = _title_from_note(path)
            if title:
                titles.add(title)
    return titles


def synthesize_proposal_candidates(
    cognition_signals: dict[str, Any],
    *,
    existing_titles: set[str] | None = None,
    max_proposals: int = 3,
    min_signal_strength: int = 2,
    created_at: str | None = None,
) -> list[dict[str, Any]]:
    if max_proposals <= 0:
        return []
    existing_titles = existing_titles or set()
    signal_text = _flatten(cognition_signals)
    created_at = created_at or _now_iso()
    proposals: list[dict[str, Any]] = []

    for index, template in enumerate(PROPOSAL_TEMPLATES, start=1):
        if len(proposals) >= max_proposals:
            break
        if template["title"] in existing_titles:
            continue
        matched = [signal for signal in template["required_signals"] if signal in signal_text]
        if len(matched) < min_signal_strength:
            continue
        proposals.append({
            "proposal_id": f"GEN-{_slug(template['title'])}",
            "title": template["title"],
            "created_at": created_at,
            "status": "DRAFT",
            "truth_status": "unverified",
            "confidence": "weak_signal",
            "operator_review": "required",
            "source_signals": template["source_signals"],
            "synthesis_logic": template["synthesis_logic"],
            "linked_entities": template["linked_entities"],
            "linked_frontiers": template["linked_frontiers"],
            "linked_contradictions": template["linked_contradictions"],
            "why_it_matters": template["why_it_matters"],
            "suggested_next_review": template["suggested_next_review"],
            "prohibited_actions": PROHIBITED_ACTIONS,
            "governance_safety_note": (
                "Generated proposal is DRAFT-only, unverified, weak-signal, and requires operator review. "
                "It grants no replay, trading, truth-promotion, or governance authority."
            ),
            "generation_rank": index,
        })
    return proposals


def _proposal_note(proposal: dict[str, Any]) -> str:
    lines = [
        f"# {proposal['title']}",
        "",
        f"title: {proposal['title']}",
        f"proposal_id: {proposal['proposal_id']}",
        f"created_at: {proposal['created_at']}",
        "status: DRAFT",
        "truth_status: unverified",
        "confidence: weak_signal",
        "operator_review: required",
        f"source_signals: {', '.join(proposal['source_signals'])}",
        "",
        "## Source Signals",
        *[f"- {signal}" for signal in proposal["source_signals"]],
        "",
        "## Synthesis Logic",
        proposal["synthesis_logic"],
        "",
        "## Linked Entities",
        *[f"- [[{entity}]]" for entity in proposal["linked_entities"]],
        "",
        "## Linked Frontiers",
        *[f"- [[{frontier}]]" for frontier in proposal["linked_frontiers"]],
        "",
        "## Linked Contradictions",
        *([f"- [[{item}]]" for item in proposal["linked_contradictions"]] or ["- none"]),
        "",
        "## Why It Matters",
        proposal["why_it_matters"],
        "",
        "## Suggested Next Review",
        proposal["suggested_next_review"],
        "",
        "## Prohibited Actions",
        *[f"- {action}" for action in proposal["prohibited_actions"]],
        "",
        "## Governance Safety Note",
        proposal["governance_safety_note"],
        "",
    ]
    return "\n".join(lines)


def write_generated_proposals(
    proposals: list[dict[str, Any]],
    *,
    generated_dir: Path = GENERATED_PROPOSAL_DIR,
    output_dir: Path = PROPOSAL_OUTPUT_DIR,
    json_name: str = "latest_generated_proposals.json",
) -> dict[str, Any]:
    generated_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)
    proposal_paths: list[str] = []
    for proposal in proposals:
        path = generated_dir / f"{proposal['proposal_id']}.md"
        path.write_text(_proposal_note(proposal), encoding="utf-8")
        proposal_paths.append(str(path))

    json_path = output_dir / json_name
    payload = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "proposal_count": len(proposals),
        "proposal_titles": [proposal["title"] for proposal in proposals],
        "proposals": proposals,
        "proposal_paths": proposal_paths,
        "json_path": str(json_path),
        "safety": {
            "runtime_behavior_changed": False,
            "live_behavior_changed": False,
            "trading_runtime_modified": False,
            "replay_logic_modified": False,
            "runtime_repo_modified": False,
            "autonomous_trading_enabled": False,
            "autonomous_replay_execution_enabled": False,
            "autonomous_truth_mutation_enabled": False,
            "autonomous_governance_mutation_enabled": False,
        },
    }
    json_path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    return {"json_path": str(json_path), "proposal_paths": proposal_paths, "payload": payload}


def build_cognition_signals() -> dict[str, Any]:
    from hermes_cognition_runtime import build_cognition_status

    return build_cognition_status(write_outputs=False)


def generate_proposals(max_proposals: int = 3) -> dict[str, Any]:
    existing_titles = collect_existing_proposal_titles()
    cognition_signals = build_cognition_signals()
    proposals = synthesize_proposal_candidates(
        cognition_signals,
        existing_titles=existing_titles,
        max_proposals=max_proposals,
    )
    result = write_generated_proposals(proposals)
    result["payload"]["skipped_duplicate_titles"] = sorted(existing_titles)
    result["payload"]["max_proposals"] = max_proposals
    result["payload"]["duplicate_prevention_enabled"] = True
    result["payload"]["automatic_approval_enabled"] = False
    LATEST_PROPOSALS_JSON.write_text(json.dumps(result["payload"], indent=2, default=str), encoding="utf-8")
    return result["payload"]


def _json_load(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _proposal_safety() -> dict[str, bool]:
    return {
        "runtime_behavior_changed": False,
        "live_behavior_changed": False,
        "trading_runtime_modified": False,
        "replay_logic_modified": False,
        "runtime_repo_modified": False,
        "protected_runtime_repo_scanned": False,
        "broad_vault_scan_fallback_used": False,
        "autonomous_trading_enabled": False,
        "autonomous_replay_execution_enabled": False,
        "autonomous_truth_mutation_enabled": False,
        "autonomous_governance_mutation_enabled": False,
        "secrets_exposed": False,
    }


def _required_index_paths(index_dir: Path) -> dict[str, Path]:
    return {
        "frontier_candidate_index": index_dir / "frontier_candidate_index.json",
        "proposal_candidate_index": index_dir / "proposal_candidate_index.json",
        "entity_link_index": index_dir / "entity_link_index.json",
        "scan_summary": index_dir / "scan_summary.json",
    }


def _missing_fast_index_payload(index_dir: Path, output_dir: Path) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    missing = [str(path) for path in _required_index_paths(index_dir).values() if not path.exists()]
    payload = {
        "generated_at": _now_iso(),
        "status": "INDEX_MISSING",
        "authority": "advisory_only",
        "proposal_count": 0,
        "proposal_titles": [],
        "proposals": [],
        "source_candidate_count": 0,
        "missing_index_files": missing,
        "next_action": "Run hermes --cognition-index before fast proposal generation.",
        "index_dir": str(index_dir),
        "json_path": str(output_dir / "latest_fast_generated_proposals.json"),
        "trace_path": str(output_dir / "fast_generation_trace.json"),
        "duplicate_prevention_enabled": True,
        "automatic_approval_enabled": False,
        "safety": _proposal_safety(),
    }
    (output_dir / "latest_fast_generated_proposals.json").write_text(
        json.dumps(payload, indent=2, default=str),
        encoding="utf-8",
    )
    (output_dir / "fast_generation_trace.json").write_text(
        json.dumps({"status": "INDEX_MISSING", "missing_index_files": missing, "source_candidates": []}, indent=2),
        encoding="utf-8",
    )
    return payload


def _candidate_value(candidate: dict[str, Any]) -> int:
    text = _flatten(candidate)
    score = 0
    for token in [
        "p0",
        "blocking",
        "high",
        "pressure",
        "contradiction",
        "frontier",
        "generated",
        "gap",
        "proposal_backlog",
        "frontier_stall",
    ]:
        if token in text:
            score += 1
    return score


def _is_candidate_allowed(candidate: dict[str, Any], *, include_archived: bool, include_stale: bool) -> bool:
    text = _flatten(candidate)
    if not include_archived and "archive" in text:
        return False
    if not include_stale and "stale" in text and "pressure" not in text:
        return False
    return True


def _index_candidates(
    index_payloads: dict[str, dict[str, Any]],
    *,
    max_source_candidates: int,
    include_archived: bool = False,
    include_stale: bool = False,
) -> list[dict[str, Any]]:
    frontier = index_payloads["frontier_candidate_index"]
    proposal = index_payloads["proposal_candidate_index"]
    ordered_groups = [
        frontier.get("pressure_notes", []),
        frontier.get("frontiers", []),
        frontier.get("contradictions", []),
        proposal.get("generated_proposals", []),
        proposal.get("proposals", []),
        frontier.get("canonical_entities", []),
        frontier.get("recently_modified", []),
    ]
    selected: list[dict[str, Any]] = []
    seen: set[str] = set()
    for group in ordered_groups:
        if not isinstance(group, list):
            continue
        for candidate in sorted(group, key=lambda item: (-_candidate_value(item), item.get("relative_path", ""))):
            if not isinstance(candidate, dict):
                continue
            key = candidate.get("relative_path") or candidate.get("title") or json.dumps(candidate, sort_keys=True)
            if key in seen:
                continue
            if not _is_candidate_allowed(candidate, include_archived=include_archived, include_stale=include_stale):
                continue
            seen.add(key)
            selected.append(candidate)
            if len(selected) >= max_source_candidates:
                return selected
    return selected


def _signals_from_index_candidates(
    candidates: list[dict[str, Any]],
    index_payloads: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    return {
        "source": "fast_cognition_index",
        "source_candidates": candidates,
        "entity_links": index_payloads["entity_link_index"].get("wiki_link_index", {}),
        "scan_summary": index_payloads["scan_summary"],
        "candidate_titles": [candidate.get("title") for candidate in candidates],
        "candidate_summaries": [candidate.get("short_summary") for candidate in candidates],
        "candidate_links": [candidate.get("wiki_links", []) for candidate in candidates],
    }


def generate_fast_proposals(
    *,
    index_dir: Path = COGNITION_INDEX_DIR,
    output_dir: Path = PROPOSAL_OUTPUT_DIR,
    generated_dir: Path = GENERATED_PROPOSAL_DIR,
    proposal_root: Path = PROPOSAL_ROOT_DIR,
    max_source_candidates: int = 25,
    max_proposals: int = 3,
    min_signal_overlap: int = 2,
    include_archived: bool = False,
    include_stale: bool = False,
) -> dict[str, Any]:
    index_dir = Path(index_dir)
    output_dir = Path(output_dir)
    generated_dir = Path(generated_dir)
    proposal_root = Path(proposal_root)
    paths = _required_index_paths(index_dir)
    if any(not path.exists() for path in paths.values()):
        return _missing_fast_index_payload(index_dir, output_dir)

    index_payloads = {name: _json_load(path) for name, path in paths.items()}
    source_candidates = _index_candidates(
        index_payloads,
        max_source_candidates=max(0, max_source_candidates),
        include_archived=include_archived,
        include_stale=include_stale,
    )
    existing_titles = collect_existing_proposal_titles(proposal_root=proposal_root, generated_dir=generated_dir)
    cognition_signals = _signals_from_index_candidates(source_candidates, index_payloads)
    proposals = synthesize_proposal_candidates(
        cognition_signals,
        existing_titles=existing_titles,
        max_proposals=max_proposals,
        min_signal_strength=min_signal_overlap,
    )
    result = write_generated_proposals(
        proposals,
        generated_dir=generated_dir,
        output_dir=output_dir,
        json_name="latest_fast_generated_proposals.json",
    )
    payload = result["payload"]
    payload.update({
        "status": "OK",
        "source": "fast_cognition_index",
        "source_candidate_count": len(source_candidates),
        "max_source_candidates": max_source_candidates,
        "max_proposals": max_proposals,
        "min_signal_overlap": min_signal_overlap,
        "skipped_duplicate_titles": sorted(existing_titles),
        "duplicate_prevention_enabled": True,
        "automatic_approval_enabled": False,
        "broad_vault_scan_fallback_used": False,
        "index_paths": {name: str(path) for name, path in paths.items()},
        "trace_path": str(output_dir / "fast_generation_trace.json"),
        "json_path": str(output_dir / "latest_fast_generated_proposals.json"),
        "safety": _proposal_safety(),
    })
    trace = {
        "generated_at": _now_iso(),
        "status": "OK",
        "source": "fast_cognition_index",
        "source_candidate_count": len(source_candidates),
        "source_candidates": source_candidates,
        "proposal_titles": payload["proposal_titles"],
        "skipped_duplicate_titles": payload["skipped_duplicate_titles"],
        "broad_vault_scan_fallback_used": False,
        "protected_runtime_repo_scanned": False,
    }
    (output_dir / "latest_fast_generated_proposals.json").write_text(
        json.dumps(payload, indent=2, default=str),
        encoding="utf-8",
    )
    (output_dir / "fast_generation_trace.json").write_text(
        json.dumps(trace, indent=2, default=str),
        encoding="utf-8",
    )
    LATEST_PROPOSALS_JSON.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    return payload


def proposal_generation_status(use_index: bool = False) -> dict[str, Any]:
    generated_titles = collect_existing_proposal_titles(generated_dir=GENERATED_PROPOSAL_DIR)
    latest = {}
    latest_path = LATEST_FAST_PROPOSALS_JSON if use_index else LATEST_PROPOSALS_JSON
    if latest_path.exists():
        latest = json.loads(latest_path.read_text(encoding="utf-8"))
    return {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "generated_dir": str(GENERATED_PROPOSAL_DIR),
        "latest_json_path": str(latest_path),
        "generated_note_count": len(list(GENERATED_PROPOSAL_DIR.glob("*.md"))) if GENERATED_PROPOSAL_DIR.exists() else 0,
        "latest_proposal_count": latest.get("proposal_count", 0),
        "latest_proposal_titles": latest.get("proposal_titles", []),
        "use_index": use_index,
        "source_candidate_count": latest.get("source_candidate_count", 0),
        "broad_vault_scan_fallback_used": latest.get("broad_vault_scan_fallback_used", False),
        "known_titles": sorted(generated_titles),
        "duplicate_prevention_enabled": True,
        "automatic_approval_enabled": False,
        "runtime_repo_scanned": False,
        "protected_runtime_repo_scanned": False,
    }
