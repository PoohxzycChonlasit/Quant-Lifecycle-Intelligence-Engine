# Executable Cognition Notifications

Created: 2026-05-26

Status: canonical Hermes notification design

Runtime source repo: `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1`

Memory scope: cognition only. No runtime data is stored here.

Related: [[EXECUTABLE_OBSERVATORY]], [[EXECUTABLE_INGEST_MAPPING]], [[EXECUTABLE_BLOCKER_TAXONOMY]], [[EXECUTABLE_TRUTH_FRONTIER]], [[HERMES_EXECUTABLE_INGEST_RULES]], [[EXECUTABLE_UNLOCK_CONDITIONS]], [[Path Truth]], [[Replay]], [[Lifecycle]], [[Hermes cognition]], [[Research frontier]]

## Current State

```text
SIGNAL_MODE / EVIDENCE_FARMING
EXECUTABLE_TRUTH_NOT_REACHED
EXECUTABLE_PNL = BLOCKED / N_A
GROWTH_MODE = BLOCKED
```

Notifications must preserve:

- paper != executable
- signal != growth
- path truth != executable truth
- dust != executable

This is a design note only. It does not implement Telegram, runtime alerts, or automation.

## Notification Classes

| Class | Purpose | Priority | Default Cooldown | Notify When |
|---|---|---|---|---|
| `BLOCKER_ALERT` | confirm a major executable blocker persists or worsens | P2 | daily digest unless severe | blocker count rises materially, or a blocker prevents a misleading promotion |
| `UNLOCK_PROGRESS` | announce a blocker weakening without approval | P1 | once per new unlock type per day | first MOS pass, first direct path join, first fill/cancel/partial-fill field |
| `EXECUTABLE_FRONTIER` | summarize movement toward executable truth | P1 / P2 | daily digest, weekly synthesis | candidate pressure changes or multiple unlocks cluster |
| `DUST_CLUSTER` | warn that trades remain simulation-only dust | P2 | daily digest | dust rate remains high, or all rows fail MOS |
| `MOS_PROGRESS` | track minimum-size frontier | P1 for first pass, P2 thereafter | first occurrence immediate, then daily | MOS1/MOS3/MOS5 clear rates change |
| `PATH_JOIN_PROGRESS` | track path lineage maturity | P1 for first direct join, P2 thereafter | first occurrence immediate, then daily | direct path join rate changes from zero or regresses |

Priority labels:

| Priority | Meaning | Delivery |
|---|---|---|
| P0 | safety-critical contradiction or false executable approval risk | immediate, rare |
| P1 | first unlock or major frontier transition | immediate or next operator digest |
| P2 | useful blocker state / daily cognition update | daily digest |
| P3 | background context / no state change | weekly digest only or suppress |

## Templates

### BLOCKER_ALERT

```text
EXEC BLOCKER
Status: executable_pnl BLOCKED / N_A
Blocker: {blocker_name}
Evidence: {count}/{total} rows affected
Truth: SIGNAL_MODE / PAPER_SIMULATED
Action: keep as blocker evidence; do not promote executable PnL.
```

Example:

```text
EXEC BLOCKER
Status: executable_pnl BLOCKED / N_A
Blocker: minimum size failure
Evidence: 77/77 rows below MOS1
Truth: SIGNAL_MODE / PAPER_SIMULATED
Action: ingest as dust/blocker evidence only.
```

### UNLOCK_PROGRESS

```text
EXEC UNLOCK WATCH
Unlock: {unlock_name}
Evidence: {metric_change}
Still blocked by: {remaining_blockers}
Truth: {truth_level}
Action: record frontier progress, not executable approval.
```

Example:

```text
EXEC UNLOCK WATCH
Unlock: first MOS1 pass observed
Evidence: MOS1 clear rate moved from 0% to >0%
Still blocked by: MOS authority, fill truth, cancel truth, partial-fill truth
Action: record unlock evidence only.
```

### EXECUTABLE_FRONTIER

```text
EXEC FRONTIER
Stage: {stage}
Signal evidence: {signal_count}
Blockers: {top_blockers}
Unlocks: {recent_unlocks}
Executable evidence: {blocked_or_approved}
Growth: BLOCKED
```

### DUST_CLUSTER

```text
DUST CLUSTER
Rows: {dust_rows}/{total_rows}
MOS: MOS1 {mos1_clear}, MOS3 {mos3_clear}, MOS5 {mos5_clear}
Read: simulation-only signal evidence
Action: do not ingest as executable PnL.
```

### MOS_PROGRESS

```text
MOS PROGRESS
MOS1 clear: {mos1_clear}/{total}
MOS3 clear: {mos3_clear}/{total}
MOS5 clear: {mos5_clear}/{total}
Confidence: {SAFE|PARTIAL|BLOCKED}
Read: {blocker_or_unlock}
```

### PATH_JOIN_PROGRESS

```text
PATH JOIN
Direct joins: {direct}/{total}
Proxy joins: {proxy}/{total}
Blocked joins: {blocked}/{total}
Read: path lineage {BLOCKED|PARTIAL|IMPROVING}
Executable PnL: still blocked unless all approval dependencies exist.
```

## Priority

### P0: False Approval Risk

Use only when a note, digest, report, or operator surface would imply:

- executable PnL approval without required evidence
- Growth Mode readiness
- live profitability
- paper fill as live fill truth
- proxy path truth as direct continuity

P0 notifications should be rare and corrective.

### P1: First Unlocks

Use for first occurrence of:

- first MOS1 pass
- first MOS3/MOS5 pass
- first direct path-truth join
- first fill truth field
- first cancel truth field
- first partial-fill truth field
- first nonzero executable candidate count

P1 still says:

```text
NOT_EXECUTABLE_APPROVAL
```

### P2: Persistent Blockers

Use for daily status:

- dust cluster persists
- MOS failures persist
- path joins remain proxy-only
- fill/cancel/partial-fill truth remains missing
- executable PnL remains blocked despite signal PnL movement

### P3: Background Context

Use for weekly or manual review only:

- no material blocker change
- same dust/MOS/path state as previous digest
- low-sample observations without state transition

## Cooldown

| Class | Cooldown Rule |
|---|---|
| `BLOCKER_ALERT` | once per blocker per day, unless P0 contradiction risk |
| `UNLOCK_PROGRESS` | once per unlock type per day; repeat only on new threshold |
| `EXECUTABLE_FRONTIER` | daily digest plus weekly synthesis |
| `DUST_CLUSTER` | daily digest only unless dust rate crosses a configured threshold |
| `MOS_PROGRESS` | immediate on first pass; then daily aggregate |
| `PATH_JOIN_PROGRESS` | immediate on first direct join; then daily aggregate |

Dedup key shape:

```text
notification_class + blocker_or_unlock + date + truth_level
```

Examples:

```text
DUST_CLUSTER:MOS1_FAIL:2026-05-26:SIGNAL_MODE
UNLOCK_PROGRESS:FIRST_PATH_DIRECT_JOIN:2026-05-26:SIGNAL_MODE
```

## Aggregation

Aggregate before notifying whenever possible.

Required aggregation dimensions:

- date
- run_id
- asset
- side
- session_hour_utc
- lifecycle_phase
- price_bucket
- MOS scenario
- path join status
- truth level

Daily aggregation should include:

- total rows
- signal rows
- dust rows
- MOS1/MOS3/MOS5 clear and reject counts
- path direct/proxy/blocked counts
- fill/cancel/partial-fill coverage
- executable candidate count
- executable PnL approval count

Weekly aggregation should include:

- trend in dust rate
- trend in MOS clear rate
- trend in path direct join rate
- first/last unlock events
- persistent blockers
- remaining unlock conditions
- Hermes ingest status

## Anti Spam

Suppress notifications when:

- the same blocker repeats without count or rate change
- evidence is below minimum sample and not a first unlock
- the message would restate `EXECUTABLE_PNL = BLOCKED` without new evidence
- a daily digest will cover the same fact
- the fact is only a raw scan/debug event
- the fact would require runtime implementation to interpret safely

Require aggregation for:

- repeated dust rows
- repeated MOS rejects
- repeated proxy path joins
- repeated missing fill/cancel/partial-fill truth

Immediate alerts are reserved for:

- first unlocks
- contradiction / false approval risk
- regression from direct/strong evidence back to proxy/blocked evidence

## Telegram Ideas

Telegram copy should be short, explicit, and non-promotional.

Allowed:

```text
EXEC BLOCKER: 77/77 rows remain dust under MOS1/MOS3/MOS5. executable_pnl stays N/A.
EXEC UNLOCK WATCH: first MOS1 pass observed. Still blocked by fill/cancel/partial-fill truth.
PATH JOIN WATCH: direct path join rate moved above 0%. Not executable approval.
```

Blocked:

```text
EXECUTABLE PNL PROFITABLE
GROWTH READY
LIVE READY
MOS PASS = EXECUTABLE EDGE
PATH DIRECT = EXECUTABLE PNL
```

Telegram footer for all executable cognition messages:

```text
Truth: SIGNAL_MODE / PAPER_SIMULATED | Growth: BLOCKED
```

## Hermes Digest Ideas

### Daily Digest

```text
EXECUTABLE TRUTH DAILY
Mode: SIGNAL_MODE / EVIDENCE_FARMING
Rows: {rows_total}
Signal PnL: signal evidence only
Dust: {dust_rows}/{rows_total}
MOS clear: M1 {mos1_clear}, M3 {mos3_clear}, M5 {mos5_clear}
Path joins: direct {direct}, proxy {proxy}, blocked {blocked}
Fill truth: {fill_truth_status}
Cancel truth: {cancel_truth_status}
Partial fill: {partial_fill_status}
Executable PnL: BLOCKED / N_A
Growth: BLOCKED
```

### Weekly Digest

```text
EXECUTABLE FRONTIER WEEKLY
Trend: {frontier_direction}
Persistent blockers: {top_blockers}
Unlocks observed: {unlock_list}
Regressions: {regression_list}
Next safe frontier: {next_research_step}
Hermes ingest: signal + dust + blocker + unlock evidence only
```

## Operator Value

The notification layer should help the operator answer:

- Are we still signal-only?
- Did any trade clear practical size?
- Did a blocker weaken?
- Did path truth become directly joinable?
- Did fill/cancel/partial-fill truth appear?
- Is executable PnL still blocked?
- Is any surface accidentally implying Growth Mode?

Good notifications reduce ambiguity. They do not create urgency where no operator action exists.

## What Not To Notify

Do not notify:

- every trade close
- every paper PnL movement
- every repeated dust row
- every repeated MOS fail
- every repeated missing fill/cancel/partial-fill field
- raw orderbook/debug details
- proxy path joins as if they were direct joins
- paper simulated fill as if it were live fill
- signal PnL as executable PnL
- Growth Mode readiness
- live profitability
- live readiness

Do not use positive alert framing for:

- blocked executable PnL
- dust clusters
- assumed MOS
- proxy joins
- paper-only fills

## Notification Rule

Hermes should notify only when one of these is true:

1. A blocker state changes materially.
2. An unlock appears for the first time.
3. A contradiction could cause false executable approval.
4. A daily or weekly digest can compress many facts into one operator-useful message.

Otherwise, update memory silently.

