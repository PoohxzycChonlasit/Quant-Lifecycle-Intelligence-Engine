# Graph Color Model

## How to Apply in Obsidian Graph View

Obsidian Graph View supports custom color groups through **Settings → Graph View → Groups**.

Each group is defined by a query (path, tag, or file name pattern) and a color.

---

## Color Group Configuration

Copy and apply these groups in **Graph View → Groups → Add group**:

### Group 1 — Novel Synthesis (PURPLE)
```
Query: path:52_NOVEL_SYNTHESIS
Color: #a855f7
```

### Group 2 — Emergent Frontiers (RED)
```
Query: path:53_EMERGENT_FRONTIERS
Color: #ef4444
```

### Group 3 — Proposals (ORANGE)
```
Query: path:18_COGNITION_PROPOSALS
Color: #f97316
```

### Group 4 — Lifecycle / Replay (YELLOW)
```
Query: path:05_LIFECYCLE OR path:04_REPLAY OR path:15_REPLAY_COGNITION OR path:40_LONG_HORIZON_CONTINUITY
Color: #eab308
```

### Group 5 — External Research (GREEN)
```
Query: path:50_EXTERNAL_RESEARCH
Color: #22c55e
```

### Group 6 — Microstructure / Inventory (CYAN)
```
Query: path:06_MICROSTRUCTURE
Color: #06b6d4
```

### Group 7 — Machine Artifacts (GREY)
```
Query: path:bridge_syntheses OR path:discovery_candidates OR path:manual_intake
Color: #6b7280
```

### Group 8 — Canonical Entities (BLUE)
```
Query: path:17_CANONICAL_ENTITIES
Color: #3b82f6
```

### Group 9 — Contradictions (DARK RED)
```
Query: path:12_CONTRADICTIONS OR path:19_FRONTIER_PRESSURE
Color: #b91c1c
```

### Group 10 — Facts / Hypotheses (TEAL)
```
Query: path:01_FACTS OR path:02_HYPOTHESES
Color: #14b8a6
```

---

## Semantic Color Rationale

| Color | Semantic | Meaning |
|-------|----------|---------|
| 🟣 Purple | Novel Synthesis | High-level cognition emergence |
| 🔴 Red | Emergent Frontiers | Unknown territory, future research |
| 🟠 Orange | Proposals | Pending review, action required |
| 🟡 Yellow | Lifecycle/Replay | Core domain: timing, continuity |
| 🟢 Green | External Research | Outside signals, ingestion inputs |
| 🔵 Cyan | Microstructure | Execution layer, inventory, quote |
| ⚫ Grey | Machine Artifacts | Generated noise, hide by default |
| 🔵 Blue | Entities | Canonical knowledge anchors |
| 🔴 Dark Red | Contradictions | Tension zones, investigation needed |
| 🩵 Teal | Facts/Hypotheses | Verified knowledge, working theory |

---

## Force Graph Settings (Recommended)

For the global graph, these settings reduce visual noise:

```
Node size: 5
Link thickness: 1
Link opacity: 0.4
Center force: 0.3
Repel force: 15
Link force: 1
Animate: off
```

---

## Governance

- truth_status: unverified
- advisory_only: true
- No runtime changes implied by color groups.
