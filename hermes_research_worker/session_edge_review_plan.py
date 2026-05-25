"""Phase 63F: Session edge evidence review plan.

Defines evidence required to eventually resolve the SESSION_EDGE contradiction.
Review plan only: no runtime changes, no replay execution, no contradiction
resolution, and no truth promotion.
"""
from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT
from contradiction_memory import scan_contradictions


TARGET_CONTRADICTION_ID = "CM-20260525-CA5703"
SESSION_EDGE_REL = "82_SESSION_EDGE_REVIEW"
OUTPUT_DIR = HERMES / "outputs" / "session_edge_review"
PLAN_FILE = "session_edge_review_plan.json"
STATUS_FILE = "session_edge_review_status.json"

EVIDENCE_REQUIREMENTS: dict[str, str] = {
    "09h10h_vs_outside_session_sample_size": "Compare sufficient 09h10h observations against outside-session observations.",
    "executable_realism": "Verify fills, fees, latency, slippage, and executable constraints.",
    "pnl_asymmetry": "Measure net PnL asymmetry by session and direction.",
    "drawdown_loss_clustering": "Measure drawdown, loss streaks, and clustered losses inside and outside session.",
    "market_regime_split": "Separate results by volatility, trend, liquidity, and macro/event regime.",
    "btc_vs_eth_split": "Separate BTC and ETH behavior before claiming shared session structure.",
    "lifecycle_phase_split": "Separate discovery, validation, degradation, and retirement phases.",
    "paper_vs_executable_delta": "Quantify paper signal delta versus executable-realistic results.",
}

SESSION_EDGE_DOCS: dict[str, str] = {
    "SESSION_EDGE_REVIEW_POLICY.md": """# Session Edge Review Policy

The session edge review plan defines evidence needed before resolving the SESSION_EDGE contradiction.

- Review plan only.
- No contradiction resolution.
- No truth promotion.
- No runtime, replay, trading, execution, or risk authority.
- Operator review remains mandatory.
""",
    "EVIDENCE_REQUIREMENTS.md": """# Evidence Requirements

Required evidence gates:

- 09h10h vs outside-session sample size
- executable realism
- PnL asymmetry
- drawdown / loss clustering
- market regime split
- BTC vs ETH split
- lifecycle phase split
- paper vs executable delta
""",
    "RESOLUTION_CRITERIA.md": """# Resolution Criteria

SESSION_EDGE may be resolved only after operator review confirms whether 09h10h edge is stable, executable-realistic, and separable from outside-session weakness.

Resolution is forbidden from this review-plan command. This layer only defines evidence requirements.
""",
}


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _safety() -> dict[str, bool]:
    return {
        "review_plan_only": True,
        "truth_promoted": False,
        "auto_resolved": False,
        "contradiction_resolved": False,
        "runtime_modified": False,
        "runtime_repo_modified": False,
        "replay_executed": False,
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


def ensure_session_edge_docs(vault_dir: Path | None = None) -> list[str]:
    root = (vault_dir or OBSIDIAN_VAULT) / SESSION_EDGE_REL
    root.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for name, content in SESSION_EDGE_DOCS.items():
        path = root / name
        if not path.exists():
            path.write_text(content.strip() + "\n", encoding="utf-8")
        written.append(str(path))
    return written


def _target_record(vault_dir: Path) -> dict[str, Any]:
    for record in scan_contradictions(vault_dir):
        if record.get("contradiction_id") == TARGET_CONTRADICTION_ID:
            return record
    return {
        "contradiction_id": TARGET_CONTRADICTION_ID,
        "state": "MISSING",
        "conflict_type": "SESSION_EDGE",
        "severity": "UNKNOWN",
    }


def _requirements() -> list[dict[str, str]]:
    return [
        {
            "evidence_key": key,
            "requirement": requirement,
            "status": "REQUIRED",
            "authority": "operator_review_required",
        }
        for key, requirement in EVIDENCE_REQUIREMENTS.items()
    ]


def build_session_edge_review_plan(
    vault_dir: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    vault = vault_dir or OBSIDIAN_VAULT
    out = output_dir or OUTPUT_DIR
    docs = ensure_session_edge_docs(vault)
    record = _target_record(vault)
    state = str(record.get("state", "UNKNOWN")).upper()
    generated_at = _now_iso()
    result = {
        "status": "READY",
        "generated_at": generated_at,
        "contradiction_id": TARGET_CONTRADICTION_ID,
        "contradiction_state": state,
        "conflict_type": record.get("conflict_type", "SESSION_EDGE"),
        "classification": [
            "EDGE_WEAKENING",
            "REGIME_SPLIT_CANDIDATE",
            "SESSION_EDGE_CANDIDATE",
        ],
        "evidence_requirements": _requirements(),
        "resolution_allowed": False,
        "recommended_next_action": "collect_session_edge_evidence",
        "operator_action": (
            "Collect required session-edge evidence; keep contradiction in REVIEWING "
            "until operator has executable-realistic session split evidence."
        ),
        "policy_docs": docs,
        "outputs": {
            "session_edge_review_plan": str(out / PLAN_FILE),
            "session_edge_review_status": str(out / STATUS_FILE),
        },
        "safety": _safety(),
    }
    status = {
        "status": "READY",
        "generated_at": generated_at,
        "contradiction_id": TARGET_CONTRADICTION_ID,
        "contradiction_state": state,
        "evidence_requirement_count": len(EVIDENCE_REQUIREMENTS),
        "resolution_allowed": False,
        "recommended_next_action": result["recommended_next_action"],
        "safety": _safety(),
    }
    _write_json(out / PLAN_FILE, result)
    _write_json(out / STATUS_FILE, status)
    return result


def session_edge_review_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    path = out / STATUS_FILE
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False}
    data = _load_json(path)
    data["vault_mutated"] = False
    return data


def session_edge_review_plan_check(output_dir: Path | None = None) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    path = out / PLAN_FILE
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False}
    data = _load_json(path)
    data["vault_mutated"] = False
    return data


if __name__ == "__main__":
    print(json.dumps(build_session_edge_review_plan(), indent=2))
