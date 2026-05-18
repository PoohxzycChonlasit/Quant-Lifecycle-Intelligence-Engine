"""
Hermes replay evidence mapping v1.

Research mapping only. This module reads fixed weak-signal and queue notes plus
bounded source-project filenames from allowed read-only locations. It does not
run replay jobs, read huge logs, call a model, or modify source-project files.
"""

from __future__ import annotations

import datetime
import re
from dataclasses import dataclass
from pathlib import Path

from hermes_paths import OBSIDIAN_VAULT, SOURCE_PROJECT
from hermes_utf8_guard import guard_text

REPLAY_DIR = OBSIDIAN_VAULT / "04_REPLAY"
OPERATOR_DIR = OBSIDIAN_VAULT / "09_OPERATOR"

INPUT_FILES = {
    "weak_signals": OBSIDIAN_VAULT / "11_EVIDENCE_PROMOTION" / "weak_signals.md",
    "task_queue": OPERATOR_DIR / "RESEARCH_TASK_QUEUE.md",
    "next_actions": OBSIDIAN_VAULT / "00_DASHBOARD" / "NEXT_BEST_RESEARCH_ACTIONS.md",
}

OUTPUT_FILES = {
    "map": REPLAY_DIR / "REPLAY_EVIDENCE_MAP.md",
    "requirements": REPLAY_DIR / "WEAK_SIGNAL_REPLAY_REQUIREMENTS.md",
    "source_index": REPLAY_DIR / "REPLAY_SOURCE_INDEX.md",
    "queue": OPERATOR_DIR / "REPLAY_COLLECTION_QUEUE.md",
}

KEYWORDS = (
    "replay",
    "lifecycle",
    "runtime",
    "session",
    "no_entry",
    "entry",
    "ev",
    "prob",
    "regime",
    "markov",
    "quality",
    "candidate",
    "readiness",
    "admission",
    "timing",
    "cutoff",
    "orderbook",
    "observability",
)


@dataclass(frozen=True)
class WeakSignal:
    """Weak-signal claim parsed from evidence-promotion markdown."""

    signal_id: str
    claim: str
    entity: str
    source_notes: str
    uncertainty: str


@dataclass(frozen=True)
class ReplayMapping:
    """Replay evidence mapping for one weak signal."""

    signal_id: str
    claim: str
    entity: str
    needed_evidence_type: str
    likely_source_folders: tuple[str, ...]
    likely_source_files: tuple[str, ...]
    relevant_report_names: tuple[str, ...]
    relevant_tool_names: tuple[str, ...]
    relevant_test_names: tuple[str, ...]
    missing_evidence: str
    next_safe_command_suggestion: str
    priority: int
    source: str


def _read(path: Path) -> str:
    try:
        return guard_text(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return ""


def _rel(path: Path, root: Path = SOURCE_PROJECT) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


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
                "uncertainty": cells[9],
                "source_notes": cells[10],
            }
        )
    return rows


def load_weak_signals() -> list[WeakSignal]:
    """Load weak signals from the fixed Phase 8 weak-signals note."""
    rows = [row for row in _claim_rows(_read(INPUT_FILES["weak_signals"])) if row["stage"] == "WEAK_SIGNAL"]
    signals = []
    for idx, row in enumerate(rows, 1):
        signals.append(
            WeakSignal(
                signal_id=f"WS-{idx:03d}",
                claim=row["claim"],
                entity=row["entity"],
                source_notes=row["source_notes"],
                uncertainty=row["uncertainty"],
            )
        )
    return signals


def _bounded_files(path: Path, suffixes: tuple[str, ...], recursive: bool = True) -> list[Path]:
    if not path.exists():
        return []
    iterator = path.rglob("*") if recursive else path.glob("*")
    return sorted(
        item
        for item in iterator
        if item.is_file() and item.suffix.lower() in suffixes
    )


def _matching_names(names: list[str], terms: tuple[str, ...], limit: int = 10) -> tuple[str, ...]:
    matches = []
    for term in terms:
        for name in names:
            lower = name.lower()
            if term in lower and name not in matches:
                matches.append(name)
            if len(matches) >= limit:
                return tuple(matches)
    return tuple(matches)


def collect_replay_sources() -> dict[str, object]:
    """Collect allowed source-project filenames and small index surfaces only."""
    docs = [
        _rel(path)
        for path in _bounded_files(SOURCE_PROJECT / "docs", (".md",), recursive=True)
        if any(keyword in _rel(path).lower() for keyword in KEYWORDS)
    ]
    research = [_rel(path) for path in _bounded_files(SOURCE_PROJECT / "research", (".md", ".json", ".py"), recursive=True)]
    runtime_reports = [
        _rel(path)
        for path in _bounded_files(SOURCE_PROJECT / "runtime" / "reports", (".json", ".md", ".txt"), recursive=False)
        if any(keyword in path.name.lower() for keyword in KEYWORDS)
    ]
    tools = [path.name for path in _bounded_files(SOURCE_PROJECT / "tools", (".py",), recursive=False)]
    tests = [path.name for path in _bounded_files(SOURCE_PROJECT / "tests", (".py",), recursive=False)]
    root_indexes = [
        path.name
        for path in _bounded_files(SOURCE_PROJECT, (".md",), recursive=False)
        if path.name.lower().startswith(("readme", "file_index", "current_project_status", "project_rules", "known_issues"))
    ]

    report_families: dict[str, int] = {}
    for name in runtime_reports:
        base = Path(name).name
        family = re.sub(r"(_run_.*|_\d{4}-\d{2}-\d{2}.*|_\d{8}T.*|_\d{4}\.json$)", "", base)
        family = re.sub(r"_2026.*", "", family)
        report_families[family] = report_families.get(family, 0) + 1

    return {
        "docs": docs,
        "research": research,
        "runtime_reports": runtime_reports,
        "tools": tools,
        "tests": tests,
        "root_indexes": root_indexes,
        "report_families": dict(sorted(report_families.items())),
        "source_counts": {
            "docs": len(docs),
            "research": len(research),
            "runtime_reports": len(runtime_reports),
            "tools": len(tools),
            "tests": len(tests),
            "root_indexes": len(root_indexes),
        },
    }


def _terms_for_signal(signal: WeakSignal) -> tuple[str, ...]:
    claim = signal.claim.lower()
    entity = signal.entity.lower()
    terms = []
    if "markov" in claim:
        terms.extend(["markov", "lifecycle_truth", "regime"])
    if "expected value" in claim or "ev_field" in claim:
        terms.extend(["ev_field", "cross_run_ev", "prob"])
    if "probability" in claim:
        terms.extend(["probability", "prob_semantics", "calibration"])
    if "regime" in claim:
        terms.extend(["regime", "lifecycle", "timing"])
    if "no-entry" in claim or "liquidity" in claim:
        terms.extend(["no_entry", "market_readiness", "admission", "liquidity"])
    if "live" in claim:
        terms.extend(["readiness", "live_validation", "preflight", "no_entry"])
    if "module existence" in claim or "tool existing" in claim:
        terms.extend(["replay_analyzer", "test_replay", "research_gap", "operator_summary"])
    if "logs" in claim or "observability" in claim:
        terms.extend(["observability", "quality", "compact_run", "candidate_path"])
    if "lifecycle" in claim or entity == "hypotheses":
        terms.extend(["lifecycle", "session_runtime", "runtime_reports"])
    if "hermes" in claim:
        terms.extend(["research_state", "operator_summary", "compact_run"])
    terms.extend(["replay", "session_runtime", "quant_data_quality"])
    return tuple(dict.fromkeys(terms))


def _evidence_type(signal: WeakSignal) -> str:
    claim = signal.claim.lower()
    if "markov" in claim:
        return "Markov/replay comparison with lifecycle truth linkage"
    if "expected value" in claim or "ev_field" in claim:
        return "EV field coverage replay evidence"
    if "probability" in claim:
        return "Probability calibration replay or report evidence"
    if "regime" in claim:
        return "Regime diagnostics replay evidence"
    if "no-entry" in claim or "liquidity" in claim:
        return "No-entry and admission blocker evidence"
    if "live" in claim:
        return "Readiness/preflight evidence showing live-path limitations"
    if "module existence" in claim:
        return "Evidence separating module presence from validated edge"
    if "replay tool existing" in claim:
        return "Reviewed replay report evidence, not tool existence"
    if "logs" in claim or "observability" in claim:
        return "Runtime report and data-quality evidence"
    if "lifecycle" in claim:
        return "Lifecycle replay/session report evidence"
    return "Replay-backed research evidence with source report linkage"


def _source_folders(signal: WeakSignal) -> tuple[str, ...]:
    claim = signal.claim.lower()
    folders = ["runtime/reports", "docs/research", "docs/research_memory"]
    if "markov" in claim:
        folders.append("research")
    if "no-entry" in claim or "liquidity" in claim or "live" in claim:
        folders.append("tools")
    if "module existence" in claim or "tool existing" in claim:
        folders.extend(["tools", "tests"])
    return tuple(dict.fromkeys(folders))


def _likely_files(signal: WeakSignal, sources: dict[str, object]) -> tuple[str, ...]:
    terms = _terms_for_signal(signal)
    candidates: list[str] = []
    for bucket in ("research", "docs", "root_indexes"):
        for name in sources[bucket]:
            if any(term in name.lower() for term in terms):
                candidates.append(name)
            if len(candidates) >= 8:
                return tuple(candidates)
    return tuple(candidates)


def _tool_names(signal: WeakSignal, sources: dict[str, object]) -> tuple[str, ...]:
    terms = _terms_for_signal(signal)
    return _matching_names(sources["tools"], terms, limit=6)


def _test_names(signal: WeakSignal, sources: dict[str, object]) -> tuple[str, ...]:
    terms = tuple(f"test_{term}" for term in _terms_for_signal(signal)) + _terms_for_signal(signal)
    return _matching_names(sources["tests"], terms, limit=6)


def _report_names(signal: WeakSignal, sources: dict[str, object]) -> tuple[str, ...]:
    return _matching_names(sources["runtime_reports"], _terms_for_signal(signal), limit=8)


def _priority(signal: WeakSignal) -> int:
    claim = signal.claim.lower()
    if "live" in claim or "module existence" in claim or "replay tool existing" in claim:
        return 95
    if "no-entry" in claim or "liquidity" in claim or "observability" in claim:
        return 92
    if "expected value" in claim or "probability" in claim or "regime" in claim:
        return 90
    if "markov" in claim:
        return 88
    return 85


def map_weak_signal(signal: WeakSignal, sources: dict[str, object]) -> ReplayMapping:
    """Map one weak signal to replay evidence requirements."""
    reports = _report_names(signal, sources)
    tools = _tool_names(signal, sources)
    tests = _test_names(signal, sources)
    files = _likely_files(signal, sources)
    missing = "Replay evidence is missing; current claim remains WEAK_SIGNAL and cannot be promoted."
    if not reports:
        missing += " No directly matching runtime report filename was found in the bounded index."
    suggestion = "No command executed. Operator-approved next step: inspect the named offline tool/report and confirm exact replay command before running any job."
    if tools:
        suggestion = f"No command executed. Operator-approved next step: review `{tools[0]}` help/usage and map it to the listed report files before any replay job."
    return ReplayMapping(
        signal_id=signal.signal_id,
        claim=signal.claim,
        entity=signal.entity,
        needed_evidence_type=_evidence_type(signal),
        likely_source_folders=_source_folders(signal),
        likely_source_files=files,
        relevant_report_names=reports,
        relevant_tool_names=tools,
        relevant_test_names=tests,
        missing_evidence=missing,
        next_safe_command_suggestion=suggestion,
        priority=_priority(signal),
        source=signal.source_notes,
    )


def build_replay_evidence_map() -> dict[str, object]:
    """Build deterministic replay evidence mapping for all weak signals."""
    signals = load_weak_signals()
    sources = collect_replay_sources()
    mappings = [map_weak_signal(signal, sources) for signal in signals]
    mappings = sorted(mappings, key=lambda item: (-item.priority, item.signal_id))
    highest = mappings[0] if mappings else None
    missing_count = sum(1 for item in mappings if "missing" in item.missing_evidence.lower())
    queue = [item for item in mappings if item.missing_evidence]
    return {
        "signals": signals,
        "sources": sources,
        "mappings": mappings,
        "queue": queue,
        "weak_signals_mapped": len(mappings),
        "missing_replay_evidence": missing_count,
        "replay_collection_queue_count": len(queue),
        "highest_priority_replay_mapping": highest,
        "replay_sources_found": sources["source_counts"]["runtime_reports"],
        "broad_drive_scan": False,
        "replay_jobs_executed": False,
        "model_called": False,
        "source_project_modified": False,
    }


def _write(path: Path, title: str, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join([f"# {title}", "", *lines, ""]), encoding="utf-8")


def _join(items: tuple[str, ...] | list[str], empty: str = "NEEDS_EVIDENCE") -> str:
    return "<br>".join(items) if items else empty


def _mapping_table(mappings: list[ReplayMapping]) -> list[str]:
    lines = [
        "| signal_id | entity | priority | needed_evidence_type | likely_source_folders | relevant_report_names | relevant_tool_names | relevant_test_names | missing_evidence | next_safe_command_suggestion | source |",
        "|---|---|---:|---|---|---|---|---|---|---|---|",
    ]
    for item in mappings:
        cells = [
            item.signal_id,
            item.entity,
            str(item.priority),
            item.needed_evidence_type,
            _join(item.likely_source_folders),
            _join(item.relevant_report_names),
            _join(item.relevant_tool_names),
            _join(item.relevant_test_names),
            item.missing_evidence,
            item.next_safe_command_suggestion,
            item.source,
        ]
        cells = [cell.replace("|", "\\|") for cell in cells]
        lines.append("| " + " | ".join(cells) + " |")
    return lines


def write_replay_evidence_outputs(result: dict[str, object] | None = None) -> dict[str, object]:
    """Write replay evidence map, requirements, source index, and queue."""
    result = result if result is not None else build_replay_evidence_map()
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    mappings: list[ReplayMapping] = result["mappings"]
    sources: dict[str, object] = result["sources"]
    highest: ReplayMapping | None = result["highest_priority_replay_mapping"]

    common = [
        "## Evidence / Source",
        "",
        "- `11_EVIDENCE_PROMOTION/weak_signals.md`",
        "- `09_OPERATOR/RESEARCH_TASK_QUEUE.md`",
        "- `00_DASHBOARD/NEXT_BEST_RESEARCH_ACTIONS.md`",
        "- Source-project filenames from allowed read-only folders only.",
        "",
        "## Safety Status",
        "",
        "- Source project modified: No.",
        "- Runtime behavior changed: No.",
        "- Replay logic changed: No.",
        "- Replay jobs executed: No.",
        "- Model called: No.",
        "- Broad drive scan: No.",
        "- Huge logs read fully: No.",
        "",
    ]

    map_lines = [
        "## Purpose",
        "",
        "Map weak signals to likely replay evidence sources without running replay jobs.",
        "",
        "## Summary",
        "",
        f"- Generated: {ts}",
        f"- weak_signals_mapped: {result['weak_signals_mapped']}",
        f"- missing_replay_evidence: {result['missing_replay_evidence']}",
        f"- replay_collection_queue_count: {result['replay_collection_queue_count']}",
        f"- highest_priority_replay_mapping: {highest.signal_id if highest else 'NONE'}",
        "",
        "## Replay Evidence Map",
        "",
        *_mapping_table(mappings),
        "",
        *common,
    ]
    _write(OUTPUT_FILES["map"], "Replay Evidence Map", map_lines)

    req_lines = [
        "## Weak Signal Replay Requirements",
        "",
        "Each weak signal remains WEAK_SIGNAL until replay-backed evidence is attached and reviewed.",
        "",
    ]
    for item in mappings:
        req_lines.extend(
            [
                f"## {item.signal_id} - {item.entity}",
                "",
                f"- Claim: {item.claim}",
                f"- Needed evidence type: {item.needed_evidence_type}",
                f"- Missing evidence: {item.missing_evidence}",
                f"- Next safe command suggestion: {item.next_safe_command_suggestion}",
                "",
            ]
        )
    req_lines.extend(common)
    _write(OUTPUT_FILES["requirements"], "Weak Signal Replay Requirements", req_lines)

    source_counts = sources["source_counts"]
    index_lines = [
        "## Source Inventory",
        "",
        f"- docs_matched: {source_counts['docs']}",
        f"- research_files: {source_counts['research']}",
        f"- runtime_report_names: {source_counts['runtime_reports']}",
        f"- tool_names: {source_counts['tools']}",
        f"- test_names: {source_counts['tests']}",
        f"- root_index_files: {source_counts['root_indexes']}",
        "",
        "## Runtime Report Families",
        "",
    ]
    for family, count in sources["report_families"].items():
        index_lines.append(f"- {family}: {count}")
    index_lines.extend(["", "## Tool Names", ""])
    for name in sources["tools"]:
        index_lines.append(f"- {name}")
    index_lines.extend(["", "## Test Names", ""])
    for name in sources["tests"]:
        index_lines.append(f"- {name}")
    index_lines.extend(["", "## Research Files", ""])
    for name in sources["research"]:
        index_lines.append(f"- {name}")
    index_lines.extend(["", *common])
    _write(OUTPUT_FILES["source_index"], "Replay Source Index", index_lines)

    queue_lines = [
        "## Replay Collection Queue",
        "",
        f"- queue_count: {result['replay_collection_queue_count']}",
        f"- highest_priority: {highest.signal_id if highest else 'NONE'}",
        "",
        "## Queue",
        "",
        *_mapping_table(result["queue"]),
        "",
        "## Rule",
        "",
        "This queue is advisory only. It identifies evidence to collect; it does not authorize replay execution.",
        "",
        *common,
    ]
    _write(OUTPUT_FILES["queue"], "Replay Collection Queue", queue_lines)

    result["output_files"] = {name: str(path) for name, path in OUTPUT_FILES.items()}
    return result


def run_replay_evidence_mapping(write_outputs: bool = True) -> dict[str, object]:
    """Build replay evidence mapping and optionally write outputs."""
    result = build_replay_evidence_map()
    if write_outputs:
        result = write_replay_evidence_outputs(result)
    return result
