# Obsidian Rollback Plan

## Scope

Rollback planning only. No migration, relink, move, archive, delete, runtime access, replay, or push is authorized.

## Rollback Readiness

`NOT_READY`

Reasons:

- migration readiness is `NOT_READY`,
- active review folders remain open,
- dashboard hub is placeholder-only,
- link inventory is incomplete,
- no operator-approved move manifest exists,
- no rollback checkpoint commit exists for a future migration.

## Rollback Strategy

Any future migration must be reversible by batch. Rollback must restore:

- original folder paths,
- original note paths,
- original dashboard links,
- original index links,
- active review links,
- archive registry semantics,
- git working tree state.

## Migration Checkpoints

| checkpoint | required artifact |
|---|---|
| preflight | clean git status and operator approval |
| manifest | exact old path -> new path map |
| link inventory | source references by folder and note |
| dashboard snapshot | master/dashboard link snapshot |
| index snapshot | all source and destination indexes |
| archive snapshot | archive registry and isolation status |
| active review snapshot | contradiction/session/executable active state |
| rollback script plan | non-destructive restore sequence |

## Operator Stop Conditions

Stop any future migration if:

- `CM-20260525-CA5703` remains active and affected,
- executable blocker state would move without approval,
- master index or dashboard links cannot be validated,
- archived duplicate exclusion semantics are uncertain,
- external research references cannot be mapped,
- git status is dirty beyond approved migration files,
- rollback plan is missing,
- operator approval is absent.

## High-Risk Rollback Groups

- `50_EXTERNAL_RESEARCH`
- `69_COMPRESSION_EXECUTOR`
- `57_DECISION_MEMORY`
- `76_CONTRADICTION_MEMORY`
- `82_SESSION_EDGE_REVIEW`
- executable PH86-PH96 folders
- `90_MASTER_INDEX`
- `00_DASHBOARD`

## Future Rollback Batches

1. Topology-only rollback.
2. Phase-freeze checkpoint/handoff rollback.
3. Frontier low-density rollback.
4. Runtime mapping docs rollback.
5. External/archive rollback.
6. Memory/decision rollback.
7. Executable/contradiction/review rollback.
8. Master/dashboard relink rollback.

## Safe Validation Order

1. Git working tree.
2. File existence by manifest.
3. Active contradiction links.
4. SESSION_EDGE review links.
5. Executable blocker links.
6. Dashboard links.
7. Master index links.
8. Archive registry semantics.
9. Search/link inventory diff.

## Safety

Planning only. No changes are authorized.
