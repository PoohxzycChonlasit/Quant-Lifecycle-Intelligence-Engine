# Compact-State Retrieval Discipline

Generated: 2026-05-19
Phase: 21A design and observability only
Authority: retrieval discipline, no autonomous memory mutation

## Purpose

Compact-state retrieval discipline defines how Hermes and AI agents should retrieve research memory without broad scans, context explosion, stale truth propagation, or runtime mutation.

## Core Rule

Start compact. Retrieve narrowly. Preserve uncertainty.

The compact state is the first research-memory entry point after mandatory startup.

## Mandatory Startup Path

Every task starts with:

1. `shared_ai_bootstrap\START_HERE_FOR_ALL_AGENTS.md`
2. `shared_ai_bootstrap\SKILL.md`
3. `obsidian_quant_research_os\90_MASTER_INDEX\QUANT_OS_COMPACT_STATE.md`
4. `obsidian_quant_research_os\90_MASTER_INDEX\MASTER_QUANT_OS_INDEX.md`
5. exactly one task-relevant skill

After that, retrieve only task-relevant documents.

## Retrieval Model

```text
startup files
  -> compact state
  -> master index
  -> one task skill
  -> governance/memory index pointer
  -> bounded task documents
  -> cited answer or safe write target
```

## Retrieval Discipline Rules

### No Broad Scans

Do not scan the whole vault or workspace unless the operator explicitly approves deep research.

Use:

- compact state
- master index
- task-relevant skill
- governance index
- bounded file list

### Scoped Retrieval Only

Before reading additional files, identify:

- task category
- exact document family
- reason each file is needed
- context budget impact

### Compact-State-First Cognition

Use compact state to learn:

- current research phase
- active blockers
- weak signals
- highest priority action
- safety state
- contradiction/replay/evidence posture

Do not rederive everything from scratch.

### Deterministic Startup Retrieval

Startup read order is fixed.

Do not replace startup files with ad hoc docs.

Do not select multiple primary skills.

### Context Budget Protection

Prefer indexes and summaries before primary notes.

Escalate to deeper reads only when:

- source evidence is required
- operator asks for detailed analysis
- contradiction or safety review needs lineage

### Stale-Memory Protection

Before reusing a claim, check:

- confidence state
- last reviewed timestamp if available
- contradiction state
- evidence lineage
- promotion state

Do not treat old summaries as current facts without review.

### Runtime Boundary Protection

Do not inspect runtime trading code for cognition memory tasks.

Runtime evidence may be referenced only through approved reports, summaries, or operator-provided paths.

## AI Retrieval Workflow

1. Confirm workspace root is `C:\quant`.
2. Read mandatory startup docs.
3. Select one skill.
4. Classify task:
   - governance
   - contradiction
   - research memory
   - evidence promotion
   - operator workflow
   - repo boundary
5. Use `MASTER_GOVERNANCE_INDEX.md` or future memory index only when relevant.
6. Read the minimum additional docs.
7. Preserve source references in outputs.
8. Stop before runtime, replay, or truth-transition ambiguity.

## Avoiding Context Explosion

Use these limits by default:

- startup: 4 files
- skill: 1 file
- normal task: bounded to task docs
- deep research: requires operator approval
- full vault scan: forbidden without explicit approval

Summarize rather than copy.

Reference documents by path rather than loading every linked file.

## Stale-Memory Propagation Controls

A claim should not be reused as reliable if:

- confidence is `LOW`, `WEAK_SIGNAL`, `HYPOTHESIS`, `NEEDS_EVIDENCE`, `UNRESOLVED`, or `STALE`
- contradiction is active
- evidence lineage is missing
- replay context is obsolete
- governance policy has changed

Allowed behavior:

- cite as unresolved or needs evidence
- request review
- recommend next validation step

Forbidden behavior:

- promote to fact
- hide uncertainty
- convert memory into runtime instruction

## Future Index Retrieval Schema

```yaml
retrieval_request:
  task_id: "optional"
  task_type: "research_memory"
  selected_skill: "MARKET_MEMORY_SKILL.md"
  compact_state_read: true
  requested_topics:
    - "replay_evidence"
    - "contradiction"
  max_documents: 5
  excluded_boundaries:
    - "runtime_repo"
    - "secrets"

retrieval_result:
  documents:
    - path: "obsidian_quant_research_os/..."
      reason: "needed for evidence lineage"
      confidence_state: "WEAK_SIGNAL"
      stale_state: false
  unresolved_contradictions:
    - "CR-YYYYMMDD-0001"
  safety:
    runtime_authority: false
    broad_scan: false
```

## Integration Boundaries

### Research Memory Index

May provide:

- bounded pointers
- topics
- stale flags
- contradiction references

Must not:

- rewrite source notes
- decide truth

### Compact State

May summarize:

- current state
- retrieval pointers
- unresolved blocker counts

Must not:

- become a hidden authority layer

### Contradiction Governance

May inform retrieval:

- do not reuse impacted claim as settled
- surface unresolved contradiction

Must not:

- resolve contradiction automatically

### Evidence Promotion

May inform retrieval:

- maturity state
- promotion block

Must not:

- promote facts based on retrieval alone

### Runtime Repository

Must remain out of scope unless a future operator-approved runtime task explicitly changes scope.

## Future Roadmap

### Phase A: Passive Indexing

Create passive memory index records over approved docs only.

### Phase B: Scoped Retrieval

Use index records to retrieve small document sets for a task.

### Phase C: Replay/Evidence Linkage

Link memory records to approved replay/evidence summaries without replay execution.

### Phase D: Contradiction-Aware Retrieval

Surface unresolved contradictions before claim reuse.

### Phase E: Research Continuity Intelligence

Detect stale memory, missing lineage, and continuity gaps for operator review.

## Non-Goals

- runtime integration
- replay execution
- autonomous memory rewriting
- hidden ranking authority
- FACT auto-promotion
- contradiction auto-resolution
- broad vault scan
- secret inspection

## Phase 21A Status

This document is design only.

No retrieval engine was implemented.
No index was created.
No compact state was modified.
No runtime repo files were inspected or modified.
No replay jobs were run.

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
