# Master Governance Index

Generated: 2026-05-19
Scope: Quant Cognition OS governance navigation
Authority: documentation and index only

## Purpose

This index is the canonical navigation layer for governance architecture in `C:\quant`.

It reduces context drift by showing which documents define repository boundaries, contradiction governance, passive observability, operator review, evidence lineage, runtime isolation, and AI workflow discipline.

## Canonical Read Order For Governance Tasks

Use the universal startup order first:

1. `shared_ai_bootstrap\START_HERE_FOR_ALL_AGENTS.md`
2. `shared_ai_bootstrap\SKILL.md`
3. `obsidian_quant_research_os\90_MASTER_INDEX\QUANT_OS_COMPACT_STATE.md`
4. `obsidian_quant_research_os\90_MASTER_INDEX\MASTER_QUANT_OS_INDEX.md`
5. one task-relevant skill only

Then use this index to select the smallest relevant governance subset. Do not broad-scan the vault.

## Repository Governance

Primary docs:

- `REPOSITORY_BOUNDARY_POLICY.md`
- `AI_REPO_GOVERNANCE_RULES.md`
- `GIT_COLLISION_INVENTORY.md`
- `REPO_GOVERNANCE_RECOMMENDATIONS.md`
- `GIT_TOPOLOGY_DISCOVERY_REPORT.md`
- `CANONICAL_REPO_ARCHITECTURE_OPTIONS.md`

Core rule:

- `C:\quant` is the meta cognition repository.
- `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1` is the protected runtime repository.
- Option C is canonical: runtime remains separate from cognition/governance.

## Contradiction Governance

Primary docs:

- `HERMES_CONTRADICTION_REVIEW_ENGINE.md`
- `CONTRADICTION_GOVERNANCE_POLICY.md`
- `PASSIVE_CONTRADICTION_SCHEMA.md`
- `CONTRADICTION_OBSERVABILITY_FLOW.md`
- `OPERATOR_REVIEW_QUEUE_SPEC.md`
- `CONTRADICTION_REVIEW_WORKFLOW.md`

Core rule:

- contradictions preserve uncertainty and queue review.
- contradictions do not decide truth automatically.
- unresolved contradictions block impacted FACT promotion.

## Observability Governance

Primary docs:

- `PASSIVE_CONTRADICTION_SCHEMA.md`
- `CONTRADICTION_OBSERVABILITY_FLOW.md`

Core rule:

- observability records candidates and lineage only.
- observability does not resolve, suppress, promote, delete, or execute.

## Operator Review Workflow

Primary docs:

- `OPERATOR_REVIEW_QUEUE_SPEC.md`
- `CONTRADICTION_REVIEW_WORKFLOW.md`

Core rule:

- operator authority controls truth transitions.
- Hermes and AI agents may summarize, queue, and preserve lineage, but may not finalize resolution without explicit operator approval.

## Evidence Lineage

Primary docs:

- `HERMES_CONTRADICTION_REVIEW_ENGINE.md`
- `PASSIVE_CONTRADICTION_SCHEMA.md`
- `OPERATOR_REVIEW_QUEUE_SPEC.md`

Required lineage concepts:

- source file
- source claim
- originating report
- timestamp lineage
- confidence state
- evidence references
- promotion state
- operator review history

## Runtime Isolation

Primary docs:

- `REPOSITORY_BOUNDARY_POLICY.md`
- `AI_REPO_GOVERNANCE_RULES.md`
- `CANONICAL_REPO_ARCHITECTURE_OPTIONS.md`
- `GIT_TOPOLOGY_DISCOVERY_REPORT.md`

Core rule:

- cognition governance cannot mutate runtime trading, replay, wallet, risk, strategy, or execution code.
- runtime repo history must remain isolated.
- no accidental monorepo merge.

## AI Workflow Discipline

Primary docs:

- `shared_ai_bootstrap\START_HERE_FOR_ALL_AGENTS.md`
- `shared_ai_bootstrap\SKILL.md`
- `AI_REPO_GOVERNANCE_RULES.md`
- `REPOSITORY_BOUNDARY_POLICY.md`

Core rule:

- bounded startup first
- one task-relevant skill only
- no broad vault scans
- no `git add .`
- exact write targets only
- stop on runtime boundary ambiguity

## Terminology Alignment

### contradiction

A reviewable signal that two or more claims, evidence records, confidence states, or governance statements may not all be simultaneously reliable.

It is not a verdict.

### evidence

A cited source, report, note, or lineage reference that supports, contradicts, or contextualizes a claim.

AI interpretation alone is not evidence.

### promoted FACT

A claim accepted into validated fact memory after evidence review and operator/governance approval.

No unresolved contradiction may exist for the impacted claim.

### unresolved state

A contradiction or evidence issue remains open and must continue to limit confidence or block promotion.

### observability

Passive recording and surfacing of signals, lineage, statuses, and review needs.

Observability does not execute or decide.

### lineage

The trace from a claim to source file, source claim, originating report, timestamp, confidence state, evidence references, and review history.

### operator resolution

A human-authorized decision about a contradiction candidate.

Resolution may classify the candidate but does not automatically mutate runtime or promote facts.

### passive detection

Bounded, non-mutating identification of possible contradiction signals.

Passive detection cannot run replay, scan broadly, suppress, delete, or resolve.

## Governance Roadmap Summary

Completed:

- repository collision inventory
- repository topology discovery
- Option C boundary normalization
- first governance baseline commit
- contradiction review engine design
- contradiction governance policy
- passive contradiction schema
- contradiction observability flow
- operator review queue specification
- contradiction review workflow
- master governance index
- governance hierarchy map

Future planned phases:

- passive detector implementation with dry-run output only
- explicit contradiction candidate JSONL store after approval
- operator-review Obsidian queue after approval
- research-state contradiction summary after approval
- evidence-promotion contradiction blocking after approval
- lineage intelligence over approved replay/evidence summaries

Non-goals:

- runtime integration
- replay execution
- automatic truth mutation
- autonomous governance execution
- broad vault scanning
- runtime repo mutation

## Future AI Onboarding Guidance

For governance tasks:

1. Read the mandatory startup files.
2. Select exactly one task-relevant skill.
3. Use this index to choose the minimal document subset.
4. Verify whether the task touches repo governance, contradiction governance, observability, operator review, or runtime isolation.
5. Confirm exact write targets.
6. Avoid broad scans.
7. Stop before any runtime, replay, git topology, or truth-transition ambiguity.

## Expansion Constraints

Future governance expansion must not introduce:

- hidden authority
- automatic truth mutation
- autonomous replay governance
- uncontrolled AI memory mutation
- runtime feedback loops
- unreviewed FACT promotion
- silent contradiction suppression
- hidden scoring systems

## Safety Confirmation

- Runtime behavior changed: No
- Live behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Runtime repo modified: No
- Contradictions auto-resolved: No
- FACT auto-promoted: No
- Merge performed: No
- Secrets exposed: No
- Replay/trading runtime executed: No
