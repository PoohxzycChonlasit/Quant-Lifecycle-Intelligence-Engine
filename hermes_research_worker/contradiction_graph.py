"""Phase 62C: Contradiction Graph Integration.

Advisory-only graph layer connecting contradiction memory to Decision Memory,
frontiers, quant reasoning, synthesis, and evidence documents.
No truth promotion, no auto-resolution, no runtime, no replay, no trading.
"""
from __future__ import annotations

import datetime
import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT


CONTRADICTION_MEMORY_REL = "76_CONTRADICTION_MEMORY"
CONTRADICTION_GRAPH_REL = "77_CONTRADICTION_GRAPH"
OUTPUT_DIR = HERMES / "outputs" / "contradiction_graph"

CONTRADICTION_GRAPH_DOCS: dict[str, str] = {
    "CONTRADICTION_GRAPH_POLICY.md": """# Contradiction Graph Policy

The contradiction graph connects OPEN contradiction memory to adjacent research governance layers.

- Advisory only.
- No automatic resolution.
- No truth promotion.
- No runtime repo access or mutation.
- No replay, trading, execution, or risk authority.
- OPEN contradictions remain OPEN unless an operator changes them through the contradiction memory workflow.
""",
    "CONTRADICTION_LINK_SCHEMA.md": """# Contradiction Link Schema

Link categories:

- contradiction
- decision_memory
- frontier
- quant_reasoning
- novel_synthesis
- evidence_doc

Each edge stores source contradiction id, target, target_type, and evidence_origin.
""",
    "CONTRADICTION_REVIEW_POLICY.md": """# Contradiction Review Policy

1. Use graph links to find context.
2. Review evidence manually.
3. Do not promote either side of a contradiction as true from graph linkage.
4. Do not auto-resolve contradictions from linked decisions, frontiers, reasoning chains, or synthesis notes.
5. Keep runtime, replay, and trading systems untouched.
""",
}


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _safety() -> dict[str, bool]:
    return {
        "advisory_only": True,
        "truth_promoted": False,
        "auto_resolved": False,
        "open_contradictions_preserved": True,
        "runtime_modified": False,
        "runtime_repo_modified": False,
        "replay_modified": False,
        "trading_modified": False,
        "protected_runtime_repo_scanned": False,
    }


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str), encoding="utf-8")


def _load_json(path: Path) -> Any:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def ensure_contradiction_graph_docs(vault_dir: Path | None = None) -> list[str]:
    root = (vault_dir or OBSIDIAN_VAULT) / CONTRADICTION_GRAPH_REL
    root.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for name, content in CONTRADICTION_GRAPH_DOCS.items():
        path = root / name
        if not path.exists():
            path.write_text(content.strip() + "\n", encoding="utf-8")
        written.append(str(path))
    return written


def _normalize_target(target: str) -> str:
    text = str(target).strip().strip("[]")
    text = text.split("|", 1)[0].split("#", 1)[0].strip()
    return text.replace("\\", "/")


def classify_target(target: str) -> str:
    normalized = _normalize_target(target)
    upper = normalized.upper()
    stem = Path(normalized).stem.upper()
    if "57_DECISION_MEMORY" in upper or "DECISION_MEMORY" in upper or stem.startswith("DM-"):
        return "decision_memory"
    if "18_COGNITION_PROPOSALS" in upper or stem.startswith("GEN-") or upper.startswith("GEN-"):
        return "evidence_doc"
    if "53_EMERGENT_FRONTIERS" in upper or "53_GRAPH_INTELLIGENCE" in upper:
        return "frontier"
    if "FRONTIER_" in upper or stem.startswith("FRONTIER_") or stem.startswith("EMERGENT-"):
        return "frontier"
    if "56_QUANT_REASONING" in upper or stem.startswith("QR-") or upper.startswith("QR-"):
        return "quant_reasoning"
    if "52_NOVEL_SYNTHESIS" in upper or stem.startswith("NOVEL-") or "NOVEL_SYNTHESIS" in upper:
        return "novel_synthesis"
    if normalized.lower().endswith(".md") or "/" in normalized:
        return "evidence_doc"
    return "unclassified"


def _extract_wikilinks(text: str) -> list[str]:
    return re.findall(r"\[\[([^\[\]|#]+?)(?:[|#][^\]]+)?\]\]", text)


def _parse_fields(text: str) -> dict[str, Any]:
    data: dict[str, Any] = {}
    for line in text.splitlines():
        if ": " not in line:
            continue
        key, value = line.split(": ", 1)
        if key in {
            "contradiction_id", "claim_a", "claim_b", "source_a", "source_b",
            "conflict_type", "severity", "state", "operator_review_required",
            "created_at", "updated_at",
        }:
            data[key] = value.strip()
    if "operator_review_required" in data:
        data["operator_review_required"] = str(data["operator_review_required"]).lower() == "true"
    return data


def _split_source_targets(source_value: str) -> list[str]:
    if not source_value:
        return []
    parts = re.split(r"[;\n]+", source_value)
    targets: list[str] = []
    for part in parts:
        cleaned = part.strip().strip("- ").strip()
        if cleaned:
            targets.append(cleaned)
    return targets


def _resolve_vault_path(target: str, vault_dir: Path) -> Path | None:
    normalized = _normalize_target(target)
    if not normalized.lower().endswith(".md"):
        return None
    prefixes = ("obsidian_quant_research_os/", "QUANT_RESEARCH_OS/")
    rel = normalized
    for prefix in prefixes:
        if rel.startswith(prefix):
            rel = rel[len(prefix):]
            break
    path = vault_dir / rel
    return path if path.exists() else None


def _targets_from_source_docs(targets: list[str], vault_dir: Path) -> list[str]:
    discovered: list[str] = []
    for target in targets:
        path = _resolve_vault_path(target, vault_dir)
        if not path:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        discovered.extend(_extract_wikilinks(text))
    return discovered


def _scan_contradiction_notes(vault_dir: Path) -> list[dict[str, Any]]:
    root = vault_dir / CONTRADICTION_MEMORY_REL
    if not root.exists():
        return []
    records: list[dict[str, Any]] = []
    for path in sorted(root.rglob("CM-*.md")):
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        record = _parse_fields(text)
        record["path"] = str(path)
        record["_text"] = text
        records.append(record)
    return records


def _append_target(index: dict[str, set[str]], target_type: str, target: str) -> None:
    if target_type == "unclassified":
        return
    index[target_type].add(_normalize_target(target))


def _build_node(record: dict[str, Any], vault_dir: Path) -> tuple[dict[str, Any], list[dict[str, str]]]:
    cid = record.get("contradiction_id", "")
    source_targets = _split_source_targets(record.get("source_a", "")) + _split_source_targets(record.get("source_b", ""))
    all_targets = source_targets + _extract_wikilinks(record.get("_text", ""))
    all_targets += _targets_from_source_docs(source_targets, vault_dir)

    typed: dict[str, set[str]] = defaultdict(set)
    links: list[dict[str, str]] = []
    seen_edges: set[tuple[str, str, str]] = set()

    for target in all_targets:
        target_type = classify_target(target)
        normalized = _normalize_target(target)
        if target_type == "unclassified":
            continue
        edge_key = (cid, target_type, normalized)
        if edge_key in seen_edges:
            continue
        seen_edges.add(edge_key)
        _append_target(typed, target_type, normalized)
        links.append({
            "source_contradiction_id": cid,
            "target": normalized,
            "target_type": target_type,
            "evidence_origin": "source_or_wikilink",
            "authority": "advisory_only",
        })

    node = {
        "contradiction_id": cid,
        "state": record.get("state", "OPEN"),
        "severity": record.get("severity", ""),
        "conflict_type": record.get("conflict_type", ""),
        "claim_a": record.get("claim_a", ""),
        "claim_b": record.get("claim_b", ""),
        "note_path": record.get("path", ""),
        "decision_memory_links": sorted(typed.get("decision_memory", set())),
        "frontier_links": sorted(typed.get("frontier", set())),
        "quant_reasoning_links": sorted(typed.get("quant_reasoning", set())),
        "novel_synthesis_links": sorted(typed.get("novel_synthesis", set())),
        "evidence_doc_links": sorted(typed.get("evidence_doc", set())),
    }
    node["total_links"] = sum(len(node[key]) for key in (
        "decision_memory_links", "frontier_links", "quant_reasoning_links",
        "novel_synthesis_links", "evidence_doc_links",
    ))
    return node, links


def _build_link_index(nodes: list[dict[str, Any]], links: list[dict[str, str]]) -> dict[str, Any]:
    by_type: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    for link in links:
        by_type[link["target_type"]][link["target"]].append(link["source_contradiction_id"])
    return {
        "status": "READY",
        "generated_at": _now_iso(),
        "total_links": len(links),
        "decision_link_count": len(by_type.get("decision_memory", {})),
        "frontier_link_count": len(by_type.get("frontier", {})),
        "quant_reasoning_link_count": len(by_type.get("quant_reasoning", {})),
        "novel_synthesis_link_count": len(by_type.get("novel_synthesis", {})),
        "evidence_doc_link_count": len(by_type.get("evidence_doc", {})),
        "orphans": [n["contradiction_id"] for n in nodes if n.get("total_links", 0) == 0],
        "links": links,
        "by_type": {
            kind: {target: sorted(ids) for target, ids in sorted(targets.items())}
            for kind, targets in sorted(by_type.items())
        },
        "safety": _safety(),
    }


def build_contradiction_graph(
    vault_dir: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    vault = vault_dir or OBSIDIAN_VAULT
    out = output_dir or OUTPUT_DIR
    out.mkdir(parents=True, exist_ok=True)
    docs = ensure_contradiction_graph_docs(vault)
    records = _scan_contradiction_notes(vault)

    nodes: list[dict[str, Any]] = []
    links: list[dict[str, str]] = []
    state_counts: dict[str, int] = defaultdict(int)
    severity_counts: dict[str, int] = defaultdict(int)
    for record in records:
        node, node_links = _build_node(record, vault)
        nodes.append(node)
        links.extend(node_links)
        state_counts[node.get("state", "OPEN")] += 1
        severity_counts[node.get("severity", "")] += 1

    link_index = _build_link_index(nodes, links)
    graph = {
        "status": "READY",
        "generated_at": _now_iso(),
        "contradiction_count": len(nodes),
        "open_count": state_counts.get("OPEN", 0),
        "orphan_count": len(link_index["orphans"]),
        "state_counts": dict(state_counts),
        "severity_counts": dict(severity_counts),
        "nodes": nodes,
        "edges": links,
        "policy_docs": docs,
        "safety": _safety(),
    }
    status = {
        "status": "READY",
        "generated_at": graph["generated_at"],
        "contradiction_count": len(nodes),
        "open_count": graph["open_count"],
        "orphan_count": graph["orphan_count"],
        "total_link_count": len(links),
        "decision_link_count": link_index["decision_link_count"],
        "frontier_link_count": link_index["frontier_link_count"],
        "quant_reasoning_link_count": link_index["quant_reasoning_link_count"],
        "novel_synthesis_link_count": link_index["novel_synthesis_link_count"],
        "evidence_doc_link_count": link_index["evidence_doc_link_count"],
        "outputs": {
            "contradiction_graph": str(out / "contradiction_graph.json"),
            "contradiction_links": str(out / "contradiction_links.json"),
            "contradiction_graph_status": str(out / "contradiction_graph_status.json"),
        },
        "safety": _safety(),
    }
    _write_json(out / "contradiction_graph.json", graph)
    _write_json(out / "contradiction_links.json", link_index)
    _write_json(out / "contradiction_graph_status.json", status)
    return status


def contradiction_graph_status(output_dir: Path | None = None) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    path = out / "contradiction_graph_status.json"
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False}
    data = _load_json(path)
    data["vault_mutated"] = False
    return data


def contradiction_links_check(output_dir: Path | None = None) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    path = out / "contradiction_links.json"
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False}
    data = _load_json(path)
    return {
        "status": data.get("status", "READY"),
        "total_links": data.get("total_links", 0),
        "decision_link_count": data.get("decision_link_count", 0),
        "frontier_link_count": data.get("frontier_link_count", 0),
        "quant_reasoning_link_count": data.get("quant_reasoning_link_count", 0),
        "novel_synthesis_link_count": data.get("novel_synthesis_link_count", 0),
        "evidence_doc_link_count": data.get("evidence_doc_link_count", 0),
        "orphans": data.get("orphans", []),
        "generated_at": data.get("generated_at", ""),
        "vault_mutated": False,
    }


def contradiction_summary_graph_check(output_dir: Path | None = None) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    status_path = out / "contradiction_graph_status.json"
    if not status_path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False}
    status = _load_json(status_path)
    return {
        "status": status.get("status", "READY"),
        "contradiction_count": status.get("contradiction_count", 0),
        "open_count": status.get("open_count", 0),
        "orphan_count": status.get("orphan_count", 0),
        "total_link_count": status.get("total_link_count", 0),
        "decision_link_count": status.get("decision_link_count", 0),
        "frontier_link_count": status.get("frontier_link_count", 0),
        "quant_reasoning_link_count": status.get("quant_reasoning_link_count", 0),
        "novel_synthesis_link_count": status.get("novel_synthesis_link_count", 0),
        "evidence_doc_link_count": status.get("evidence_doc_link_count", 0),
        "safety": status.get("safety", _safety()),
        "generated_at": status.get("generated_at", ""),
        "vault_mutated": False,
    }


if __name__ == "__main__":
    print(json.dumps(build_contradiction_graph(), indent=2))
