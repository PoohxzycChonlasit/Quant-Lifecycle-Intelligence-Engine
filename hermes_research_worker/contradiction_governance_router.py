"""Phase 63A: Contradiction-informed governance routing.

Uses unresolved contradiction status as advisory input to governance pressure
and promotion-block hints. No truth promotion, auto-resolution, runtime, replay,
or trading authority.
"""
from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT
from contradiction_graph import build_contradiction_graph
from contradiction_memory import scan_contradictions


ROUTER_REL = "81_CONTRADICTION_GOVERNANCE_ROUTER"
OUTPUT_DIR = HERMES / "outputs" / "contradiction_governance_router"
GRAPH_OUTPUT_DIR = HERMES / "outputs" / "contradiction_graph"
STATUS_FILE = "contradiction_governance_status.json"
ROUTING_FILE = "contradiction_governance_routing.json"

UNRESOLVED_STATES = frozenset({"OPEN", "REVIEWING"})
HIGH_PRESSURE_SEVERITIES = frozenset({"HIGH", "CRITICAL"})

ROUTER_DOCS: dict[str, str] = {
    "ROUTING_POLICY.md": """# Contradiction Governance Routing Policy

Contradiction governance routing uses unresolved contradiction state as an advisory input.

- HIGH and CRITICAL unresolved contradictions increase governance pressure.
- Routing does not resolve contradictions.
- Routing does not promote truth.
- Routing has no runtime, replay, trading, execution, or risk authority.
""",
    "PROMOTION_BLOCK_POLICY.md": """# Promotion Block Policy

Advisory promotion blocks:

- Unresolved EXECUTABILITY contradictions block runtime-promotion recommendations.
- Unresolved GOVERNANCE contradictions block truth-promotion recommendations.
- Resolved contradictions reduce pressure and do not create new blocks.

Blocks are advisory operator guidance only.
""",
}


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _safety() -> dict[str, bool]:
    return {
        "advisory_only": True,
        "truth_promoted": False,
        "auto_resolved": False,
        "runtime_modified": False,
        "runtime_repo_modified": False,
        "replay_modified": False,
        "trading_modified": False,
    }


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False), encoding="utf-8")


def _load_json(path: Path) -> Any:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def ensure_router_docs(vault_dir: Path | None = None) -> list[str]:
    root = (vault_dir or OBSIDIAN_VAULT) / ROUTER_REL
    root.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for name, content in ROUTER_DOCS.items():
        path = root / name
        if not path.exists():
            path.write_text(content.strip() + "\n", encoding="utf-8")
        written.append(str(path))
    return written


def _is_unresolved(record: dict[str, Any]) -> bool:
    return str(record.get("state", "")).upper() in UNRESOLVED_STATES


def _cid(record: dict[str, Any]) -> str:
    return str(record.get("contradiction_id", "")).strip()


def _pressure_label(open_critical_count: int, open_high_count: int, unresolved_count: int) -> str:
    if open_critical_count:
        return "CRITICAL"
    if open_high_count:
        return "HIGH"
    if unresolved_count:
        return "WARNING"
    return "NORMAL"


def _operator_action(runtime_blocked: bool, truth_blocked: bool, pressure: str) -> str:
    actions: list[str] = []
    if runtime_blocked:
        actions.append("keep runtime promotion advisory blocked until EXECUTABILITY contradictions resolve")
    if truth_blocked:
        actions.append("keep truth-promotion advisory blocked until GOVERNANCE contradictions resolve")
    if actions:
        return "Operator review required: " + "; ".join(actions) + "."
    if pressure != "NORMAL":
        return "Review unresolved contradiction pressure before promoting new governance conclusions."
    return "No contradiction governance blocks currently active."


def build_contradiction_governance_status(
    vault_dir: Path | None = None,
    output_dir: Path | None = None,
    graph_output_dir: Path | None = None,
) -> dict[str, Any]:
    vault = vault_dir or OBSIDIAN_VAULT
    out = output_dir or OUTPUT_DIR
    graph_out = graph_output_dir or GRAPH_OUTPUT_DIR
    docs = ensure_router_docs(vault)
    build_contradiction_graph(vault_dir=vault, output_dir=graph_out)

    records = scan_contradictions(vault)
    unresolved = [record for record in records if _is_unresolved(record)]
    resolved = [record for record in records if str(record.get("state", "")).upper() == "RESOLVED"]
    open_high = [
        record for record in unresolved
        if str(record.get("state", "")).upper() == "OPEN" and str(record.get("severity", "")).upper() == "HIGH"
    ]
    open_critical = [
        record for record in unresolved
        if str(record.get("state", "")).upper() == "OPEN" and str(record.get("severity", "")).upper() == "CRITICAL"
    ]
    high_or_critical = [
        record for record in unresolved
        if str(record.get("severity", "")).upper() in HIGH_PRESSURE_SEVERITIES
    ]
    runtime_blockers = [
        _cid(record) for record in unresolved
        if str(record.get("conflict_type", "")).upper() == "EXECUTABILITY"
    ]
    truth_blockers = [
        _cid(record) for record in unresolved
        if str(record.get("conflict_type", "")).upper() == "GOVERNANCE"
    ]
    pressure_delta = (len(open_critical) * 3) + (len(open_high) * 2)
    pressure = _pressure_label(len(open_critical), len(open_high), len(unresolved))
    routing_reasons = []
    if open_critical:
        routing_reasons.append(f"critical_open:{len(open_critical)}")
    if open_high:
        routing_reasons.append(f"high_open:{len(open_high)}")
    if runtime_blockers:
        routing_reasons.append("runtime_promotion_blocked_by_executability")
    if truth_blockers:
        routing_reasons.append("truth_promotion_blocked_by_governance")
    if resolved:
        routing_reasons.append(f"resolved_reduce_pressure:{len(resolved)}")

    generated_at = _now_iso()
    status = {
        "status": "READY",
        "generated_at": generated_at,
        "total_contradictions": len(records),
        "unresolved_count": len(unresolved),
        "resolved_count": len(resolved),
        "open_high_count": len(open_high),
        "open_critical_count": len(open_critical),
        "high_or_critical_unresolved_count": len(high_or_critical),
        "governance_pressure": pressure,
        "pressure_delta": pressure_delta,
        "runtime_promotion_blocked": bool(runtime_blockers),
        "runtime_promotion_blockers": runtime_blockers,
        "truth_promotion_blocked": bool(truth_blockers),
        "truth_promotion_blockers": truth_blockers,
        "operator_action": _operator_action(bool(runtime_blockers), bool(truth_blockers), pressure),
        "routing_reasons": routing_reasons,
        "policy_docs": docs,
        "outputs": {
            "contradiction_governance_status": str(out / STATUS_FILE),
            "contradiction_governance_routing": str(out / ROUTING_FILE),
        },
        "safety": _safety(),
    }
    routing = {
        "status": "READY",
        "generated_at": generated_at,
        "governance_pressure": pressure,
        "pressure_delta": pressure_delta,
        "promotion_blocks": {
            "runtime_promotion": {
                "blocked": bool(runtime_blockers),
                "blockers": runtime_blockers,
                "reason": "unresolved EXECUTABILITY contradiction",
            },
            "truth_promotion": {
                "blocked": bool(truth_blockers),
                "blockers": truth_blockers,
                "reason": "unresolved GOVERNANCE contradiction",
            },
        },
        "operator_action": status["operator_action"],
        "routing_reasons": routing_reasons,
        "safety": _safety(),
    }
    _write_json(out / STATUS_FILE, status)
    _write_json(out / ROUTING_FILE, routing)
    return status


def contradiction_governance_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    path = out / STATUS_FILE
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False}
    data = _load_json(path)
    data["vault_mutated"] = False
    return data


def contradiction_governance_routing_check(output_dir: Path | None = None) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    path = out / ROUTING_FILE
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False}
    data = _load_json(path)
    data["vault_mutated"] = False
    return data


if __name__ == "__main__":
    print(json.dumps(build_contradiction_governance_status(), indent=2))
