# OPERATOR_WORKFLOW — Human Operator Workflow and Approval Gates

**Layer:** Phase 3 Governance
**Created:** 2026-05-18
**Authority Level:** Research governance only. No runtime authority.

---

## Purpose

Define the workflow for the human operator in managing, directing, and approving research activity within this workspace. Clarify which decisions require operator approval, which can be delegated to agents, and how agents should escalate when they reach a decision boundary.

## Scope

The human operator of the Quant Lifecycle Intelligence Engine. All agent-to-operator and operator-to-agent interactions within the research governance layer.

## Rules

### Operator Authority

1. **The operator is the only entity with authority to approve live execution, strategy changes, or phase advancement.** No agent can self-authorize these actions.
2. **The operator may override task scope only by explicit instruction.** Implicit scope expansion is not permitted.
3. **The operator may approve a full vault scan by explicit statement.** Without explicit approval, vault scans are forbidden per [[SAFETY_GOVERNANCE]].
4. **The operator may authorize deep research (up to 15 files) per task.** Standard tasks are capped at 7 files without approval.

### Approval Gates

The following actions require explicit operator approval before proceeding:

| Action | Approval Gate |
|--------|---------------|
| Advancing from Phase 1 to Phase 2 (inventory replay research) | Operator must confirm Phase 1 paper evidence is sufficient |
| Advancing from Phase 2 to Phase 3 (bounded multi-price inventory) | Operator must confirm Phase 2 replay evidence meets threshold |
| Advancing from Phase 3 to Phase 4 (continuous probabilistic inventory) | Operator must confirm Phase 3 paper evidence is PASS-rated |
| Full vault scan | Explicit operator approval per session |
| Deep research context budget (15 files) | Explicit operator approval per task |
| Writing to any path outside `QUANT_RESEARCH_OS/` | Explicit operator approval |
| Recommending any change to `polymarket/` or `hft/` | Operator review; no autonomous implementation |
| Any action that touches live execution paths | Operator approval plus Phase gate |

### Agent Escalation Protocol

When an agent reaches a decision boundary it cannot resolve autonomously, it must:

1. Stop the current task.
2. Report the blocking condition clearly (what was attempted, what boundary was reached).
3. Propose the minimum action needed to proceed (e.g., "request operator approval for deep research context").
4. Wait for operator instruction.

Agents must not work around approval gates by re-scoping the task, using alternative paths, or assuming implicit approval.

### Operator Daily Workflow (Recommended)

Based on available operational docs (NEEDS_EVIDENCE for current operator practice):

1. **Session start**: Read `runtime/research_state/latest_research_state.md` as compact context.
2. **Check known issues**: Read `KNOWN_ISSUES.md` from source project.
3. **Review paper session evidence**: Check latest paper session reports via offline tools.
4. **Direct research task**: Assign specific research task with explicit scope and output target.
5. **Review research output**: Review agent output before approving any next action.
6. **Update research state**: Approve or request agent to update `latest_research_state.md` if session was productive.

### Research Task Format

A well-formed research task should specify:

- **Goal**: What question is being answered or what evidence is being gathered.
- **Scope**: Which files/logs/tools are in scope.
- **Output target**: Where the output should be written (within allowed paths).
- **Evidence requirement**: What constitutes a complete result.

Poorly scoped tasks risk context overflow, governance violations, and low-quality outputs.

### Escalation vs. Autonomous Resolution

| Situation | Agent Action |
|-----------|-------------|
| Needs to read a file within allowed paths | Autonomous — read it |
| Needs to read a file in prohibited paths | Escalate to operator |
| Finds a bug in trading logic | Escalate to operator — do not patch autonomously |
| Finds a contradiction in evidence | Flag in [[CONTRADICTION_RULES]] format — do not resolve autonomously |
| Task requires live execution | Escalate — never autonomous |
| Task requires strategy modification | Escalate — never autonomous |
| Context budget about to be exceeded | Pause and report to operator |

## Inputs

- Operator task instructions
- Research outputs from agents
- `runtime/research_state/latest_research_state.md` (compact context for operator)
- Phase gate evidence from offline tools

## Outputs

- Operator approvals or denials for gated actions
- Directed research tasks
- Phase advancement decisions
- Escalation resolutions

## Failure Modes

| Failure | Consequence | Mitigation |
|---------|-------------|------------|
| Operator approves live execution without full paper evidence | Premature live exposure with unproven system | Enforce phase ladder; require PASS-rated paper evidence |
| Agent works around approval gate | Governance bypass; potential runtime interference | Agents must halt and escalate, not route around gates |
| Operator gives implicit scope expansion | Agent may over-read or over-write | Task instructions must be explicit |
| No operator review before action | Unreviewed research drives uninformed changes | Research outputs are recommendations, not directives |

## Related Links

- [[SAFETY_GOVERNANCE]]
- [[RESEARCH_DOCTRINE]]
- [[RUNTIME_BOUNDARIES]]
- [[AGENT_EXECUTION_RULES]]
- [[RESEARCH_STATE_RULES]]
- [[MASTER_QUANT_OS_INDEX]]

## Next Action

Ensure all approval gates listed above are communicated to all agents operating in this workspace before any phase advancement task is assigned.
