"""
hermes_skill_router.py - deterministic task-to-skill routing for Hermes.

This module is research workflow only. It does not call models, scan the vault
broadly, execute tasks, or grant runtime authority.
"""

from __future__ import annotations

import datetime
import json
from dataclasses import dataclass
from pathlib import Path

from hermes_paths import BOOTSTRAP, OBSIDIAN_VAULT


SKILLS_DIR = OBSIDIAN_VAULT / "13_SKILLS"
STATUS_FILE = SKILLS_DIR / "SKILL_ROUTER_STATUS.md"
ROUTER_FILE = SKILLS_DIR / "SKILL_ROUTER.md"
TABLE_FILE = SKILLS_DIR / "SKILL_ROUTING_TABLE.md"

STARTUP_FILES = [
    "shared_ai_bootstrap/START_HERE_FOR_ALL_AGENTS.md",
    "shared_ai_bootstrap/SKILL.md",
    "obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md",
    "obsidian_quant_research_os/90_MASTER_INDEX/MASTER_QUANT_OS_INDEX.md",
]

DEFAULT_SKILL = "TASK_QUEUE_SKILL.md"


@dataclass(frozen=True)
class SkillRule:
    """A deterministic routing rule for one primary skill."""

    skill: str
    category: str
    keywords: tuple[str, ...]
    allowed_files: tuple[str, ...]


ROUTING_RULES: tuple[SkillRule, ...] = (
    SkillRule(
        skill="REPLAY_EVIDENCE_SKILL.md",
        category="replay evidence",
        keywords=(
            "replay",
            "replay evidence",
            "weak signal",
            "weak signals",
            "result intake",
            "replay result",
            "replay queue",
            "replay plan",
            "operator approval",
            "manual_results",
        ),
        allowed_files=(
            "obsidian_quant_research_os/04_REPLAY/REPLAY_EVIDENCE_MAP.md",
            "obsidian_quant_research_os/04_REPLAY/REPLAY_COMMAND_PLAN.md",
            "obsidian_quant_research_os/04_REPLAY/REPLAY_RESULT_INDEX.md",
            "obsidian_quant_research_os/09_OPERATOR/REPLAY_COLLECTION_QUEUE.md",
        ),
    ),
    SkillRule(
        skill="EVIDENCE_PROMOTION_SKILL.md",
        category="evidence promotion",
        keywords=(
            "promote",
            "promotion",
            "maturity",
            "maturity stage",
            "fact",
            "fact candidate",
            "hypothesis status",
            "claim maturity",
            "oos",
            "validated",
        ),
        allowed_files=(
            "obsidian_quant_research_os/11_EVIDENCE_PROMOTION/evidence_maturity_summary.md",
            "obsidian_quant_research_os/11_EVIDENCE_PROMOTION/promotion_candidates.md",
            "obsidian_quant_research_os/11_EVIDENCE_PROMOTION/fact_candidates.md",
            "obsidian_quant_research_os/11_EVIDENCE_PROMOTION/oos_needed.md",
        ),
    ),
    SkillRule(
        skill="RESEARCH_STATE_SKILL.md",
        category="research state",
        keywords=(
            "state",
            "current status",
            "status",
            "maturity score",
            "blocker",
            "blockers",
            "current blockers",
            "research phase",
            "next best research",
            "next action",
        ),
        allowed_files=(
            "obsidian_quant_research_os/00_DASHBOARD/RESEARCH_STATE.md",
            "obsidian_quant_research_os/00_DASHBOARD/ACTIVE_BLOCKERS.md",
            "obsidian_quant_research_os/00_DASHBOARD/NEXT_BEST_RESEARCH_ACTIONS.md",
            "obsidian_quant_research_os/00_DASHBOARD/RESEARCH_MATURITY.md",
        ),
    ),
    SkillRule(
        skill="TASK_QUEUE_SKILL.md",
        category="task queue",
        keywords=(
            "task queue",
            "task",
            "next task",
            "priority",
            "utility",
            "utility score",
            "operator queue",
            "route task",
            "unclear",
        ),
        allowed_files=(
            "obsidian_quant_research_os/09_OPERATOR/RESEARCH_TASK_QUEUE.md",
            "obsidian_quant_research_os/09_OPERATOR/TASK_UTILITY_SCORECARD.md",
            "obsidian_quant_research_os/09_OPERATOR/NEXT_OPERATOR_ACTION.md",
            "obsidian_quant_research_os/13_SKILLS/RESEARCH_SKILLS_INDEX.md",
        ),
    ),
    SkillRule(
        skill="SEMANTIC_LINKING_SKILL.md",
        category="semantic linking",
        keywords=(
            "link",
            "links",
            "graph",
            "entity",
            "entities",
            "orphan",
            "registry",
            "semantic",
            "aliases",
        ),
        allowed_files=(
            "obsidian_quant_research_os/90_MASTER_INDEX/SEMANTIC_ENTITY_REGISTRY.md",
            "obsidian_quant_research_os/00_DASHBOARD/SEMANTIC_LINK_HEALTH.md",
            "obsidian_quant_research_os/90_MASTER_INDEX/MASTER_QUANT_OS_INDEX.md",
        ),
    ),
    SkillRule(
        skill="CONTRADICTION_REVIEW_SKILL.md",
        category="contradiction review",
        keywords=(
            "contradiction",
            "contradictions",
            "conflict",
            "conflicting",
            "inconsistent",
            "inconsistent claims",
            "reject",
            "rejected claims",
        ),
        allowed_files=(
            "obsidian_quant_research_os/12_CONTRADICTIONS",
            "obsidian_quant_research_os/11_EVIDENCE_PROMOTION/evidence_maturity_summary.md",
            "obsidian_quant_research_os/04_REPLAY/REPLAY_EVIDENCE_CLASSIFICATION.md",
        ),
    ),
    SkillRule(
        skill="MARKET_MEMORY_SKILL.md",
        category="market memory",
        keywords=(
            "market personality",
            "regime memory",
            "market memory",
            "btc",
            "eth",
            "btc/eth",
            "behavior",
            "recurring condition",
            "market regime",
        ),
        allowed_files=(
            "obsidian_quant_research_os/07_MARKET_MEMORY",
            "obsidian_quant_research_os/00_DASHBOARD/RESEARCH_STATE.md",
            "obsidian_quant_research_os/04_REPLAY/REPLAY_RESULT_INDEX.md",
        ),
    ),
)


def _score_rule(text: str, rule: SkillRule) -> int:
    """Score a rule by deterministic keyword matches."""
    score = 0
    for keyword in rule.keywords:
        if keyword in text:
            score += 3 if " " in keyword or "/" in keyword else 1
    return score


def _rule_for_skill(skill: str) -> SkillRule:
    for rule in ROUTING_RULES:
        if rule.skill == skill:
            return rule
    raise KeyError(skill)


def _ignored_skill_files(primary: str, supporting: list[str]) -> list[str]:
    selected = {primary, *supporting}
    return [str(SKILLS_DIR / rule.skill) for rule in ROUTING_RULES if rule.skill not in selected]


def route_skill(task_text: str) -> dict[str, object]:
    """Route task text to exactly one primary skill and up to two supporting skills."""
    normalized = " ".join(task_text.lower().split())
    scored = [
        {
            "skill": rule.skill,
            "category": rule.category,
            "score": _score_rule(normalized, rule),
            "matched_keywords": [keyword for keyword in rule.keywords if keyword in normalized],
        }
        for rule in ROUTING_RULES
    ]
    scored.sort(key=lambda item: (-int(item["score"]), str(item["skill"])))

    top = scored[0] if scored else {"skill": DEFAULT_SKILL, "score": 0, "matched_keywords": []}
    if int(top["score"]) == 0:
        primary = DEFAULT_SKILL
        reason = "No deterministic keyword match; defaulted to TASK_QUEUE_SKILL.md."
    else:
        primary = str(top["skill"])
        reason = "Matched keywords: " + ", ".join(top["matched_keywords"])

    supporting = [
        str(item["skill"])
        for item in scored
        if str(item["skill"]) != primary and int(item["score"]) > 0
    ][:2]

    primary_rule = _rule_for_skill(primary)
    allowed_files = [*STARTUP_FILES, str(SKILLS_DIR / primary), *primary_rule.allowed_files]
    intentionally_ignored = [
        *_ignored_skill_files(primary, supporting),
        "Polymarket-Adaptive-Quant-Engine-v.1/runtime",
        "Polymarket-Adaptive-Quant-Engine-v.1/logs",
        "Polymarket-Adaptive-Quant-Engine-v.1/.env",
        "Polymarket-Adaptive-Quant-Engine-v.1/wallet/risk/execution/strategy/replay code",
    ]

    return {
        "task_text": task_text,
        "primary_skill": primary,
        "supporting_skills": supporting,
        "reason": reason,
        "allowed_files": allowed_files[:7],
        "intentionally_ignored_files": intentionally_ignored,
        "context_budget": {
            "startup_max_files": 4,
            "normal_task_max_files": 7,
            "deep_research_max_files": 15,
            "deep_research_requires_operator_approval": True,
            "full_vault_scan": "forbidden",
        },
        "safety": {
            "skills_are_guidance_only": True,
            "runtime_authority": False,
            "model_called": False,
            "broad_vault_scan": False,
        },
        "scores": scored,
    }


def router_status() -> dict[str, object]:
    """Return status for deterministic skill routing."""
    return {
        "total_skills": len(ROUTING_RULES),
        "routing_rules": len(ROUTING_RULES),
        "default_skill": DEFAULT_SKILL,
        "last_status": "OK",
        "skills": [rule.skill for rule in ROUTING_RULES],
        "safety": {
            "skills_are_guidance_only": True,
            "runtime_authority": False,
            "model_called": False,
            "broad_vault_scan": False,
        },
    }


def _write(path: Path, title: str, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = "# " + title + "\n\n" + "\n".join(lines).rstrip() + "\n"
    path.write_text(text, encoding="utf-8")


def write_router_docs() -> dict[str, object]:
    """Write router docs, routing table, and status dashboard."""
    status = router_status()
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    router_lines = [
        "## Purpose",
        "",
        "Define deterministic task-to-skill routing for the Quant Research OS.",
        "",
        "## Rules",
        "",
        "- Exactly one primary skill.",
        "- Up to two supporting skills only when keyword evidence exists.",
        "- If unclear, default to `TASK_QUEUE_SKILL.md`.",
        "- Skills are guidance only.",
        "- Skill choice does not authorize runtime changes.",
        "- Full vault scans are forbidden.",
        "",
        "## CLI",
        "",
        "```powershell",
        "..\\hermes_research_worker.venv\\Scripts\\python.exe hermes_worker.py --route-skill \"collect replay evidence for weak signals\"",
        "..\\hermes_research_worker.venv\\Scripts\\python.exe hermes_worker.py --skill-router-status",
        "```",
        "",
        "## Output Fields",
        "",
        "- primary_skill",
        "- supporting_skills",
        "- reason",
        "- allowed_files",
        "- intentionally_ignored_files",
        "- context_budget",
        "",
        "## Safety Confirmation",
        "",
        "- Runtime behavior changed: No.",
        "- Replay logic changed: No.",
        "- Model called: No.",
        "- Autonomous execution created: No.",
    ]
    _write(ROUTER_FILE, "Skill Router", router_lines)

    table_lines = [
        "## Routing Table",
        "",
        "| Primary Skill | Category | Keywords |",
        "|---|---|---|",
    ]
    for rule in ROUTING_RULES:
        table_lines.append(f"| `{rule.skill}` | {rule.category} | {', '.join(rule.keywords)} |")
    table_lines.extend([
        "",
        "## Default",
        "",
        f"- default_skill: `{DEFAULT_SKILL}`",
        "- Used when deterministic keyword evidence is absent.",
    ])
    _write(TABLE_FILE, "Skill Routing Table", table_lines)

    status_lines = [
        "## Summary",
        "",
        f"- Generated: {ts}",
        f"- total_skills: {status['total_skills']}",
        f"- routing_rules: {status['routing_rules']}",
        f"- default_skill: {status['default_skill']}",
        f"- last_status: {status['last_status']}",
        "- broad_vault_scan: No",
        "- model_called: No",
        "- runtime_behavior_changed: No",
        "",
        "## Skills",
        "",
    ]
    status_lines.extend([f"- `{skill}`" for skill in status["skills"]])
    status_lines.extend([
        "",
        "## Next Action",
        "",
        "Use `--route-skill` with the operator task text before selecting task-specific files.",
    ])
    _write(STATUS_FILE, "Skill Router Status", status_lines)

    status["status_path"] = str(STATUS_FILE)
    status["router_doc"] = str(ROUTER_FILE)
    status["routing_table"] = str(TABLE_FILE)
    return status


def route_skill_json(task_text: str) -> str:
    """Return pretty JSON for CLI output."""
    return json.dumps(route_skill(task_text), indent=2, ensure_ascii=False)


def run_skill_router_status(write_outputs: bool = True) -> dict[str, object]:
    """Run status and optionally write router docs."""
    if write_outputs:
        return write_router_docs()
    return router_status()
