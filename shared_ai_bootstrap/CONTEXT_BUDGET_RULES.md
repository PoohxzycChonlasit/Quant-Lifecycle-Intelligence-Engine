# Context Budget Rules

## Default Budgets

- Startup: 3 files maximum.
- Normal task: 7 files maximum.
- Deep research: 15 files maximum with operator approval.
- Full vault scan: forbidden without operator approval.

## Startup Budget

Startup files are:

1. `shared_ai_bootstrap\START_HERE_FOR_ALL_AGENTS.md`
2. `PROJECT_DISCOVERY_REPORT.md`
3. One task-specific index or compact state file only if required

If the third file is not necessary, do not read it.

## Normal Task Budget

A normal task may read up to 7 files total, including startup files. Prefer indexes, compact state files, and directly relevant notes over broad directory scans.

## Deep Research Budget

Deep research may read up to 15 files only after operator approval. The agent must state:

- Why deep research is needed.
- Which files or folders will be sampled.
- What protected paths remain off limits.
- What output will be produced.

## Forbidden Context Behavior

- Do not scan the full Obsidian vault without approval.
- Do not scan the entire drive.
- Do not read `.env`, key, token, or wallet files.
- Do not use generated runtime logs as authority without labeling them as evidence.
- Do not assume missing evidence means a fact is false.

## Evidence Priority

Prefer context in this order:

1. Operator instruction.
2. Discovery report and compact state.
3. Reviewed project docs.
4. Replay and runtime evidence.
5. Obsidian notes with evidence links.
6. Hypotheses marked as unvalidated.
