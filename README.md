# Quant-Lifecycle-Intelligence-Engine

**Status:** Research workspace and governance scaffold. Planned Hermes and Obsidian components are not presented as a deployed system. Trading runtime, execution and wallet handling are outside the README’s operating scope.


## Project Purpose

Quant-Lifecycle-Intelligence-Engine is a research-first monorepo for organizing quantitative market research, AI agent operating discipline, lifecycle intelligence, and evidence promotion around the existing Polymarket adaptive quant engine.

The repository is intended to separate research memory, Hermes analysis work, and Obsidian knowledge management from trading runtime behavior.

## Folder Structure

- `Polymarket-Adaptive-Quant-Engine-v.1/` - existing source project and trading runtime boundary.
- `PROJECT_DISCOVERY_REPORT.md` - read-only discovery report describing the existing project.
- `shared_ai_bootstrap/` - planned startup discipline and context budget rules for AI agents.
- `obsidian_quant_research_os/` - planned Obsidian research vault.
- `QUANT_RESEARCH_OS/` - planned governance and control layer.
- `hermes_research_worker/` - planned research-only Hermes scaffold.

## Research-First Doctrine

Research artifacts must be evidence-led. Hypotheses, facts, contradictions, and operational lessons should be promoted only when backed by observed reports, replay output, logs, or reviewed documentation.

No research artifact should silently alter trading behavior.

## Runtime Boundary

The existing trading runtime, strategy, replay logic, wallet handling, risk controls, and execution paths are protected boundaries. This monorepo bootstrap does not modify those systems.

Runtime files are treated as source-of-truth inputs for research review, not as targets for automated research-side edits.

## Hermes

Hermes is planned as a research-only worker. Its role is to read approved evidence sources, maintain compact research state, link knowledge, and prepare operator-facing summaries.

Hermes must not execute trades, change strategy, handle wallets, manage secrets, or create feedback loops into live runtime behavior.

## Obsidian Research OS

The Obsidian Research OS is planned as a structured vault for facts, hypotheses, non-edge findings, replay notes, lifecycle evidence, market memory, AI workflow rules, operator notes, reports, evidence promotion, contradictions, and skills.

Facts must remain empty or marked `NEEDS_EVIDENCE` unless supported by discovery, replay, logs, reports, or reviewed documentation.

## AI Startup Discipline

AI agents should start from a compact, bounded context set and avoid broad scans. The planned startup rule is:

1. `START_HERE_FOR_ALL_AGENTS.md`
2. `QUANT_OS_COMPACT_STATE.md`
3. `MASTER_QUANT_OS_INDEX.md`

Startup context is capped at 3 files, normal tasks at 7 files, and deep research at 15 files unless the operator explicitly approves a broader review.
