"""
Hermes semantic linking engine v1.

The engine is deterministic and evidence-only. It scans a fixed set of allowed
Obsidian notes, extracts existing wikilinks and note titles, writes registry and
health reports, and never mutates ordinary notes.
"""

from __future__ import annotations

import datetime
import re
from pathlib import Path

from hermes_entity_registry import register_entity, save_registry
from hermes_paths import OBSIDIAN_VAULT
from hermes_utf8_guard import guard_text

SEMANTIC_HEALTH_REPORT = OBSIDIAN_VAULT / "00_DASHBOARD" / "SEMANTIC_LINK_HEALTH.md"

_WIKILINK_RE = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]")


def _safe_read(path: Path) -> str:
    try:
        return guard_text(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return ""


def _h1_title(text: str, fallback: str) -> str:
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return fallback


def extract_wikilinks(markdown_text: str) -> list[str]:
    """Extract normalized wikilink targets from Markdown text."""
    seen: set[str] = set()
    links: list[str] = []
    for match in _WIKILINK_RE.finditer(markdown_text):
        target = match.group(1).strip()
        if target and target not in seen:
            seen.add(target)
            links.append(target)
    return links


def scan_allowed_notes() -> list[Path]:
    """
    Return allowed notes only.

    Scope: starter notes, dashboard notes, facts, hypotheses, non-edge, and
    master index notes. This is not a full vault scan and does not recurse.
    """
    paths: list[Path] = []
    allowed_dirs = [
        OBSIDIAN_VAULT / "00_DASHBOARD",
        OBSIDIAN_VAULT / "01_FACTS",
        OBSIDIAN_VAULT / "02_HYPOTHESES",
        OBSIDIAN_VAULT / "03_NON_EDGE",
        OBSIDIAN_VAULT / "08_AI_WORKFLOW",
        OBSIDIAN_VAULT / "13_SKILLS",
        OBSIDIAN_VAULT / "90_MASTER_INDEX",
    ]
    for directory in allowed_dirs:
        if directory.exists():
            paths.extend(sorted(path for path in directory.glob("*.md") if path.is_file()))
    phase_report = OBSIDIAN_VAULT / "PHASE_2_REPORT.md"
    if phase_report.exists():
        paths.append(phase_report)
    return sorted(dict.fromkeys(paths), key=lambda path: str(path).lower())


def _note_record(path: Path) -> dict[str, object]:
    text = _safe_read(path)
    stem = path.stem
    title = _h1_title(text, stem)
    links = extract_wikilinks(text)
    return {
        "path": path,
        "relative_path": str(path.relative_to(OBSIDIAN_VAULT)),
        "stem": stem,
        "title": title,
        "links": links,
        "text": text,
    }


def build_semantic_links(write_outputs: bool = True) -> dict[str, object]:
    """
    Build semantic entities and note-link metrics from allowed notes.

    If write_outputs is True, write registry and semantic health report.
    """
    records = [_note_record(path) for path in scan_allowed_notes()]
    stems = {str(record["stem"]) for record in records}
    registry = {}

    for record in records:
        source = str(record["relative_path"])
        register_entity(
            registry,
            str(record["stem"]),
            "note",
            source,
            aliases=[str(record["title"])],
            confidence="high",
            status="observed",
        )
        for link in record["links"]:
            status = "resolved" if link in stems else "needs_note"
            confidence = "high" if status == "resolved" else "low"
            register_entity(registry, link, "wikilink", source, confidence=confidence, status=status)

    suggestions = suggest_related_notes(records)
    orphans = orphan_note_detection(records)
    health = semantic_health_summary(records, registry, orphans)
    health["suggestions"] = suggestions

    registry_summary = {"entity_count": len(registry), "duplicate_candidates": 0, "path": ""}
    if write_outputs:
        registry_summary = save_registry(registry)
        health["entity_count"] = registry_summary["entity_count"]
        health["duplicate_candidates"] = registry_summary["duplicate_candidates"]
        write_semantic_health_report(health)

    return {
        "records": records,
        "registry": registry,
        "health": health,
        "registry_summary": registry_summary,
    }


def suggest_related_notes(records: list[dict[str, object]] | None = None) -> dict[str, list[str]]:
    """Suggest related notes only when notes share existing wikilink targets."""
    records = records if records is not None else [_note_record(path) for path in scan_allowed_notes()]
    suggestions: dict[str, list[str]] = {}
    for record in records:
        current_links = set(record["links"])
        related: list[str] = []
        if not current_links:
            suggestions[str(record["relative_path"])] = related
            continue
        for other in records:
            if other is record:
                continue
            if current_links.intersection(set(other["links"])):
                related.append(str(other["relative_path"]))
        suggestions[str(record["relative_path"])] = sorted(set(related))
    return suggestions


def orphan_note_detection(records: list[dict[str, object]] | None = None) -> list[str]:
    """Return notes with no inbound and no outbound links within allowed notes."""
    records = records if records is not None else [_note_record(path) for path in scan_allowed_notes()]
    stems = {str(record["stem"]) for record in records}
    inbound = {stem: 0 for stem in stems}
    for record in records:
        for link in record["links"]:
            if link in inbound:
                inbound[link] += 1
    orphans = []
    for record in records:
        stem = str(record["stem"])
        if not record["links"] and inbound.get(stem, 0) == 0:
            orphans.append(str(record["relative_path"]))
    return sorted(orphans)


def semantic_health_summary(
    records: list[dict[str, object]] | None = None,
    registry: dict | None = None,
    orphans: list[str] | None = None,
) -> dict[str, object]:
    """Return semantic health metrics for allowed notes."""
    records = records if records is not None else [_note_record(path) for path in scan_allowed_notes()]
    if registry is None:
        built = build_semantic_links(write_outputs=False)
        registry = built["registry"]
        orphans = built["health"]["orphan_notes_list"]
    orphans = orphans if orphans is not None else orphan_note_detection(records)
    note_count = len(records)
    linked_notes = sum(1 for record in records if record["links"])
    coverage_ratio = round(linked_notes / note_count, 4) if note_count else 0.0
    return {
        "note_count": note_count,
        "linked_notes": linked_notes,
        "orphan_notes": len(orphans),
        "orphan_notes_list": orphans,
        "entity_count": len(registry),
        "duplicate_candidates": 0,
        "coverage_ratio": coverage_ratio,
        "broad_scan": False,
        "model_called": False,
    }


def write_semantic_health_report(health: dict[str, object]) -> str:
    """Write the semantic link health dashboard report."""
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        "# Semantic Link Health",
        "",
        "## Purpose",
        "",
        "Report deterministic semantic-link health for the allowed Obsidian note set.",
        "",
        "## Evidence / Source",
        "",
        "- Fixed allowed note scan only.",
        "- Existing note filenames, H1 titles, and wikilinks.",
        "- No model call and no broad vault scan.",
        "",
        "## Metrics",
        "",
        f"- Timestamp: {ts}",
        f"- note_count: {health['note_count']}",
        f"- linked_notes: {health['linked_notes']}",
        f"- orphan_notes: {health['orphan_notes']}",
        f"- entity_count: {health['entity_count']}",
        f"- duplicate_candidates: {health['duplicate_candidates']}",
        f"- coverage_ratio: {health['coverage_ratio']}",
        "",
        "## Orphan Notes",
        "",
    ]
    if health["orphan_notes_list"]:
        for note in health["orphan_notes_list"]:
            lines.append(f"- `{note}`")
    else:
        lines.append("- None.")
    lines.extend(
        [
            "",
            "## Confidence",
            "",
            "Medium. Metrics reflect link structure only, not research truth.",
            "",
            "## Uncertainty",
            "",
            "- Coverage does not prove evidence quality.",
            "- Entity frequency does not prove trading edge.",
            "- Duplicate candidates require operator review.",
            "",
            "## Related Links",
            "",
            "- [[SEMANTIC_ENTITY_REGISTRY]]",
            "- [[MASTER_QUANT_OS_INDEX]]",
            "- [[QUANT_OS_COMPACT_STATE]]",
            "",
            "## Next Action",
            "",
            "Review orphan notes and duplicate candidates before Phase 8 evidence promotion.",
            "",
        ]
    )
    SEMANTIC_HEALTH_REPORT.parent.mkdir(parents=True, exist_ok=True)
    SEMANTIC_HEALTH_REPORT.write_text("\n".join(lines), encoding="utf-8")
    return str(SEMANTIC_HEALTH_REPORT)


def resolve_wikilink(link_text: str, vault_root: Path = OBSIDIAN_VAULT) -> Path | None:
    """Resolve a wikilink target inside the allowed note set only."""
    target = link_text.strip().split("|", 1)[0].split("#", 1)[0]
    for path in scan_allowed_notes():
        if path.stem == target and path.is_relative_to(vault_root):
            return path
    return None


def build_link_map(file_paths: list[Path]) -> dict[str, list[str]]:
    """Build a file-to-wikilinks map from explicit paths only."""
    result: dict[str, list[str]] = {}
    allowed = set(scan_allowed_notes())
    for path in file_paths:
        path = Path(path)
        if path not in allowed:
            continue
        result[str(path.relative_to(OBSIDIAN_VAULT))] = extract_wikilinks(_safe_read(path))
    return result
