"""Phase 65C: Executable truth blocker registry.

Persistent advisory registry for executable cognition blockers. This module
does not mutate runtime repositories, run replay, run bots, approve executable
evidence, promote truth, or automatically unblock blockers.
"""
from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT
from executable_approval_gate import build_executable_approval_gate


OUTPUT_DIR = HERMES / "outputs" / "executable_blocker_registry"
BLOCKER_REGISTRY_REL = "88_EXECUTABLE_BLOCKERS"

BLOCKER_STATES = {"ACTIVE", "WATCHING", "RESOLVED", "STALE", "ARCHIVED"}
SEVERITY_ORDER = {"CRITICAL": 4000, "HIGH": 3000, "MEDIUM": 2000, "LOW": 1000}
INITIAL_BLOCKER_IDS = [
    "EXECUTABLE_PNL_BLOCKED",
    "DUST_CLUSTER_77_CLOSES",
    "PATH_JOIN_0_77",
    "MOS_UNKNOWN",
    "RUNTIME_TRUTH_UNKNOWN",
]

BLOCKER_REGISTRY_DOCS: dict[str, str] = {
    "BLOCKER_REGISTRY_POLICY.md": """# Executable Blocker Registry Policy

The executable blocker registry persists executable truth blockers for operator review.

- Advisory only.
- No runtime repository mutation.
- No replay execution.
- No bot execution.
- No executable approval.
- No truth promotion.
- No automatic unblock.
- Operator review is required before any blocker can leave `ACTIVE`.
""",
    "BLOCKER_LIFECYCLE.md": """# Executable Blocker Lifecycle

Allowed states:

- `ACTIVE`: blocker currently prevents executable approval.
- `WATCHING`: blocker remains open while evidence is monitored.
- `RESOLVED`: operator reviewed and explicitly resolved the blocker.
- `STALE`: blocker requires operator refresh before use.
- `ARCHIVED`: blocker retained for lineage only.

No state transition is automatic. This registry records blockers; it does not clear them.
""",
    "UNBLOCK_CRITERIA.md": """# Executable Unblock Criteria

Unblocking requires operator action and source evidence.

- `EXECUTABLE_PNL_BLOCKED`: executable realism/MOS scope is defined and non-`N/A` executable PnL evidence is accepted.
- `DUST_CLUSTER_77_CLOSES`: dust/minimum-size rejection no longer blocks the relevant executable evidence.
- `PATH_JOIN_0_77`: path joins are present and lineage is operator-reviewed.
- `MOS_UNKNOWN`: MOS assumptions and minimum executable scope are defined.
- `RUNTIME_TRUTH_UNKNOWN`: runtime-truth source is accepted without replay or bot execution.

Meeting criteria permits review only. It does not approve execution or promote truth.
""",
}

INITIAL_BLOCKERS: list[dict[str, Any]] = [
    {
        "blocker_id": "EXECUTABLE_PNL_BLOCKED",
        "state": "ACTIVE",
        "severity": "CRITICAL",
        "source": "Phase64 runtime mapping; executable approval gate",
        "why_it_blocks": "executable_pnl remains BLOCKED/N/A, so executable edge cannot be approved.",
        "unblock_condition": "Operator defines MOS/executable realism scope and accepts non-N/A executable_pnl evidence.",
        "operator_action": "Operator must keep executable PnL blocked until scope and evidence are explicitly reviewed.",
    },
    {
        "blocker_id": "DUST_CLUSTER_77_CLOSES",
        "state": "ACTIVE",
        "severity": "HIGH",
        "source": "EXECUTABLE_COGNITION_NOTIFICATIONS.md; executable review queue",
        "why_it_blocks": "dust and minimum-size rejection can make signal evidence non-executable.",
        "unblock_condition": "Operator accepts that dust/minimum-size rejection no longer blocks the evidence window.",
        "operator_action": "Operator must review dust cluster evidence as blocker context only.",
    },
    {
        "blocker_id": "PATH_JOIN_0_77",
        "state": "ACTIVE",
        "severity": "HIGH",
        "source": "EXECUTABLE_OBSERVATORY.md; executable approval gate",
        "why_it_blocks": "0/77 path joins means executable lineage is not established.",
        "unblock_condition": "Operator accepts positive path joins with traceable evidence lineage.",
        "operator_action": "Operator must require path-join lineage before executable approval can be considered.",
    },
    {
        "blocker_id": "MOS_UNKNOWN",
        "state": "ACTIVE",
        "severity": "HIGH",
        "source": "EXECUTABLE_OBSERVATORY.md; MOS_PROGRESS notifications",
        "why_it_blocks": "MOS authority and minimum executable scope remain undefined.",
        "unblock_condition": "Operator defines MOS assumptions, minimum scope, and acceptance boundaries.",
        "operator_action": "Operator must define MOS before executable PnL evidence is reviewed.",
    },
    {
        "blocker_id": "RUNTIME_TRUTH_UNKNOWN",
        "state": "ACTIVE",
        "severity": "HIGH",
        "source": "Phase64 runtime truth requirements; executable approval gate",
        "why_it_blocks": "runtime truth remains unknown, so audit-derived evidence cannot become executable truth.",
        "unblock_condition": "Operator accepts a read-only runtime truth source without replay, bot, or log mutation.",
        "operator_action": "Operator must classify runtime truth before any executable promotion review.",
    },
]


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _safety() -> dict[str, bool]:
    return {
        "advisory_only": True,
        "runtime_mutated": False,
        "runtime_repo_modified": False,
        "replay_executed": False,
        "bot_run": False,
        "truth_promoted": False,
        "executable_approved": False,
        "auto_resolved": False,
        "auto_unblocked": False,
        "operator_required": True,
    }


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


def _load_json(path: Path) -> Any:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def ensure_executable_blocker_docs(vault_dir: Path | None = None) -> list[str]:
    root = (vault_dir or OBSIDIAN_VAULT) / BLOCKER_REGISTRY_REL
    root.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for name, content in BLOCKER_REGISTRY_DOCS.items():
        path = root / name
        if not path.exists():
            path.write_text(content.strip() + "\n", encoding="utf-8")
        written.append(str(path))
    return written


def _sort_blockers(blockers: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(
        blockers,
        key=lambda item: (
            -SEVERITY_ORDER.get(str(item.get("severity", "LOW")).upper(), SEVERITY_ORDER["LOW"]),
            INITIAL_BLOCKER_IDS.index(item["blocker_id"]) if item.get("blocker_id") in INITIAL_BLOCKER_IDS else 999,
            str(item.get("blocker_id", "")),
        ),
    )


def build_executable_blocker_registry(
    vault_dir: Path | None = None,
    queue_output_dir: Path | None = None,
    gate_output_dir: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    out.mkdir(parents=True, exist_ok=True)
    docs = ensure_executable_blocker_docs(vault_dir)
    gate = build_executable_approval_gate(
        vault_dir=vault_dir,
        queue_output_dir=queue_output_dir,
        output_dir=gate_output_dir,
    )

    blockers = _sort_blockers([dict(item) for item in INITIAL_BLOCKERS])
    top_blocker = blockers[0] if blockers else {}
    generated_at = _now_iso()
    counts_by_state = {state: sum(1 for item in blockers if item.get("state") == state) for state in BLOCKER_STATES}

    result = {
        "status": "READY",
        "generated_at": generated_at,
        "blocker_count": len(blockers),
        "active_count": counts_by_state["ACTIVE"],
        "watching_count": counts_by_state["WATCHING"],
        "resolved_count": counts_by_state["RESOLVED"],
        "stale_count": counts_by_state["STALE"],
        "archived_count": counts_by_state["ARCHIVED"],
        "top_blocker": top_blocker,
        "operator_action": (
            "Operator review required; no executable blocker can be cleared without explicit evidence "
            "and no blocker clearance approves execution."
        ),
        "approval_gate_status": gate.get("gate_status", "BLOCKED"),
        "approval_top_blocker": gate.get("top_blocker", {}),
        "blockers": blockers,
        "policy_docs": docs,
        "outputs": {
            "executable_blocker_registry": str(out / "executable_blocker_registry.json"),
            "executable_blocker_status": str(out / "executable_blocker_status.json"),
        },
        "safety": _safety(),
    }
    status = {
        "status": "READY",
        "generated_at": generated_at,
        "blocker_count": result["blocker_count"],
        "active_count": result["active_count"],
        "watching_count": result["watching_count"],
        "resolved_count": result["resolved_count"],
        "stale_count": result["stale_count"],
        "archived_count": result["archived_count"],
        "top_blocker": top_blocker,
        "operator_action": result["operator_action"],
        "approval_gate_status": result["approval_gate_status"],
        "safety": _safety(),
    }
    _write_json(out / "executable_blocker_registry.json", result)
    _write_json(out / "executable_blocker_status.json", status)
    return result


def executable_blocker_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    path = out / "executable_blocker_status.json"
    if not path.exists():
        return {"status": "NOT_RUN", "blocker_count": 0, "vault_mutated": False}
    data = _load_json(path)
    return {
        "status": data.get("status", "READY"),
        "generated_at": data.get("generated_at", ""),
        "blocker_count": data.get("blocker_count", 0),
        "active_count": data.get("active_count", 0),
        "watching_count": data.get("watching_count", 0),
        "resolved_count": data.get("resolved_count", 0),
        "stale_count": data.get("stale_count", 0),
        "archived_count": data.get("archived_count", 0),
        "top_blocker": data.get("top_blocker", {}),
        "operator_action": data.get("operator_action", ""),
        "approval_gate_status": data.get("approval_gate_status", "BLOCKED"),
        "safety": data.get("safety", _safety()),
        "vault_mutated": False,
    }


if __name__ == "__main__":
    print(json.dumps(build_executable_blocker_registry(), indent=2))
