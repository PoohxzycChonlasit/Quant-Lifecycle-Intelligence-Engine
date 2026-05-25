"""Registry-aware helpers for separating raw and active vault notes."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

from hermes_paths import HERMES

ARCHIVED_DUPLICATES_REL = "69_COMPRESSION_EXECUTOR/ARCHIVED_DUPLICATES"


@dataclass(frozen=True)
class ActiveNoteRegistry:
    registered_paths: frozenset[str]
    registered_stems: frozenset[str]
    decision_stems: frozenset[str]


def _norm_rel(value: str | Path) -> str:
    return str(value).replace("\\", "/").strip("/").casefold()


def _load_json(path: Path) -> Any:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def registry_base(output_dir: Path | None = None) -> Path:
    if output_dir is not None:
        return Path(output_dir).parent
    return HERMES / "outputs"


def _registry_files(base: Path) -> list[Path]:
    return [
        base / "compression_archive_lifecycle" / "archive_registry.json",
        base / "73_COMPRESSION_ARCHIVE" / "archive_registry.json",
        base / "secondary_memory_debt_reducer" / "secondary_reduction_registry.json",
        base / "74_SECONDARY_MEMORY_REDUCTION" / "secondary_reduction_registry.json",
        base / "decision_orphan_isolation" / "isolated_decisions.json",
        base / "71_DECISION_ORPHAN_ISOLATION" / "isolated_decisions.json",
    ]


def load_active_note_registry(output_dir: Path | None = None) -> ActiveNoteRegistry:
    paths: set[str] = set()
    stems: set[str] = set()
    decision_stems: set[str] = set()
    base = registry_base(output_dir)

    for path in _registry_files(base):
        data = _load_json(path)
        if not isinstance(data, dict):
            continue
        is_decision = path.name == "isolated_decisions.json"
        for key, entry in data.items():
            if is_decision:
                decision_stems.add(str(key).casefold())
                if isinstance(entry, dict) and entry.get("source_path"):
                    paths.add(_norm_rel(entry["source_path"]))
                continue
            if isinstance(key, str) and key.lower().endswith(".md"):
                paths.add(_norm_rel(key))
                stems.add(Path(key.replace("\\", "/")).stem.casefold())
            elif isinstance(key, str):
                stems.add(key.casefold())
            if isinstance(entry, dict) and entry.get("source_path"):
                paths.add(_norm_rel(entry["source_path"]))
            if isinstance(entry, dict) and entry.get("stem"):
                stems.add(str(entry["stem"]).casefold())

    return ActiveNoteRegistry(frozenset(paths), frozenset(stems), frozenset(decision_stems))


def relative_note_path(note: Path, vault: Path) -> str:
    try:
        return _norm_rel(note.relative_to(vault))
    except ValueError:
        return _norm_rel(note)


def is_isolated_note(note: Path, vault: Path, registry: ActiveNoteRegistry) -> bool:
    rel = relative_note_path(note, vault)
    archived = _norm_rel(ARCHIVED_DUPLICATES_REL)
    if rel == archived or rel.startswith(f"{archived}/"):
        return True
    if rel in registry.registered_paths:
        return True
    if note.stem.casefold() in registry.registered_stems:
        return True
    return rel.startswith("57_decision_memory/") and note.stem.casefold() in registry.decision_stems


def split_active_notes(
    notes: Iterable[Path],
    vault: Path,
    registry: ActiveNoteRegistry,
) -> tuple[list[Path], list[Path]]:
    active: list[Path] = []
    isolated: list[Path] = []
    for note in notes:
        if is_isolated_note(note, vault, registry):
            isolated.append(note)
        else:
            active.append(note)
    return active, isolated
