# Obsidian Restore Checklist

## Scope

Checklist for future restore/rollback validation. Planning only.

## Pre-Restore Stop Conditions

- Operator approval missing.
- Clean checkpoint commit missing.
- Move manifest missing.
- Link inventory missing.
- Dashboard snapshot missing.
- Active review snapshot missing.
- Affected batch is unclear.

## Restore Checklist

### 1. Git State

- Confirm current branch.
- Confirm checkpoint commit/tag.
- Record `git status`.
- Identify uncommitted files.

### 2. Path Restore

- Compare old path -> new path manifest.
- Restore only affected batch.
- Confirm no duplicate paths.
- Confirm no missing files.

### 3. Broken Link Recovery

- Validate active contradiction links.
- Validate SESSION_EDGE links.
- Validate executable blocker links.
- Validate external research links.
- Validate archive/compression links.

### 4. Dashboard Recovery

- Validate master dashboard.
- Validate operator dashboard.
- Validate contradiction dashboard.
- Validate SESSION_EDGE dashboard.
- Validate executable dashboard.
- Validate archive dashboard.

### 5. Index Recovery

- Validate source folder indexes.
- Validate destination folder indexes.
- Validate old-path redirect/index notes if used.
- Validate master index references.

### 6. Archive Rollback

- Confirm no active note is archived.
- Confirm archive manifest matches files.
- Confirm archive registry semantics are unchanged.
- Confirm active metric exclusion remains intact.

### 7. Active State Validation

- `CM-20260525-CA5703` state preserved.
- SESSION_EDGE review state preserved.
- Executable truth state preserved.
- Executable blockers preserved.
- Governance/promotional state preserved.

### 8. Final Validation

- Search for old/new path references.
- Compare link inventory diff.
- Confirm no truth promotion.
- Confirm no executable approval.
- Confirm no runtime access.
- Operator signs off before resuming.

## Safe Validation Order

1. Git state.
2. Path existence.
3. Active review links.
4. Executable blocker links.
5. Dashboard links.
6. Index links.
7. Archive registry semantics.
8. Link inventory diff.
9. Operator signoff.

## Stop Conditions During Restore

- active review link unresolved,
- executable blocker link unresolved,
- dashboard hub inaccessible,
- master index broken,
- archive registry mismatch,
- unexpected file deletion,
- unapproved truth/executable state change.

## Safety

Checklist only. No restore action is authorized now.
