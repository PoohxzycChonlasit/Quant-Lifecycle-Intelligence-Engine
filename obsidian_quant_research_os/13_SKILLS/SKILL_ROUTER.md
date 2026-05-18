# Skill Router

## Purpose

Define deterministic task-to-skill routing for the Quant Research OS.

## Rules

- Exactly one primary skill.
- Up to two supporting skills only when keyword evidence exists.
- If unclear, default to `TASK_QUEUE_SKILL.md`.
- Skills are guidance only.
- Skill choice does not authorize runtime changes.
- Full vault scans are forbidden.

## CLI

```powershell
..\hermes_research_worker.venv\Scripts\python.exe hermes_worker.py --route-skill "collect replay evidence for weak signals"
..\hermes_research_worker.venv\Scripts\python.exe hermes_worker.py --skill-router-status
```

## Output Fields

- primary_skill
- supporting_skills
- reason
- allowed_files
- intentionally_ignored_files
- context_budget

## Safety Confirmation

- Runtime behavior changed: No.
- Replay logic changed: No.
- Model called: No.
- Autonomous execution created: No.
