# Phase 17 Report - Hermes Skill Router + Task-to-Skill Selection v1

## Purpose

Create deterministic routing from operator task text to exactly one primary Quant Research OS skill.

## Files Created

- `hermes_research_worker/hermes_skill_router.py`
- `hermes_research_worker/docs/SKILL_ROUTER.md`
- `hermes_research_worker/PHASE_17_REPORT.md`
- `obsidian_quant_research_os/13_SKILLS/SKILL_ROUTER.md`
- `obsidian_quant_research_os/13_SKILLS/SKILL_ROUTING_TABLE.md`
- `obsidian_quant_research_os/13_SKILLS/SKILL_ROUTER_STATUS.md`
- `shared_ai_bootstrap/SKILL_ROUTING_PROTOCOL.md`

## Files Modified

- `hermes_research_worker/hermes_worker.py`
- `hermes_research_worker/hermes_compact_state.py`
- `shared_ai_bootstrap/SKILL.md`
- `obsidian_quant_research_os/13_SKILLS/RESEARCH_SKILLS_INDEX.md`
- `obsidian_quant_research_os/13_SKILLS/SKILLS_INDEX.md`
- `obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md`

## Routing Rules

- `REPLAY_EVIDENCE_SKILL.md`
- `EVIDENCE_PROMOTION_SKILL.md`
- `RESEARCH_STATE_SKILL.md`
- `TASK_QUEUE_SKILL.md`
- `SEMANTIC_LINKING_SKILL.md`
- `CONTRADICTION_REVIEW_SKILL.md`
- `MARKET_MEMORY_SKILL.md`

## Verification Results

- `py_compile`: Passed for all `hermes_research_worker/*.py`.
- `hermes_worker.py --skill-router-status`: Passed.
- `hermes_worker.py --route-skill "collect replay evidence for weak signals"`: `REPLAY_EVIDENCE_SKILL.md`.
- `hermes_worker.py --route-skill "promote hypothesis to fact candidate"`: `EVIDENCE_PROMOTION_SKILL.md`.
- `hermes_worker.py --route-skill "find current blockers and next action"`: `RESEARCH_STATE_SKILL.md`.
- `hermes_worker.py --dry-run`: Passed.
- `hermes_worker.py --dry-run --update-compact-state`: Passed.

## Routing Status

- routing_rules: 7
- total_skills: 7
- default_skill: `TASK_QUEUE_SKILL.md`
- last_status: OK
- supporting_skill_limit: 2

## Sample Routing Outputs

| Task Text | Primary Skill | Supporting Skills | Reason |
|---|---|---|---|
| collect replay evidence for weak signals | `REPLAY_EVIDENCE_SKILL.md` | None | Matched replay and weak signal keywords. |
| promote hypothesis to fact candidate | `EVIDENCE_PROMOTION_SKILL.md` | None | Matched promote, fact, and fact candidate keywords. |
| find current blockers and next action | `RESEARCH_STATE_SKILL.md` | None | Matched blocker, current blockers, and next action keywords. |

## Safety Confirmation

- Runtime behavior changed: No.
- Replay logic changed: No.
- Wallet/risk/strategy/execution changed: No.
- Trading repo modified: No.
- Model called: No.
- Broad vault scan run: No.
- Autonomous execution created: No.

## Next Action

Use `hermes_worker.py --route-skill "task text"` before selecting task-specific skill guidance.
