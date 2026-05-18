"""
Hermes semantic entity registry v1.

Entities are deterministic and evidence-derived from allowed Obsidian notes:
file stems, H1 titles, and existing wikilinks. No model calls, no inferred facts,
and no regular note mutation.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from hermes_paths import OBSIDIAN_VAULT
from hermes_utf8_guard import guard_text

REGISTRY_FILE = OBSIDIAN_VAULT / "90_MASTER_INDEX" / "SEMANTIC_ENTITY_REGISTRY.md"


@dataclass
class Entity:
    """Semantic entity record."""

    name: str
    type: str = "note"
    aliases: set[str] = field(default_factory=set)
    frequency: int = 0
    source_notes: set[str] = field(default_factory=set)
    confidence: str = "medium"
    status: str = "observed"

    def to_dict(self) -> dict[str, object]:
        return {
            "name": self.name,
            "type": self.type,
            "aliases": sorted(self.aliases),
            "frequency": self.frequency,
            "source_notes": sorted(self.source_notes),
            "confidence": self.confidence,
            "status": self.status,
        }


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", text.lower())


def load_registry() -> dict[str, dict[str, object]]:
    """
    Load the existing Markdown registry if present.

    This lightweight parser reads table rows produced by save_registry().
    Missing or malformed registry returns an empty dict.
    """
    if not REGISTRY_FILE.exists():
        return {}
    try:
        text = guard_text(REGISTRY_FILE.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return {}

    registry: dict[str, dict[str, object]] = {}
    for line in text.splitlines():
        if not line.startswith("| `") or " | " not in line:
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) < 7 or cells[0] == "`name`":
            continue
        name = cells[0].strip("`")
        aliases = [item.strip() for item in cells[2].split(",") if item.strip() and item.strip() != "-"]
        sources = [item.strip() for item in cells[4].split(",") if item.strip() and item.strip() != "-"]
        try:
            frequency = int(cells[3])
        except ValueError:
            frequency = 0
        registry[name] = {
            "name": name,
            "type": cells[1],
            "aliases": aliases,
            "frequency": frequency,
            "source_notes": sources,
            "confidence": cells[5],
            "status": cells[6],
        }
    return registry


def register_entity(
    registry: dict[str, Entity],
    name: str,
    entity_type: str,
    source_note: str,
    aliases: list[str] | None = None,
    confidence: str = "medium",
    status: str = "observed",
) -> Entity:
    """Register or update one evidence-derived entity."""
    clean_name = name.strip()
    if not clean_name:
        raise ValueError("entity name is required")
    entity = registry.get(clean_name)
    if entity is None:
        entity = Entity(name=clean_name, type=entity_type, confidence=confidence, status=status)
        registry[clean_name] = entity
    entity.frequency += 1
    entity.source_notes.add(source_note)
    for alias in aliases or []:
        alias = alias.strip()
        if alias and alias != clean_name:
            entity.aliases.add(alias)
    return entity


def entity_frequency_summary(registry: dict[str, Entity] | dict[str, dict[str, object]]) -> list[dict[str, object]]:
    """Return entities sorted by frequency descending, then name."""
    rows: list[dict[str, object]] = []
    for value in registry.values():
        row = value.to_dict() if isinstance(value, Entity) else dict(value)
        rows.append(row)
    return sorted(rows, key=lambda item: (-int(item.get("frequency", 0)), str(item.get("name", ""))))


def detect_duplicate_entities(registry: dict[str, Entity] | dict[str, dict[str, object]]) -> list[dict[str, object]]:
    """Detect duplicate candidates by normalized name/alias."""
    buckets: dict[str, set[str]] = {}
    for value in registry.values():
        row = value.to_dict() if isinstance(value, Entity) else dict(value)
        names = [str(row["name"])] + [str(alias) for alias in row.get("aliases", [])]
        for name in names:
            key = _slug(name)
            if key:
                buckets.setdefault(key, set()).add(str(row["name"]))
    duplicates = []
    for key, names in sorted(buckets.items()):
        if len(names) > 1:
            duplicates.append({"key": key, "entities": sorted(names)})
    return duplicates


def save_registry(registry: dict[str, Entity] | dict[str, dict[str, object]]) -> dict[str, object]:
    """Write SEMANTIC_ENTITY_REGISTRY.md and return write summary."""
    rows = entity_frequency_summary(registry)
    duplicates = detect_duplicate_entities(registry)
    REGISTRY_FILE.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        "# Semantic Entity Registry",
        "",
        "## Purpose",
        "",
        "Track deterministic semantic entities observed in allowed Obsidian notes.",
        "",
        "## Evidence / Source",
        "",
        "- Allowed starter/dashboard/facts/hypotheses/non-edge/master-index notes.",
        "- Existing note filenames, H1 titles, and wikilinks only.",
        "",
        "## Canonical Entities",
        "",
        "| name | type | aliases | frequency | source_notes | confidence | status |",
        "|---|---|---|---:|---|---|---|",
    ]
    for row in rows:
        aliases = ", ".join(row.get("aliases", [])) or "-"
        sources = ", ".join(row.get("source_notes", [])) or "-"
        lines.append(
            f"| `{row['name']}` | {row['type']} | {aliases} | {row['frequency']} | "
            f"{sources} | {row['confidence']} | {row['status']} |"
        )

    lines.extend(
        [
            "",
            "## Aliases",
            "",
        ]
    )
    for row in rows:
        aliases = ", ".join(row.get("aliases", [])) or "-"
        lines.append(f"- `{row['name']}`: {aliases}")

    lines.extend(["", "## Frequency", ""])
    for row in rows:
        lines.append(f"- `{row['name']}`: {row['frequency']}")

    lines.extend(["", "## Related Notes", ""])
    for row in rows:
        sources = ", ".join(row.get("source_notes", [])) or "-"
        lines.append(f"- `{row['name']}`: {sources}")

    lines.extend(["", "## Confidence", ""])
    for row in rows:
        lines.append(f"- `{row['name']}`: {row['confidence']}")

    lines.extend(
        [
            "",
            "## Uncertainty",
            "",
            "- Entity presence does not validate research truth or trading edge.",
            "- Links are evidence-derived from existing notes only.",
            "- Duplicate candidates require operator review before merge.",
            "",
            "## Duplicate Candidates",
            "",
        ]
    )
    if duplicates:
        for item in duplicates:
            lines.append(f"- `{item['key']}`: {', '.join(item['entities'])}")
    else:
        lines.append("- None detected.")

    lines.extend(
        [
            "",
            "## Next Action",
            "",
            "Review duplicate candidates and unresolved orphan notes before Phase 8 evidence promotion.",
            "",
        ]
    )
    REGISTRY_FILE.write_text("\n".join(lines), encoding="utf-8")
    return {
        "path": str(REGISTRY_FILE),
        "entity_count": len(rows),
        "duplicate_candidates": len(duplicates),
    }
