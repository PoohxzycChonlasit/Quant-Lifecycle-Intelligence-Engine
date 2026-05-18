"""
Hermes evidence promotion engine v1.

Deterministic research-memory scoring only. This module never writes to
FACTS.md, never calls a model, never scans the full vault, and never changes
runtime, replay, wallet, risk, strategy, or execution behavior.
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

SOURCE_FILES = {
    "hypotheses": OBSIDIAN_VAULT / "02_HYPOTHESES" / "HYPOTHESES.md",
    "non_edge": OBSIDIAN_VAULT / "03_NON_EDGE" / "NON_EDGE.md",
    "models": OBSIDIAN_VAULT / "90_MASTER_INDEX" / "MODELS.md",
}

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


def _extract_candidate_lines() -> list[tuple[str, Path]]:
    """Extract candidate claims from a fixed allowlist only."""
    candidates: list[tuple[str, Path]] = []
    for path in SOURCE_FILES.values():
        text = _read(path)
        for line in text.splitlines():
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
                if claim:
                    candidates.append((claim, path))
    return candidates


def _infer_entity(claim: str) -> str:
    text = claim.lower()
    rules = [
        ("markov", "MODELS"),
        ("probability", "MODELS"),
        ("expected value", "MODELS"),
        ("regime", "MODELS"),
        ("no-entry", "NON_EDGE"),
        ("liquidity", "NON_EDGE"),
        ("live", "NON_EDGE"),
        ("replay", "PLAYBOOK"),
        ("hermes", "HERMES"),
        ("lifecycle", "HYPOTHESES"),
        ("observability", "HYPOTHESES"),
    ]
    for needle, entity in rules:
        if needle in text:
            return entity
    return "NEEDS_ENTITY_REVIEW"


def _has_positive_replay_support(claim: str) -> bool:
    text = claim.lower()
    if "replay_validated" in text or "replay validated" in text:
        return True
    if "backtest result:" in text or "replay result:" in text:
        return True
    return False


def _has_oos_support(claim: str) -> bool:
    text = claim.lower()
    return "oos_validated" in text or "oos validated" in text or "out-of-sample validated" in text


def score_claim(
    claim: str,
    source_note: Path,
    last_reviewed: str | None = None,
) -> EvidenceClaim:
    """Score one claim using conservative deterministic gates."""
    reviewed = last_reviewed or datetime.date.today().isoformat()
    replay_support = _has_positive_replay_support(claim)
    oos_support = _has_oos_support(claim)
    contradiction_count = 1 if "contradiction" in claim.lower() else 0
    evidence_count = 1

    confidence = "low"
    score = 10
    if evidence_count > 1:
        score += 10
    if replay_support:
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
    elif not replay_support:
        # Hard gate: no replay support cannot exceed WEAK_SIGNAL.
        stage = "WEAK_SIGNAL"
        score = min(score, 25)
        next_step = "Collect replay evidence before considering replay validation."
        uncertainty = "NEEDS_REPLAY_EVIDENCE"
    elif replay_support and not oos_support:
        # Hard gate: no OOS support cannot exceed REPLAY_VALIDATED.
        stage = "REPLAY_VALIDATED"
        score = min(score, 70)
        next_step = "Run out-of-sample validation before fact-candidate review."
        uncertainty = "NEEDS_OOS_VALIDATION"
    elif replay_support and oos_support:
        stage = "FACT_CANDIDATE"
        score = min(max(score, 80), 95)
        next_step = "Operator review required before FACT promotion."
        uncertainty = "NEEDS_OPERATOR_REVIEW"
    else:
        stage = "HYPOTHESIS"
        next_step = "Add traceable evidence source."
        uncertainty = "NEEDS_EVIDENCE"

    # FACT is intentionally unreachable without a documented operator-review flag.
    if (
        replay_support
        and oos_support
        and contradiction_count == 0
        and "operator_review: approved" in claim.lower()
        and confidence == "high"
    ):
        stage = "FACT"
        score = 100
        next_step = "No automatic FACTS.md write; operator-approved manual promotion required."
        uncertainty = "LOW"

    return EvidenceClaim(
        claim=claim,
        entity=_infer_entity(claim),
        source_notes=(_source_rel(source_note),),
        evidence_count=evidence_count,
        replay_support=replay_support,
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
    claims = [score_claim(claim, path) for claim, path in _extract_candidate_lines()]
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
        "- FACT requires replay, OOS, low contradiction, high confidence, and documented operator review.",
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
    fact_candidates = [claim for claim in claims if claim.maturity_stage == "FACT_CANDIDATE"]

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
