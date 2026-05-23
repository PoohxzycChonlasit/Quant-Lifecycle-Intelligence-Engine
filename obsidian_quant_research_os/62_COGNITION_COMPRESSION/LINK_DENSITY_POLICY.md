# Link Density Policy

## Status: ACTIVE — Phase 59E

## Cluster Density

Each scanned folder is assigned a **density ratio** = `duplicate_pairs / max_possible_pairs`.

- `max_possible_pairs = N * (N-1) / 2` where N = note count in folder
- High density indicates a folder has accumulated many similarly-titled notes
- Advisory threshold: density_ratio > 0.10 warrants operator review of that folder

## Bidirectional Density

**Bidirectional density** = fraction of directed links A→B where B also links back to A.

- Computed across all scanned graph folders
- Low bidirectional density (< 0.10) indicates a one-directional citation pattern — synthesis notes consume sources without being referenced back
- High bidirectional density (> 0.30) indicates a well-integrated knowledge graph

## Targets

| Metric                  | Target     | Warning   |
|-------------------------|------------|-----------|
| Avg cluster density     | < 0.05     | > 0.10    |
| Bidirectional density   | > 0.15     | < 0.05    |
| Orphan ratio            | < 0.20     | > 0.30    |

## Operator Response to High Density

1. Run `--duplicate-report` to get the specific pairs in the dense folder
2. Review pairs manually — many will be versioned notes (V1/V2) that can be consolidated
3. After consolidation, re-run `--compression-status` to verify density drop

## Safety

Density metrics are read-only computations. No vault mutation occurs.
