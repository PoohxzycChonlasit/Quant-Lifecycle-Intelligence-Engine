# Obsidian Normalization Phases

## Phase 1: Indexes

Status: started by OBS-A.

Goal:

- Ensure every high-priority folder has an index.
- Keep all current paths stable.
- Add missing indexes only.

Exit criteria:

- high-priority folder index coverage verified
- no active review folder lacks an index
- master index knows where future index hub will live

## Phase 2: Dashboard

Status: planned by OBS-B.

Goal:

- Define dashboard hub.
- Normalize dashboard ownership.
- Link indexes into dashboards.

Exit criteria:

- master dashboard hub planned or created in a future approved phase
- review dashboard plan exists
- executable/session/frontier/memory dashboard ownership is clear

## Phase 3: Archive

Status: planned by OBS-C.

Goal:

- Define archive eligibility.
- Separate generated/archive pressure from active review memory.
- Preserve audit lineage.

Exit criteria:

- archive eligibility registry exists
- link impact review exists
- archive dashboard coverage exists
- operator approval manifest exists

## Phase 4: Folder Migration

Status: not authorized.

Goal:

- Migrate approved folders/files into normalized topology.

Required before execution:

- exact source and destination manifest
- link preservation plan
- rollback plan
- operator approval

Prohibited now:

- moves
- renames
- deletes
- archives
- rewrites

## Phase 5: Dashboard Relink

Status: not authorized.

Goal:

- Update dashboards and indexes to point to migrated locations.

Required before execution:

- folder migration complete
- link validation report
- old path redirect/index notes if needed
- operator approval

## Phase 6: Cleanup Validation

Status: not authorized.

Goal:

- Validate no active review, blocker, dashboard, or memory link was broken.

Validation checklist:

- master dashboard opens all domain dashboards
- active SESSION_EDGE links resolve
- active executable blocker links resolve
- contradiction memory links resolve
- archive manifests match moved files
- no truth or executable state changed

## Safe Migration Order

1. Index-only recovery.
2. Dashboard hub and domain dashboard planning.
3. Archive eligibility registry.
4. Link impact review.
5. Archive/dashboard coverage.
6. Operator approval.
7. Migrate low-risk generated/archive material first.
8. Migrate root checkpoint/handoff only after phase-freeze index.
9. Delay active review and blocker folders until last.
10. Validate dashboards and active links.

## Safety

Planning only. No runtime access, replay, push, moves, renames, archive actions, deletes, or dashboard relinks are authorized.
