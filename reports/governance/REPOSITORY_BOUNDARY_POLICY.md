# Repository Boundary Policy

Generated: 2026-05-19
Architecture decision: Option C - runtime repo separate from cognition/governance repo

## Canonical Ownership

`C:\quant` is the Meta Cognition Repository.

It owns:

- `QUANT_RESEARCH_OS/`
- `shared_ai_bootstrap/`
- `hermes_research_worker/`
- `obsidian_quant_research_os/` stable research notes and shared Markdown knowledge
- root-level governance reports approved by the operator

`C:\quant\Polymarket-Adaptive-Quant-Engine-v.1` is the Protected Runtime Repository.

It owns:

- trading source code
- replay code
- wallet, risk, strategy, and execution code
- source-project tests and runtime-specific docs
- its own `.git` history and remote

## Runtime Isolation Rule

The cognition repo must not absorb, flatten, or rewrite the runtime repo.

AI agents working from `C:\quant` must treat `Polymarket-Adaptive-Quant-Engine-v.1` as an external protected boundary, even though it is physically nested under the workspace folder.

## What Belongs In The Cognition Repo

- Governance doctrine and safety policy
- AI startup and routing protocols
- Hermes research worker source, docs, and requirements
- Obsidian Markdown notes that are shared research memory
- Operator dashboards and review queues when they are intended as durable research state
- Boundary reports and topology reports after operator approval

## What Belongs In The Runtime Repo

- Runtime trading code
- Replay implementation
- Wallet, risk, strategy, execution, and market interface code
- Runtime project tests
- Runtime project docs and source-specific reports
- Runtime repo `.gitignore` and repository-local configuration

## What Must Never Be Committed By Default

- virtual environments
- Python caches and bytecode
- `.env`, keys, tokens, and secret-like files
- logs
- `runtime/` generated outputs
- `tmp/` and cache folders
- generated replay outputs unless explicitly sanitized and approved
- Obsidian UI state such as `.obsidian/workspace*.json`
- local AI scratch folders such as `.claude/`, `.codex/`, `.cursor/`, and temporary agent folders

## Obsidian Inclusion Policy

Include:

- stable Markdown notes
- master indexes
- skill docs
- operator review notes
- evidence promotion notes
- contradiction notes

Exclude:

- `.obsidian/workspace*.json`
- `.obsidian/cache/`
- personal UI state
- local plugin state unless explicitly approved

Current known risk:

- `origin/main` tracks `obsidian_quant_research_os/.obsidian/workspace.json`.
- Removing it from tracking must be a later approved operation using index-only removal, not local file deletion.

## Generated Artifact Policy

Generated artifacts are local-only unless approved.

Runtime and replay artifacts require special care:

- Raw artifacts should remain in runtime-local ignored paths.
- Research notes may cite or summarize evidence without copying volatile output into the cognition repo.
- Any generated evidence artifact proposed for versioning must be reviewed for secrets, account data, wallet data, and runtime authority implications.

## Nested Repo Warning

`C:\quant` and `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1` are separate Git roots.

Before any Git operation, run:

```powershell
git rev-parse --show-toplevel
```

If the result is not the intended repository, stop.

## SCM Ambiguity Warning

VS Code or other SCM tools may detect both repositories when opened at `C:\quant`.

Agents and operators must verify the active repository before staging or committing. The parent cognition repo must not stage runtime source files, and the runtime repo must not stage cognition governance files.

## No Accidental Monorepo Merge Rule

Do not convert the runtime repo into ordinary tracked files in the cognition repo.

Do not remove nested `.git` directories.

Do not use force operations to reconcile the parent and child histories.

## Safety Confirmation

- Runtime behavior changed: No
- Live behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Files overwritten: No
- Merge performed: No
- Commit performed: No
- Push performed: No
- Secrets exposed: No
- Replay/trading runtime executed: No
