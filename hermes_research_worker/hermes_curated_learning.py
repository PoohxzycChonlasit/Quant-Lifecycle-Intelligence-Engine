"""Curated external learning layer for Hermes.

Operator-curated sources only. This module does not browse, fetch URLs, scrape
feeds, trust sources automatically, execute replay, or touch trading runtime
code.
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
OUTPUT_DIR = HERMES / "outputs" / "curated_learning"
STATUS_FILE = OUTPUT_DIR / "curated_learning_status.json"
DIGEST_FILE = OUTPUT_DIR / "latest_curated_learning_digest.json"
REVIEW_FILE = OUTPUT_DIR / "curated_learning_review.json"
PROPOSAL_FILE = OUTPUT_DIR / "curated_learning_proposals.json"
GENERATED_PROPOSALS_DIR = OBSIDIAN_VAULT / "18_COGNITION_PROPOSALS" / "generated"

SOURCE_FOLDERS = [
    "YOUTUBE",
    "X_THREADS",
    "GITHUB",
    "BLOGS",
    "POLYMARKET",
    "CRYPTO_MARKET_STRUCTURE",
    "CURATED_PLAYLISTS",
    "LEARNING_QUEUE",
]

SOURCE_TYPE_ALIASES = {
    "X": "X_THREADS",
    "TWITTER": "X_THREADS",
    "X_THREADS": "X_THREADS",
    "YOUTUBE": "YOUTUBE",
    "GITHUB": "GITHUB",
    "BLOG": "BLOGS",
    "BLOGS": "BLOGS",
    "POLYMARKET": "POLYMARKET",
    "CRYPTO": "CRYPTO_MARKET_STRUCTURE",
    "CRYPTO_MARKET_STRUCTURE": "CRYPTO_MARKET_STRUCTURE",
}

DEFAULT_WEAK_SIGNALS = [
    "cross venue delay",
    "queue priority",
    "weather resolver timing",
    "market archetype",
    "inventory pressure",
    "replay continuity",
]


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
        "autonomous_source_expansion_enabled": False,
        "autonomous_trading_enabled": False,
        "autonomous_replay_execution_enabled": False,
        "autonomous_truth_mutation_enabled": False,
        "secrets_exposed": False,
        "replay_trading_runtime_executed": False,
    }


def _slug(text: str, limit: int = 72) -> str:
    slug = re.sub(r"[^A-Za-z0-9]+", "_", text.strip()).strip("_").upper()
    return slug[:limit] or "UNTITLED"


def _hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str), encoding="utf-8")


def _read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _source_type(value: str) -> str:
    normalized = value.strip().upper().replace("-", "_")
    if normalized not in SOURCE_TYPE_ALIASES:
        raise ValueError(f"Unsupported curated source type: {value}")
    return SOURCE_TYPE_ALIASES[normalized]


def ensure_curated_learning_structure(*, vault_root: Path = OBSIDIAN_VAULT) -> dict[str, Any]:
    root = Path(vault_root) / "50_EXTERNAL_RESEARCH"
    root.mkdir(parents=True, exist_ok=True)
    for folder in SOURCE_FOLDERS:
        (root / folder).mkdir(parents=True, exist_ok=True)
    return {"external_root": str(root), "folders": SOURCE_FOLDERS, "safety": _safety()}


def _source_path(root: Path, source_type: str, title: str) -> Path:
    return root / "LEARNING_QUEUE" / f"CURATED-{source_type}-{_slug(title)}.md"


def _infer_signal(title: str, topic: str | None = None) -> str:
    text = f"{title} {topic or ''}".lower()
    if "queue" in text or "fill" in text:
        return "queue priority"
    if "delay" in text or "source" in text:
        return "cross venue delay"
    if "weather" in text or "resolver" in text:
        return "weather resolver timing"
    if "inventory" in text:
        return "inventory pressure"
    if "replay" in text:
        return "replay continuity"
    if "archetype" in text or "market" in text:
        return "market archetype"
    return "weak external cognition signal"


def _infer_entity(signal: str) -> str:
    if "queue" in signal or "delay" in signal:
        return "ENTITY_OBSERVABILITY_GAP"
    if "replay" in signal:
        return "ENTITY_REPLAY_STARVATION"
    if "inventory" in signal:
        return "ENTITY_CONTRADICTION_PRESSURE"
    return "ENTITY_LIFECYCLE_FRACTURE"


def _infer_market(source_type: str, title: str) -> str:
    text = title.lower()
    if source_type == "POLYMARKET" or "polymarket" in text:
        return "Polymarket"
    if "crypto" in text:
        return "crypto market structure"
    return "prediction markets"


def _note_text(
    *,
    source_type: str,
    title: str,
    source: str,
    topic: str,
    entity: str,
    market: str,
    signal_type: str,
    weak_signal: str,
    confidence: str,
    created_at: str,
) -> str:
    return "\n".join([
        f"# {title}",
        "",
        f"created_at: {created_at}",
        f"title: {title}",
        f"source_type: {source_type}",
        f"source: {source}",
        "trust_status: CANDIDATE_SOURCE",
        "review_required: true",
        "operator_review: required",
        "truth_status: unverified",
        f"topic: {topic}",
        f"entity: {entity}",
        f"market: {market}",
        f"signal_type: {signal_type}",
        f"confidence: {confidence}",
        f"weak_signal: {weak_signal}",
        "",
        "## Curated Learning Signal",
        "",
        f"- {weak_signal}",
        "",
        "## Governance",
        "",
        "- No auto trust.",
        "- No autonomous browsing.",
        "- No autonomous source expansion.",
        "- Operator review required before use.",
        "- No FACT promotion.",
        "",
    ])


def _list_sources(root: Path) -> list[dict[str, Any]]:
    queue = root / "LEARNING_QUEUE"
    if not queue.exists():
        return []
    items: list[dict[str, Any]] = []
    for path in sorted(queue.glob("CURATED-*.md")):
        text = path.read_text(encoding="utf-8", errors="replace")
        data: dict[str, Any] = {"path": str(path), "title": path.stem}
        for line in text.splitlines():
            if ":" in line and not line.startswith("#"):
                key, value = line.split(":", 1)
                data[key.strip()] = value.strip()
        items.append(data)
    return items


def add_curated_source(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
    source_type: str,
    title: str,
    source: str | None = None,
    topic: str | None = None,
    entity: str | None = None,
    market: str | None = None,
    signal_type: str | None = None,
    confidence: str = "weak_signal",
    weak_signal: str | None = None,
) -> dict[str, Any]:
    structure = ensure_curated_learning_structure(vault_root=Path(vault_root))
    root = Path(structure["external_root"])
    stype = _source_type(source_type)
    path = _source_path(root, stype, title)
    duplicate = path.exists()
    signal = weak_signal or _infer_signal(title, topic)
    selected_topic = topic or signal
    selected_entity = entity or _infer_entity(signal)
    selected_market = market or _infer_market(stype, title)
    selected_source = source or title
    selected_signal_type = signal_type or "curated_external_weak_signal"
    if not duplicate:
        path.write_text(
            _note_text(
                source_type=stype,
                title=title,
                source=selected_source,
                topic=selected_topic,
                entity=selected_entity,
                market=selected_market,
                signal_type=selected_signal_type,
                weak_signal=signal,
                confidence=confidence,
                created_at=_now_iso(),
            ),
            encoding="utf-8",
        )
    curated_learning_status(vault_root=Path(vault_root), output_dir=Path(output_dir))
    return {
        "status": "DUPLICATE_SKIPPED" if duplicate else "ADDED",
        "duplicate_skipped": duplicate,
        "source_type": stype,
        "title": title,
        "note_path": str(path),
        "trust_status": "CANDIDATE_SOURCE",
        "review_required": True,
        "operator_review": "required",
        "weak_signal": signal,
        "safety": _safety(),
    }


def curated_learning_status(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
) -> dict[str, Any]:
    structure = ensure_curated_learning_structure(vault_root=Path(vault_root))
    root = Path(structure["external_root"])
    sources = _list_sources(root)
    counts: dict[str, int] = {}
    for item in sources:
        counts[item.get("source_type", "UNKNOWN")] = counts.get(item.get("source_type", "UNKNOWN"), 0) + 1
    payload = {
        "status": "READY",
        "generated_at": _now_iso(),
        "external_root": str(root),
        "folders": SOURCE_FOLDERS,
        "source_count": len(sources),
        "source_counts": counts,
        "trust_status_default": "CANDIDATE_SOURCE",
        "auto_trust_enabled": False,
        "autonomous_browsing_enabled": False,
        "autonomous_source_expansion_enabled": False,
        "safety": _safety(),
    }
    _write_json(Path(output_dir) / "curated_learning_status.json", payload)
    return payload


def _source_label(source_type: str) -> tuple[str, str]:
    return {
        "YOUTUBE": ("📺", "YouTube"),
        "X_THREADS": ("🐦", "X"),
        "GITHUB": ("📦", "GitHub"),
        "BLOGS": ("📝", "Blogs"),
        "POLYMARKET": ("🏛️", "Polymarket"),
        "CRYPTO_MARKET_STRUCTURE": ("🧭", "Crypto Market Structure"),
    }.get(source_type, ("📚", source_type.replace("_", " ").title()))


def format_curated_learning_digest(sources: list[dict[str, Any]], proposal_count: int = 0) -> str:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for item in sources:
        grouped.setdefault(item.get("source_type", "UNKNOWN"), []).append(item)
    lines = ["🌐 Curated Research", "━━━━━━━━━━━━━━━━"]
    if not sources:
        lines.extend(["📚 Learning Queue", "No curated sources queued."])
    for source_type in ["YOUTUBE", "X_THREADS", "GITHUB", "BLOGS", "POLYMARKET", "CRYPTO_MARKET_STRUCTURE"]:
        items = grouped.get(source_type, [])
        if not items:
            continue
        emoji, label = _source_label(source_type)
        lines.extend([f"{emoji} {label}"])
        for item in items[:3]:
            title = item.get("title", Path(item.get("path", "")).stem.replace("_", " "))
            weak_signal = item.get("weak_signal", "weak signal")
            lines.append(f"• {title} — {weak_signal}")
        lines.append("")
    lines.extend([
        f"🧠 Generated proposals: {proposal_count}",
        "",
        "Operator review required",
        "Advisory only · No trading · No replay execution",
    ])
    return "\n".join(lines).strip()


def curated_learning_digest(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
) -> dict[str, Any]:
    structure = ensure_curated_learning_structure(vault_root=Path(vault_root))
    root = Path(structure["external_root"])
    sources = _list_sources(root)
    proposals = _read_json(Path(output_dir) / "curated_learning_proposals.json")
    proposal_count = int(proposals.get("proposal_count", 0) or 0)
    message = format_curated_learning_digest(sources, proposal_count)
    payload = {
        "generated_at": _now_iso(),
        "source_count": len(sources),
        "proposal_count": proposal_count,
        "telegram_preview": message,
        "safety": _safety(),
    }
    _write_json(Path(output_dir) / "latest_curated_learning_digest.json", payload)
    return payload


def curated_learning_review(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
) -> dict[str, Any]:
    structure = ensure_curated_learning_structure(vault_root=Path(vault_root))
    root = Path(structure["external_root"])
    sources = _list_sources(root)
    review_items = [
        {
            "title": item.get("title"),
            "source_type": item.get("source_type"),
            "trust_status": item.get("trust_status", "CANDIDATE_SOURCE"),
            "operator_review": item.get("operator_review", "required"),
            "weak_signal": item.get("weak_signal"),
        }
        for item in sources
    ]
    payload = {
        "generated_at": _now_iso(),
        "review_count": len(review_items),
        "review_items": review_items,
        "no_auto_trust": True,
        "safety": _safety(),
    }
    _write_json(Path(output_dir) / "curated_learning_review.json", payload)
    return payload


def _proposal_title(item: dict[str, Any]) -> str:
    signal = item.get("weak_signal", "Curated Signal")
    return f"Curated {signal.title()} Review"


def curated_generate_proposals(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
    generated_proposals_dir: Path | None = None,
    max_proposals: int = 3,
) -> dict[str, Any]:
    structure = ensure_curated_learning_structure(vault_root=Path(vault_root))
    root = Path(structure["external_root"])
    generated_dir = Path(generated_proposals_dir) if generated_proposals_dir else Path(vault_root) / "18_COGNITION_PROPOSALS" / "generated"
    generated_dir.mkdir(parents=True, exist_ok=True)
    proposals: list[dict[str, Any]] = []
    seen_titles: set[str] = set()
    for item in _list_sources(root):
        title = _proposal_title(item)
        if title in seen_titles:
            continue
        seen_titles.add(title)
        path = generated_dir / f"GEN-CURATED-{_slug(title)}.md"
        if path.exists():
            continue
        lines = [
            f"# {title}",
            "",
            f"created_at: {_now_iso()}",
            "status: DRAFT",
            "truth_status: unverified",
            "confidence: weak_signal",
            "operator_review: required",
            "source_scope: curated_external_learning",
            "trust_status: CANDIDATE_SOURCE",
            f"source_title: {item.get('title')}",
            f"source_type: {item.get('source_type')}",
            f"weak_signal: {item.get('weak_signal')}",
            f"linked_entity: {item.get('entity')}",
            "",
            "## Synthesis",
            "",
            "External curated source + internal cognition candidate -> DRAFT proposal for operator review.",
            "",
            "## Prohibited Actions",
            "",
            "- No autonomous browsing",
            "- No replay execution",
            "- No trading authority",
            "- No FACT promotion",
            "",
        ]
        path.write_text("\n".join(lines), encoding="utf-8")
        proposals.append({"title": title, "path": str(path), "status": "DRAFT", "truth_status": "unverified"})
        if len(proposals) >= max_proposals:
            break
    payload = {
        "generated_at": _now_iso(),
        "proposal_count": len(proposals),
        "proposals": proposals,
        "no_auto_trust": True,
        "safety": _safety(),
    }
    _write_json(Path(output_dir) / "curated_learning_proposals.json", payload)
    return payload
