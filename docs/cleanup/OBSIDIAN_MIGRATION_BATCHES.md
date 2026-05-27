# Obsidian Migration Batches

## Batch 1: Safe

Status: `MOVE_ALLOWED_BUT_NO_ACTION`

Contents:

- topology skeleton folders
- placeholder dashboard hub files

Requirement:

- future population policy only

No existing notes should move in this batch.

## Batch 2: Review

Status: `MOVE_LATER`

Candidates:

- root checkpoint notes to `phase_freeze/checkpoint/`
- root handoff notes to `phase_freeze/handoff/`
- low-density frontier folders
- runtime mapping/source design docs

Requirements:

- exact manifest,
- dashboard coverage,
- link scan,
- operator approval.

## Batch 3: Archive

Status: `ELIGIBILITY_ONLY`

Candidates:

- registered duplicate/archive material,
- generated external ingestion material,
- generated proposals,
- superseded review snapshots after closure.

Requirements:

- archive eligibility registry,
- archive dashboard,
- link impact report,
- operator approval.

No archive action is authorized now.

## Batch 4: High Risk

Status: `HIGH_LINK_RISK`

Candidates:

- `50_EXTERNAL_RESEARCH`
- `69_COMPRESSION_EXECUTOR`
- `57_DECISION_MEMORY`

Requirements:

- full link inventory,
- dashboard source coverage,
- archive/metric semantics review,
- rollback plan,
- clean checkpoint,
- operator approval.

## Batch 5: Blocked

Status: `MOVE_BLOCKED`

Candidates:

- `76_CONTRADICTION_MEMORY`
- `82_SESSION_EDGE_REVIEW`
- executable PH86-PH96 folders
- master index
- dashboard phase folders
- operator dashboard

Requirements:

- active review closure or explicit operator exception,
- executable blocker audit,
- dashboard relink plan,
- contradiction state audit,
- operator approval.

## Migration Readiness

Overall: `NOT_READY`

Reason:

- only batch 1 is structurally safe,
- batch 2 needs manifests,
- batch 3 needs archive eligibility,
- batch 4 needs link/semantic audits,
- batch 5 is blocked by active state.

## Safety

Planning only. No moves, relinks, archive actions, runtime access, replay, or push.
