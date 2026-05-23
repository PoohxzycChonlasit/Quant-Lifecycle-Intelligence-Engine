# Decision Memory

phase: 57C
scope: research_only
authority: advisory_only

## Purpose

Decision Memory stores durable research governance decisions beneath Hermes. It converts operator-reviewed research outcomes into searchable decision records without promoting truth, changing runtime behavior, or executing replay.

## Structure

- `ACCEPTED/`: operator-reviewed accepted research decisions.
- `REJECTED/`: proposals, syntheses, or reasoning paths rejected for research use.
- `INVALIDATED/`: reasoning, assumptions, or claims contradicted by later evidence.
- `ARCHIVED/`: retired paths that are no longer active but are not necessarily false.
- `OPERATOR_DECISIONS/`: explicit human operator decisions governing future research behavior.

## Record Governance

Decision records are advisory governance metadata. They must include source links, reason, uncertainty status, operator review status, and safety flags. They do not authorize trading, replay execution, protected repo access, runtime changes, or fact promotion.

## Safety

- Runtime behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Runtime repo modified: No
- Protected runtime repo scanned: No
- Protected runtime repo modified: No
- Replay/trading runtime executed: No
- Truth promoted: No
- Vault auto rewrite performed: No
