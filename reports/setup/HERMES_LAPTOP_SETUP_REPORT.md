# Hermes Laptop Setup Report

Generated: 2026-05-19
Hermes root: `C:\quant\hermes_research_worker`
Hermes venv: `C:\quant\hermes_research_worker.venv`

## Environment

- Venv status: created and present
- Python: `3.12.10`
- Pip: `25.0.1`

Installed packages:

- `certifi 2026.4.22`
- `charset-normalizer 3.4.7`
- `idna 3.15`
- `PyYAML 6.0.3`
- `requests 2.34.2`
- `urllib3 2.7.0`

## Dependency Install

Command passed:

```powershell
cd C:\quant\hermes_research_worker
C:\quant\hermes_research_worker.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Result: dependencies installed successfully.

## Compile Verification

Command passed:

```powershell
C:\quant\hermes_research_worker.venv\Scripts\python.exe -m compileall -q C:\quant\hermes_research_worker
```

Result: Hermes Python modules compiled successfully.

## Hermes Checks

Commands passed:

```powershell
C:\quant\hermes_research_worker.venv\Scripts\python.exe hermes_worker.py --check-paths
C:\quant\hermes_research_worker.venv\Scripts\python.exe hermes_worker.py --skills-status
C:\quant\hermes_research_worker.venv\Scripts\python.exe hermes_worker.py --skill-router-status
C:\quant\hermes_research_worker.venv\Scripts\python.exe hermes_worker.py --skill-audit
C:\quant\hermes_research_worker.venv\Scripts\python.exe hermes_worker.py --research-state
C:\quant\hermes_research_worker.venv\Scripts\python.exe hermes_worker.py --task-queue
C:\quant\hermes_research_worker.venv\Scripts\python.exe hermes_worker.py --dry-run
```

Key results:

- `--check-paths`: canonical paths OK; optional `HERMES_REPORTS` not yet created
- `--skills-status`: 11 skill files checked, 11 OK
- `--skill-router-status`: 7 skills, 7 routing rules, status OK
- `--skill-audit`: 12 checked, 12 OK, startup compliance COMPLIANT
- `--research-state`: phase `weak-signal replay collection`, derived state only, model not called
- `--task-queue`: 19 total tasks, advisory only, runtime instructions No
- `--dry-run`: research-only true, no runtime writes true, Telegram false, autonomous loop false
- Final dry-run after model setup: `qwen3:latest` available in `ollama list`

## Safety Confirmation

- Hermes checks did not run trading runtime.
- Hermes checks did not run replay jobs.
- Hermes checks did not call the model.
- Hermes checks did not enable Telegram or autonomous loop.
- Hermes checks did not touch secrets.
