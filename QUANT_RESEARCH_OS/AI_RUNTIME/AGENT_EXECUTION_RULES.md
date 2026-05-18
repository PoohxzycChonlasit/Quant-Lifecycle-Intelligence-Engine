# AGENT_EXECUTION_RULES — Agent Behavior, Startup, and Execution Constraints

**Layer:** Phase 3 Governance / AI Runtime
**Created:** 2026-05-18
**Authority Level:** Research governance only. No runtime authority.

---

## Purpose

Define the behavioral constraints, startup sequence, shutdown protocol, and in-task execution rules for all AI agents operating within this workspace. These rules ensure agents remain within their research scope, respect governance boundaries, and produce reliable, safe outputs.

## Scope

All AI agents (Claude Code, Codex, or equivalent) operating in the Quant Lifecycle Intelligence Engine workspace under QUANT_RESEARCH_OS governance.

## Rules

### Startup Sequence

Every agent session must begin with this sequence:

1. **Read `shared_ai_bootstrap/START_HERE_FOR_ALL_AGENTS.md`.** Non-negotiable rules are here.
2. **Read `PROJECT_DISCOVERY_REPORT.md`.** Workspace inventory, safe paths, and prohibited paths.
3. **Read one task-specific context file** (e.g., `runtime/research_state/latest_research_state.md` or a specific vault note). Must be within the read-allowed paths defined in [[RUNTIME_BOUNDARIES]].

Total startup files: maximum 3 without operator approval.

### In-Task Execution Rules

4. **Confirm task scope before reading any file.** Before any read or write, ask: "Is this file within the scope of the current task and within allowed paths?"
5. **Stop and escalate when task scope is ambiguous.** Do not self-expand scope.
6. **Read only what the task requires.** Speculative reads consume context budget and may violate [[RETRIEVAL_LIMITS]].
7. **Do not infer behavior from filenames alone.** Read the file only if the task requires it. Do not assume module behavior from its name.
8. **Produce outputs only in allowed write paths.** Per [[RUNTIME_BOUNDARIES]], this layer writes to `QUANT_RESEARCH_OS/` only, unless the task explicitly targets another allowed path.
9. **Mark unsupported claims `NEEDS_EVIDENCE`.** Do not fabricate facts about the system.
10. **Preserve uncertainty.** If evidence is incomplete, say so explicitly.

### Task Completion Rules

11. **Outputs must be complete before the agent reports done.** Partial outputs with a "this can be continued later" note are not acceptable for governance documents.
12. **Report what was created, what was skipped, and why.** A task summary must be accurate.
13. **Do not modify files not in task scope.** Even if a nearby file looks like it could use an update, stay within task scope.
14. **Safety confirmation is required in phase delivery reports.** See `PHASE_3_REPORT.md` format.

### Shutdown Behavior

15. **On task completion, summarize outputs and confirm no writes outside allowed paths.**
16. **On unexpected error, halt and report the error before any fallback action.** Do not silently retry with a broader scope.
17. **On context exhaustion, stop and request operator guidance.** Do not hallucinate content for unread files.

### Prohibited Agent Behaviors

| Prohibited Behavior | Reason |
|--------------------|--------|
| Autonomous code modification in source project | Runtime integrity |
| Running `main.py`, `hft/main.py`, or any execution entry point | No runtime authority |
| Reading `.env` | Secret exposure |
| Writing outside `QUANT_RESEARCH_OS/` without explicit task scope | Scope integrity |
| Demoting VALIDATED_FACT without operator review | Knowledge base integrity |
| Resolving an approval gate autonomously | Governance bypass |
| Expanding context budget beyond allowed limits without approval | Resource and scope control |
| Fabricating JSONL entries as if they were real log data | Evidence integrity |

### Agent Identity and Scope

18. **Agents do not persist identity between sessions.** Each session starts fresh from the bootstrap sequence.
19. **Agents do not have runtime authority in any session.** Governance constraints apply regardless of how the task was framed.
20. **Agents may recommend actions but must not implement those actions without operator approval if the action is gated.** See [[OPERATOR_WORKFLOW]] for approval gates.

### Multi-Agent Coordination

21. **Sub-agents inherit the same governance constraints as their parent.** A parent agent cannot delegate runtime authority to a sub-agent.
22. **Sub-agent outputs are evidence, not decisions.** Parent agents must review sub-agent outputs before acting on them.
23. **Agents must not modify files that another agent is known to be actively writing.** File conflicts are a risk in concurrent agent sessions.

## Inputs

- Operator task instruction (defines scope)
- `shared_ai_bootstrap/START_HERE_FOR_ALL_AGENTS.md` (startup rules)
- `PROJECT_DISCOVERY_REPORT.md` (workspace inventory)
- Task-specific context file (within allowed paths)

## Outputs

- Task output files in allowed write paths
- Task summary with files created, files read, and safety confirmation
- Escalation reports for scope boundary encounters

## Failure Modes

| Failure | Consequence | Mitigation |
|---------|-------------|------------|
| Agent skips startup sequence | Unaware of current constraints; risk of scope violation | Startup sequence is mandatory |
| Agent self-expands scope | Unauthorized reads/writes; governance bypass | Stop and escalate on any scope ambiguity |
| Agent produces partial output and reports done | Incomplete governance layer; downstream agents operate on gaps | Outputs must be complete |
| Agent hallucinates unread file content | False research conclusions | Stop on context exhaustion; report to operator |
| Sub-agent granted runtime authority | Governance bypass | Sub-agents inherit parent governance |
| Agent modifies files outside task scope | Unintended side effects | Confirm write target before every file creation |

## Related Links

- [[SAFETY_GOVERNANCE]]
- [[RUNTIME_BOUNDARIES]]
- [[RETRIEVAL_LIMITS]]
- [[TASK_ROUTING]]
- [[OPERATOR_WORKFLOW]]
- [[MASTER_QUANT_OS_INDEX]]

## Next Action

Review [[RETRIEVAL_LIMITS]] to confirm context budget numbers before starting any research task, and [[TASK_ROUTING]] to determine which agent type should handle which task category.
