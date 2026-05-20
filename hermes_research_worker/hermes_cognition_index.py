"""
Governed fast cognition index for Obsidian Markdown notes.

The indexer reads only the configured Obsidian vault, writes compact Hermes
outputs, and skips unchanged notes using size and mtime metadata. It has no
runtime, replay, trading, Telegram, fact-promotion, or governance authority.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import re
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT


OUTPUT_DIR = HERMES / "outputs" / "cognition_index"
FILE_INDEX_JSON = OUTPUT_DIR / "cognition_file_index.json"
ENTITY_LINK_INDEX_JSON = OUTPUT_DIR / "entity_link_index.json"
FRONTIER_CANDIDATE_INDEX_JSON = OUTPUT_DIR / "frontier_candidate_index.json"
PROPOSAL_CANDIDATE_INDEX_JSON = OUTPUT_DIR / "proposal_candidate_index.json"
SCAN_SUMMARY_JSON = OUTPUT_DIR / "scan_summary.json"

WIKI_LINK_RE = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]")
MARKDOWN_LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
INLINE_TAG_RE = re.compile(r"(?<!\w)#([A-Za-z][A-Za-z0-9_/-]*)")
FRONTMATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n?", re.DOTALL)


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _json_write(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


def _json_load(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _frontmatter(text: str) -> tuple[dict[str, str], str]:
    match = FRONTMATTER_RE.match(text)
    if not match:
        return {}, text
    values: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        values[key.strip()] = value.strip()
    return values, text[match.end():]


def _extract_tags(text: str, frontmatter: dict[str, str]) -> list[str]:
    tags: set[str] = set(INLINE_TAG_RE.findall(text))
    raw_tags = frontmatter.get("tags", "")
    if raw_tags:
        cleaned = raw_tags.strip().strip("[]")
        for item in re.split(r"[, ]+", cleaned):
            tag = item.strip().strip("'\"#")
            if tag:
                tags.add(tag)
    return sorted(tags)


def _extract_title(text: str, frontmatter: dict[str, str], fallback: str) -> str:
    if frontmatter.get("title"):
        return frontmatter["title"].strip().strip("'\"")
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("# "):
            return stripped[2:].strip()
    return fallback


def _extract_summary(body: str) -> str:
    for line in body.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or stripped.startswith("- **"):
            continue
        if stripped.startswith("---"):
            continue
        return stripped[:220]
    return ""


def _category(relative_path: str, title: str, tags: list[str]) -> str:
    signal = " ".join([relative_path, title, " ".join(tags)]).lower()
    if "18_cognition_proposals/generated" in signal or "\\generated\\" in signal:
        return "generated_proposal"
    if "05_active_frontiers" in signal or "frontier" in signal:
        return "active_frontier"
    if "12_contradictions" in signal or "contradiction" in signal:
        return "contradiction"
    if "17_canonical_entities" in signal or "entity_" in signal:
        return "canonical_entity"
    if "19_frontier_pressure" in signal or "pressure" in signal or "priority" in signal:
        return "pressure"
    if "proposal" in signal:
        return "proposal"
    return "cognition_note"


def _note_record(path: Path, vault_root: Path) -> dict[str, Any]:
    stat = path.stat()
    text = path.read_text(encoding="utf-8", errors="replace")
    frontmatter, body = _frontmatter(text)
    relative = path.relative_to(vault_root).as_posix()
    title = _extract_title(body, frontmatter, path.stem)
    tags = _extract_tags(text, frontmatter)
    wiki_links = sorted(set(link.strip() for link in WIKI_LINK_RE.findall(text)))
    markdown_links = sorted(set(link.strip() for link in MARKDOWN_LINK_RE.findall(text)))
    category = _category(relative, title, tags)
    return {
        "file_path": str(path),
        "relative_path": relative,
        "folder": path.parent.relative_to(vault_root).as_posix(),
        "title": title,
        "modified_time": datetime.datetime.fromtimestamp(stat.st_mtime, datetime.timezone.utc).isoformat(),
        "modified_time_ns": stat.st_mtime_ns,
        "size": stat.st_size,
        "content_hash": _sha256(text),
        "frontmatter_keys": sorted(frontmatter.keys()),
        "tags": tags,
        "wiki_links": wiki_links,
        "outbound_markdown_links": markdown_links,
        "markdown_links": markdown_links,
        "short_summary": _extract_summary(body),
        "cognition_category": category,
    }


def _previous_records(output_dir: Path) -> dict[str, dict[str, Any]]:
    payload = _json_load(output_dir / "cognition_file_index.json")
    files = payload.get("files", [])
    if not isinstance(files, list):
        return {}
    return {record.get("relative_path", ""): record for record in files if isinstance(record, dict)}


def _is_unchanged(path: Path, previous: dict[str, Any]) -> bool:
    if not previous:
        return False
    stat = path.stat()
    return previous.get("modified_time_ns") == stat.st_mtime_ns and previous.get("size") == stat.st_size


def _markdown_files(vault_root: Path) -> list[Path]:
    return sorted(path for path in vault_root.rglob("*.md") if path.is_file())


def _rank(record: dict[str, Any]) -> tuple[int, int, str]:
    text = " ".join([
        record.get("relative_path", ""),
        record.get("title", ""),
        record.get("short_summary", ""),
        " ".join(record.get("tags", [])),
    ]).lower()
    score = 0
    for token in ["p0", "blocking", "high", "pressure", "contradiction", "frontier", "generated", "draft"]:
        if token in text:
            score += 1
    return (-score, -int(record.get("modified_time_ns", 0)), record.get("relative_path", ""))


def _bounded(records: list[dict[str, Any]], limit: int = 25) -> list[dict[str, Any]]:
    return sorted(records, key=_rank)[:limit]


def _candidate_payload(records: list[dict[str, Any]], *, limit: int = 25) -> dict[str, Any]:
    frontiers = [record for record in records if record["cognition_category"] == "active_frontier"]
    contradictions = [record for record in records if record["cognition_category"] == "contradiction"]
    proposals = [record for record in records if record["cognition_category"] in {"proposal", "generated_proposal"}]
    entities = [record for record in records if record["cognition_category"] == "canonical_entity"]
    pressure = [
        record for record in records
        if record["cognition_category"] == "pressure"
        or "pressure" in record["relative_path"].lower()
        or "priority" in record["short_summary"].lower()
    ]
    generated = [record for record in records if record["cognition_category"] == "generated_proposal"]
    recent = sorted(records, key=lambda record: -int(record.get("modified_time_ns", 0)))[:limit]
    return {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "limit": limit,
        "frontiers": _bounded(frontiers, limit),
        "contradictions": _bounded(contradictions, limit),
        "proposals": _bounded(proposals, limit),
        "canonical_entities": _bounded(entities, limit),
        "pressure_notes": _bounded(pressure, limit),
        "recently_modified": recent,
        "generated_proposals": _bounded(generated, limit),
        "candidate_counts": {
            "frontiers": len(frontiers),
            "contradictions": len(contradictions),
            "proposals": len(proposals),
            "canonical_entities": len(entities),
            "pressure_notes": len(pressure),
            "recently_modified": len(records),
            "generated_proposals": len(generated),
        },
        "safety": _safety(),
    }


def _entity_link_payload(records: list[dict[str, Any]]) -> dict[str, Any]:
    wiki_index: dict[str, list[str]] = {}
    tag_index: dict[str, list[str]] = {}
    for record in records:
        for link in record["wiki_links"]:
            wiki_index.setdefault(link, []).append(record["relative_path"])
        for tag in record["tags"]:
            tag_index.setdefault(tag, []).append(record["relative_path"])
    return {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "wiki_link_index": {key: sorted(value) for key, value in sorted(wiki_index.items())},
        "tag_index": {key: sorted(value) for key, value in sorted(tag_index.items())},
        "linked_entity_count": len(wiki_index),
        "tag_count": len(tag_index),
        "safety": _safety(),
    }


def _safety() -> dict[str, bool]:
    return {
        "runtime_behavior_changed": False,
        "live_behavior_changed": False,
        "trading_runtime_modified": False,
        "replay_logic_modified": False,
        "runtime_repo_modified": False,
        "protected_runtime_repo_scanned": False,
        "autonomous_trading_enabled": False,
        "autonomous_replay_execution_enabled": False,
        "autonomous_truth_mutation_enabled": False,
        "secrets_exposed": False,
        "replay_trading_runtime_executed": False,
    }


def build_cognition_index(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
    candidate_limit: int = 25,
) -> dict[str, Any]:
    vault_root = Path(vault_root)
    output_dir = Path(output_dir)
    previous = _previous_records(output_dir)
    records_by_relative: dict[str, dict[str, Any]] = {}
    reindexed = 0
    skipped = 0
    files = _markdown_files(vault_root)

    for path in files:
        relative = path.relative_to(vault_root).as_posix()
        previous_record = previous.get(relative, {})
        if _is_unchanged(path, previous_record):
            records_by_relative[relative] = previous_record
            skipped += 1
            continue
        records_by_relative[relative] = _note_record(path, vault_root)
        reindexed += 1

    deleted = sorted(set(previous) - set(records_by_relative))
    records = [records_by_relative[key] for key in sorted(records_by_relative)]
    candidates = _candidate_payload(records, limit=candidate_limit)
    entity_links = _entity_link_payload(records)
    summary = {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "vault_root": str(vault_root),
        "output_dir": str(output_dir),
        "total_markdown_files": len(files),
        "total_files_indexed": len(records),
        "reindexed_files": reindexed,
        "skipped_unchanged_files": skipped,
        "deleted_files": len(deleted),
        "deleted_relative_paths": deleted,
        "candidate_counts": candidates["candidate_counts"],
        "output_paths": {
            "cognition_file_index": str(output_dir / "cognition_file_index.json"),
            "entity_link_index": str(output_dir / "entity_link_index.json"),
            "frontier_candidate_index": str(output_dir / "frontier_candidate_index.json"),
            "proposal_candidate_index": str(output_dir / "proposal_candidate_index.json"),
            "scan_summary": str(output_dir / "scan_summary.json"),
        },
        "safety": _safety(),
    }

    _json_write(output_dir / "cognition_file_index.json", {
        "generated_at": summary["generated_at"],
        "authority": "advisory_only",
        "vault_root": str(vault_root),
        "file_count": len(records),
        "files": records,
        "safety": _safety(),
    })
    _json_write(output_dir / "entity_link_index.json", entity_links)
    _json_write(output_dir / "frontier_candidate_index.json", {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "frontiers": candidates["frontiers"],
        "contradictions": candidates["contradictions"],
        "canonical_entities": candidates["canonical_entities"],
        "pressure_notes": candidates["pressure_notes"],
        "recently_modified": candidates["recently_modified"],
        "candidate_counts": candidates["candidate_counts"],
        "safety": _safety(),
    })
    _json_write(output_dir / "proposal_candidate_index.json", {
        "generated_at": _now_iso(),
        "authority": "advisory_only",
        "proposals": candidates["proposals"],
        "generated_proposals": candidates["generated_proposals"],
        "candidate_counts": candidates["candidate_counts"],
        "safety": _safety(),
    })
    _json_write(output_dir / "scan_summary.json", summary)
    return summary


def select_cognition_candidates(*, output_dir: Path = OUTPUT_DIR, limit: int = 25) -> dict[str, Any]:
    payload = _json_load(Path(output_dir) / "cognition_file_index.json")
    records = payload.get("files", [])
    if not isinstance(records, list):
        records = []
    return _candidate_payload(records, limit=limit)


def cognition_index_status(*, output_dir: Path = OUTPUT_DIR) -> dict[str, Any]:
    output_dir = Path(output_dir)
    summary = _json_load(output_dir / "scan_summary.json")
    if not summary:
        return {
            "status": "NOT_BUILT",
            "output_dir": str(output_dir),
            "total_files_indexed": 0,
            "skipped_unchanged_files": 0,
            "reindexed_files": 0,
            "candidate_counts": {},
            "safety": _safety(),
        }
    return {
        "status": "READY",
        **summary,
    }
