# SEMANTIC_LINKING_RULES — Obsidian Wikilink and Cross-Linking Conventions

**Layer:** Phase 3 Governance / Cognition
**Created:** 2026-05-18
**Authority Level:** Research governance only. No runtime authority.

---

## Purpose

Define the conventions for using Obsidian-style wikilinks and cross-references within the knowledge base and governance layer. Consistent linking makes the knowledge graph navigable, reduces dead ends, and ensures context flows correctly between related notes.

## Scope

All notes in `obsidian_quant_research_os/` and all governance documents in `QUANT_RESEARCH_OS/`. Applies to all agents and the human operator.

## Rules

### Wikilink Format

1. **Use `[[NOTE_NAME]]` format for all internal links.** Use the note's filename without extension and without path prefix.
   - Correct: `[[SAFETY_GOVERNANCE]]`
   - Incorrect: `[[GOVERNANCE/SAFETY_GOVERNANCE.md]]`
2. **Use `[[NOTE_NAME|Display Text]]` format when the link text should differ from the note name.**
   - Example: `[[EVIDENCE_PROMOTION_RULES|evidence promotion ladder]]`
3. **Wikilinks are case-sensitive in Obsidian.** Use the exact filename case.

### When to Link

4. **Link when referencing a concept that has its own governance document.** If the concept is defined in this layer, link to it rather than re-defining it inline.
5. **Link on first use within a section.** Do not repeat the link for every mention — once per section is sufficient.
6. **Link to the most specific document.** If the concept is covered in both `SAFETY_GOVERNANCE` and `RUNTIME_BOUNDARIES`, link to whichever is more directly applicable.
7. **Link forward and backward.** If document A links to document B, document B should link back to A or to a common parent index.

### Required Links in All Documents

Per the governance layer standard, every document in this layer must include a `## Related Links` section. Required links:

- Every document links to `[[MASTER_QUANT_OS_INDEX]]`
- Every governance document links to `[[SAFETY_GOVERNANCE]]`
- Every cognition document links to at least one other cognition document
- Every AI_RUNTIME document links to at least one governance document

### Vault Folder Links

Use folder-level wikilinks when referencing a section of the vault, not a specific note:

- `[[00_DASHBOARD]]` — operator entry point
- `[[01_FACTS]]` — validated facts folder
- `[[02_HYPOTHESES]]` — hypotheses folder
- `[[12_CONTRADICTIONS]]` — contradictions folder

### Semantic Linking Intent

8. **Evidence links: `Source: [[NOTE_OR_PATH]]`.** When citing evidence within a note, use a Source line rather than embedding a wikilink in prose.
9. **Contradiction links: `Contradicts: [[NOTE_NAME]]`.** When a note conflicts with another, note the contradiction explicitly.
10. **Supersedes links: `Supersedes: [[OLD_NOTE_NAME]]`.** When a note replaces an older one, include this line.
11. **See also links: `See also: [[NOTE_NAME]]`.** For related but non-linked concepts.

### Prohibited Link Patterns

12. **Do not wikilink to files outside the knowledge base.** Do not use `[[polymarket/trader.py]]` or `[[.env]]` — these are not vault notes.
13. **Do not wikilink to runtime data files.** No links to JSONL paths or CSV scan logs.
14. **Do not wikilink to external URLs.** Obsidian wikilinks are internal. Use markdown links `[text](url)` for external references.
15. **Do not create circular dependency chains.** A links to B, B links to C, C links back to A is acceptable. A links to B which links back to A as the *only* link is a navigation trap — add a third node.

### Broken Link Resolution

16. **If a wikilink target does not yet exist, mark it `NEEDS_NOTE` in the Related Links section.**
   - Example: `- [[HERMES_WORKFLOW]] — NEEDS_NOTE`
17. **Do not leave silently broken links.** An unresolved wikilink in Obsidian appears as a red/gray link — it must either be created or marked `NEEDS_NOTE`.

## Inputs

- Note filenames from `MASTER_QUANT_OS_INDEX.md` and `obsidian_quant_research_os/90_MASTER_INDEX/`
- Governance document list from this layer
- Operator-directed link structure

## Outputs

- A navigable, consistent knowledge graph
- No silent dead-end links
- Explicit `NEEDS_NOTE` markers for planned but not-yet-created notes

## Failure Modes

| Failure | Consequence | Mitigation |
|---------|-------------|------------|
| Wikilinks with wrong case | Obsidian fails to resolve link; appears broken | Match exact filename case |
| Links to runtime files | Confusion between governance and runtime; potential navigation to prohibited paths | Only link within knowledge base |
| Missing backlinks | Knowledge graph becomes one-directional; context is lost | Add backlink on every cross-reference |
| Silent broken links | Agents navigate to dead ends; context missing | Mark all unresolved links `NEEDS_NOTE` |
| Over-linking (every word linked) | Note becomes noisy; important links lost in clutter | Link on first use per section only |

## Related Links

- [[KNOWLEDGE_BASE_RULES]]
- [[EVIDENCE_PROMOTION_RULES]]
- [[CONTRADICTION_RULES]]
- [[SAFETY_GOVERNANCE]]
- [[MASTER_QUANT_OS_INDEX]]

## Next Action

Apply these conventions when creating any new note. Review [[KNOWLEDGE_BASE_RULES]] for organization rules and [[CONTRADICTION_RULES]] for handling conflicting evidence.
