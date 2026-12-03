---
name: capability-writing
description: Read before writing or editing a capability (docs/capabilities/). Defines EARS sentence templates for business rules, references to enforcing checks, scope boundaries and interface contracts.
---

# Capability Writing

A capability is the current contract of one feature area: what the system guarantees. Start from the `capability`
template.

## Business Rules

Write each rule as one EARS sentence with an RFC 2119 keyword. Choose the template by what triggers the rule:

| Template | Trigger | Illustrative example |
| --- | --- | --- |
| `<system> MUST <response>` | Always | The exporter MUST write UTF-8. |
| `WHEN <event>, <system> MUST <response>` | An event | WHEN an import finishes, the exporter MUST print one summary line. |
| `WHILE <state>, <system> MUST <response>` | A state | WHILE a lock is held, the exporter MUST refuse a second run. |
| `IF <unwanted condition>, THEN <system> MUST <response>` | An error or invalid input | IF the input is empty, THEN the exporter MUST exit `2` with `INPUT_EMPTY`. |
| `WHERE <feature or setting>, <system> MUST <response>` | An optional feature | WHERE `--dry-run` is given, the exporter MUST write no file. |

- Combine clauses when a rule needs them: `WHILE <state>, WHEN <event>, ...`.
- Keep one response per rule; split a rule with two responses into two numbered rules.
- Start each rule with a short bold name: `1. **Name**: ...`.
- End a rule a check enforces with that check: `RULE-<slug>` or a test path.

## Rule IDs

A column-0 numbered item that opens with a bold name is a rule, and its bold name is the source of its ID
`<CAP ID>#<slug>`: the name lower-cased, code-span text kept without backticks, apostrophes dropped, accents folded
to ASCII and every other run of characters turned into one `-`. `` **Use `--force` now** `` gives `use-force-now`.

- Keep each bold name short and unique within the document; `RULE-capability-rule-ids` reports a slug two rules
  share or a name that yields none.
- Put any marker or note after the closing `**`: text outside the bold span never changes the ID.
- Cite a rule as `` `<CAP ID>#<slug>` `` in a code span, never by its number.
- Give an unnamed numbered item a bold name when something must point at it; bullets and nested items are never
  rules.
- When renaming a rule, update every citation of its old ID in the same change: the ID changes and no alias keeps
  the old one. Search the old `<CAP ID>#<slug>` across the repository, because `RULE-document-reference` reports a
  stale citation only in documents, steering files and quick references, not in bundle assets, source comments or
  docstrings.

## Scope and Interfaces

- Name each In-Scope responsibility once. Name the owner of each Out-of-Scope item: another capability or an
  external system.
- List interfaces exactly: commands with flags, output kinds, exit and error codes, payload fields.

## What Stays Out

A capability states what a consumer can observe or rely on. Leave out the rest and route it by the fact-type table
in `living-spec-writing`:

- Implementation pseudocode and internal algorithm steps go to a design, or stay in the source alone.
- A format only the implementation reads back goes to a design datasheet.
- Command, flag and code syntax beyond the interface list goes to a reference page.
- A paragraph another document owns becomes one sentence citing that owner by full ID.
