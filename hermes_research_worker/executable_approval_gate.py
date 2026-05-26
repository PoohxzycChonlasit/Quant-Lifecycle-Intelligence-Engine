"""Phase 65B: Executable cognition approval gate.

Advisory-only approval gate for executable cognition queue items. The gate
does not approve execution; it only classifies whether items are blocked,
need evidence, or are approved for operator review.
"""
from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT
from executable_review_queue import build_executable_review_queue


OUTPUT_DIR = HERMES / "outputs" / "executable_approval_gate"
REVIEW_QUEUE_REL = "87_EXECUTABLE_APPROVAL_GATE"

APPROVAL_GATE_DOCS: dict[str, str] = {
    "APPROVAL_GATE_POLICY.md": """# Executable Approval Gate Policy

The executable approval gate classifies executable cognition queue items for operator review.

- Advisory only.
- No runtime mutation.
- No replay execution.
- No bot execution.
- No executable approval.
- No truth promotion.
- No automatic resolution.
- Operator review is required.
""",
    "EXECUTABLE_APPROVAL_CRITERIA.md": """# Executable Approval Criteria

Gate states:

- BLOCKED
- NEEDS_EVIDENCE
- APPROVED_FOR_REVIEW

Rules:

- `executable_pnl` cannot be approved while it is `N/A`.
- Dust and minimum-size rejection block executable approval.
- Path join `0/77` blocks executable approval.
- MOS unknown blocks executable approval.
- SIGNAL_MODE may be approved only as advisory evidence.
- BLOCKER_EVIDENCE may be approved only as blocker evidence.
""",
    "BLOCKER_DECISION_MODEL.md": """# Blocker Decision Model

Hard blockers remain `BLOCKED` until direct operator-approved evidence removes them.

Current hard blockers:

- `EXECUTABLE_PNL_BLOCKED`
- `DUST_CLUSTER_77_CLOSES`
- `PATH_JOIN_0_77`
- `MOS_UNKNOWN`
- `RUNTIME_TRUTH_UNKNOWN`

Frontier items may be `APPROVED_FOR_REVIEW`, but that does not approve executable PnL.
""",
}

HARD_BLOCKERS = {
    "EXECUTABLE_PNL_BLOCKED": "executable_pnl is N/A/BLOCKED",
    "DUST_CLUSTER_77_CLOSES": "dust/minimum-size rejection blocks executable approval",
    "PATH_JOIN_0_77": "path join 0/77 blocks executable approval",
    "MOS_UNKNOWN": "MOS unknown blocks executable approval",
    "RUNTIME_TRUTH_UNKNOWN": "runtime truth unknown blocks executable truth promotion",
}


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


def ensure_executable_approval_docs(vault_dir: Path | None = None) -> list[str]:
    root = (vault_dir or OBSIDIAN_VAULT) / REVIEW_QUEUE_REL
    root.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for name, content in APPROVAL_GATE_DOCS.items():
        path = root / name
        if not path.exists():
            path.write_text(content.strip() + "\n", encoding="utf-8")
        written.append(str(path))
    return written


def _gate_item(item: dict[str, Any]) -> dict[str, Any]:
    item_id = str(item.get("item_id", ""))
    queue_class = str(item.get("queue_class", ""))
    gate_item = dict(item)

    if item_id in HARD_BLOCKERS:
        gate_item.update({
            "gate_state": "BLOCKED",
            "approval_type": "BLOCKER_EVIDENCE",
            "blocker": HARD_BLOCKERS[item_id],
            "review_only": True,
        })
        return gate_item

    if queue_class in {"FRONTIER", "UNLOCK"}:
        gate_item.update({
            "gate_state": "APPROVED_FOR_REVIEW",
            "approval_type": "ADVISORY_EVIDENCE",
            "blocker": "",
            "review_only": True,
        })
        return gate_item

    gate_item.update({
        "gate_state": "NEEDS_EVIDENCE",
        "approval_type": "ADVISORY_EVIDENCE",
        "blocker": "operator evidence review required",
        "review_only": True,
    })
    return gate_item


def build_executable_approval_gate(
    vault_dir: Path | None = None,
    queue_output_dir: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    out.mkdir(parents=True, exist_ok=True)
    docs = ensure_executable_approval_docs(vault_dir)
    queue = build_executable_review_queue(vault_dir=vault_dir, output_dir=queue_output_dir)
    gated_items = [_gate_item(item) for item in queue.get("items", [])]

    blocked_items = [item for item in gated_items if item["gate_state"] == "BLOCKED"]
    needs_evidence_items = [item for item in gated_items if item["gate_state"] == "NEEDS_EVIDENCE"]
    approved_for_review_items = [item for item in gated_items if item["gate_state"] == "APPROVED_FOR_REVIEW"]
    top_blocker = blocked_items[0] if blocked_items else {}
    gate_status = "BLOCKED" if blocked_items else "NEEDS_EVIDENCE" if needs_evidence_items else "APPROVED_FOR_REVIEW"
    generated_at = _now_iso()

    result = {
        "status": "READY",
        "generated_at": generated_at,
        "gate_status": gate_status,
        "blocked_items": blocked_items,
        "needs_evidence_items": needs_evidence_items,
        "approved_for_review_items": approved_for_review_items,
        "top_blocker": top_blocker,
        "operator_action": (
            "Operator review required; keep executable approval blocked until MOS, path joins, "
            "runtime truth, and executable_pnl evidence are proven."
        ),
        "policy_docs": docs,
        "outputs": {
            "executable_approval_gate": str(out / "executable_approval_gate.json"),
            "executable_approval_status": str(out / "executable_approval_status.json"),
        },
        "safety": _safety(),
    }
    status = {
        "status": "READY",
        "generated_at": generated_at,
        "gate_status": gate_status,
        "blocked_count": len(blocked_items),
        "needs_evidence_count": len(needs_evidence_items),
        "approved_for_review_count": len(approved_for_review_items),
        "top_blocker": top_blocker,
        "operator_action": result["operator_action"],
        "safety": _safety(),
    }
    _write_json(out / "executable_approval_gate.json", result)
    _write_json(out / "executable_approval_status.json", status)
    return result


def executable_approval_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    path = out / "executable_approval_status.json"
    if not path.exists():
        return {"status": "NOT_RUN", "gate_status": "NOT_RUN", "vault_mutated": False}
    data = _load_json(path)
    return {
        "status": data.get("status", "READY"),
        "generated_at": data.get("generated_at", ""),
        "gate_status": data.get("gate_status", "BLOCKED"),
        "blocked_count": data.get("blocked_count", 0),
        "needs_evidence_count": data.get("needs_evidence_count", 0),
        "approved_for_review_count": data.get("approved_for_review_count", 0),
        "top_blocker": data.get("top_blocker", {}),
        "operator_action": data.get("operator_action", ""),
        "safety": data.get("safety", _safety()),
        "vault_mutated": False,
    }


if __name__ == "__main__":
    print(json.dumps(build_executable_approval_gate(), indent=2))
