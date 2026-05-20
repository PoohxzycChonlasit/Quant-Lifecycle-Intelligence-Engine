"""
Bridge governed external research signals into internal cognition candidates.

This module reads existing external DRAFT notes and existing fast cognition
index outputs only. It does not browse, expand sources, promote truth, execute
replay, or touch trading runtime code.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import re
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT


EXTERNAL_ROOT = OBSIDIAN_VAULT / "50_EXTERNAL_RESEARCH"
BRIDGE_DIR = EXTERNAL_ROOT / "INGESTION_QUEUE" / "bridge_syntheses"
COGNITION_INDEX_DIR = HERMES / "outputs" / "cognition_index"
OUTPUT_DIR = HERMES / "outputs" / "external_ingestion"
LATEST_BRIDGE_SYNTHESES = OUTPUT_DIR / "latest_bridge_syntheses.json"
EXTERNAL_BRIDGE_STATUS = OUTPUT_DIR / "external_bridge_status.json"
GENERATED_PROPOSAL_DIR = OBSIDIAN_VAULT / "18_COGNITION_PROPOSALS" / "generated"

STOPWORDS = {
    "the", "and", "may", "with", "from", "this", "that", "into", "under",
    "external", "research", "signal", "draft", "required", "operator",
    "review", "status", "truth", "source", "scope", "unverified",
    "frontier", "pressure", "model", "entity", "proposal", "cognition",
    "memory", "timeline", "architecture", "priority", "candidate",
    "governed", "internal", "bridge", "synthesis", "flow", "governance",
    "fact", "confidence", "lineage", "note", "notes", "linked", "link",
    "links", "created", "summary", "summaries", "output", "outputs",
    "generated", "generation", "queue", "state", "weak", "weak_signal",
}


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _safety() -> dict[str, bool]:
    return {
        "runtime_behavior_changed": False,
        "live_behavior_changed": False,
        "trading_runtime_modified": False,
        "replay_logic_modified": False,
        "runtime_repo_modified": False,
        "protected_runtime_repo_scanned": False,
        "autonomous_browsing_enabled": False,
        "autonomous_source_expansion_enabled": False,
        "autonomous_trading_enabled": False,
        "autonomous_replay_execution_enabled": False,
        "autonomous_truth_mutation_enabled": False,
        "secrets_exposed": False,
        "replay_trading_runtime_executed": False,
    }


def _json_load(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def _json_write(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str), encoding="utf-8")


def _slug(text: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9]+", "_", text.strip()).strip("_").upper()
    return slug[:90] or "UNTITLED"


def _hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def _tokens(text: str) -> set[str]:
    return {
        token for token in re.findall(r"[a-z0-9_]+", text.lower())
        if len(token) > 2 and token not in STOPWORDS
    }


def _note_title(text: str, fallback: str) -> str:
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
        if line.lower().startswith("title:"):
            return line.split(":", 1)[1].strip()
    return fallback


def _note_field(text: str, field: str, fallback: str = "") -> str:
    prefix = f"{field.lower()}:"
    for line in text.splitlines():
        if line.lower().startswith(prefix):
            return line.split(":", 1)[1].strip()
    return fallback


def _section_text(text: str, heading: str) -> str:
    lines = text.splitlines()
    capture = False
    captured: list[str] = []
    for line in lines:
        if line.strip().lower() == f"## {heading}".lower():
            capture = True
            continue
        if capture and line.startswith("## "):
            break
        if capture:
            captured.append(line)
    return "\n".join(captured).strip()


def _hype_risk(text: str) -> str:
    for line in text.splitlines():
        stripped = line.strip().lower()
        if stripped.startswith("- risk:"):
            return stripped.split(":", 1)[1].strip().upper()
    return "UNKNOWN"


def _load_external_notes(external_root: Path) -> list[dict[str, Any]]:
    if not external_root.exists():
        return []
    notes: list[dict[str, Any]] = []
    for path in sorted(external_root.rglob("EXT-*.md")):
        if "bridge_syntheses" in path.parts:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        signal = _section_text(text, "Extracted Research Signal") or text
        notes.append({
            "title": _note_title(text, path.stem),
            "path": str(path),
            "relative_path": path.relative_to(external_root).as_posix(),
            "text": text,
            "signal": signal,
            "truth_status": _note_field(text, "truth_status", "unverified"),
            "hype_risk": _hype_risk(text),
            "tokens": sorted(_tokens(text + " " + signal)),
        })
    return notes


def _index_records(index_dir: Path) -> list[dict[str, Any]]:
    frontier = _json_load(index_dir / "frontier_candidate_index.json")
    proposal = _json_load(index_dir / "proposal_candidate_index.json")
    groups = [
        ("frontier", frontier.get("frontiers", [])),
        ("contradiction", frontier.get("contradictions", [])),
        ("entity", frontier.get("canonical_entities", [])),
        ("pressure", frontier.get("pressure_notes", [])),
        ("generated_proposal", proposal.get("generated_proposals", [])),
        ("proposal", proposal.get("proposals", [])),
    ]
    records: list[dict[str, Any]] = []
    seen: set[str] = set()
    for group_name, group in groups:
        if not isinstance(group, list):
            continue
        for item in group:
            if not isinstance(item, dict):
                continue
            key = item.get("relative_path") or item.get("title") or json.dumps(item, sort_keys=True)
            if key in seen:
                continue
            seen.add(key)
            text = " ".join([
                item.get("title", ""),
                item.get("relative_path", ""),
                item.get("short_summary", ""),
                " ".join(item.get("wiki_links", [])),
            ])
            records.append({**item, "bridge_group": group_name, "tokens": sorted(_tokens(text))})
    return records


def _match_note(note: dict[str, Any], records: list[dict[str, Any]]) -> dict[str, Any]:
    signal_tokens = _tokens(note["title"] + " " + note["signal"])
    note_text = (note["text"] + " " + note["signal"]).lower()
    explicit_links = set(re.findall(r"\[\[([^\]]+)\]\]", note["text"]))
    matched_entities: list[str] = []
    matched_frontiers: list[str] = []
    matched_contradictions: list[str] = []
    matched_records: list[dict[str, Any]] = []

    for link in explicit_links:
        if link.startswith("ENTITY_"):
            matched_entities.append(link)
        if link.startswith("FRONTIER_"):
            matched_frontiers.append(link)
        if "CONTRADICTION" in link or link.startswith("PRESSURE_"):
            matched_contradictions.append(link)

    for record in records:
        overlap = signal_tokens & set(record["tokens"])
        links = set(record.get("wiki_links", []))
        title = record.get("title", "")
        rel = record.get("relative_path", "")
        record_ids = {
            _slug(title),
            Path(rel).stem.upper() if rel else "",
        }
        direct_note_link = bool(explicit_links & record_ids)
        strong_signal_overlap = len(overlap) >= 2
        if strong_signal_overlap or direct_note_link:
            matched_records.append({
                "title": title,
                "relative_path": rel,
                "bridge_group": record.get("bridge_group"),
                "overlap": sorted(overlap),
            })
            for link in links:
                if link not in explicit_links:
                    continue
                if link.startswith("ENTITY_"):
                    matched_entities.append(link)
                if link.startswith("FRONTIER_"):
                    matched_frontiers.append(link)
                if "CONTRADICTION" in link or "PRESSURE_" in link:
                    matched_contradictions.append(link)
            if record.get("bridge_group") == "entity":
                matched_entities.append(_slug(title) if title and not title.startswith("ENTITY_") else title)
            if record.get("bridge_group") == "frontier":
                if "FRONTIER_" in " ".join(links):
                    pass
                elif "OBSERVABILITY" in _slug(title + rel):
                    matched_frontiers.append("FRONTIER_OBSERVABILITY")
            if record.get("bridge_group") in {"contradiction", "pressure"}:
                matched_contradictions.append(record.get("title", "CONTRADICTION_CANDIDATE"))

    if "queue" in note_text or "fill" in note_text or "liquidity" in note_text:
        matched_entities.append("ENTITY_OBSERVABILITY_GAP")
        matched_frontiers.append("FRONTIER_OBSERVABILITY")
    if "prediction market" in note_text or "polymarket" in note_text:
        matched_entities.append("ENTITY_LIFECYCLE_FRACTURE")
        matched_frontiers.append("FRONTIER_LIFECYCLE_TIMING")
    if "replay" in note_text:
        matched_entities.append("ENTITY_REPLAY_STARVATION")
    if "contradiction" in note_text:
        matched_contradictions.append("PRESSURE_CONTRADICTION_ZONES")

    def _limit(values: list[str], count: int) -> list[str]:
        return sorted(set(item for item in values if item))[:count]

    return {
        "matched_internal_entities": _limit(matched_entities, 8),
        "matched_frontiers": _limit(matched_frontiers, 6),
        "matched_contradictions": _limit(matched_contradictions, 6),
        "matched_records": matched_records[:10],
    }


def _bridge_title(note: dict[str, Any], match: dict[str, Any]) -> str:
    text = " ".join([note["title"], note["signal"]]).lower()
    if "queue" in text and ("fill" in text or "priority" in text):
        return "Queue Priority Observability Frontier"
    if match["matched_frontiers"]:
        return f"External Signal Bridge - {match['matched_frontiers'][0]}"
    return f"External Signal Bridge - {note['title']}"


def _write_bridge_note(note: dict[str, Any], match: dict[str, Any], bridge_dir: Path) -> dict[str, Any]:
    title = _bridge_title(note, match)
    path = bridge_dir / f"BRIDGE-{_slug(title)}-{_hash(note['path'])}.md"
    bridge_dir.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# {title}",
        "",
        f"source_external_note: {note['path']}",
        "external_truth_status: unverified",
        f"matched_internal_entities: {', '.join(match['matched_internal_entities']) or 'none'}",
        f"matched_frontiers: {', '.join(match['matched_frontiers']) or 'none'}",
        f"matched_contradictions: {', '.join(match['matched_contradictions']) or 'none'}",
        f"synthesis_candidate: {title}",
        "confidence: weak_signal",
        "operator_review: required",
        "",
        "## Why It Might Matter",
        "External weak signal may point at an internal cognition frontier that deserves operator review.",
        "",
        "## External Signal",
        note["signal"],
        "",
        "## Matched Internal Records",
        *[f"- {item['title']} ({item['bridge_group']})" for item in match["matched_records"]],
        "",
        "## Prohibited Actions",
        "- No autonomous trading",
        "- No autonomous replay execution",
        "- No autonomous truth mutation",
        "- No autonomous source expansion",
        "",
        "## no_truth_promotion_note",
        "This bridge is DRAFT-only, weak-signal, and unverified. It does not promote external claims or internal hypotheses to FACT.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")
    return {
        "title": title,
        "note_path": str(path),
        "source_external_note": note["path"],
        "external_truth_status": "unverified",
        "confidence": "weak_signal",
        "operator_review": "required",
        **{key: match[key] for key in ["matched_internal_entities", "matched_frontiers", "matched_contradictions"]},
    }


def _write_proposal(bridge: dict[str, Any], generated_dir: Path) -> dict[str, Any]:
    title = bridge["title"]
    path = generated_dir / f"GEN-EXT-{_slug(title)}.md"
    generated_dir.mkdir(parents=True, exist_ok=True)
    entity_lines = [f"- [[{item}]]" for item in bridge["matched_internal_entities"]] or ["- none"]
    frontier_lines = [f"- [[{item}]]" for item in bridge["matched_frontiers"]] or ["- none"]
    lines = [
        f"# {title}",
        "",
        f"title: {title}",
        f"proposal_id: GEN-EXT-{_slug(title)}",
        f"created_at: {_now_iso()}",
        "status: DRAFT",
        "truth_status: unverified",
        "confidence: weak_signal",
        "operator_review: required",
        "source_scope: external_bridge",
        f"source_external_note: {bridge['source_external_note']}",
        "",
        "## Synthesis Logic",
        "External signal + internal cognition candidate -> DRAFT proposal for operator review.",
        "",
        "## Linked Entities",
        *entity_lines,
        "",
        "## Linked Frontiers",
        *frontier_lines,
        "",
        "## Governance Safety Note",
        "DRAFT-only external bridge proposal. No FACT promotion, replay execution, trading authority, or automatic approval.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")
    return {"title": title, "path": str(path), "status": "DRAFT", "truth_status": "unverified"}


def _status_payload(
    *,
    external_root: Path = EXTERNAL_ROOT,
    output_dir: Path = OUTPUT_DIR,
    latest: dict[str, Any] | None = None,
) -> dict[str, Any]:
    bridge_dir = external_root / "INGESTION_QUEUE" / "bridge_syntheses"
    payload = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "external_root": str(external_root),
        "bridge_dir": str(bridge_dir),
        "external_note_count": len(list(external_root.rglob("EXT-*.md"))) if external_root.exists() else 0,
        "bridge_note_count": len(list(bridge_dir.glob("BRIDGE-*.md"))) if bridge_dir.exists() else 0,
        "latest_bridge_count": (latest or {}).get("bridge_count", 0),
        "latest_proposal_count": len((latest or {}).get("proposals_created", [])),
        "output_paths": {
            "latest_bridge_syntheses": str(output_dir / "latest_bridge_syntheses.json"),
            "external_bridge_status": str(output_dir / "external_bridge_status.json"),
        },
        "safety": _safety(),
    }
    _json_write(output_dir / "external_bridge_status.json", payload)
    return payload


def external_bridge_status(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
) -> dict[str, Any]:
    output_dir = Path(output_dir)
    latest = _json_load(output_dir / "latest_bridge_syntheses.json")
    return _status_payload(
        external_root=Path(vault_root) / "50_EXTERNAL_RESEARCH",
        output_dir=output_dir,
        latest=latest,
    )


def build_external_signal_bridge(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    index_dir: Path = COGNITION_INDEX_DIR,
    output_dir: Path = OUTPUT_DIR,
    bridge_dir: Path | None = None,
    generated_proposal_dir: Path = GENERATED_PROPOSAL_DIR,
    create_proposals: bool = False,
    allow_hype_proposals: bool = False,
) -> dict[str, Any]:
    external_root = Path(vault_root) / "50_EXTERNAL_RESEARCH"
    bridge_dir = Path(bridge_dir) if bridge_dir else external_root / "INGESTION_QUEUE" / "bridge_syntheses"
    output_dir = Path(output_dir)
    notes = _load_external_notes(external_root)
    records = _index_records(Path(index_dir))
    syntheses: list[dict[str, Any]] = []
    proposals: list[dict[str, Any]] = []
    hype_filtered = 0
    for note in notes:
        match = _match_note(note, records)
        if not (match["matched_internal_entities"] or match["matched_frontiers"] or match["matched_contradictions"]):
            continue
        bridge = _write_bridge_note(note, match, bridge_dir)
        syntheses.append(bridge)
        high_hype = note["hype_risk"] == "HIGH"
        if create_proposals and high_hype and not allow_hype_proposals:
            hype_filtered += 1
            continue
        if create_proposals:
            proposals.append(_write_proposal(bridge, Path(generated_proposal_dir)))
    payload = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "bridge_count": len(syntheses),
        "bridge_syntheses": syntheses,
        "proposals_created": proposals,
        "hype_filtered_count": hype_filtered,
        "autonomous_browsing_used": False,
        "protected_runtime_repo_scanned": False,
        "secrets_printed": False,
        "safety": _safety(),
    }
    _json_write(output_dir / "latest_bridge_syntheses.json", payload)
    _status_payload(external_root=external_root, output_dir=output_dir, latest=payload)
    return payload


def format_bridge_digest(payload: dict[str, Any]) -> str:
    lines = [
        "External Signal Bridge Digest",
        f"Bridge syntheses: {payload.get('bridge_count', 0)}",
        f"Proposals created: {len(payload.get('proposals_created', []))}",
        "truth_status: unverified",
        "",
    ]
    for index, item in enumerate(payload.get("bridge_syntheses", [])[:5], start=1):
        lines.append(f"{index}. {item['title']}")
        if item.get("matched_frontiers"):
            lines.append(f"   frontier: {', '.join(item['matched_frontiers'][:2])}")
    lines.extend(["", "Advisory only. Operator review required."])
    return "\n".join(lines)
