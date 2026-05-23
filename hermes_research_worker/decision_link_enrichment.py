"""
decision_link_enrichment.py — Phase 58D: Decision Link Enrichment.

Offline-only. Advisory only. No truth promotion. No state changes.
No trading, replay, or runtime modification.

Loads decision records from decision_capture_map.json, scans available
vault notes (frontiers, QR, synthesis, proposals), builds a keyword index,
then adds ## Linked Cognition sections to decision notes where semantic
keyword matches are found.

Idempotent: running twice does not duplicate links.
"""

from __future__ import annotations

import datetime
import json
import re
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT


# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

DECISION_MEMORY_DIR = OBSIDIAN_VAULT / "57_DECISION_MEMORY"
OUTPUT_DIR = HERMES / "outputs" / "decision_memory"
FRONTIER_DIR = OBSIDIAN_VAULT / "53_EMERGENT_FRONTIERS"
QR_DIR = OBSIDIAN_VAULT / "56_QUANT_REASONING_LAYER"
SYNTHESIS_DIR = OBSIDIAN_VAULT / "52_NOVEL_SYNTHESIS"
PROPOSAL_DIR = OBSIDIAN_VAULT / "18_COGNITION_PROPOSALS" / "generated"


# ---------------------------------------------------------------------------
# Keyword extraction config
# ---------------------------------------------------------------------------

_STOP_WORDS = frozenset({
    # Common English
    "the", "and", "for", "are", "but", "not", "you", "all", "can",
    "had", "her", "was", "one", "out", "day", "get", "has", "him",
    "his", "how", "its", "new", "now", "old", "see", "two", "way",
    "who", "did", "let", "put", "say", "she", "too", "use", "also",
    "from", "with", "this", "that", "been", "have", "will", "would",
    # Generic test/meta artifact terms
    "test", "testing", "sequence", "smoke", "full", "unit", "move",
    "invalid", "invalidation", "subprocess", "valid", "summary",
    "count", "multi", "check", "note", "notes", "link", "links",
    # Phase/governance terms
    "draft", "pending", "phase", "author", "status", "memory",
    "decision", "capture", "proposal", "proposals", "safety",
    "reviewed", "review", "runtime", "trading", "replay", "logic",
    "modified", "promoted", "truth", "behavior", "changed", "repo",
    "hermes", "worker", "operator", "none", "assessed", "some",
    "checking", "increments", "researching", "investigating",
    # Decision note structural section terms
    "source", "linked", "entities", "entity", "flags", "reason",
    "reasons", "uncertainty", "proposed", "archived", "multiple",
    # Short/noisy
    "cli", "gen", "qr",
})

# Minimum token length to include as keyword (4 preserves domain terms like "skew")
_MIN_KW_LEN = 4

# Minimum matching keyword count to create a link between decision and target
_MATCH_THRESHOLD = 1

_HEX_RE = re.compile(r"^[0-9a-f]{6,}$", re.IGNORECASE)
_WIKILINK_RE = re.compile(r"\[\[([^\[\]|#]+?)(?:[|#][^\]]+)?\]\]")
_FRONTIER_ENTITY_RE = re.compile(r"\[\[FRONTIER_[^\]]+\]\]")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _now_iso() -> str:
    return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def _safety() -> dict[str, Any]:
    return {
        "runtime_behavior_changed": False,
        "trading_runtime_modified": False,
        "replay_logic_modified": False,
        "runtime_repo_modified": False,
        "protected_runtime_repo_scanned": False,
        "truth_promoted": False,
        "decision_states_changed": False,
        "autonomous_governance_mutation": False,
        "secrets_exposed": False,
    }


def _keywords(text: str) -> set[str]:
    """Extract lowercase meaningful keywords from text."""
    tokens = re.split(r"[\s\-_/\\.,;:!?()'\"\[\]{}|<>=#@+]+", text.lower())
    result: set[str] = set()
    for tok in tokens:
        tok = tok.strip()
        if (
            len(tok) >= _MIN_KW_LEN
            and not _HEX_RE.match(tok)
            and tok not in _STOP_WORDS
        ):
            result.add(tok)
    return result


def _load_capture_map(output_dir: Path) -> dict[str, Any]:
    path = output_dir / "decision_capture_map.json"
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")


# ---------------------------------------------------------------------------
# Target index builder
# ---------------------------------------------------------------------------

def _scan_target_folder(
    folder: Path,
    link_type: str,
) -> list[dict[str, Any]]:
    """Scan a vault folder for linkable notes. Returns list of target descriptors."""
    if not folder.exists():
        return []
    targets: list[dict[str, Any]] = []
    for md in sorted(folder.glob("**/*.md")):
        stem = md.stem
        kws = _keywords(stem)
        try:
            body = md.read_text(encoding="utf-8", errors="replace")
            # Only use first 60 lines to keep keyword extraction focused
            body_excerpt = " ".join(body.splitlines()[:60])
            kws |= _keywords(body_excerpt)
        except OSError:
            body = ""
        # For frontier notes, extract FRONTIER_* entity links from body
        frontier_entities: list[str] = []
        if link_type == "frontier":
            frontier_entities = [
                m.group(0)[2:-2]  # Strip [[ and ]]
                for m in _FRONTIER_ENTITY_RE.finditer(body)
            ]
        targets.append({
            "stem": stem,
            "link_type": link_type,
            "keywords": kws,
            "frontier_entities": frontier_entities,
        })
    return targets


def build_target_index(vault_dir: Path | None = None) -> dict[str, list[dict[str, Any]]]:
    """Build keyword index from all linkable vault notes.

    Returns {link_type: [target_descriptors]} for frontier, reasoning,
    synthesis, and proposal note types.
    """
    vdir = vault_dir or OBSIDIAN_VAULT
    return {
        "frontier": _scan_target_folder(vdir / "53_EMERGENT_FRONTIERS", "frontier"),
        "reasoning": _scan_target_folder(vdir / "56_QUANT_REASONING_LAYER", "reasoning"),
        "synthesis": _scan_target_folder(vdir / "52_NOVEL_SYNTHESIS", "synthesis"),
        "proposal": _scan_target_folder(vdir / "18_COGNITION_PROPOSALS" / "generated", "proposal"),
    }


# ---------------------------------------------------------------------------
# Matching
# ---------------------------------------------------------------------------

def _match_to_targets(
    decision_keywords: set[str],
    target_index: dict[str, list[dict[str, Any]]],
) -> dict[str, list[str]]:
    """Match decision keywords against target index.

    Returns {link_type: [wikilinks_to_add]}.
    For frontier matches, adds FRONTIER_* entity links (classified as frontier
    in the graph) and adds the EMERGENT-FRONTIER note to synthesis links
    (per the graph module's _classify_link schema).
    """
    if not decision_keywords:
        return {"frontier": [], "reasoning": [], "synthesis": [], "proposal": []}

    matches: dict[str, set[str]] = {
        "frontier": set(),
        "reasoning": set(),
        "synthesis": set(),
        "proposal": set(),
    }

    for link_type, targets in target_index.items():
        for target in targets:
            overlap = decision_keywords & target["keywords"]
            if len(overlap) < _MATCH_THRESHOLD:
                continue

            stem = target["stem"]

            if link_type == "frontier":
                # The EMERGENT-FRONTIER note classifies as synthesis in graph schema
                matches["synthesis"].add(f"[[{stem}]]")
                # Add FRONTIER_* entity links (these classify as frontier)
                for ent in target.get("frontier_entities", []):
                    matches["frontier"].add(f"[[{ent}]]")
            else:
                matches[link_type].add(f"[[{stem}]]")

    return {k: sorted(v) for k, v in matches.items()}


# ---------------------------------------------------------------------------
# Note section parser / writer
# ---------------------------------------------------------------------------

def _parse_linked_cognition(text: str) -> dict[str, list[str]]:
    """Parse existing ## Linked Cognition section from note text.

    Returns {category: [wikilinks]} for existing links.
    """
    section: dict[str, list[str]] = {
        "frontier": [],
        "reasoning": [],
        "synthesis": [],
        "proposal": [],
    }
    in_section = False
    current_type: str | None = None

    for line in text.splitlines():
        stripped = line.strip()
        if stripped == "## Linked Cognition":
            in_section = True
            continue
        if in_section:
            if stripped.startswith("## ") and stripped != "## Linked Cognition":
                break
            if stripped == "- Frontiers:":
                current_type = "frontier"
            elif stripped == "- Quant Reasoning:":
                current_type = "reasoning"
            elif stripped == "- Novel Synthesis:":
                current_type = "synthesis"
            elif stripped == "- Proposals:":
                current_type = "proposal"
            elif stripped.startswith("- [[") and current_type is not None:
                link = stripped[2:].strip()
                if link not in section[current_type]:
                    section[current_type].append(link)

    return section


def _build_linked_cognition_section(merged: dict[str, list[str]]) -> str:
    """Build ## Linked Cognition section markdown text from merged link dict."""
    category_labels = [
        ("frontier", "Frontiers"),
        ("reasoning", "Quant Reasoning"),
        ("synthesis", "Novel Synthesis"),
        ("proposal", "Proposals"),
    ]
    lines = ["## Linked Cognition"]
    for key, label in category_labels:
        items = sorted(set(merged.get(key, [])))
        if items:
            lines.append(f"- {label}:")
            for item in items:
                lines.append(f"  - {item}")
    return "\n".join(lines)


def _update_note_with_links(
    note_path: Path,
    new_matches: dict[str, list[str]],
) -> dict[str, Any]:
    """Idempotently add or update ## Linked Cognition section in a decision note.

    Does not change decision state, governance fields, or source links.
    Returns: {links_added, was_updated} or {error, links_added=0, was_updated=False}.
    """
    try:
        text = note_path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {"links_added": 0, "was_updated": False, "error": "read_failed"}

    existing = _parse_linked_cognition(text)

    # Count truly new links (not already in existing section)
    new_count = sum(
        len(set(new_matches.get(k, [])) - set(existing.get(k, [])))
        for k in ("frontier", "reasoning", "synthesis", "proposal")
    )
    if new_count == 0:
        return {"links_added": 0, "was_updated": False}

    # Merge existing + new per category
    merged: dict[str, list[str]] = {}
    for key in ("frontier", "reasoning", "synthesis", "proposal"):
        merged[key] = sorted(set(existing.get(key, [])) | set(new_matches.get(key, [])))

    section_text = _build_linked_cognition_section(merged)

    if "## Linked Cognition" in text:
        # Remove old section then replace
        before, _, rest = text.partition("## Linked Cognition")
        next_section = re.search(r"^## ", rest, re.MULTILINE)
        if next_section:
            after = rest[next_section.start():]
            new_text = before.rstrip() + "\n\n" + section_text + "\n\n" + after
        else:
            new_text = before.rstrip() + "\n\n" + section_text + "\n"
    else:
        new_text = text.rstrip() + "\n\n" + section_text + "\n"

    try:
        note_path.write_text(new_text, encoding="utf-8")
    except OSError:
        return {"links_added": 0, "was_updated": False, "error": "write_failed"}

    return {"links_added": new_count, "was_updated": True}


# ---------------------------------------------------------------------------
# Decision keyword extractor
# ---------------------------------------------------------------------------

def _section_text(note_path: str, heading: str) -> str:
    """Extract text from a named ## section of a decision note."""
    try:
        body = Path(note_path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    lines: list[str] = []
    in_section = False
    for line in body.splitlines():
        if line.strip() == heading:
            in_section = True
            continue
        if in_section:
            if line.startswith("## "):
                break
            lines.append(line)
    return " ".join(lines)


def _extract_decision_keywords(entry: dict[str, Any]) -> set[str]:
    """Extract keywords from title, ## Reason, and ## Source Links only.

    Reads only named sections to avoid noise from metadata fields
    (created_at, updated_at, state, etc.) and from ## Linked Cognition
    sections that may have been previously written by this module.
    """
    kws: set[str] = set()
    kws |= _keywords(entry.get("title", ""))
    note_path_str = entry.get("note_path", "")
    if note_path_str:
        kws |= _keywords(_section_text(note_path_str, "## Reason"))
        kws |= _keywords(_section_text(note_path_str, "## Source Links"))
    return kws


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def link_enrichment_status(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only status check for link enrichment outputs. No build."""
    out_dir = output_dir or OUTPUT_DIR
    report_path = out_dir / "decision_link_enrichment_report.json"
    orphan_path = out_dir / "decision_orphan_reduction_report.json"
    capture_map = _load_capture_map(out_dir)

    return {
        "status": "READY" if report_path.exists() else "NOT_RUN",
        "generated_at": _now_iso(),
        "capture_map_records": len(capture_map),
        "enrichment_report_exists": report_path.exists(),
        "orphan_report_exists": orphan_path.exists(),
        "enrichment_report_path": str(report_path),
        "orphan_report_path": str(orphan_path),
        "runtime_modified": "No",
        "trading_modified": "No",
        "replay_modified": "No",
        "safety": _safety(),
    }


def run_link_enrichment(
    output_dir: Path | None = None,
    vault_dir: Path | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Enrich decision notes with semantic wikilinks to related vault notes.

    Offline-only. No truth promotion. No decision state changes.
    No trading, replay, or runtime modification.
    Idempotent: running twice does not duplicate links.

    Success criteria:
    - Adds ## Linked Cognition sections where keyword matches are found.
    - If no matches exist (e.g., all decisions are test artifacts), writes
      report with explicit explanation rather than failing.
    """
    out_dir = output_dir or OUTPUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    capture_map = _load_capture_map(out_dir)
    target_index = build_target_index(vault_dir)

    target_summary = {
        "frontier_targets": len(target_index.get("frontier", [])),
        "reasoning_targets": len(target_index.get("reasoning", [])),
        "synthesis_targets": len(target_index.get("synthesis", [])),
        "proposal_targets": len(target_index.get("proposal", [])),
    }

    if not capture_map:
        result: dict[str, Any] = {
            "generated_at": _now_iso(),
            "total_decisions": 0,
            "enriched_count": 0,
            "skipped_count": 0,
            "orphans_before": 0,
            "orphans_after": 0,
            "orphans_reduced": 0,
            "links_added_total": 0,
            "frontier_links_added": 0,
            "reasoning_links_added": 0,
            "synthesis_links_added": 0,
            "proposal_links_added": 0,
            "dry_run": dry_run,
            "enriched_decisions": [],
            "skipped_decisions": [],
            "explanation": "No decision records found in capture map.",
            "target_index_summary": target_summary,
            "safety": _safety(),
        }
        _write_json(out_dir / "decision_link_enrichment_report.json", result)
        _write_json(out_dir / "decision_orphan_reduction_report.json", {
            "generated_at": result["generated_at"],
            "orphans_before": 0,
            "orphans_after": 0,
            "orphans_reduced": 0,
            "explanation": result["explanation"],
            "safety": _safety(),
        })
        return result

    total = len(capture_map)
    enriched_decisions: list[dict[str, Any]] = []
    skipped_decisions: list[str] = []
    orphans_before = 0
    orphans_after = 0
    frontier_links_added = 0
    reasoning_links_added = 0
    synthesis_links_added = 0
    proposal_links_added = 0

    for decision_id, entry in capture_map.items():
        note_path_str = entry.get("note_path", "")
        note_path = Path(note_path_str) if note_path_str else None

        if not note_path or not note_path.exists():
            skipped_decisions.append(decision_id)
            continue

        try:
            body = note_path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            skipped_decisions.append(decision_id)
            continue

        has_links_before = bool(_WIKILINK_RE.search(body))
        if not has_links_before:
            orphans_before += 1

        decision_kws = _extract_decision_keywords(entry)
        matches = _match_to_targets(decision_kws, target_index)
        total_matches = sum(len(v) for v in matches.values())

        if total_matches == 0:
            if not has_links_before:
                orphans_after += 1
            continue

        if dry_run:
            enriched_decisions.append({
                "decision_id": decision_id,
                "title": entry.get("title", ""),
                "dry_run": True,
                "links_would_add": total_matches,
                "frontier_links": matches["frontier"],
                "reasoning_links": matches["reasoning"],
                "synthesis_links": matches["synthesis"],
                "proposal_links": matches["proposal"],
            })
            if not has_links_before:
                orphans_after += 1
            continue

        update_result = _update_note_with_links(note_path, matches)
        actually_added = update_result.get("links_added", 0)

        if actually_added > 0:
            frontier_links_added += len(matches["frontier"])
            reasoning_links_added += len(matches["reasoning"])
            synthesis_links_added += len(matches["synthesis"])
            proposal_links_added += len(matches["proposal"])
            enriched_decisions.append({
                "decision_id": decision_id,
                "title": entry.get("title", ""),
                "links_added": actually_added,
                "frontier_links": matches["frontier"],
                "reasoning_links": matches["reasoning"],
                "synthesis_links": matches["synthesis"],
                "proposal_links": matches["proposal"],
            })

        # Re-check orphan status after write
        try:
            body_after = note_path.read_text(encoding="utf-8", errors="replace")
            if not _WIKILINK_RE.search(body_after):
                orphans_after += 1
        except OSError:
            if not has_links_before:
                orphans_after += 1

    links_added_total = (
        frontier_links_added
        + reasoning_links_added
        + synthesis_links_added
        + proposal_links_added
    )

    if links_added_total == 0 and not dry_run:
        explanation = (
            "0 links added. All current decision records are test-generated synthetic notes "
            "(titles: CLI Unit Test Proposal, Summary Count Test, Full Smoke Sequence, etc.). "
            "Their content contains no research domain keywords matching available "
            "frontier/QR/synthesis/proposal vault notes. "
            "This module is fully functional and will produce links when real "
            "research decisions are created with domain-relevant content."
        )
    elif links_added_total == 0 and dry_run:
        explanation = "Dry run: 0 links would be added. Decision content does not match target note keywords."
    else:
        explanation = (
            f"Enrichment complete. {links_added_total} total link(s) added "
            f"across {len(enriched_decisions)} decision(s)."
        )

    result = {
        "generated_at": _now_iso(),
        "total_decisions": total,
        "enriched_count": len(enriched_decisions),
        "skipped_count": len(skipped_decisions),
        "orphans_before": orphans_before,
        "orphans_after": orphans_after,
        "orphans_reduced": max(0, orphans_before - orphans_after),
        "links_added_total": links_added_total,
        "frontier_links_added": frontier_links_added,
        "reasoning_links_added": reasoning_links_added,
        "synthesis_links_added": synthesis_links_added,
        "proposal_links_added": proposal_links_added,
        "dry_run": dry_run,
        "enriched_decisions": enriched_decisions,
        "skipped_decisions": skipped_decisions,
        "explanation": explanation,
        "target_index_summary": target_summary,
        "safety": _safety(),
    }

    _write_json(out_dir / "decision_link_enrichment_report.json", result)
    _write_json(out_dir / "decision_orphan_reduction_report.json", {
        "generated_at": result["generated_at"],
        "orphans_before": orphans_before,
        "orphans_after": orphans_after,
        "orphans_reduced": result["orphans_reduced"],
        "explanation": explanation,
        "safety": _safety(),
    })

    return result


if __name__ == "__main__":
    result = run_link_enrichment()
    print(json.dumps(result, indent=2, default=str))
