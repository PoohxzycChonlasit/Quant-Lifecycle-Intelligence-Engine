# Contradiction Governance Policy

Generated: 2026-05-19
Phase: 20A design and governance only

## Policy Statement

Contradictions are first-class research governance objects.

They preserve uncertainty, prevent stale truth propagation, and protect operators from treating incomplete or conflicting evidence as resolved fact.

Contradiction governance does not decide truth automatically.

## Scope

This policy applies to:

- Hermes research governance
- Quant Cognition OS research memory
- evidence promotion workflows
- operator review queues
- AI-generated summaries and interpretations
- replay/evidence lineage summaries

This policy does not apply as runtime authority.

## Non-Negotiable Boundaries

Contradiction governance must not:

- modify trading runtime
- modify replay logic
- run replay jobs
- enable live trading
- inspect or expose secrets
- mutate the protected runtime repo
- auto-promote facts
- auto-resolve contradictions
- convert an AI interpretation into ground truth

## Required Behavior

When a contradiction is detected or suspected:

1. Preserve both sides of the conflict.
2. Cite the source files or reports.
3. Record the impacted claim.
4. Assign a provisional contradiction type.
5. Assign provisional severity.
6. Queue operator review.
7. Lower or freeze confidence for impacted claims.
8. Block FACT promotion until resolved.

## Contradiction Types

- `REPLAY_CONTRADICTION`
- `STALE_PROMOTED_FACT`
- `CONFLICTING_REPLAY_CONCLUSION`
- `EVIDENCE_MISMATCH`
- `DUPLICATE_HYPOTHESIS`
- `RUNTIME_RESEARCH_MISMATCH`
- `OUTDATED_GOVERNANCE_TRUTH`
- `CONFLICTING_AI_INTERPRETATION`
- `FACT_CANDIDATE_CONFLICT`
- `SOURCE_IDENTITY_CONFLICT`

## Severity Policy

### LOW

Use when:

- duplicate or near-duplicate hypothesis
- minor wording drift
- minor metadata uncertainty

Policy:

- queue for review
- do not block unrelated work
- avoid deletion or consolidation without operator review

### MEDIUM

Use when:

- evidence linkage is incomplete
- AI summaries disagree
- research prioritization may be affected

Policy:

- lower confidence
- block promotion of impacted claim
- require operator review

### HIGH

Use when:

- replay conclusions conflict
- evidence promotion state is affected
- governance-critical policy may be stale

Policy:

- freeze impacted promotion path
- surface in research state
- require explicit operator review before reuse

### CRITICAL

Use when:

- contradiction could imply unsafe runtime action
- live-readiness or operator approval is ambiguous
- wallet, risk, strategy, execution, or replay safety could be affected

Policy:

- escalate immediately
- block propagation
- assert no runtime authority
- require operator resolution

## Lifecycle Policy

Allowed lifecycle states:

- `detected`
- `queued`
- `under_review`
- `unresolved`
- `operator_resolved`
- `archived`

Only an operator or explicitly authorized governance workflow may move a contradiction to `operator_resolved`.

Hermes may recommend a transition but must not finalize resolution without approval.

## Evidence Lineage Requirements

Every contradiction record must include, where available:

- source file
- source claim
- originating report
- report timestamp
- observation timestamp
- confidence state
- evidence references
- promotion state
- impacted maturity stage
- operator review status

Minimum evidence rule:

- at least two cited sources, or
- one source that directly conflicts with a claim under review

## Fact Promotion Rule

No fact candidate may be promoted while it has an unresolved contradiction.

Allowed behavior:

- mark as blocked by contradiction
- request additional evidence
- queue operator review

Forbidden behavior:

- automatic FACTS.md update
- automatic contradiction dismissal
- automatic claim deletion

## AI Interpretation Rule

AI-generated interpretations are not evidence by themselves.

If AI summaries conflict:

- cite the underlying source evidence
- mark the conflict as interpretation-level until evidence is compared
- do not choose a winner automatically

## Runtime Safety Rule

Any contradiction touching runtime, live readiness, replay logic, wallet, risk, strategy, or execution is at least `HIGH` severity.

If it could imply runtime action or operator approval confusion, it is `CRITICAL`.

Contradiction review must never create runtime instructions.

## Operator Review Policy

Each queued contradiction should state:

- why review is needed
- what claim is impacted
- what evidence conflicts
- what validation is needed next
- whether fact promotion is blocked
- whether runtime safety is implicated

Operator outcomes may include:

- confirmed contradiction
- false alarm
- duplicate hypothesis
- stale claim superseded
- evidence repaired
- unresolved pending more evidence
- archived as historical

## Integration Safety Policy

### Research State

May summarize active contradiction counts and highest severity.

Must not resolve contradictions.

### Evidence Promotion

Must check unresolved contradiction status before promotion.

Must block impacted fact candidates.

### Obsidian Memory

May store contradiction records and operator review notes.

Must not broad-scan or bulk-rewrite the vault.

### Replay Reports

May be cited as evidence lineage.

Must not be executed by contradiction governance.

### Governance Summaries

May surface stale-truth warnings and review queues.

Must preserve uncertainty.

## Future Implementation Guardrails

Future code phases must:

- define explicit write targets
- start with passive detection only
- avoid broad vault scans
- avoid runtime repo mutation
- avoid replay execution
- include dry-run mode first
- include operator review output before any memory integration
- include tests or fixtures that do not require runtime execution

## Stop Condition

Phase 20A stops after design and governance policy creation.

Implementation, Hermes code changes, Obsidian queue writes, and commits require later operator approval.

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
