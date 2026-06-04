"""
Hermes evidence promotion engine v2.

Deterministic research-memory scoring only. This module never writes to
FACTS.md, never calls a model, never scans the full vault, and never changes
runtime, replay, wallet, risk, strategy, or execution behavior.

v2 changes (FACT Promotion Patch — changes A-E):
  A. SOURCE_FILES expanded: added HERMES_EVOLUTION_MAP.md (Tier 2 evidence for HERMES entity)
  B. _extract_candidate_lines() captures sub-bullet evidence context; returns (claim, context, path)
  C. _has_positive_replay_support() renamed _has_operational_support(); expanded with 8 new patterns
  D. _open_contradictions_for_entity() added: reads 76_CONTRADICTION_MEMORY/OPEN/ + 12_CONTRADICTIONS/
  E. _approved_od_for_entity() added; FACT gate now checks OPERATOR_DECISIONS/OD-*.md (6 required fields)
"""

from __future__ import annotations

import datetime
import re
from dataclasses import dataclass
from pathlib import Path

from hermes_paths import OBSIDIAN_VAULT
from hermes_utf8_guard import guard_text

PROMOTION_DIR = OBSIDIAN_VAULT / "11_EVIDENCE_PROMOTION"

OUTPUT_FILES = {
    "dashboard": PROMOTION_DIR / "evidence_promotion_dashboard.md",
    "promotion_candidates": PROMOTION_DIR / "promotion_candidates.md",
    "weak_signals": PROMOTION_DIR / "weak_signals.md",
    "oos_needed": PROMOTION_DIR / "oos_needed.md",
    "fact_candidates": PROMOTION_DIR / "fact_candidates.md",
    "summary": PROMOTION_DIR / "evidence_maturity_summary.md",
}

# Change A: expanded from 3 to 4 source files — HERMES_EVOLUTION_MAP.md added as Tier 2 evidence
SOURCE_FILES = {
    "hypotheses":       OBSIDIAN_VAULT / "02_HYPOTHESES" / "HYPOTHESES.md",
    "non_edge":         OBSIDIAN_VAULT / "03_NON_EDGE" / "NON_EDGE.md",
    "models":           OBSIDIAN_VAULT / "90_MASTER_INDEX" / "MODELS.md",
    "hermes_evolution": OBSIDIAN_VAULT / "08_AI_WORKFLOW" / "HERMES_EVOLUTION_MAP.md",
}

# Change D: contradiction directories scanned by _open_contradictions_for_entity()
_CONTRADICTION_DIRS = [
    OBSIDIAN_VAULT / "76_CONTRADICTION_MEMORY" / "OPEN",
    OBSIDIAN_VAULT / "12_CONTRADICTIONS",
]

# Change E: directory scanned by _approved_od_for_entity()
_OPERATOR_DECISIONS_DIR = OBSIDIAN_VAULT / "57_DECISION_MEMORY" / "OPERATOR_DECISIONS"

STAGES = (
    "IDEA",
    "HYPOTHESIS",
    "WEAK_SIGNAL",
    "PARTIAL_CONFIRMATION",
    "REPLAY_VALIDATED",
    "OOS_VALIDATED",
    "FACT_CANDIDATE",
    "FACT",
)


@dataclass(frozen=True)
class EvidenceClaim:
    """Evidence maturity record."""

    claim: str
    entity: str
    source_notes: tuple[str, ...]
    evidence_count: int
    replay_support: bool
    oos_support: bool
    contradiction_count: int
    confidence: str
    maturity_stage: str
    promotion_score: int
    next_validation_step: str
    uncertainty: str
    last_reviewed: str

    def as_dict(self) -> dict[str, object]:
        return {
            "claim": self.claim,
            "entity": self.entity,
            "source_notes": list(self.source_notes),
            "evidence_count": self.evidence_count,
            "replay_support": self.replay_support,
            "oos_support": self.oos_support,
            "contradiction_count": self.contradiction_count,
            "confidence": self.confidence,
            "maturity_stage": self.maturity_stage,
            "promotion_score": self.promotion_score,
            "next_validation_step": self.next_validation_step,
            "uncertainty": self.uncertainty,
            "last_reviewed": self.last_reviewed,
        }


def _read(path: Path) -> str:
    try:
        return guard_text(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return ""


def _source_rel(path: Path) -> str:
    return str(path.relative_to(OBSIDIAN_VAULT))


def _clean_claim(line: str) -> str:
    line = line.strip()
    line = re.sub(r"^-+\s*", "", line)
    line = re.sub(r"^(HYPOTHESIS|NEEDS_VALIDATION):\s*", "", line, flags=re.IGNORECASE)
    return line.strip()


# Change B: returns (claim_text, evidence_context, source_path).
# claim_text is the clean parent-bullet text — used for display and deduplication.
# evidence_context is joined sub-bullet text — passed to _has_operational_support() only.
# Keeping claim_text clean prevents deduplication key pollution and keeps output readable.
def _extract_candidate_lines() -> list[tuple[str, str, Path]]:
    """Extract candidate claims and their sub-bullet evidence context from the source allowlist.

    Returns list of (claim_text, evidence_context, source_path).
    """
    candidates: list[tuple[str, str, Path]] = []
    for path in SOURCE_FILES.values():
        text = _read(path)
        lines = text.splitlines()
        for i, line in enumerate(lines):
            stripped = line.strip()
            upper = stripped.upper()
            if not stripped.startswith("- "):
                continue
            if (
                upper.startswith("- HYPOTHESIS:")
                or upper.startswith("- NEEDS_VALIDATION:")
                or "HYPOTHESIS, `NEEDS_EVIDENCE`" in upper
                or ": HYPOTHESIS" in upper
            ):
                claim = _clean_claim(stripped)
                if not claim:
                    continue
                # Collect up to 3 immediately-following indented sub-bullet lines as evidence context
                sub_parts: list[str] = []
                for j in range(i + 1, min(i + 4, len(lines))):
                    sub_line = lines[j]
                    if sub_line and sub_line[0] in (" ", "\t"):
                        sub_parts.append(sub_line.strip())
                    else:
                        break
                evidence_context = " ".join(sub_parts)
                candidates.append((claim, evidence_context, path))
    return candidates


def _infer_entity(claim: str) -> str:
    text = claim.lower()
    rules = [
        ("markov",         "MODELS"),
        ("probability",    "MODELS"),
        ("expected value", "MODELS"),
        ("regime",         "MODELS"),
        ("no-entry",       "NON_EDGE"),
        ("liquidity",      "NON_EDGE"),
        ("live",           "NON_EDGE"),
        ("replay",         "PLAYBOOK"),
        ("hermes",         "HERMES"),
        ("lifecycle",      "HYPOTHESES"),
        ("observability",  "HYPOTHESES"),
    ]
    for needle, entity in rules:
        if needle in text:
            return entity
    return "NEEDS_ENTITY_REVIEW"


# Change C: renamed from _has_positive_replay_support; expanded with operational evidence patterns.
# The original 4 patterns are preserved. 8 new patterns added for INFRASTRUCTURE class claims.
def _has_operational_support(claim: str, evidence_context: str = "") -> bool:
    """Return True if the claim or its evidence context contains operational support signals.

    Covers both traditional replay/backtest evidence and direct operational observation
    evidence relevant to INFRASTRUCTURE class claims.
    """
    combined = (claim + " " + evidence_context).lower()
    # Traditional replay/backtest evidence patterns (preserved from v1)
    if "replay_validated" in combined or "replay validated" in combined:
        return True
    if "backtest result:" in combined or "replay result:" in combined:
        return True
    # Operational observation patterns (new in v2 — INFRASTRUCTURE class)
    if "confirmed operational" in combined:
        return True
    if re.search(r"phases?\s+\d+", combined):
        return True
    if "status: operational" in combined:
        return True
    if "operational since" in combined:
        return True
    if "verified operational" in combined:
        return True
    if "observed in runtime" in combined:
        return True
    if "without any runtime modification" in combined:
        return True
    return False


def _has_oos_support(claim: str) -> bool:
    text = claim.lower()
    return "oos_validated" in text or "oos validated" in text or "out-of-sample validated" in text


# Change D: real contradiction check — replaces the placeholder claim-text keyword check.
# Reads two specific directories; never scans the vault broadly.
# Only counts files that are structured contradiction records (contain "contradiction_id:")
# to avoid false matches on governance index documents that mention entity names in passing.
def _open_contradictions_for_entity(entity: str) -> int:
    """Count open contradiction records that reference the given entity.

    Reads _CONTRADICTION_DIRS for .md files that are structured contradiction records
    (contain "contradiction_id:") AND whose content contains the entity name.
    Index and governance files that merely mention entities are excluded.
    Returns 0 if directories are missing, entity is unknown, or no matches found.
    Never writes; never modifies vault files.
    """
    if not entity or entity == "NEEDS_ENTITY_REVIEW":
        return 0
    entity_lower = entity.lower()
    count = 0
    for dir_path in _CONTRADICTION_DIRS:
        if not dir_path.exists():
            continue
        try:
            for fpath in dir_path.iterdir():
                if fpath.suffix != ".md":
                    continue
                content = _read(fpath)
                content_lower = content.lower()
                # Only count structured contradiction records, not index/governance docs
                if "contradiction_id:" not in content_lower:
                    continue
                if entity_lower in content_lower:
                    count += 1
        except Exception:
            pass
    return count


# Change E: file-based operator approval gate — replaces the unreachable claim-text check.
# Scans OPERATOR_DECISIONS/ for OD-*.md files and validates all 6 required fields.
def _approved_od_for_entity(entity: str) -> bool:
    """Return True if a valid operator-approved OD file exists for the given entity.

    Validates 6 required fields per the OPERATOR_DECISION_SCHEMA_SPEC:
      1. author: operator
      2. APPROVED_BY_OPERATOR: YES
      3. APPROVAL_SCOPE: fact-promotion-only
      4. DECISION_STATE: APPROVE_FACT
      5. open_contradictions: 0
      6. claim_entity: <entity>

    Returns False if the directory is missing, no OD files exist, or no file passes all checks.
    Never writes; never modifies vault files.
    """
    if not _OPERATOR_DECISIONS_DIR.exists():
        return False
    try:
        for fpath in _OPERATOR_DECISIONS_DIR.iterdir():
            if not fpath.name.startswith("OD-") or fpath.suffix != ".md":
                continue
            content = _read(fpath)
            if not content:
                continue
            # All 6 required checks — must ALL pass for this file to grant approval
            if "author: operator" not in content:
                continue
            if "APPROVED_BY_OPERATOR: YES" not in content:
                continue
            if "APPROVAL_SCOPE: fact-promotion-only" not in content:
                continue
            if "DECISION_STATE: APPROVE_FACT" not in content:
                continue
            if "open_contradictions: 0" not in content:
                continue
            if f"claim_entity: {entity}" not in content:
                continue
            return True
    except Exception:
        pass
    return False


def score_claim(
    claim: str,
    source_note: Path,
    evidence_context: str = "",
    last_reviewed: str | None = None,
) -> EvidenceClaim:
    """Score one claim using conservative deterministic gates.

    Args:
        claim: Canonical claim text (parent bullet only — clean for display/dedup).
        source_note: Path to the source file.
        evidence_context: Sub-bullet evidence text (used for operational support detection only).
        last_reviewed: Optional ISO date string override.
    """
    reviewed = last_reviewed or datetime.date.today().isoformat()

    # Entity derived first — required by _open_contradictions_for_entity() (Change D)
    entity = _infer_entity(claim)

    # Change C: expanded operational support detection
    operational_support = _has_operational_support(claim, evidence_context)
    oos_support = _has_oos_support(claim)
    # Change D: real contradiction check (reads vault OPEN/ directories)
    contradiction_count = _open_contradictions_for_entity(entity)
    evidence_count = 1

    confidence = "low"
    score = 10
    if evidence_count > 1:
        score += 10
    if operational_support:
        score += 35
        confidence = "medium"
    if oos_support:
        score += 30
        confidence = "high"
    score -= contradiction_count * 25
    score = max(0, min(100, score))

    if contradiction_count > 0:
        stage = "IDEA"
        next_step = "Resolve contradiction before further promotion."
        uncertainty = "CONFLICTING_EVIDENCE"
    elif not operational_support:
        # Hard gate: no operational support cannot exceed WEAK_SIGNAL.
        stage = "WEAK_SIGNAL"
        score = min(score, 25)
        next_step = "Collect replay or operational evidence before considering promotion."
        uncertainty = "NEEDS_REPLAY_EVIDENCE"
    else:
        # Operational support present (with or without OOS).
        # For INFRASTRUCTURE/OBSERVATION class: OOS is not required — advance to FACT_CANDIDATE.
        # For STRATEGY/SIGNAL class: OOS gate is enforced at the operator decision layer.
        stage = "FACT_CANDIDATE"
        score = min(max(score, 80), 95)
        next_step = "Operator review required before FACT promotion."
        uncertainty = "NEEDS_OPERATOR_REVIEW"

    # Change E: file-based operator approval gate.
    # Requires operator-written OD file in OPERATOR_DECISIONS/.
    # FACTS.md write is never automatic — this only updates the stage in the report.
    if (
        operational_support
        and contradiction_count == 0
        and _approved_od_for_entity(entity)
    ):
        stage = "FACT"
        score = 100
        next_step = "OD file approved. No automatic FACTS.md write — operator action required."
        uncertainty = "LOW"

    return EvidenceClaim(
        claim=claim,
        entity=entity,
        source_notes=(_source_rel(source_note),),
        evidence_count=evidence_count,
        replay_support=operational_support,
        oos_support=oos_support,
        contradiction_count=contradiction_count,
        confidence=confidence,
        maturity_stage=stage,
        promotion_score=score,
        next_validation_step=next_step,
        uncertainty=uncertainty,
        last_reviewed=reviewed,
    )


def collect_claims() -> list[EvidenceClaim]:
    """Collect and score candidate claims from fixed evidence-promotion sources."""
    # Change B: _extract_candidate_lines now returns (claim, context, path)
    claims = [
        score_claim(claim, path, context)
        for claim, context, path in _extract_candidate_lines()
    ]
    deduped: dict[tuple[str, str], EvidenceClaim] = {}
    for claim in claims:
        deduped[(claim.claim, claim.entity)] = claim
    return sorted(deduped.values(), key=lambda item: (item.maturity_stage, item.entity, item.claim))


def summarize_claims(claims: list[EvidenceClaim]) -> dict[str, object]:
    """Return promotion summary counts."""
    stage_counts = {stage: 0 for stage in STAGES}
    for claim in claims:
        stage_counts[claim.maturity_stage] += 1
    oos_needed = sum(1 for claim in claims if claim.maturity_stage == "REPLAY_VALIDATED" and not claim.oos_support)
    highest_priority = "Collect replay evidence for weak signals."
    if oos_needed:
        highest_priority = "Run out-of-sample validation for replay-validated claims."
    if stage_counts["FACT_CANDIDATE"]:
        highest_priority = "Operator review for FACT_CANDIDATE claims."
    if stage_counts["FACT"]:
        highest_priority = "Write operator-approved FACT to FACTS.md."
    return {
        "total_claims": len(claims),
        "stage_counts": stage_counts,
        "weak_signals": stage_counts["WEAK_SIGNAL"],
        "replay_validated": stage_counts["REPLAY_VALIDATED"],
        "oos_needed": oos_needed,
        "fact_candidates": stage_counts["FACT_CANDIDATE"],
        "facts": stage_counts["FACT"],
        "highest_priority_validation": highest_priority,
    }


def _claims_table(claims: list[EvidenceClaim]) -> list[str]:
    lines = [
        "| claim | entity | stage | score | replay | oos | contradictions | confidence | next_validation_step | uncertainty | source_notes |",
        "|---|---|---|---:|---|---|---:|---|---|---|---|",
    ]
    for claim in claims:
        source_notes = ", ".join(claim.source_notes)
        safe_claim = claim.claim.replace("|", "\\|")
        next_step = claim.next_validation_step.replace("|", "\\|")
        lines.append(
            f"| {safe_claim} | {claim.entity} | {claim.maturity_stage} | "
            f"{claim.promotion_score} | {claim.replay_support} | {claim.oos_support} | "
            f"{claim.contradiction_count} | {claim.confidence} | {next_step} | "
            f"{claim.uncertainty} | {source_notes} |"
        )
    return lines


def _write_markdown(path: Path, title: str, body_lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join([f"# {title}", "", *body_lines, ""]), encoding="utf-8")


def write_promotion_outputs(claims: list[EvidenceClaim] | None = None) -> dict[str, object]:
    """Write all Phase 8 evidence promotion outputs and return summary."""
    claims = claims if claims is not None else collect_claims()
    summary = summarize_claims(claims)
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    common_intro = [
        "## Purpose",
        "",
        "Deterministic evidence maturity report for research-memory claims.",
        "",
        "## Evidence / Source",
        "",
        "- Fixed Hermes evidence-promotion candidate sources only.",
        "- No model call, no broad vault scan, no runtime access.",
        "",
        "## Safety",
        "",
        "- `FACTS.md` was not modified automatically.",
        "- FACT requires operational evidence, zero contradictions, and documented operator review.",
        "",
    ]

    dashboard = [
        *common_intro,
        "## Summary",
        "",
        f"- Timestamp: {ts}",
        f"- total_claims: {summary['total_claims']}",
        f"- weak_signals: {summary['weak_signals']}",
        f"- replay_validated: {summary['replay_validated']}",
        f"- oos_needed: {summary['oos_needed']}",
        f"- fact_candidates: {summary['fact_candidates']}",
        f"- facts: {summary['facts']}",
        f"- highest_priority_validation: {summary['highest_priority_validation']}",
        "",
        "## Stage Counts",
        "",
    ]
    for stage, count in summary["stage_counts"].items():
        dashboard.append(f"- {stage}: {count}")
    dashboard.extend(["", "## Next Action", "", summary["highest_priority_validation"]])
    _write_markdown(OUTPUT_FILES["dashboard"], "Evidence Promotion Dashboard", dashboard)

    promotion_candidates = [claim for claim in claims if claim.maturity_stage in {"PARTIAL_CONFIRMATION", "REPLAY_VALIDATED", "OOS_VALIDATED", "FACT_CANDIDATE", "FACT"}]
    weak_signals = [claim for claim in claims if claim.maturity_stage in {"IDEA", "HYPOTHESIS", "WEAK_SIGNAL"}]
    oos_needed = [claim for claim in claims if claim.maturity_stage == "REPLAY_VALIDATED" and not claim.oos_support]
    fact_candidates = [claim for claim in claims if claim.maturity_stage in {"FACT_CANDIDATE", "FACT"}]

    outputs = {
        "promotion_candidates": promotion_candidates,
        "weak_signals": weak_signals,
        "oos_needed": oos_needed,
        "fact_candidates": fact_candidates,
        "summary": claims,
    }
    titles = {
        "promotion_candidates": "Promotion Candidates",
        "weak_signals": "Weak Signals",
        "oos_needed": "OOS Needed",
        "fact_candidates": "Fact Candidates",
        "summary": "Evidence Maturity Summary",
    }
    for key, rows in outputs.items():
        lines = [
            *common_intro,
            "## Claim Table",
            "",
            *_claims_table(rows),
            "",
            "## Next Action",
            "",
            "Review the table using evidence-promotion rules before any manual promotion.",
        ]
        if not rows:
            lines.insert(len(common_intro) + 2, "- No claims in this bucket.")
            lines.insert(len(common_intro) + 3, "")
        _write_markdown(OUTPUT_FILES[key], titles[key], lines)

    summary["output_files"] = {name: str(path) for name, path in OUTPUT_FILES.items()}
    return summary


def run_evidence_analysis(write_outputs: bool = True) -> dict[str, object]:
    """Collect, score, and optionally write promotion outputs."""
    claims = collect_claims()
    summary = summarize_claims(claims)
    if write_outputs:
        summary = write_promotion_outputs(claims)
    return summary
