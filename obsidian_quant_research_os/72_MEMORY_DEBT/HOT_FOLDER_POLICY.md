# Hot Folder Policy

## Audit: Phase 61A — 2026-05-24

Policy governing HOT folders — vault folders with ≥ 50 notes that are the primary drivers of memory debt.

---

## What Makes a Folder HOT?

A folder becomes HOT when it accumulates ≥ 50 notes. HOT folders are the primary targets for debt reduction because:
1. They individually hold a large share of total vault notes
2. A single operator action (compress or archive) can reduce debt significantly
3. They are rarely the result of active governance — they typically grow from automated pipelines

---

## Current HOT Folders (Phase 61A)

| Folder | Notes | Debt Share | Driver |
|---|---|---|---|
| `69_COMPRESSION_EXECUTOR` | 340 | 36.4% | Compression executor outputs |
| `50_EXTERNAL_RESEARCH` | 105 | 11.2% | External ingestion pipeline |
| `55_QUANT_LEARNING_OS` | 54 | 5.8% | Learning OS pipeline |

These three folders together hold **53.4%** of all vault notes.

---

## HOT Folder Response Protocol

When a folder reaches HOT tier:

1. **Identify cause** — is it a pipeline accumulating outputs, or operator-authored research?
2. **Run `--memory-archive-plan`** to see advisory recommendations
3. **Prioritize `archive_or_compress`** action for pipeline output folders
4. **Do not auto-delete** — review contents before any reduction

For `69_COMPRESSION_EXECUTOR`:
- Contains executor outputs from cognition compression runs
- Archive sub-folders of completed executor plans
- Follow [[COMPRESSION_REVIEW_QUEUE]] for compression workflow

For `50_EXTERNAL_RESEARCH`:
- Contains external ingestion queue entries
- Prune processed/rejected items that are no longer referenced
- Follow [[EXTERNAL_COMPRESSION_POLICY]] if available

For `55_QUANT_LEARNING_OS`:
- Contains learning OS documents
- Review for synthesis candidates vs. stale scaffold

---

## HOT Folder Thresholds

The tier boundary of 50 notes is calibrated against the CRITICAL debt threshold of 800:
- A single HOT folder at the minimum (50 notes) represents ~6% of the CRITICAL threshold
- A HOT folder at 340 notes represents 42% of the CRITICAL threshold by itself

Folders crossing 100 notes should be treated as priority-1 reduction targets.

---

## No Automatic Actions

The Memory Debt Observatory:
- Does NOT delete HOT folder contents
- Does NOT move notes out of HOT folders
- Does NOT archive or compress automatically
- Reports HOT status as advisory output only

---

## Related Policies

- [[MEMORY_DEBT_POLICY]] — overall debt classification
- [[ARCHIVE_RECOMMENDATION_POLICY]] — archive candidate selection
