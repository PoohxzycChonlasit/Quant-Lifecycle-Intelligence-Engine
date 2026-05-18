# Hermes Semantic Linking Engine v1

## Purpose

Document the deterministic Hermes semantic linking layer.

## Scope

The engine reads only a fixed Obsidian allowlist:

- dashboard notes in `00_DASHBOARD`
- facts in `01_FACTS`
- hypotheses in `02_HYPOTHESES`
- non-edge notes in `03_NON_EDGE`
- AI workflow starter notes in `08_AI_WORKFLOW`
- skill starter notes in `13_SKILLS`
- master index notes in `90_MASTER_INDEX`
- `PHASE_2_REPORT.md`

It does not recurse through the full vault and does not mutate regular notes.

## Rules

- Deterministic only.
- No model calls.
- No hallucinated links.
- Preserve uncertainty.
- Do not create duplicate notes.
- Create links/entities only when evidence exists in filenames, H1 titles, or wikilinks.
- Write only the registry, semantic dashboard report, and compact-state summary.

## Outputs

- `obsidian_quant_research_os/90_MASTER_INDEX/SEMANTIC_ENTITY_REGISTRY.md`
- `obsidian_quant_research_os/00_DASHBOARD/SEMANTIC_LINK_HEALTH.md`
- `obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md`

## CLI

```powershell
..\hermes_research_worker.venv\Scripts\python.exe hermes_worker.py --semantic-health
..\hermes_research_worker.venv\Scripts\python.exe hermes_worker.py --build-links
```

## Metrics

- `note_count`
- `linked_notes`
- `orphan_notes`
- `entity_count`
- `duplicate_candidates`
- `coverage_ratio`

## Failure Modes

- Broken wikilink: represented as a low-confidence `needs_note` registry entity.
- Orphan note: reported in the semantic health dashboard.
- Duplicate candidate: reported for operator review; never auto-merged.
- Broad vault scan request: refused unless explicitly approved by operator.

## Related Links

- `../hermes_linker.py`
- `../hermes_entity_registry.py`
- `../../QUANT_RESEARCH_OS/COGNITION/SEMANTIC_LINKING_RULES.md`
- `../../obsidian_quant_research_os/90_MASTER_INDEX/SEMANTIC_ENTITY_REGISTRY.md`
- `../../obsidian_quant_research_os/00_DASHBOARD/SEMANTIC_LINK_HEALTH.md`

## Next Action

Use Phase 8 to promote evidence only after semantic health and duplicate candidates are reviewed.
