# Hermes Knowledge + Memory Layer v1

## Purpose

Document the Phase 6 Hermes research memory layer.

## Scope

This layer is research memory only. It validates a fixed set of Obsidian knowledge files, writes one bounded memory health report, and updates compact state summaries.

It does not modify trading runtime, replay logic, wallet handling, risk, strategy, execution, Telegram, dashboards, autonomous loops, or model behavior.

## Knowledge Files

Hermes manages this fixed knowledge set:

- `obsidian_quant_research_os/01_FACTS/FACTS.md`
- `obsidian_quant_research_os/02_HYPOTHESES/HYPOTHESES.md`
- `obsidian_quant_research_os/03_NON_EDGE/NON_EDGE.md`
- `obsidian_quant_research_os/90_MASTER_INDEX/MODELS.md`
- `obsidian_quant_research_os/90_MASTER_INDEX/PLAYBOOK.md`

Rules:

- Do not invent facts.
- Facts require evidence.
- Hypotheses remain hypotheses.
- Missing files are recreated only as conservative `NEEDS_EVIDENCE` templates.
- Healthy starter notes are not rewritten.

## Memory Files

Hermes checks only the starter Obsidian files and top-level Markdown reports in `10_REPORTS`.

The memory health report is written to:

`obsidian_quant_research_os/00_DASHBOARD/MEMORY_HEALTH.md`

No broad vault scan is performed.

## CLI

```powershell
..\hermes_research_worker.venv\Scripts\python.exe hermes_worker.py --check-knowledge
..\hermes_research_worker.venv\Scripts\python.exe hermes_worker.py --memory-health
```

Both commands are deterministic and do not call a model.

## Compact State

Phase 6 adds or updates:

- `## Knowledge Summary`
- `## Memory Health Summary`

These sections summarize validation state only. They do not validate trading edge.

## Failure Modes

- Missing knowledge note: recreate a conservative template with `NEEDS_EVIDENCE`.
- Missing required sections: report `CAUTION`; do not auto-promote claims.
- Missing memory file: report `MISSING`; operator review required.
- Broad scan request: refuse unless operator approval is explicit.

## Related Links

- `../hermes_knowledge.py`
- `../hermes_memory.py`
- `../hermes_worker.py`
- `../../obsidian_quant_research_os/00_DASHBOARD/MEMORY_HEALTH.md`
- `../../obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md`

## Next Action

Use Phase 7 to add semantic linking only after this bounded memory layer is verified.
