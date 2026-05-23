# Compression Safety

## Status: ACTIVE — Phase 59E

## Absolute Constraints

The compression and graph repair engines are **read-only governance tools**. They MUST NEVER:

- Delete any note
- Merge any notes
- Rewrite any `[[wikilinks]]`
- Move any file
- Create any new notes
- Modify any vault file whatsoever

All outputs go to `outputs/compression/` and `outputs/graph_repair/` — directories outside the vault proper.

## Safety Flags (Verified at Runtime)

Every `compression_status.json` and `graph_repair_status.json` output contains a `safety` block:

```json
"safety": {
  "notes_deleted": false,
  "notes_merged": false,
  "links_rewritten": false,
  "notes_moved": false,
  "vault_mutated": false,
  "runtime_modified": false,
  "trading_modified": false
}
```

Any non-false value in the safety block is a critical violation.

## Operator-Only Actions

All remediation is **manual, operator-initiated**:

1. Operator reads the advisory report
2. Operator decides which action to take (merge, archive, link)
3. Operator manually edits vault notes
4. Operator re-runs the monitoring command to verify improvement

## Audit Trail

- `outputs/compression/compression_status.json` — `generated_at` timestamp
- `outputs/graph_repair/graph_repair_status.json` — `generated_at` timestamp

These timestamps provide a compressed governance audit trail without requiring vault mutation.
