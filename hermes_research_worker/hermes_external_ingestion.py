"""
Governed external research ingestion foundation for Hermes.

This module accepts manually curated text or URL drafts only. It does not
browse, crawl feeds, trust sources automatically, promote facts, execute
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
OUTPUT_DIR = HERMES / "outputs" / "external_ingestion"
LATEST_EXTERNAL_DIGEST = OUTPUT_DIR / "latest_external_digest.json"
INGESTION_QUEUE_STATUS = OUTPUT_DIR / "ingestion_queue_status.json"

SOURCE_TYPES = [
    "YOUTUBE",
    "X_THREADS",
    "GITHUB",
    "BLOGS",
    "PAPERS",
    "POLYMARKET",
    "CRYPTO_MARKET_STRUCTURE",
    "INGESTION_QUEUE",
]

GOVERNANCE_DOCS = {
    "SOURCE_REGISTRY.md": """# Source Registry

Purpose: track operator-curated external sources before any research signal is trusted.

## Trust Rule

- Default trust classification: UNVERIFIED.
- Operator review is required before a source can become recurring or preferred.
- Hermes must not auto-create trusted sources.
- External signals cannot promote FACT status.

## Source Classes

- UNVERIFIED: manually supplied but not reviewed.
- WATCHLIST: useful enough for repeated review, still untrusted.
- REVIEWED: operator-reviewed source, still evidence-bound.
- REJECTED: source should not influence research routing.
""",
    "EXTERNAL_INGESTION_POLICY.md": """# External Ingestion Policy

Hermes may ingest manually supplied URLs or text snippets as DRAFT external research notes.

## Allowed

- Operator-provided text snippets.
- Operator-provided URLs saved as queued drafts.
- Weak-signal extraction and hype-risk flagging.

## Prohibited

- Autonomous browsing.
- Autonomous source expansion.
- Random feed ingestion.
- FACT promotion.
- Replay execution.
- Runtime or strategy mutation.
""",
    "SOURCE_TRUST_CLASSIFICATION.md": """# Source Trust Classification

All external sources begin as UNVERIFIED.

## Classes

- UNVERIFIED: default for all new sources.
- WATCHLIST: repeated operator interest, no truth authority.
- REVIEWED: manually reviewed source quality, no automatic truth authority.
- REJECTED: excluded from future use unless operator reopens it.
""",
    "EXTERNAL_SIGNAL_SCHEMA.md": """# External Signal Schema

Required fields for external research notes:

- title
- created_at
- status: DRAFT
- truth_status: unverified
- source_scope: external
- source_type
- operator_review: required
- source_url when available
- extracted_signal
- hype_filter_flags
- linked_frontiers
- linked_entities
- governance_safety_note
""",
    "HYPE_FILTERING_RULES.md": """# Hype Filtering Rules

Flag suspicious claims without rejecting them automatically.

## High-Risk Language

- guaranteed
- risk-free
- 100x
- secret alpha
- can't lose
- sure profit
- insider
- foolproof

Hype flags lower confidence; they do not create truth judgments.
""",
}

HYPE_TERMS = [
    "guaranteed",
    "risk-free",
    "100x",
    "secret alpha",
    "can't lose",
    "cant lose",
    "sure profit",
    "insider",
    "foolproof",
]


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


def _slug(text: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9]+", "_", text.strip()).strip("_").upper()
    return slug[:80] or "UNTITLED"


def _hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def _json_write(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str), encoding="utf-8")


def _safe_source_type(source_type: str) -> str:
    normalized = source_type.strip().upper()
    if normalized not in SOURCE_TYPES:
        raise ValueError(f"Unsupported source_type: {source_type}")
    return normalized


def classify_hype_risk(text: str) -> dict[str, Any]:
    lowered = text.lower()
    flags = [term for term in HYPE_TERMS if term in lowered]
    if len(flags) >= 3:
        risk = "HIGH"
    elif flags:
        risk = "MEDIUM"
    else:
        risk = "LOW"
    return {
        "risk": risk,
        "flags": flags,
        "truth_status": "unverified",
        "operator_review": "required",
    }


def classify_source_type_from_url(url: str) -> str:
    lowered = url.lower()
    if "youtube.com" in lowered or "youtu.be" in lowered:
        return "YOUTUBE"
    if "twitter.com" in lowered or "x.com" in lowered:
        return "X_THREADS"
    if "github.com" in lowered:
        return "GITHUB"
    if "polymarket" in lowered:
        return "POLYMARKET"
    if "arxiv.org" in lowered or "ssrn.com" in lowered:
        return "PAPERS"
    return "BLOGS"


def create_external_research_structure(*, vault_root: Path = OBSIDIAN_VAULT) -> dict[str, Any]:
    root = Path(vault_root) / "50_EXTERNAL_RESEARCH"
    root.mkdir(parents=True, exist_ok=True)
    for folder in SOURCE_TYPES:
        (root / folder).mkdir(parents=True, exist_ok=True)
    for filename, text in GOVERNANCE_DOCS.items():
        path = root / filename
        if not path.exists():
            path.write_text(text, encoding="utf-8")
    return {
        "status": "READY",
        "external_root": str(root),
        "source_type_folders": SOURCE_TYPES,
        "governance_docs": sorted(GOVERNANCE_DOCS),
        "safety": _safety(),
    }


def _note_path(root: Path, source_type: str, title: str, text: str, *, queue: bool = False) -> Path:
    folder = "INGESTION_QUEUE" if queue else source_type
    return root / folder / f"EXT-{_slug(title)}-{_hash(text)}.md"


def _frontier_hints(text: str) -> list[str]:
    lowered = text.lower()
    hints: list[str] = []
    if "queue" in lowered or "fill" in lowered or "liquidity" in lowered:
        hints.append("FRONTIER_OBSERVABILITY")
    if "prediction market" in lowered or "polymarket" in lowered:
        hints.append("FRONTIER_LIFECYCLE_TIMING")
    if "ev" in lowered or "edge" in lowered or "alpha" in lowered:
        hints.append("FRONTIER_EV_BLINDNESS")
    return sorted(set(hints))


def _entity_hints(text: str) -> list[str]:
    lowered = text.lower()
    hints: list[str] = []
    if "queue" in lowered or "fill" in lowered:
        hints.append("ENTITY_OBSERVABILITY_GAP")
    if "prediction market" in lowered or "polymarket" in lowered:
        hints.append("ENTITY_LIFECYCLE_FRACTURE")
    if "alpha" in lowered or "edge" in lowered:
        hints.append("ENTITY_EV_BLINDNESS")
    return sorted(set(hints))


def _external_note(
    *,
    title: str,
    source_type: str,
    text: str,
    source_url: str | None,
    queued: bool,
) -> tuple[str, dict[str, Any]]:
    created_at = _now_iso()
    hype = classify_hype_risk(text + " " + (source_url or ""))
    frontiers = _frontier_hints(text)
    entities = _entity_hints(text)
    extracted_signal = text.strip()[:500] or "URL queued for operator-curated ingestion."
    lines = [
        f"# {title}",
        "",
        f"title: {title}",
        f"created_at: {created_at}",
        "status: DRAFT",
        "truth_status: unverified",
        "source_scope: external",
        f"source_type: {source_type}",
        "operator_review: required",
        f"ingestion_mode: {'url_draft_no_browsing' if queued else 'manual_text'}",
        f"source_url: {source_url or 'none'}",
        "",
        "## Extracted Research Signal",
        extracted_signal,
        "",
        "## Hype Filter Flags",
        f"- risk: {hype['risk']}",
        *[f"- flag: {flag}" for flag in hype["flags"]],
        "",
        "## Linked Frontier Candidates",
        *([f"- [[{item}]]" for item in frontiers] or ["- NEEDS_OPERATOR_REVIEW"]),
        "",
        "## Linked Entity Candidates",
        *([f"- [[{item}]]" for item in entities] or ["- NEEDS_OPERATOR_REVIEW"]),
        "",
        "## Governance Safety Note",
        "External note is DRAFT-only, unverified, and requires operator review. It grants no trading, replay, truth-promotion, or source-trust authority.",
        "",
        "## Prohibited Actions",
        "- No autonomous browsing",
        "- No autonomous source expansion",
        "- No FACT promotion",
        "- No replay execution",
        "- No runtime trading change",
        "",
    ]
    meta = {
        "title": title,
        "created_at": created_at,
        "status": "DRAFT",
        "truth_status": "unverified",
        "source_scope": "external",
        "source_type": source_type,
        "operator_review": "required",
        "source_url": source_url,
        "hype_risk": hype["risk"],
        "hype_flags": hype["flags"],
        "linked_frontiers": frontiers,
        "linked_entities": entities,
        "autonomous_browsing_used": False,
    }
    return "\n".join(lines), meta


def _queue_status(*, external_root: Path, output_dir: Path, last_result: dict[str, Any] | None = None) -> dict[str, Any]:
    queue_dir = external_root / "INGESTION_QUEUE"
    draft_count = len(list(external_root.rglob("EXT-*.md"))) if external_root.exists() else 0
    queued_count = len(list(queue_dir.glob("EXT-*.md"))) if queue_dir.exists() else 0
    payload = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "external_root": str(external_root),
        "draft_note_count": draft_count,
        "queued_url_draft_count": queued_count,
        "last_result": last_result or {},
        "truth_status": "unverified",
        "operator_review": "required",
        "safety": _safety(),
    }
    _json_write(output_dir / "ingestion_queue_status.json", payload)
    return payload


def ingest_external_text(
    *,
    source_type: str,
    title: str,
    text: str,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
) -> dict[str, Any]:
    source_type = _safe_source_type(source_type)
    structure = create_external_research_structure(vault_root=vault_root)
    root = Path(structure["external_root"])
    note_text, meta = _external_note(title=title, source_type=source_type, text=text, source_url=None, queued=False)
    path = _note_path(root, source_type, title, text, queue=False)
    path.write_text(note_text, encoding="utf-8")
    result = {
        "status": "DRAFT_CREATED",
        "note_path": str(path),
        "source_type": source_type,
        "truth_status": "unverified",
        "operator_review": "required",
        "source_scope": "external",
        "hype_filter": {"risk": meta["hype_risk"], "flags": meta["hype_flags"]},
        "autonomous_browsing_used": False,
        "secrets_printed": False,
        "safety": _safety(),
    }
    _queue_status(external_root=root, output_dir=Path(output_dir), last_result=result)
    return result


def ingest_external_url_draft(
    *,
    source_type: str | None,
    title: str,
    url: str,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
) -> dict[str, Any]:
    resolved_type = _safe_source_type(source_type or classify_source_type_from_url(url))
    structure = create_external_research_structure(vault_root=vault_root)
    root = Path(structure["external_root"])
    note_text, meta = _external_note(title=title, source_type=resolved_type, text=f"URL queued: {url}", source_url=url, queued=True)
    path = _note_path(root, resolved_type, title, url, queue=True)
    path.write_text(note_text, encoding="utf-8")
    result = {
        "status": "QUEUED_DRAFT",
        "note_path": str(path),
        "source_type": resolved_type,
        "truth_status": "unverified",
        "operator_review": "required",
        "source_scope": "external",
        "hype_filter": {"risk": meta["hype_risk"], "flags": meta["hype_flags"]},
        "autonomous_browsing_used": False,
        "secrets_printed": False,
        "safety": _safety(),
    }
    _queue_status(external_root=root, output_dir=Path(output_dir), last_result=result)
    return result


def build_external_research_digest(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
) -> dict[str, Any]:
    structure = create_external_research_structure(vault_root=vault_root)
    root = Path(structure["external_root"])
    notes = sorted(root.rglob("EXT-*.md"), key=lambda path: path.stat().st_mtime, reverse=True)
    items = []
    for path in notes[:10]:
        text = path.read_text(encoding="utf-8", errors="replace")
        title = path.stem
        for line in text.splitlines():
            if line.startswith("# "):
                title = line[2:].strip()
                break
        items.append({
            "title": title,
            "path": str(path),
            "source_type": path.parent.name,
            "truth_status": "unverified",
            "operator_review": "required",
        })
    payload = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "truth_status": "unverified",
        "draft_note_count": len(notes),
        "recent_items": items,
        "digest_message": format_external_digest_message(items, len(notes)),
        "safety": _safety(),
    }
    _json_write(Path(output_dir) / "latest_external_digest.json", payload)
    _queue_status(external_root=root, output_dir=Path(output_dir))
    return payload


def format_external_digest_message(items: list[dict[str, Any]], total_count: int) -> str:
    lines = [
        "External Research Digest",
        f"Draft external signals: {total_count}",
        "truth_status: unverified",
        "",
    ]
    for index, item in enumerate(items[:5], start=1):
        lines.append(f"{index}. {item['title']} [{item['source_type']}]")
    if total_count > 5:
        lines.append(f"{total_count - 5} more pending review")
    lines.extend(["", "Advisory only. Operator review required."])
    return "\n".join(lines)


def external_ingestion_status(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
) -> dict[str, Any]:
    structure = create_external_research_structure(vault_root=vault_root)
    root = Path(structure["external_root"])
    queue = _queue_status(external_root=root, output_dir=Path(output_dir))
    return {
        **structure,
        "draft_note_count": queue["draft_note_count"],
        "queued_url_draft_count": queue["queued_url_draft_count"],
        "queue_status_path": str(Path(output_dir) / "ingestion_queue_status.json"),
        "digest_path": str(Path(output_dir) / "latest_external_digest.json"),
        "secrets_printed": False,
    }
