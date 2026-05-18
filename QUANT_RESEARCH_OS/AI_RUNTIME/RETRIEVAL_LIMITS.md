# RETRIEVAL_LIMITS — Context Budget and File Retrieval Limits

**Layer:** Phase 3 Governance / AI Runtime
**Created:** 2026-05-18
**Authority Level:** Research governance only. No runtime authority.

---

## Purpose

Define the context budget limits and file retrieval rules that govern how much information agents may load into working context for any given task. These limits prevent context overflow, protect against unauthorized vault scans, and ensure agents remain focused on their task scope.

## Scope

All AI agents operating in this workspace. Applies to every session regardless of task type or agent capability.

## Rules

### Context Budget Tiers

| Budget Tier | File Limit | Approval Required |
|-------------|-----------|-------------------|
| Startup | 3 files | No |
| Normal Task | 7 files | No |
| Deep Research | 15 files | Yes — explicit operator approval per task |
| Full Vault Scan | Forbidden | No exceptions without explicit operator approval |

These limits are sourced directly from `shared_ai_bootstrap/START_HERE_FOR_ALL_AGENTS.md`.

### File Counting Rules

1. **Every file read counts against the budget.** This includes: governance documents, vault notes, source file headers, log files, backtest results, and any other file opened during the task.
2. **The startup sequence uses 3 budget slots.** After startup, a normal task has 4 remaining slots (7 total).
3. **A file read speculatively (not required by the task) still consumes a budget slot.** Avoid speculative reads.
4. **Re-reading a file already in context does not consume an additional slot.** Only new file opens count.
5. **Partial reads (reading a section of a large file) count as one file read.**
6. **Summarized or indexed content from an external tool does not count.** Only direct file opens.

### What Counts as a File

For budget purposes, a "file" is any discrete artifact that requires a filesystem read:

- Any `.md` document
- Any `.py` source file
- Any `.json`, `.jsonl`, or `.csv` data file
- Any `.txt` or configuration file

Directory listings (without reading file contents) do not count as file reads.

### Retrieval Priority Rules

7. **Prefer compact summaries over raw data files.** Reading `runtime/research_state/latest_research_state.md` (one file) is preferable to reading 5 JSONL logs directly.
8. **Prefer offline tool outputs over raw JSONL.** When replay analysis is needed, use the offline tools (which produce summary outputs) rather than opening raw JSONL directly.
9. **Prefer documentation over source code when the question is behavioral.** `PROJECT_DISCOVERY_REPORT.md` describes module behavior; reading source code is usually unnecessary for research tasks.
10. **If a file must be read but would exceed the budget, stop and request operator approval for a deep research budget.**

### Prohibited Retrieval Patterns

11. **No bulk reads of `runtime/quant_data/` JSONL files.** These are large, generated files. Use offline tools to produce summaries.
12. **No reading of entire `polymarket/` or `hft/` source trees.** Source browsing is not a research task. If specific behavior needs to be verified, read the specific file with a specific question.
13. **No reading of `.env`.** This is an absolute prohibition regardless of context budget.
14. **No recursive directory scans that open all files found.** Targeted reads only.

### Budget Escalation Protocol

When an agent needs more than the current budget allows:

1. Stop at the current budget limit.
2. Report: what has been read, what still needs to be read, and why.
3. Request operator approval for the next budget tier.
4. Do not proceed until approval is given.

### Deep Research Budget (15 Files)

Deep research budget requires explicit operator approval per task. The operator approval should specify:

- The task that justifies the expanded budget
- The specific files or file categories that will be read
- The time window for the expanded budget (single task session only)

The deep research budget does not carry over between sessions.

## Inputs

- Task instructions with scope definition
- `shared_ai_bootstrap/START_HERE_FOR_ALL_AGENTS.md` (budget source of truth)
- Operator approval for deep research or vault scan

## Outputs

- Focused, in-budget research outputs
- Budget escalation requests when limits are reached
- Confirmation in task summary of files read and budget used

## Failure Modes

| Failure | Consequence | Mitigation |
|---------|-------------|------------|
| Budget exceeded without approval | Context overflow; slow; potential unauthorized reads | Stop at limit; escalate to operator |
| Speculative reads consume budget | Less room for task-critical reads | Read only what the task explicitly requires |
| Bulk JSONL read overwhelms context | Analysis quality degrades; raw data mixed with research | Use offline tools; never read JSONL directly in bulk |
| Agent re-scopes task to avoid needing budget approval | Scope creep; governance bypass | Stop and escalate; do not self-scope-expand |
| Startup files not counted in budget | Budget underestimated; task runs over before agent realizes | Startup reads always count against the 7-file normal budget |

## Related Links

- [[AGENT_EXECUTION_RULES]]
- [[RUNTIME_BOUNDARIES]]
- [[TASK_ROUTING]]
- [[SAFETY_GOVERNANCE]]
- [[OPERATOR_WORKFLOW]]
- [[MASTER_QUANT_OS_INDEX]]

## Next Action

Review [[TASK_ROUTING]] to understand how different task types map to agent types and which budget tier applies to each task category.
