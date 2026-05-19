# AI Repository Governance Rules

Generated: 2026-05-19
Applies to: AI agents operating in `C:\quant`

## Prime Directive

Preserve the separation between:

- Meta Cognition Repository: `C:\quant`
- Protected Runtime Repository: `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1`

The runtime repo is not a write target for cognition/governance tasks unless the operator explicitly authorizes runtime work.

## Required Preflight Before Git Work

Run and inspect:

```powershell
git rev-parse --show-toplevel
git status --short --ignored
git remote -v
```

For runtime-sensitive checks, also run:

```powershell
git -C C:\quant\Polymarket-Adaptive-Quant-Engine-v.1 status --short --ignored
```

Stop if the repository root is not the intended target.

## AI Write Permissions

Allowed in cognition repo with task approval:

- governance Markdown
- AI bootstrap Markdown
- Hermes research worker source and docs
- Obsidian stable research Markdown
- root-level approved reports
- parent `.gitignore`

Not allowed without explicit operator approval:

- runtime trading code
- replay code
- wallet, risk, strategy, or execution code
- runtime logs or generated outputs
- source repo history or remote configuration
- nested `.git` directories
- submodule/gitlink normalization operations

## Commit Discipline

Never run:

```powershell
git add .
```

Stage explicit paths only.

Before any commit, list exactly what will be staged and why. If a path includes the runtime repo, stop unless the operator explicitly approved runtime repository work.

## Forbidden Git Operations Without Explicit Approval

- `git pull`
- `git merge`
- `git reset --hard`
- `git clean`
- `git push --force`
- deleting or moving repository roots
- removing nested `.git` directories
- converting the runtime repo into parent-tracked source files
- resolving submodule/gitlink ambiguity automatically

## Runtime Protection Rules

AI agents must not:

- run trading runtime
- run replay jobs
- enable live trading
- modify wallet, risk, strategy, execution, or replay logic
- expose or inspect secrets beyond confirming ignore coverage
- promote research notes into runtime behavior

## Generated Artifact Rules

Keep local-only unless explicitly approved:

- `runtime/`
- `logs/`
- `tmp/`
- caches
- pycache and pyc files
- venvs
- replay outputs
- generated runtime reports
- Obsidian UI state
- AI scratch folders

If generated evidence is needed for research, prefer a stable Markdown summary that cites source location and review status without copying volatile artifacts into the cognition repo.

## Obsidian Rules

AI may modify stable Markdown notes only when the task authorizes it.

AI must not commit:

- `.obsidian/workspace*.json`
- `.obsidian/cache/`
- personal UI state

## SCM Ambiguity Protections

When opened at `C:\quant`, SCM tools may show both the parent cognition repo and the nested runtime repo.

Agents must:

- name the intended repo before staging
- verify `git rev-parse --show-toplevel`
- avoid GUI bulk staging
- avoid broad pathspecs
- stop on any unexpected repository root

## Boundary Normalization Status

Option C is the chosen architecture:

- runtime repo remains separate
- cognition repo owns governance/research/Hermes/bootstrap
- no monorepo collapse
- no submodule repair or gitlink removal in this phase

Future submodule/gitlink cleanup requires explicit operator approval.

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
