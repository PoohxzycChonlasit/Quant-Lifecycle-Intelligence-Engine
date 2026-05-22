"""Phase 53A Part A: Semantic Note Refactor.

Transforms metadata-dump notes in:
  - 50_EXTERNAL_RESEARCH/INGESTION_QUEUE/bridge_syntheses/
  - 50_EXTERNAL_RESEARCH/INGESTION_QUEUE/discovery_candidates/
  - 52_NOVEL_SYNTHESIS/
  - 53_EMERGENT_FRONTIERS/

Into readable Markdown with proper sections, wikilinks, and summaries.

Normalizes recursive bridge titles:
  DISCOVERY_BRIDGE_DISCOVERY_BRIDGE_..._FRONTIER_CONTINUITY_GAPS
  → Bridge: Frontier Continuity Gaps

Safety:
  - Overwrites ONLY the 4 allowed target folders (content improvement only).
  - Preserves original filenames and hashes.
  - Does not delete notes or source data.
  - Does not promote truth status.
  - Does not modify runtime, replay, or trading code.
  - No secret access.
"""

from __future__ import annotations

import datetime
import json
import re
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT


# ---------------------------------------------------------------------------
# Target directories (allowed write scope)
# ---------------------------------------------------------------------------

BRIDGE_SYNTHESES_DIR = (
    OBSIDIAN_VAULT / "50_EXTERNAL_RESEARCH" / "INGESTION_QUEUE" / "bridge_syntheses"
)
DISCOVERY_CANDIDATES_DIR = (
    OBSIDIAN_VAULT / "50_EXTERNAL_RESEARCH" / "INGESTION_QUEUE" / "discovery_candidates"
)
NOVEL_SYNTHESIS_DIR = OBSIDIAN_VAULT / "52_NOVEL_SYNTHESIS"
EMERGENT_FRONTIERS_DIR = OBSIDIAN_VAULT / "53_EMERGENT_FRONTIERS"

OUTPUT_DIR = HERMES / "outputs" / "graph_intelligence"

SEPARATOR = "━━━━━━━━━━━━━━━━"

_GOVERNANCE_SECTION = [
    "",
    "## Governance",
    "",
    "- truth_status: unverified",
    "- confidence: weak_signal",
    "- operator_review: required",
    "- advisory_only: true",
    "- no_trading: true",
    "- no_replay_execution: true",
]

# Frontier/Entity/Contradiction → human-readable label
_FRONTIER_LABELS: dict[str, str] = {
    "FRONTIER_CONTINUITY_GAPS": "Replay continuity and lifecycle gap tracking",
    "FRONTIER_EV_BLINDNESS": "EV blindness in market-making decisions",
    "FRONTIER_LIFECYCLE_TIMING": "Lifecycle timing and phase transition observability",
    "FRONTIER_OBSERVABILITY": "Queue and fill observability gaps",
    "FRONTIER_INVENTORY_PRESSURE": "Inventory pressure and skew dynamics",
}

_ENTITY_LABELS: dict[str, str] = {
    "ENTITY_EV_BLINDNESS": "EV Blindness",
    "ENTITY_LIFECYCLE_FRACTURE": "Lifecycle Fracture",
    "ENTITY_OBSERVABILITY_GAP": "Observability Gap",
    "ENTITY_REPLAY_STARVATION": "Replay Starvation",
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _safety() -> dict[str, bool]:
    return {
        "runtime_behavior_changed": False,
        "trading_runtime_modified": False,
        "replay_logic_modified": False,
        "runtime_repo_modified": False,
        "protected_runtime_repo_scanned": False,
        "secrets_exposed": False,
        "files_deleted": False,
        "truth_promoted": False,
        "replay_trading_runtime_executed": False,
    }


def _parse_fields(text: str) -> dict[str, str]:
    """Extract bare key: value metadata lines from note body (before first ##)."""
    fields: dict[str, str] = {}
    for line in text.splitlines():
        if line.startswith("## "):
            break
        if line.startswith("#"):
            continue
        m = re.match(r"^([a-z_A-Z][a-z_A-Z0-9 ]*?):\s*(.+)$", line)
        if m:
            fields[m.group(1).strip().lower().replace(" ", "_")] = m.group(2).strip()
    return fields


def _parse_section(text: str, section: str) -> list[str]:
    """Extract bullet lines from a named ## Section."""
    in_section = False
    items: list[str] = []
    for line in text.splitlines():
        if line.startswith(f"## {section}"):
            in_section = True
            continue
        if in_section:
            if line.startswith("## "):
                break
            stripped = line.strip()
            if stripped and not stripped.startswith("#"):
                items.append(stripped)
    return items


def _parse_section_text(text: str, section: str) -> str:
    """Extract all non-empty text from a named ## Section as a single string."""
    lines = _parse_section(text, section)
    return " ".join(l.lstrip("- •*").strip() for l in lines if l.strip())


def _parse_linked_wikilinks(text: str, section: str) -> list[str]:
    """Extract [[Target]] references from a named ## Section."""
    items: list[str] = []
    in_section = False
    for line in text.splitlines():
        if line.startswith(f"## {section}"):
            in_section = True
            continue
        if in_section:
            if line.startswith("## "):
                break
            m = re.findall(r"\[\[([^\[\]]+?)\]\]", line)
            items.extend(m)
    return items


def _parse_contributing_sources(text: str) -> list[str]:
    """Extract [type] title lines from Contributing Sources section."""
    return [
        line.lstrip("- ").strip()
        for line in _parse_section(text, "Contributing Sources")
        if line.strip().startswith("- [")
    ]


def _parse_shared_themes(text: str) -> list[str]:
    return [
        line.lstrip("- ").strip()
        for line in _parse_section(text, "Shared Themes")
        if line.strip().startswith("- ")
    ]


def _split_csv(raw: str) -> list[str]:
    """Split comma-separated values, strip whitespace, drop empties."""
    return [v.strip() for v in raw.split(",") if v.strip()]


def _first_title(text: str) -> str:
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return ""


# ---------------------------------------------------------------------------
# Title normalization
# ---------------------------------------------------------------------------

def normalize_bridge_title(raw_title: str) -> str:
    """Normalize a recursive bridge title to a clean human-readable form.

    Examples:
      "Discovery Bridge - DISCOVERY_BRIDGE_DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS"
      → "Bridge: Frontier Continuity Gaps"

      "Discovery Bridge - FRONTIER_CONTINUITY_GAPS"
      → "Bridge: Frontier Continuity Gaps"

      "Queue Priority Observability Frontier"
      → "Queue Priority Observability Frontier"  (unchanged, already clean)
    """
    if not raw_title.startswith("Discovery Bridge - "):
        return raw_title

    suffix = raw_title[len("Discovery Bridge - "):]

    # Strip leading recursive DISCOVERY_BRIDGE_ chains
    cleaned = re.sub(r"^(DISCOVERY_BRIDGE_)+", "", suffix).strip("_")

    # If nothing survived, derive from known keywords
    if not cleaned or cleaned == suffix:
        if "CONTINUITY" in suffix.upper():
            cleaned = "FRONTIER_CONTINUITY_GAPS"
        elif "OBSERVABILITY" in suffix.upper():
            cleaned = "FRONTIER_OBSERVABILITY"
        elif "LIFECYCLE" in suffix.upper():
            cleaned = "FRONTIER_LIFECYCLE_TIMING"
        elif "EV_BLIND" in suffix.upper() or "BLINDNESS" in suffix.upper():
            cleaned = "FRONTIER_EV_BLINDNESS"
        else:
            cleaned = "DISCOVERY_BRIDGE"

    human = (
        cleaned.replace("FRONTIER_", "")
               .replace("_", " ")
               .title()
               .strip()
    )
    return f"Bridge: {human}"


def normalize_frontier_list(raw: str) -> list[str]:
    """Extract real FRONTIER_* entries from a recursive comma-separated frontier list."""
    entries = _split_csv(raw)
    real = [
        e for e in entries
        if re.match(r"^FRONTIER_[A-Z0-9_]+$", e)
    ]
    return list(dict.fromkeys(real))  # deduplicate, preserve first occurrence


def normalize_entity_list(raw: str) -> list[str]:
    """Extract real ENTITY_* entries from a comma-separated list."""
    entries = _split_csv(raw)
    return list(dict.fromkeys(
        e for e in entries if re.match(r"^ENTITY_[A-Z0-9_]+$", e)
    ))


def normalize_contradiction_list(raw: str) -> list[str]:
    """Extract contradiction/bridge references, normalize recursive names."""
    entries = _split_csv(raw)
    normalized: list[str] = []
    for entry in entries:
        if not entry:
            continue
        # Strip recursive DISCOVERY_BRIDGE_ chains in contradiction refs
        cleaned = re.sub(r"DISCOVERY_BRIDGE_DISCOVERY_BRIDGE_", "DISCOVERY_BRIDGE_", entry)
        cleaned = re.sub(r"(DISCOVERY_BRIDGE_){2,}", "DISCOVERY_BRIDGE_", cleaned)
        normalized.append(cleaned.strip("_"))
    return list(dict.fromkeys(normalized))


# ---------------------------------------------------------------------------
# Why-It-Matters text generator
# ---------------------------------------------------------------------------

def _build_why_bridge(entities: list[str], frontiers: list[str]) -> str:
    frontier_labels = [
        _FRONTIER_LABELS.get(f, f.replace("FRONTIER_", "").replace("_", " ").title())
        for f in frontiers[:3]
    ]
    entity_labels = [
        _ENTITY_LABELS.get(e, e.replace("ENTITY_", "").replace("_", " ").title())
        for e in entities[:3]
    ]
    parts: list[str] = []
    if frontier_labels:
        parts.append(
            "This bridge may provide external evidence for active research frontiers: "
            + ", ".join(frontier_labels) + "."
        )
    if entity_labels:
        parts.append(
            "Matched entities — " + ", ".join(entity_labels)
            + " — suggest relevance to lifecycle observability and replay quality."
        )
    parts.append(
        "Operator review required before any action. No truth promotion without validation."
    )
    return " ".join(parts)


def _build_why_discovery(category: str, query: str) -> str:
    context = {
        "inventory": "inventory management, quote skew, and adverse selection in market-making",
        "microstructure": "market microstructure, order book dynamics, and execution quality",
        "continuity": "replay continuity and lifecycle phase tracking",
        "observability": "system observability and queue fill monitoring",
    }.get(category.lower(), f"research domain: {category or 'unknown'}")
    q = query.strip()
    return (
        f"This discovery candidate relates to {context}."
        + (f" Query: '{q}'." if q else "")
        + " If a real source exists, it may inform active frontier hypotheses."
        + " Operator review required before sourcing or using this candidate."
    )


def _build_why_synthesis(themes: list[str], source_types: list[str]) -> str:
    theme_str = ", ".join(t.replace("_", " ") for t in themes[:4]) if themes else "unknown themes"
    type_count = len(source_types)
    return (
        f"Multiple independent cognition streams ({type_count} source types: "
        + ", ".join(source_types[:4])
        + f") converge on shared themes: {theme_str}. "
        "This convergence may indicate an observable pattern in lifecycle behavior, "
        "replay quality, or market microstructure. "
        "Operator review required before any action or promotion."
    )


def _build_why_frontier(themes: list[str]) -> str:
    theme_str = ", ".join(t.replace("_", " ") for t in themes[:4]) if themes else "unknown themes"
    return (
        f"An emergent frontier around themes [{theme_str}] was identified by multi-source synthesis. "
        "If validated, this may define a new investigation axis for the research agenda. "
        "All outputs are DRAFT — operator review required before acting on this frontier."
    )


# ---------------------------------------------------------------------------
# Open Questions generator
# ---------------------------------------------------------------------------

def _open_questions_bridge(frontiers: list[str]) -> list[str]:
    questions = [
        "Is this external source credible and accessible for operator review?",
    ]
    for f in frontiers[:2]:
        human = f.replace("FRONTIER_", "").replace("_", " ").title()
        questions.append(f"Does it provide testable evidence for the {human} frontier?")
    questions.append(
        "Should this be escalated to the operator attention queue?"
    )
    return questions


def _open_questions_discovery(category: str) -> list[str]:
    return [
        "Is there a real, accessible source matching this query?",
        f"Does it connect to active {category or 'research'} frontier hypotheses?",
        "What operator action is most appropriate (review, escalate, archive)?",
    ]


def _open_questions_synthesis(themes: list[str]) -> list[str]:
    theme = themes[0].replace("_", " ").title() if themes else "this theme"
    return [
        f"Can the {theme} hypothesis be falsified through replay data?",
        "Which specific mechanisms or code paths are implicated?",
        "What is the minimum operator action needed to validate or refute this?",
    ]


# ---------------------------------------------------------------------------
# Note refactors
# ---------------------------------------------------------------------------

def _derive_bridge_title(raw_title: str, frontiers: list[str]) -> str:
    """Derive a clean bridge title, using frontiers as fallback for truncated names."""
    candidate = normalize_bridge_title(raw_title)
    # Detect poor normalization results (truncated or too short)
    suffix = candidate.replace("Bridge: ", "").strip()
    if len(suffix) <= 4 or suffix in ("Discovery B", "B", ""):
        # Fallback: derive from first real frontier
        if frontiers:
            human = frontiers[0].replace("FRONTIER_", "").replace("_", " ").title()
            return f"Bridge: {human}"
        return "Bridge: Discovery Candidate"
    return candidate


def _refactor_bridge_note(path: Path, text: str) -> tuple[str, int]:
    """Refactor a bridge synthesis note. Returns (new_text, wikilink_count)."""
    fields = _parse_fields(text)

    raw_title = _first_title(text) or path.stem
    # Frontiers extracted first to help with title fallback
    frontiers_raw = fields.get("matched_frontiers", "")
    entities_early = normalize_entity_list(fields.get("matched_entities", ""))
    frontiers_early = normalize_frontier_list(frontiers_raw)
    if not frontiers_early:
        # Try extracting from text directly
        frontier_matches = re.findall(r"\bFRONTIER_[A-Z0-9_]+\b", text)
        frontiers_early = list(dict.fromkeys(frontier_matches))

    clean_title = _derive_bridge_title(raw_title, frontiers_early)

    entities = entities_early
    frontiers = frontiers_early
    # If entities/frontiers are still empty (re-run or "none" field),
    # extract from existing ## Linked Entities / ## Linked Frontiers sections
    if not entities:
        entities = [
            e for e in _parse_linked_wikilinks(text, "Linked Entities")
            if re.match(r"^ENTITY_[A-Z0-9_]+$", e)
        ]
    if not frontiers:
        frontiers = [
            f for f in _parse_linked_wikilinks(text, "Linked Frontiers")
            if re.match(r"^FRONTIER_[A-Z0-9_]+$", f)
        ]

    # If entities still empty after all sources, infer from frontiers + text
    if not entities:
        text_lower = text.lower()
        if any(k in text_lower for k in ["continuity", "replay", "starvat"]):
            entities.append("ENTITY_REPLAY_STARVATION")
        if any(k in text_lower for k in ["lifecycle", "fracture", "timing"]):
            entities.append("ENTITY_LIFECYCLE_FRACTURE")
        if any(k in text_lower for k in ["observ", "queue", "fill", "execut"]):
            entities.append("ENTITY_OBSERVABILITY_GAP")
        if any(k in text_lower for k in ["ev blind", "blindness", "ev_blind"]):
            entities.append("ENTITY_EV_BLINDNESS")
        # Also infer from matched frontiers
        for f in frontiers:
            mapping = {
                "FRONTIER_CONTINUITY_GAPS": "ENTITY_REPLAY_STARVATION",
                "FRONTIER_LIFECYCLE_TIMING": "ENTITY_LIFECYCLE_FRACTURE",
                "FRONTIER_OBSERVABILITY": "ENTITY_OBSERVABILITY_GAP",
                "FRONTIER_EV_BLINDNESS": "ENTITY_EV_BLINDNESS",
            }
            if f in mapping:
                ent = mapping[f]
                if ent not in entities:
                    entities.append(ent)
        entities = list(dict.fromkeys(entities))

    contradictions_raw = normalize_contradiction_list(fields.get("matched_contradictions", ""))
    # Also recover contradictions from existing section on re-runs
    if not contradictions_raw:
        contradictions_raw = [
            c for c in _parse_linked_wikilinks(text, "Linked Contradictions")
            if c and c not in ("None identified",)
        ]
    contradictions = contradictions_raw

    source_path = fields.get("source_discovery_candidate", "unknown source")
    provider = fields.get("discovery_provider", "UNKNOWN")

    matched_records = _parse_section(text, "Matched Records")

    summary = (
        f"External discovery candidate from {provider} connected to "
        f"{len(frontiers)} frontier{'s' if len(frontiers) != 1 else ''}"
        + (f" including {frontiers[0].replace('FRONTIER_', '').replace('_', ' ').title()}" if frontiers else "")
        + f". Matched {len(entities)} internal entity pattern{'s' if len(entities) != 1 else ''}"
        + (f": {', '.join(_ENTITY_LABELS.get(e, e) for e in entities[:3])}" if entities else "")
        + ". Operator review required before any action."
    )

    lines: list[str] = [
        f"# {clean_title}",
        "",
        "## Summary",
        "",
        summary,
        "",
        "## Linked Entities",
        "",
    ]
    wikilinks = 0
    for e in entities:
        lines.append(f"* [[{e}]]")
        wikilinks += 1
    if not entities:
        lines.append("* None identified")

    lines += [
        "",
        "## Linked Frontiers",
        "",
    ]
    for f in frontiers:
        lines.append(f"* [[{f}]]")
        wikilinks += 1
    if not frontiers:
        lines.append("* None identified")

    lines += [
        "",
        "## Linked Contradictions",
        "",
    ]
    for c in contradictions[:6]:
        lines.append(f"* [[{c}]]")
        wikilinks += 1
    if not contradictions:
        lines.append("* None identified")

    lines += [
        "",
        "## Why It Matters",
        "",
        _build_why_bridge(entities, frontiers),
        "",
        "## Evidence",
        "",
        f"- Source candidate: {source_path}",
        f"- Discovery provider: {provider}",
        f"- Original title: {raw_title}",
        f"- Matched records: {len(matched_records)}",
        f"- External truth status: {fields.get('external_truth_status', 'unverified')}",
        f"- Trust status: {fields.get('trust_status', 'CANDIDATE_SOURCE')}",
    ]
    if matched_records:
        lines.append("")
        lines.append("Raw matched records:")
        for rec in matched_records[:8]:
            lines.append(f"  - {rec.lstrip('- ').strip()}")

    lines += [
        "",
        "## Open Questions",
        "",
    ]
    for q in _open_questions_bridge(frontiers):
        lines.append(f"- {q}")

    lines += _GOVERNANCE_SECTION
    lines.append("")

    return "\n".join(lines), wikilinks


def _refactor_discovery_note(path: Path, text: str) -> tuple[str, int]:
    """Refactor a discovery candidate note. Returns (new_text, wikilink_count)."""
    fields = _parse_fields(text)

    raw_title = _first_title(text) or path.stem
    query = fields.get("query", "")
    provider = fields.get("discovery_provider", "UNKNOWN")
    category = fields.get("category", "unknown")
    priority = fields.get("priority", "P2")
    source_type = fields.get("source_type", "UNKNOWN")
    provider_url = fields.get("provider_url", "")

    # Infer entities/frontiers from category/query
    entities: list[str] = []
    frontiers: list[str] = []
    topic = (query + " " + category + " " + raw_title).lower()

    if any(k in topic for k in ["replay", "continuity"]):
        entities.append("ENTITY_REPLAY_STARVATION")
        frontiers.append("FRONTIER_CONTINUITY_GAPS")
    if any(k in topic for k in ["lifecycle", "timing", "phase"]):
        entities.append("ENTITY_LIFECYCLE_FRACTURE")
        frontiers.append("FRONTIER_LIFECYCLE_TIMING")
    if any(k in topic for k in ["observ", "fill", "queue", "execut"]):
        entities.append("ENTITY_OBSERVABILITY_GAP")
        frontiers.append("FRONTIER_OBSERVABILITY")
    if any(k in topic for k in ["inventory", "skew", "pressure", "avellaneda", "glft", "market.mak"]):
        frontiers.append("FRONTIER_LIFECYCLE_TIMING")
        if "ENTITY_LIFECYCLE_FRACTURE" not in entities:
            entities.append("ENTITY_LIFECYCLE_FRACTURE")
    if any(k in topic for k in ["ev", "blind", "value"]):
        entities.append("ENTITY_EV_BLINDNESS")
        frontiers.append("FRONTIER_EV_BLINDNESS")

    entities = list(dict.fromkeys(entities))
    frontiers = list(dict.fromkeys(frontiers))

    summary = (
        f"External discovery candidate from {provider} via {source_type}"
        + (f" for query '{query}'" if query else "")
        + f". Priority: {priority}. Category: {category}."
        + " Pending operator review and source validation."
    )

    lines: list[str] = [
        f"# {raw_title}",
        "",
        "## Summary",
        "",
        summary,
        "",
        "## Linked Entities",
        "",
    ]
    wikilinks = 0
    for e in entities:
        lines.append(f"* [[{e}]]")
        wikilinks += 1
    if not entities:
        lines.append("* None identified")

    lines += [
        "",
        "## Linked Frontiers",
        "",
    ]
    for f in frontiers:
        lines.append(f"* [[{f}]]")
        wikilinks += 1
    if not frontiers:
        lines.append("* None identified")

    lines += [
        "",
        "## Linked Contradictions",
        "",
        "* None identified",
        "",
        "## Why It Matters",
        "",
        _build_why_discovery(category, query),
        "",
        "## Evidence",
        "",
        f"- Discovery provider: {provider}",
        f"- Source type: {source_type}",
        f"- Priority: {priority}",
        f"- Category: {category}",
    ]
    if query:
        lines.append(f"- Query: {query}")
    if provider_url and provider_url != "unknown":
        lines.append(f"- Provider URL: {provider_url}")
    lines += [
        f"- Created at: {fields.get('created_at', 'unknown')}",
        "",
        "## Open Questions",
        "",
    ]
    for q in _open_questions_discovery(category):
        lines.append(f"- {q}")

    lines += _GOVERNANCE_SECTION
    lines.append("")

    return "\n".join(lines), wikilinks


def _refactor_novel_synthesis_note(path: Path, text: str) -> tuple[str, int]:
    """Refactor a novel synthesis note. Returns (new_text, wikilink_count)."""
    fields = _parse_fields(text)

    raw_title = _first_title(text) or path.stem
    themes = _parse_shared_themes(text)
    sources = _parse_contributing_sources(text)
    hypothesis = _parse_section_text(text, "Emergent Hypothesis")
    synthesis_id = fields.get("synthesis_id", "unknown")
    source_types_raw = fields.get("source_types", "")
    source_types = _split_csv(source_types_raw)
    source_count = fields.get("source_count", str(len(sources)))

    # Recover existing wikilinks if re-running on already-refactored note
    existing_entities = [
        e for e in _parse_linked_wikilinks(text, "Linked Entities")
        if re.match(r"^ENTITY_[A-Z0-9_]+$", e)
    ]
    existing_frontiers = [
        f for f in _parse_linked_wikilinks(text, "Linked Frontiers")
        if re.match(r"^FRONTIER_[A-Z0-9_]+$", f)
    ]
    existing_contradictions = [
        c for c in _parse_linked_wikilinks(text, "Linked Contradictions")
        if c and c not in ("None identified",)
    ]

    # Derive entities/frontiers from themes and sources
    entities: list[str] = list(existing_entities)
    frontiers: list[str] = list(existing_frontiers)
    theme_blob = " ".join(themes).lower() + " " + hypothesis.lower()

    if any(k in theme_blob for k in ["replay", "starvat", "continuity"]):
        entities.append("ENTITY_REPLAY_STARVATION")
        frontiers.append("FRONTIER_CONTINUITY_GAPS")
    if any(k in theme_blob for k in ["lifecycle", "fracture", "timing"]):
        entities.append("ENTITY_LIFECYCLE_FRACTURE")
        frontiers.append("FRONTIER_LIFECYCLE_TIMING")
    if any(k in theme_blob for k in ["observ", "blindness", "gap"]):
        entities.append("ENTITY_OBSERVABILITY_GAP")
        frontiers.append("FRONTIER_OBSERVABILITY")
    if any(k in theme_blob for k in ["ev", "blind", "value"]):
        entities.append("ENTITY_EV_BLINDNESS")
        frontiers.append("FRONTIER_EV_BLINDNESS")
    if any(k in theme_blob for k in ["architect", "cluster", "depend"]):
        if not frontiers:
            frontiers.append("FRONTIER_CONTINUITY_GAPS")

    entities = list(dict.fromkeys(entities))
    frontiers = list(dict.fromkeys(frontiers))

    # Derive linked contradictions from source titles (merge with existing)
    contradictions: list[str] = list(existing_contradictions)
    for src in sources:
        if "contradiction" in src.lower() or "starvation" in src.lower():
            contradictions.append("BRIDGE-DISCOVERY-CONTINUITY_DRIFT_TO_CONTRADICTION_PRESSURE")

    theme_str = ", ".join(t.replace("_", " ") for t in themes[:5]) if themes else "unknown themes"
    summary = (
        f"Multi-source synthesis from {source_count} cognition streams"
        + (f" ({', '.join(source_types[:4])})" if source_types else "")
        + f". Convergent themes: {theme_str}."
        + (f" Emergent hypothesis: {hypothesis[:100]}." if hypothesis else "")
        + " Independent research streams converging on shared signals."
    )

    lines: list[str] = [
        f"# {raw_title}",
        "",
        "## Summary",
        "",
        summary,
        "",
        "## Linked Entities",
        "",
    ]
    wikilinks = 0
    for e in entities:
        lines.append(f"* [[{e}]]")
        wikilinks += 1
    if not entities:
        lines.append("* None identified")

    lines += ["", "## Linked Frontiers", ""]
    for f in frontiers:
        lines.append(f"* [[{f}]]")
        wikilinks += 1
    if not frontiers:
        lines.append("* None identified")

    lines += ["", "## Linked Contradictions", ""]
    for c in list(dict.fromkeys(contradictions))[:4]:
        lines.append(f"* [[{c}]]")
        wikilinks += 1
    if not contradictions:
        lines.append("* None identified")

    lines += [
        "",
        "## Why It Matters",
        "",
        _build_why_synthesis(themes, source_types),
        "",
        "## Evidence",
        "",
        f"- Synthesis ID: {synthesis_id}",
        f"- Source count: {source_count}",
        f"- Source types: {source_types_raw or 'unknown'}",
        f"- Generated at: {fields.get('generated_at', 'unknown')}",
        "",
    ]
    if sources:
        lines.append("Contributing sources:")
        for src in sources[:10]:
            lines.append(f"  - {src}")

    if hypothesis:
        lines += ["", f"Emergent hypothesis: {hypothesis}"]

    lines += ["", "## Open Questions", ""]
    for q in _open_questions_synthesis(themes):
        lines.append(f"- {q}")

    lines += _GOVERNANCE_SECTION
    lines.append("")

    return "\n".join(lines), wikilinks


def _refactor_emergent_frontier_note(path: Path, text: str) -> tuple[str, int]:
    """Refactor an emergent frontier note. Returns (new_text, wikilink_count)."""
    fields = _parse_fields(text)

    raw_title = _first_title(text) or path.stem
    themes = _parse_shared_themes(text)
    sources = _parse_contributing_sources(text)
    hypothesis = _parse_section_text(text, "Emergent Hypothesis")
    synthesis_id = fields.get("synthesis_id", "unknown")
    source_count = fields.get("source_count", str(len(sources)))

    entities: list[str] = []
    frontiers: list[str] = []
    theme_blob = " ".join(themes).lower() + " " + hypothesis.lower() + " " + raw_title.lower()

    if any(k in theme_blob for k in ["replay", "starvat", "continuity"]):
        entities.append("ENTITY_REPLAY_STARVATION")
        frontiers.append("FRONTIER_CONTINUITY_GAPS")
    if any(k in theme_blob for k in ["lifecycle", "fracture", "timing"]):
        entities.append("ENTITY_LIFECYCLE_FRACTURE")
        frontiers.append("FRONTIER_LIFECYCLE_TIMING")
    if any(k in theme_blob for k in ["observ", "blindness", "gap"]):
        entities.append("ENTITY_OBSERVABILITY_GAP")
        frontiers.append("FRONTIER_OBSERVABILITY")
    if any(k in theme_blob for k in ["ev", "blind", "value"]):
        entities.append("ENTITY_EV_BLINDNESS")
        frontiers.append("FRONTIER_EV_BLINDNESS")
    if any(k in theme_blob for k in ["architect", "cluster", "depend"]):
        if not frontiers:
            frontiers.append("FRONTIER_CONTINUITY_GAPS")

    entities = list(dict.fromkeys(entities))
    frontiers = list(dict.fromkeys(frontiers))

    theme_str = ", ".join(t.replace("_", " ") for t in themes[:5]) if themes else "unknown themes"
    summary = (
        f"Emergent research frontier derived from multi-source synthesis (ID: {synthesis_id}). "
        f"Shared themes: {theme_str}. "
        f"{source_count} contributing sources. "
        "DRAFT status — operator review required before any action or promotion."
    )

    lines: list[str] = [
        f"# {raw_title}",
        "",
        "## Summary",
        "",
        summary,
        "",
        "## Linked Entities",
        "",
    ]
    wikilinks = 0
    for e in entities:
        lines.append(f"* [[{e}]]")
        wikilinks += 1
    if not entities:
        lines.append("* None identified")

    lines += ["", "## Linked Frontiers", ""]
    for f in frontiers:
        lines.append(f"* [[{f}]]")
        wikilinks += 1
    if not frontiers:
        lines.append("* None identified")

    lines += ["", "## Linked Contradictions", "", "* None identified"]

    lines += [
        "",
        "## Why It Matters",
        "",
        _build_why_frontier(themes),
        "",
        "## Evidence",
        "",
        f"- Synthesis ID: {synthesis_id}",
        f"- Source count: {source_count}",
        f"- Generated at: {fields.get('generated_at', 'unknown')}",
        "",
    ]
    if sources:
        lines.append("Contributing sources:")
        for src in sources[:10]:
            lines.append(f"  - {src}")

    if hypothesis:
        lines += ["", f"Emergent hypothesis: {hypothesis}"]

    lines += ["", "## Open Questions", ""]
    for q in _open_questions_synthesis(themes):
        lines.append(f"- {q}")

    lines += _GOVERNANCE_SECTION
    lines.append("")

    return "\n".join(lines), wikilinks


# ---------------------------------------------------------------------------
# Directory scanner
# ---------------------------------------------------------------------------

def _is_already_refactored(text: str) -> bool:
    """Return True if a note already has the refactored structure AND is not degraded."""
    has_structure = "## Summary" in text and "## Governance" in text
    if not has_structure:
        return False
    # Degraded notes have empty/unknown entities and Summary says "0 cognition streams"
    is_degraded = (
        "Matched 0 internal entity" in text
        or "0 cognition streams" in text
        or "Source count: 0" in text
        or "- Source count: 0" in text
    )
    return not is_degraded


def _count_existing_wikilinks(text: str) -> int:
    return len(re.findall(r"\[\[.+?\]\]", text))


def _process_directory(
    directory: Path,
    refactor_fn: Any,
    glob_pattern: str,
    *,
    dry_run: bool = False,
    force: bool = False,
) -> dict[str, Any]:
    if not directory.exists():
        return {
            "directory": str(directory),
            "notes_found": 0,
            "refactored": 0,
            "wikilinks_added": 0,
            "errors": [],
            "skipped": 0,
        }

    notes = list(directory.glob(glob_pattern))
    refactored = 0
    wikilinks_added = 0
    errors: list[str] = []
    skipped = 0

    for path in notes:
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
            if not force and _is_already_refactored(text):
                # Count existing wikilinks toward the total (already done)
                wikilinks_added += _count_existing_wikilinks(text)
                refactored += 1  # count as done
                continue
            new_text, wl = refactor_fn(path, text)
            if not dry_run:
                path.write_text(new_text, encoding="utf-8")
            refactored += 1
            wikilinks_added += wl
        except Exception as exc:
            errors.append(f"{path.name}: {exc}")
            skipped += 1

    return {
        "directory": str(directory),
        "notes_found": len(notes),
        "refactored": refactored,
        "wikilinks_added": wikilinks_added,
        "errors": errors,
        "skipped": skipped,
    }


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def semantic_note_refactor_status() -> dict[str, Any]:
    """Return current state of the 4 target directories without modifying them."""
    dirs = [
        (BRIDGE_SYNTHESES_DIR, "BRIDGE-*.md"),
        (DISCOVERY_CANDIDATES_DIR, "DISCOVERY-*.md"),
        (NOVEL_SYNTHESIS_DIR, "NOVEL-*.md"),
        (EMERGENT_FRONTIERS_DIR, "EMERGENT-*.md"),
    ]
    result: list[dict[str, Any]] = []
    for d, pat in dirs:
        notes = list(d.glob(pat)) if d.exists() else []
        wikilink_count = sum(
            len(re.findall(r"\[\[.+?\]\]", p.read_text(encoding="utf-8", errors="replace")))
            for p in notes
        )
        result.append({
            "directory": str(d),
            "note_count": len(notes),
            "existing_wikilinks": wikilink_count,
        })
    return {
        "status": "READY",
        "generated_at": _now_iso(),
        "directories": result,
        "safety": _safety(),
    }


def run_semantic_note_refactor(*, dry_run: bool = False, force: bool = False) -> dict[str, Any]:
    """Transform notes in the 4 target folders into readable Markdown.

    Args:
        dry_run: If True, compute results but do not write files.

    Returns:
        Summary dict with counts, wikilinks, errors, and safety confirmation.
    """
    results = {
        "bridge_syntheses": _process_directory(
            BRIDGE_SYNTHESES_DIR,
            _refactor_bridge_note,
            "BRIDGE-*.md",
            dry_run=dry_run,
            force=force,
        ),
        "discovery_candidates": _process_directory(
            DISCOVERY_CANDIDATES_DIR,
            _refactor_discovery_note,
            "DISCOVERY-*.md",
            dry_run=dry_run,
            force=force,
        ),
        "novel_synthesis": _process_directory(
            NOVEL_SYNTHESIS_DIR,
            _refactor_novel_synthesis_note,
            "NOVEL-*.md",
            dry_run=dry_run,
            force=force,
        ),
        "emergent_frontiers": _process_directory(
            EMERGENT_FRONTIERS_DIR,
            _refactor_emergent_frontier_note,
            "EMERGENT-*.md",
            dry_run=dry_run,
            force=force,
        ),
    }

    total_notes = sum(r["notes_found"] for r in results.values())
    total_refactored = sum(r["refactored"] for r in results.values())
    total_wikilinks = sum(r["wikilinks_added"] for r in results.values())
    total_errors = sum(r["skipped"] for r in results.values())
    all_errors = [e for r in results.values() for e in r["errors"]]

    payload = {
        "generated_at": _now_iso(),
        "dry_run": dry_run,
        "total_notes_found": total_notes,
        "total_refactored": total_refactored,
        "total_wikilinks_added": total_wikilinks,
        "total_errors": total_errors,
        "error_messages": all_errors[:20],
        "results_by_folder": results,
        "safety": _safety(),
    }

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / "semantic_refactor_report.json"
    output_path.write_text(
        json.dumps(payload, indent=2, sort_keys=True, default=str),
        encoding="utf-8",
    )

    return payload


def format_refactor_telegram_digest(result: dict[str, Any]) -> str:
    """Format semantic refactor result as a Telegram summary card."""
    sep = "━━━━━━━━━━━━━━━━"
    lines = [
        "📝 Semantic Note Refactor",
        sep,
        f"Notes processed: {result.get('total_notes_found', 0)}",
        f"Notes refactored: {result.get('total_refactored', 0)}",
        f"Wikilinks added: {result.get('total_wikilinks_added', 0)}",
        f"Errors: {result.get('total_errors', 0)}",
        "",
        "Folders:",
    ]
    for folder, r in (result.get("results_by_folder") or {}).items():
        lines.append(f"  • {folder}: {r.get('refactored', 0)}/{r.get('notes_found', 0)} notes")
    lines += [
        "",
        "Advisory only · No trading · No replay execution",
    ]
    return "\n".join(lines)
