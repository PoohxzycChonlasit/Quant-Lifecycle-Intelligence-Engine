"""
Hermes knowledge layer v1.

This module manages a fixed, conservative set of Obsidian knowledge files.
It does not scan the vault broadly, does not invent facts, and does not write
outside the allowed knowledge files unless a missing file must be recreated from
a conservative template.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from hermes_paths import OBSIDIAN_VAULT, expected_startup_files
from hermes_utf8_guard import guard_text

REQUIRED_SECTIONS = (
    "## Purpose",
    "## Evidence / Source",
    "## Confidence",
    "## Uncertainty",
    "## Related Links",
    "## Next Action",
)

KNOWLEDGE_FILES = {
    "FACTS": OBSIDIAN_VAULT / "01_FACTS" / "FACTS.md",
    "HYPOTHESES": OBSIDIAN_VAULT / "02_HYPOTHESES" / "HYPOTHESES.md",
    "NON_EDGE": OBSIDIAN_VAULT / "03_NON_EDGE" / "NON_EDGE.md",
    "MODELS": OBSIDIAN_VAULT / "90_MASTER_INDEX" / "MODELS.md",
    "PLAYBOOK": OBSIDIAN_VAULT / "90_MASTER_INDEX" / "PLAYBOOK.md",
}


@dataclass(frozen=True)
class KnowledgeValidation:
    """Validation result for one knowledge file."""

    name: str
    path: Path
    exists: bool
    missing_sections: tuple[str, ...]
    warnings: tuple[str, ...]

    @property
    def status(self) -> str:
        if not self.exists:
            return "MISSING"
        if self.missing_sections or self.warnings:
            return "CAUTION"
        return "OK"


def _template(title: str, note_type: str) -> str:
    """Return a conservative replacement template for a missing note."""
    return "\n".join(
        [
            f"# {title}",
            "",
            "## Purpose",
            "",
            f"Conservative Hermes-created {note_type} placeholder.",
            "",
            "## Evidence / Source",
            "",
            "- NEEDS_EVIDENCE",
            "",
            "## Confidence",
            "",
            "Low. This file was recreated because it was missing.",
            "",
            "## Uncertainty",
            "",
            "- NEEDS_EVIDENCE",
            "- Operator review required before promoting any claim.",
            "",
            "## Related Links",
            "",
            "- [[MASTER_QUANT_OS_INDEX]]",
            "- [[QUANT_OS_COMPACT_STATE]]",
            "",
            "## Next Action",
            "",
            "Review this recreated template and add evidence-backed content only.",
            "",
        ]
    )


def ensure_knowledge_files() -> dict[str, str]:
    """
    Ensure the fixed starter knowledge files exist.

    Missing files are recreated only with conservative NEEDS_EVIDENCE templates.
    Existing files are never rewritten by this function.
    """
    results: dict[str, str] = {}
    templates = {
        "FACTS": _template("Facts", "facts"),
        "HYPOTHESES": _template("Hypotheses", "hypotheses"),
        "NON_EDGE": _template("Non-Edge", "non-edge"),
        "MODELS": _template("Models", "models"),
        "PLAYBOOK": _template("Playbook", "playbook"),
    }
    for name, path in KNOWLEDGE_FILES.items():
        if path.exists():
            results[name] = "OK"
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(templates[name], encoding="utf-8")
        results[name] = "RECREATED_TEMPLATE"
    return results


def _read_text(path: Path) -> str:
    try:
        return guard_text(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return ""


def validate_knowledge_files() -> list[KnowledgeValidation]:
    """Validate the fixed knowledge files for required sections and safety cues."""
    validations: list[KnowledgeValidation] = []
    for name, path in KNOWLEDGE_FILES.items():
        if not path.exists():
            validations.append(
                KnowledgeValidation(name, path, False, REQUIRED_SECTIONS, ("file missing",))
            )
            continue
        text = _read_text(path)
        missing = tuple(section for section in REQUIRED_SECTIONS if section not in text)
        warnings: list[str] = []
        upper = text.upper()
        if name == "FACTS" and "HYPOTHESIS:" in upper:
            warnings.append("FACTS contains HYPOTHESIS marker")
        if name == "FACTS" and "NEEDS_EVIDENCE" not in upper and "PROJECT_DISCOVERY_REPORT" not in text:
            warnings.append("FACTS lacks explicit evidence caution or discovery source")
        if name == "HYPOTHESES" and "HYPOTHESIS" not in upper:
            warnings.append("HYPOTHESES lacks HYPOTHESIS marker")
        if name == "NON_EDGE" and "NEEDS_VALIDATION" not in upper and "NEEDS_EVIDENCE" not in upper:
            warnings.append("NON_EDGE lacks validation caution")
        validations.append(KnowledgeValidation(name, path, True, missing, tuple(warnings)))
    return validations


def read_knowledge_summary() -> dict[str, object]:
    """Return a deterministic summary of the fixed knowledge files."""
    validations = validate_knowledge_files()
    counts = {"OK": 0, "CAUTION": 0, "MISSING": 0}
    files: list[dict[str, object]] = []
    for item in validations:
        counts[item.status] += 1
        files.append(
            {
                "name": item.name,
                "path": str(item.path),
                "status": item.status,
                "missing_sections": list(item.missing_sections),
                "warnings": list(item.warnings),
            }
        )
    return {
        "files_checked": len(validations),
        "counts": counts,
        "files": files,
        "rules": [
            "Do not invent facts.",
            "Facts require evidence.",
            "Hypotheses remain hypotheses.",
            "Missing files are recreated only as conservative templates.",
        ],
    }


def update_knowledge_index() -> dict[str, object]:
    """
    Ensure required files exist and return the current knowledge summary.

    The function name is intentionally conservative in v1: it updates only by
    recreating missing required knowledge files from templates, then returns the
    validation summary. It does not rewrite healthy starter notes.
    """
    ensure_results = ensure_knowledge_files()
    summary = read_knowledge_summary()
    summary["ensure_results"] = ensure_results
    return summary


def load_startup_context() -> dict[str, str]:
    """Load the required Hermes startup files, fail-soft and fixed-scope."""
    context: dict[str, str] = {}
    for path in expected_startup_files():
        try:
            context[str(path)] = guard_text(path.read_text(encoding="utf-8", errors="replace"))
        except Exception:
            context[str(path)] = ""
    return context


def query_compact_state(query: str) -> str:
    """Return NEEDS_EVIDENCE; free-form retrieval is deferred to later phases."""
    _ = query
    return "NEEDS_EVIDENCE"


def summarize_discovery_report() -> str:
    """Return a conservative fixed statement about discovery usage."""
    return "Discovery report is the evidence source for Phase 0 structure; claims still require validation."
