"""
Hermes research state engine v1.

Derived dashboard state only. This module reads fixed Hermes/Obsidian summary
files and writes dashboard notes. It does not scan the vault broadly, call a
model, modify runtime files, or promote claims to facts.
"""

from __future__ import annotations

import datetime
import re
from pathlib import Path

from hermes_paths import OBSIDIAN_VAULT
from hermes_utf8_guard import guard_text

DASHBOARD = OBSIDIAN_VAULT / "00_DASHBOARD"

INPUT_FILES = {
    "compact_state": OBSIDIAN_VAULT / "90_MASTER_INDEX" / "QUANT_OS_COMPACT_STATE.md",
    "evidence_summary": OBSIDIAN_VAULT / "11_EVIDENCE_PROMOTION" / "evidence_maturity_summary.md",
    "evidence_dashboard": OBSIDIAN_VAULT / "11_EVIDENCE_PROMOTION" / "evidence_promotion_dashboard.md",
    "weak_signals": OBSIDIAN_VAULT / "11_EVIDENCE_PROMOTION" / "weak_signals.md",
    "semantic_registry": OBSIDIAN_VAULT / "90_MASTER_INDEX" / "SEMANTIC_ENTITY_REGISTRY.md",
    "semantic_health": DASHBOARD / "SEMANTIC_LINK_HEALTH.md",
    "memory_health": DASHBOARD / "MEMORY_HEALTH.md",
    "facts": OBSIDIAN_VAULT / "01_FACTS" / "FACTS.md",
    "non_edge": OBSIDIAN_VAULT / "03_NON_EDGE" / "NON_EDGE.md",
}

OUTPUT_FILES = {
    "research_state": DASHBOARD / "RESEARCH_STATE.md",
    "active_blockers": DASHBOARD / "ACTIVE_BLOCKERS.md",
    "next_actions": DASHBOARD / "NEXT_BEST_RESEARCH_ACTIONS.md",
    "maturity": DASHBOARD / "RESEARCH_MATURITY.md",
}


def _read(path: Path) -> str:
    try:
        return guard_text(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return ""


def _metric(text: str, name: str, default: int = 0) -> int:
    patterns = [
        rf"- \*\*{re.escape(name)}\*\*: ([0-9]+)",
        rf"- {re.escape(name)}: ([0-9]+)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return int(match.group(1))
    return default


def _float_metric(text: str, name: str, default: float = 0.0) -> float:
    patterns = [
        rf"- \*\*{re.escape(name)}\*\*: ([0-9.]+)",
        rf"- {re.escape(name)}: ([0-9.]+)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return float(match.group(1))
    return default


def _priority(text: str) -> str:
    match = re.search(r"- \*\*highest_priority_validation\*\*: (.+)", text)
    if match:
        return match.group(1).strip()
    match = re.search(r"- highest_priority_validation: (.+)", text)
    if match:
        return match.group(1).strip()
    return "Review missing evidence and collect replay support."


def _claim_rows(markdown: str) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for line in markdown.splitlines():
        if not line.startswith("| ") or line.startswith("| claim ") or line.startswith("|---"):
            continue
        cells = [cell.strip().replace("\\|", "|") for cell in line.strip("|").split("|")]
        if len(cells) < 11:
            continue
        rows.append(
            {
                "claim": cells[0],
                "entity": cells[1],
                "stage": cells[2],
                "score": cells[3],
                "replay": cells[4],
                "oos": cells[5],
                "contradictions": cells[6],
                "confidence": cells[7],
                "next_validation_step": cells[8],
                "uncertainty": cells[9],
                "source_notes": cells[10],
            }
        )
    return rows


def collect_research_state_inputs() -> dict[str, object]:
    """Read fixed input files and parse deterministic summary metrics."""
    texts = {name: _read(path) for name, path in INPUT_FILES.items()}
    missing_inputs = [name for name, path in INPUT_FILES.items() if not path.exists() or not texts[name]]
    compact = texts["compact_state"]
    evidence = texts["evidence_dashboard"]
    semantic = texts["semantic_health"]
    memory = texts["memory_health"]
    claims = _claim_rows(texts["evidence_summary"])

    data = {
        "texts": texts,
        "missing_inputs": missing_inputs,
        "claims": claims,
        "fact_count": _metric(compact, "facts", _metric(evidence, "facts")),
        "fact_candidate_count": _metric(compact, "fact_candidates", _metric(evidence, "fact_candidates")),
        "replay_validated_count": _metric(compact, "replay_validated", _metric(evidence, "replay_validated")),
        "weak_signal_count": _metric(compact, "weak_signals", _metric(evidence, "weak_signals")),
        "oos_needed_count": _metric(compact, "oos_needed", _metric(evidence, "oos_needed")),
        "orphan_count": _metric(semantic, "orphan_notes"),
        "contradiction_count": sum(int(row.get("contradictions", "0") or 0) for row in claims),
        "evidence_coverage": _float_metric(semantic, "coverage_ratio"),
        "memory_missing": _metric(memory, "Missing"),
        "memory_caution": _metric(memory, "Caution"),
        "highest_priority_validation": _priority(compact),
    }
    return data


def research_phase(data: dict[str, object]) -> str:
    """Return current research phase label."""
    if data["fact_count"]:
        return "fact-review"
    if data["fact_candidate_count"]:
        return "operator fact-candidate review"
    if data["replay_validated_count"]:
        return "oos validation needed"
    if data["weak_signal_count"]:
        return "weak-signal replay collection"
    return "foundation setup"


def maturity_score(data: dict[str, object]) -> int:
    """Compute deterministic 0-100 research maturity score."""
    score = 10
    score += int(data["fact_count"]) * 20
    score += int(data["fact_candidate_count"]) * 12
    score += int(data["replay_validated_count"]) * 8
    score += int(float(data["evidence_coverage"]) * 20)
    score -= min(int(data["weak_signal_count"]), 20)
    score -= int(data["orphan_count"]) * 3
    score -= len(data["missing_inputs"]) * 5
    score -= int(data["contradiction_count"]) * 5
    score -= int(data["oos_needed_count"]) * 2
    score -= int(data["memory_missing"]) * 3
    score -= int(data["memory_caution"])
    return max(0, min(100, score))


def active_blockers(data: dict[str, object]) -> list[str]:
    """Return current active blockers."""
    blockers: list[str] = []
    if int(data["fact_count"]) == 0:
        blockers.append("FACT=0: no claim can be treated as fact.")
    if int(data["weak_signal_count"]) > 0:
        blockers.append("Weak signals need replay evidence before promotion.")
    if int(data["replay_validated_count"]) == 0:
        blockers.append("No replay-validated claims available.")
    if int(data["fact_candidate_count"]) == 0:
        blockers.append("No fact candidates ready for operator review.")
    if data["missing_inputs"]:
        blockers.append("Missing input files: " + ", ".join(data["missing_inputs"]))
    if int(data["contradiction_count"]) > 0:
        blockers.append("Contradictions require resolution before promotion.")
    if int(data["memory_missing"]) > 0 or int(data["memory_caution"]) > 0:
        blockers.append("Memory health has missing or caution rows.")
    return blockers


def dead_non_edge_paths(data: dict[str, object]) -> list[str]:
    """Return non-edge/dead-path cautions from the fixed non-edge note."""
    text = str(data["texts"].get("non_edge", ""))
    rows = []
    for line in text.splitlines():
        if line.strip().startswith("- NEEDS_VALIDATION:"):
            rows.append(line.strip("- ").strip())
    return rows


def next_best_actions(data: dict[str, object]) -> list[str]:
    """Rank next actions by evidence value and safety relevance."""
    actions: list[str] = []
    if int(data["weak_signal_count"]) > 0:
        actions.append("Collect replay evidence for the 13 weak signals before any promotion.")
    if int(data["replay_validated_count"]) == 0:
        actions.append("Run bounded replay analysis on the highest-value weak signals; keep outputs research-only.")
    if int(data["fact_candidate_count"]) == 0:
        actions.append("Do not edit FACTS.md; wait for replay/OOS evidence and operator review.")
    if int(data["oos_needed_count"]) > 0:
        actions.append("Run OOS validation for replay-validated claims.")
    if float(data["evidence_coverage"]) < 1.0:
        actions.append("Review semantic coverage gaps without broad vault scans.")
    actions.append("Preserve uncertainty labels in all downstream reports.")
    return actions


def build_state() -> dict[str, object]:
    """Build complete derived research state."""
    data = collect_research_state_inputs()
    data["phase"] = research_phase(data)
    data["maturity_score"] = maturity_score(data)
    data["active_blockers"] = active_blockers(data)
    data["dead_non_edge_paths"] = dead_non_edge_paths(data)
    data["next_best_actions"] = next_best_actions(data)
    return data


def _write(path: Path, title: str, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join([f"# {title}", "", *lines, ""]), encoding="utf-8")


def write_research_state_outputs(state: dict[str, object] | None = None) -> dict[str, object]:
    """Write all research-state dashboard outputs."""
    state = state if state is not None else build_state()
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    claims = state["claims"]
    weak_claims = [row for row in claims if row["stage"] == "WEAK_SIGNAL"]
    strongest = [row for row in claims if row["stage"] in {"FACT", "FACT_CANDIDATE", "OOS_VALIDATED", "REPLAY_VALIDATED"}]
    if not strongest:
        strongest = weak_claims[:5]

    common = [
        "## Evidence / Source",
        "",
        "- Evidence Promotion reports.",
        "- Semantic entity registry and semantic health.",
        "- Knowledge files and memory health.",
        "- Compact state.",
        "",
        "## Safety Status",
        "",
        "- Runtime behavior changed: No.",
        "- Live behavior changed: No.",
        "- Model called: No.",
        "- Broad vault scan: No.",
        "- FACT=0 is stated clearly when no facts exist.",
        "",
    ]

    research_state_lines = [
        "## Current Research Phase",
        "",
        f"- {state['phase']}",
        "",
        "## Evidence Maturity Status",
        "",
        f"- FACT: {state['fact_count']}",
        f"- FACT_CANDIDATE: {state['fact_candidate_count']}",
        f"- REPLAY_VALIDATED: {state['replay_validated_count']}",
        f"- WEAK_SIGNAL: {state['weak_signal_count']}",
        f"- OOS needed: {state['oos_needed_count']}",
        "",
        "## Strongest Current Claims",
        "",
    ]
    for row in strongest:
        research_state_lines.append(f"- {row['stage']}: {row['claim']}")
    research_state_lines.extend(
        [
            "",
            "## Weak Signals",
            "",
            f"- Count: {len(weak_claims)}",
            "",
            "## Claims Needing Replay",
            "",
        ]
    )
    for row in weak_claims:
        research_state_lines.append(f"- {row['claim']}")
    research_state_lines.extend(
        [
            "",
            "## Claims Needing OOS",
            "",
            f"- Count: {state['oos_needed_count']}",
            "",
            "## Active Blockers",
            "",
        ]
    )
    for blocker in state["active_blockers"]:
        research_state_lines.append(f"- {blocker}")
    research_state_lines.extend(["", "## Dead/Non-Edge Paths", ""])
    for item in state["dead_non_edge_paths"]:
        research_state_lines.append(f"- {item}")
    research_state_lines.extend(
        [
            "",
            "## Research Maturity Score",
            "",
            f"- {state['maturity_score']}/100",
            "",
            "## Next Best Research Actions",
            "",
        ]
    )
    for idx, action in enumerate(state["next_best_actions"], 1):
        research_state_lines.append(f"{idx}. {action}")
    research_state_lines.extend(["", *common, "## Generated", "", f"- {ts}"])
    _write(OUTPUT_FILES["research_state"], "Research State", research_state_lines)

    blocker_lines = ["## Active Blockers", ""]
    for blocker in state["active_blockers"]:
        blocker_lines.append(f"- {blocker}")
    blocker_lines.extend(["", *common])
    _write(OUTPUT_FILES["active_blockers"], "Active Blockers", blocker_lines)

    action_lines = ["## Next Best Research Actions", ""]
    for idx, action in enumerate(state["next_best_actions"], 1):
        action_lines.append(f"{idx}. {action}")
    action_lines.extend(["", "## Ranking Basis", "", "- Evidence value.", "- Safety relevance.", "- Promotion gate dependency.", "", *common])
    _write(OUTPUT_FILES["next_actions"], "Next Best Research Actions", action_lines)

    maturity_lines = [
        "## Research Maturity Score",
        "",
        f"- Score: {state['maturity_score']}/100",
        "",
        "## Scoring Inputs",
        "",
        f"- fact_count: {state['fact_count']}",
        f"- fact_candidate_count: {state['fact_candidate_count']}",
        f"- replay_validated_count: {state['replay_validated_count']}",
        f"- weak_signal_count: {state['weak_signal_count']}",
        f"- orphan_count: {state['orphan_count']}",
        f"- missing_input_count: {len(state['missing_inputs'])}",
        f"- contradiction_count: {state['contradiction_count']}",
        f"- oos_needed_count: {state['oos_needed_count']}",
        f"- evidence_coverage: {state['evidence_coverage']}",
        "",
        "## Interpretation",
        "",
        "Low maturity is expected while FACT=0 and all candidate claims remain weak signals.",
        "",
        *common,
    ]
    _write(OUTPUT_FILES["maturity"], "Research Maturity", maturity_lines)

    state["output_files"] = {name: str(path) for name, path in OUTPUT_FILES.items()}
    return state


def run_research_state(write_outputs: bool = True) -> dict[str, object]:
    """Build derived research state and optionally write dashboards."""
    state = build_state()
    if write_outputs:
        state = write_research_state_outputs(state)
    return state
