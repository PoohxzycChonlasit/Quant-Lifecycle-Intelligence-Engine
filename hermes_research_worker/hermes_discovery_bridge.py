"""Bridge discovery candidates into governed weak-signal syntheses.

Phase 51F connects already-created discovery candidate notes to the existing
research bridge/proposal flow. It reads local candidate notes and cognition
index outputs only. It does not browse, scan protected runtime code, promote
truth, execute replay, or grant trading authority.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import re
from pathlib import Path
from typing import Any

from bridge_pipeline_gate import (
    check_bridge_gate,
    compute_bridge_cluster_key,
    record_bridge_gate_decision,
)
from discovery_query_cooldown import DISCOVERY_COOLDOWN_DIR
from hermes_external_watchlist import is_noise_query
from hermes_paths import HERMES, OBSIDIAN_VAULT
from ingestion_dedup_gate import INGESTION_GATE_DIR


OUTPUT_DIR = HERMES / "outputs" / "external_watchlist"
COGNITION_INDEX_DIR = HERMES / "outputs" / "cognition_index"
LATEST_DISCOVERY_BRIDGE = OUTPUT_DIR / "latest_discovery_bridge.json"
DISCOVERY_BRIDGE_STATUS = OUTPUT_DIR / "discovery_bridge_status.json"
DISCOVERY_BRIDGE_DIGEST = OUTPUT_DIR / "latest_discovery_bridge_digest.json"
GENERATED_PROPOSAL_DIR = OBSIDIAN_VAULT / "18_COGNITION_PROPOSALS" / "generated"

STOPWORDS = {
    "and", "the", "for", "from", "with", "candidate", "discovery", "status",
    "draft", "truth", "trust", "source", "operator", "review", "required",
    "weak", "signal", "confidence", "provider", "query", "category",
}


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


def _read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str), encoding="utf-8")


def _slug(text: str, limit: int = 96) -> str:
    slug = re.sub(r"[^A-Za-z0-9]+", "_", text.strip()).strip("_").upper()
    return slug[:limit] or "UNTITLED"


def _hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def _tokens(text: str) -> set[str]:
    return {
        token
        for token in re.findall(r"[a-z0-9_]+", text.lower())
        if len(token) > 2 and token not in STOPWORDS
    }


def _field(text: str, name: str, fallback: str = "") -> str:
    prefix = f"{name.lower()}:"
    for line in text.splitlines():
        if line.lower().startswith(prefix):
            return line.split(":", 1)[1].strip()
    return fallback


def _title(text: str, fallback: str) -> str:
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return _field(text, "title", fallback)


def _load_candidates(vault_root: Path) -> list[dict[str, Any]]:
    candidate_dir = Path(vault_root) / "50_EXTERNAL_RESEARCH" / "INGESTION_QUEUE" / "discovery_candidates"
    if not candidate_dir.exists():
        return []
    candidates: list[dict[str, Any]] = []
    for path in sorted(candidate_dir.glob("DISCOVERY-*.md")):
        text = path.read_text(encoding="utf-8", errors="replace")
        title = _title(text, path.stem)
        query = _field(text, "query")
        provider_url = _field(text, "provider_url")
        candidates.append(
            {
                "title": title,
                "path": str(path),
                "text": text,
                "discovery_provider": _field(text, "discovery_provider", "UNKNOWN"),
                "trust_status": _field(text, "trust_status", "CANDIDATE_SOURCE"),
                "truth_status": _field(text, "truth_status", "unverified"),
                "confidence": _field(text, "confidence", "weak_signal"),
                "operator_review": _field(text, "operator_review", "required"),
                "source_type": _field(text, "source_type", "UNKNOWN"),
                "priority": _field(text, "priority", "P2"),
                "category": _field(text, "category", "external_discovery"),
                "query": query,
                "provider_url": provider_url,
                "noise_risk": is_noise_query(" ".join([title, query, provider_url])),
            }
        )
    return candidates


def _index_records(index_dir: Path) -> list[dict[str, Any]]:
    frontier = _read_json(Path(index_dir) / "frontier_candidate_index.json")
    proposal = _read_json(Path(index_dir) / "proposal_candidate_index.json")
    groups = [
        ("frontier", frontier.get("frontiers", [])),
        ("contradiction", frontier.get("contradictions", [])),
        ("entity", frontier.get("canonical_entities", [])),
        ("pressure", frontier.get("pressure_notes", [])),
        ("generated_proposal", proposal.get("generated_proposals", [])),
        ("proposal", proposal.get("proposals", [])),
    ]
    records: list[dict[str, Any]] = []
    for group, items in groups:
        if not isinstance(items, list):
            continue
        for item in items:
            if not isinstance(item, dict):
                continue
            text = " ".join(
                [
                    item.get("title", ""),
                    item.get("relative_path", ""),
                    item.get("short_summary", ""),
                    " ".join(item.get("wiki_links", [])),
                ]
            )
            records.append({**item, "group": group, "tokens": sorted(_tokens(text))})
    return records


def _normalized_entity_name(record: dict[str, Any]) -> str:
    rel_stem = Path(record.get("relative_path", "")).stem
    if rel_stem.startswith("ENTITY_"):
        return rel_stem
    title_slug = _slug(record.get("title", ""))
    if "OBSERVABILITY" in title_slug:
        return "ENTITY_OBSERVABILITY_GAP"
    if "REPLAY" in title_slug:
        return "ENTITY_REPLAY_STARVATION"
    if "LIFECYCLE" in title_slug:
        return "ENTITY_LIFECYCLE_FRACTURE"
    return title_slug


def _match_candidate(candidate: dict[str, Any], records: list[dict[str, Any]]) -> dict[str, Any]:
    text = " ".join([candidate["title"], candidate["query"], candidate["text"]])
    lower_text = text.lower()
    candidate_tokens = _tokens(text)
    matched_entities: list[str] = []
    matched_frontiers: list[str] = []
    matched_contradictions: list[str] = []
    matched_records: list[dict[str, Any]] = []
    for record in records:
        overlap = candidate_tokens & set(record["tokens"])
        if len(overlap) < 2:
            continue
        matched_records.append(
            {
                "title": record.get("title", ""),
                "relative_path": record.get("relative_path", ""),
                "group": record.get("group", ""),
                "overlap": sorted(overlap),
            }
        )
        rel_stem = Path(record.get("relative_path", "")).stem
        if record["group"] == "entity":
            matched_entities.append(_normalized_entity_name(record))
        if record["group"] == "frontier":
            matched_frontiers.append(rel_stem if rel_stem.startswith("FRONTIER_") else _slug(record.get("title", "")))
        if record["group"] in {"contradiction", "pressure"}:
            matched_contradictions.append(rel_stem if rel_stem else record.get("title", "CONTRADICTION_CANDIDATE"))
        for link in record.get("wiki_links", []):
            if link.startswith("ENTITY_"):
                matched_entities.append(link)
            if link.startswith("FRONTIER_"):
                matched_frontiers.append(link)
    if any(word in lower_text for word in ["queue", "fill", "execution", "order book", "microstructure"]):
        matched_entities.append("ENTITY_OBSERVABILITY_GAP")
        matched_frontiers.append("FRONTIER_OBSERVABILITY")
    if "replay" in lower_text or "continuity" in lower_text:
        matched_entities.append("ENTITY_REPLAY_STARVATION")
        matched_frontiers.append("FRONTIER_CONTINUITY_GAPS")
    if "lifecycle" in lower_text or "timing" in lower_text:
        matched_entities.append("ENTITY_LIFECYCLE_FRACTURE")
        matched_frontiers.append("FRONTIER_LIFECYCLE_TIMING")
    if "contradiction" in lower_text or "pressure" in lower_text:
        matched_contradictions.append("PRESSURE_CONTRADICTION_ZONES")

    def limited(values: list[str], count: int) -> list[str]:
        return sorted(set(item for item in values if item))[:count]

    return {
        "matched_entities": limited(matched_entities, 8),
        "matched_frontiers": limited(matched_frontiers, 8),
        "matched_contradictions": limited(matched_contradictions, 8),
        "matched_records": matched_records[:10],
    }


def _synthesis_title(candidate: dict[str, Any], match: dict[str, Any]) -> str:
    text = " ".join([candidate["title"], candidate["query"]]).lower()
    if "queue" in text and ("priority" in text or "fill" in text):
        return "Queue Priority Observability Frontier"
    if "replay" in text and "continuity" in text:
        return "Replay Continuity Discovery Bridge"
    if match["matched_frontiers"]:
        return f"Discovery Bridge - {match['matched_frontiers'][0]}"
    return f"Discovery Bridge - {candidate['title']}"


def _bridge_note_path(bridge_dir: Path, candidate: dict[str, Any], title: str) -> Path:
    return bridge_dir / f"BRIDGE-DISCOVERY-{_slug(title, 72)}-{_hash(candidate['path'])}.md"


def _write_bridge_note(bridge_dir: Path, candidate: dict[str, Any], match: dict[str, Any]) -> dict[str, Any]:
    title = _synthesis_title(candidate, match)
    path = _bridge_note_path(bridge_dir, candidate, title)
    bridge_dir.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# {title}",
        "",
        f"source_discovery_candidate: {candidate['path']}",
        f"discovery_provider: {candidate['discovery_provider']}",
        "external_truth_status: unverified",
        "trust_status: CANDIDATE_SOURCE",
        f"matched_entities: {', '.join(match['matched_entities']) or 'none'}",
        f"matched_frontiers: {', '.join(match['matched_frontiers']) or 'none'}",
        f"matched_contradictions: {', '.join(match['matched_contradictions']) or 'none'}",
        f"synthesis_candidate: {title}",
        "confidence: weak_signal",
        "operator_review: required",
        "",
        "## Why It Might Matter",
        "Discovery weak signal may connect an external source candidate to an internal cognition frontier for operator review.",
        "",
        "## Matched Records",
        *[f"- {item['title']} ({item['group']})" for item in match["matched_records"]],
        "",
        "## Prohibited Actions",
        "- No autonomous trading",
        "- No autonomous replay execution",
        "- No autonomous truth promotion",
        "- No auto-trust source promotion",
        "",
        "## no_truth_promotion_note",
        "This bridge is weak-signal only and does not promote the candidate or synthesis to FACT.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")
    return {
        "title": title,
        "note_path": str(path),
        "source_discovery_candidate": candidate["path"],
        "discovery_provider": candidate["discovery_provider"],
        "priority": candidate["priority"],
        "external_truth_status": "unverified",
        "trust_status": "CANDIDATE_SOURCE",
        "confidence": "weak_signal",
        "operator_review": "required",
        "matched_entities": match["matched_entities"],
        "matched_frontiers": match["matched_frontiers"],
        "matched_contradictions": match["matched_contradictions"],
        "noise_risk": candidate["noise_risk"],
    }


def _proposal_path(generated_dir: Path, bridge: dict[str, Any]) -> Path:
    return generated_dir / f"GEN-DISCOVERY-{_slug(bridge['title'], 76)}.md"


def _write_proposal(generated_dir: Path, bridge: dict[str, Any]) -> dict[str, Any]:
    path = _proposal_path(generated_dir, bridge)
    if path.exists():
        return {"duplicate": True, "title": bridge["title"], "path": str(path)}
    generated_dir.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# {bridge['title']}",
        "",
        f"title: {bridge['title']}",
        f"created_at: {_now_iso()}",
        "status: DRAFT",
        "truth_status: unverified",
        "confidence: weak_signal",
        "operator_review: required",
        f"source_discovery_bridge: {bridge['note_path']}",
        f"source_discovery_candidate: {bridge['source_discovery_candidate']}",
        "",
        "## Source Signals",
        f"- discovery_provider: {bridge['discovery_provider']}",
        f"- priority: {bridge['priority']}",
        "",
        "## Synthesis Logic",
        "Discovery candidate + internal cognition match -> DRAFT proposal for operator review.",
        "",
        "## Linked Entities",
        *[f"- [[{item}]]" for item in bridge["matched_entities"]],
        "",
        "## Linked Frontiers",
        *[f"- [[{item}]]" for item in bridge["matched_frontiers"]],
        "",
        "## Governance Safety Note",
        "Advisory-only DRAFT. No automatic approval, truth promotion, replay execution, or trading authority.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")
    return {"duplicate": False, "title": bridge["title"], "path": str(path), "status": "DRAFT", "truth_status": "unverified"}


def format_discovery_bridge_digest(payload: dict[str, Any]) -> str:
    """Format discovery bridge result as an intelligent Telegram digest card."""
    from hermes_telegram_formatter import format_discovery_bridge_intelligence_card
    return format_discovery_bridge_intelligence_card(payload)


def build_discovery_bridge(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    index_dir: Path = COGNITION_INDEX_DIR,
    output_dir: Path = OUTPUT_DIR,
    bridge_dir: Path | None = None,
    generated_proposal_dir: Path = GENERATED_PROPOSAL_DIR,
    create_proposals: bool = False,
    max_proposals: int = 3,
    gate_state_dir: Path = INGESTION_GATE_DIR,
    cooldown_registry_dir: Path = DISCOVERY_COOLDOWN_DIR,
    decisions_dir: Path | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    vault_root = Path(vault_root)
    output_dir = Path(output_dir)
    bridge_dir = Path(bridge_dir) if bridge_dir else vault_root / "50_EXTERNAL_RESEARCH" / "INGESTION_QUEUE" / "bridge_syntheses"
    candidates = _load_candidates(vault_root)
    records = _index_records(Path(index_dir))
    syntheses: list[dict[str, Any]] = []
    proposals: list[dict[str, Any]] = []
    gate_decisions: list[dict[str, Any]] = []
    duplicates_skipped = 0
    noise_blocked = 0
    gate_blocked = 0
    for candidate in candidates:
        match = _match_candidate(candidate, records)
        if not (match["matched_entities"] or match["matched_frontiers"] or match["matched_contradictions"]):
            continue
        title = _synthesis_title(candidate, match)
        matched_frontiers = match.get("matched_frontiers", [])
        primary_frontier = matched_frontiers[0] if matched_frontiers else ""
        cluster_key = compute_bridge_cluster_key(
            primary_frontier,
            title,
            candidate.get("query", ""),
        )
        gate = check_bridge_gate(
            item_type="bridge_synthesis",
            cluster_key=cluster_key,
            source_type="bridge",
            title=title,
            url=candidate.get("provider_url", ""),
            query=candidate.get("query", ""),
            batch_id=candidate.get("category", ""),
            representative_key=title,
            vault_dir=vault_root,
            gate_state_dir=Path(gate_state_dir),
            cooldown_registry_dir=Path(cooldown_registry_dir),
        )
        gate_decisions.append(gate)
        if gate["action"] == "SKIP":
            gate_blocked += 1
            record_bridge_gate_decision(gate, decisions_dir=decisions_dir, dry_run=dry_run)
            continue
        if dry_run:
            record_bridge_gate_decision(gate, decisions_dir=decisions_dir, dry_run=True, record_allowed=True)
            bridge = {
                "title": title,
                "note_path": str(_bridge_note_path(bridge_dir, candidate, title)),
                "source_discovery_candidate": candidate["path"],
                "discovery_provider": candidate["discovery_provider"],
                "priority": candidate["priority"],
                "external_truth_status": "unverified",
                "trust_status": "CANDIDATE_SOURCE",
                "confidence": "weak_signal",
                "operator_review": "required",
                "matched_entities": match["matched_entities"],
                "matched_frontiers": match["matched_frontiers"],
                "matched_contradictions": match["matched_contradictions"],
                "noise_risk": candidate["noise_risk"],
                "dry_run": True,
            }
        else:
            bridge = _write_bridge_note(bridge_dir, candidate, match)
        syntheses.append(bridge)
        if not create_proposals:
            continue
        if bridge["noise_risk"]:
            noise_blocked += 1
            continue
        if len(proposals) >= max_proposals:
            continue
        if dry_run:
            continue
        proposal = _write_proposal(Path(generated_proposal_dir), bridge)
        if proposal.pop("duplicate"):
            duplicates_skipped += 1
            continue
        proposals.append(proposal)
    payload = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "candidates_loaded": len(candidates),
        "candidates_bridged": len(syntheses),
        "bridge_syntheses": syntheses,
        "bridge_gate_dry_run": dry_run,
        "bridge_gate_checked_count": len(gate_decisions),
        "bridge_gate_blocked_count": gate_blocked,
        "bridge_gate_allowed_count": len(gate_decisions) - gate_blocked,
        "bridge_gate_decisions": [
            {
                "item_type": item.get("item_type"),
                "cluster_key": item.get("cluster_key"),
                "decision": item.get("decision"),
                "action": item.get("action"),
                "blocked_by": item.get("blocked_by"),
                "reason": item.get("reason"),
            }
            for item in gate_decisions
        ],
        "proposals_created_count": len(proposals),
        "proposals_created": proposals,
        "duplicates_skipped": duplicates_skipped,
        "noise_blocked_from_proposals": noise_blocked,
        "max_proposals": max_proposals,
        "autonomous_browsing_used": False,
        "protected_runtime_repo_scanned": False,
        "replay_execution_used": False,
        "safety": _safety(),
    }
    if not dry_run:
        _write_json(output_dir / "latest_discovery_bridge.json", payload)
        _write_json(
            output_dir / "latest_discovery_bridge_digest.json",
            {
                "generated_at": _now_iso(),
                "digest_message": format_discovery_bridge_digest(payload),
                "candidates_bridged": payload["candidates_bridged"],
                "proposals_created_count": payload["proposals_created_count"],
                "safety": _safety(),
            },
        )
        discovery_bridge_status(vault_root=vault_root, output_dir=output_dir, latest=payload)
    return payload


def discovery_bridge_status(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
    latest: dict[str, Any] | None = None,
) -> dict[str, Any]:
    vault_root = Path(vault_root)
    output_dir = Path(output_dir)
    latest = latest if latest is not None else _read_json(output_dir / "latest_discovery_bridge.json")
    candidate_dir = vault_root / "50_EXTERNAL_RESEARCH" / "INGESTION_QUEUE" / "discovery_candidates"
    bridge_dir = vault_root / "50_EXTERNAL_RESEARCH" / "INGESTION_QUEUE" / "bridge_syntheses"
    payload = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "discovery_candidate_dir": str(candidate_dir),
        "bridge_dir": str(bridge_dir),
        "discovery_candidate_count": len(list(candidate_dir.glob("DISCOVERY-*.md"))) if candidate_dir.exists() else 0,
        "bridge_note_count": len(list(bridge_dir.glob("BRIDGE-DISCOVERY-*.md"))) if bridge_dir.exists() else 0,
        "latest_candidates_bridged": latest.get("candidates_bridged", 0),
        "latest_proposals_created": latest.get("proposals_created_count", 0),
        "output_paths": {
            "latest_discovery_bridge": str(output_dir / "latest_discovery_bridge.json"),
            "discovery_bridge_status": str(output_dir / "discovery_bridge_status.json"),
            "latest_discovery_bridge_digest": str(output_dir / "latest_discovery_bridge_digest.json"),
        },
        "safety": _safety(),
    }
    _write_json(output_dir / "discovery_bridge_status.json", payload)
    return payload
