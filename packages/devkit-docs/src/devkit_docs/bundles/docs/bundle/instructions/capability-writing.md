---
name: capability-writing
description: Read before writing or editing a capability (docs/behavior/capabilities/) or a rule of an invariant document. Defines EARS sentence templates, markers and IDs of rules, references to enforcing checks, scope boundaries and interface contracts.
---

# Capability Writing

Add a helper's guarantees to the capability that owns its feature area. If none fits, start from the `capability`
template. If no use case depends on the capability, keep `usecases: []`.

A capability states its purpose, its scope, the invariant documents it follows and its interface. It holds behavior
rules only for a subject without an invariant document. If the subject has one, list its ID in `invariants:`, edit the
rule only there and cite it where the interface depends on it; `invariant-writing` tells rule from presentation.
Interface commitments stay rules of the capability.

The sections on rules, markers and rule IDs hold for both kinds; `<document ID>` is the ID of either.

## Business Rules

State only supported guarantees. Omit cache insertion order unless the public contract promises it.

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
- If the capability's `entrypoints` are too broad for a rule, end the rule with one indented line `Entrypoints:`
  followed by comma-separated code spans of the workspace-relative files that build it; omit the line otherwise.
  An invariant document has no `entrypoints`, so any of its rules may carry the line.

## Planned and Partial Rules

- Mark a rule that is not built yet with a bare `[planned]` after its bold name and colon:
  `3. **Name**: [planned] WHEN ...`. Name no work item in the marker: `[planned: <ID>]` is a malformed marker that
  still reads as planned, and its ID is no reference. Never put a colon after the bracket: `[...]:` reads as a link
  label, not a marker.
- In a planned rule, cite only documents that exist; leave citations of documents still to be written to the
  work's own records.
- Write a changed rule as a planned rule under a new name whose first sentence is `Replaces **<current name>**.`;
  keep the current rule until the change lands.
- If the whole contract of a document is not built yet, set its `status: planned` instead of marking every
  rule; each of its rules then reports as planned whatever its marker.
- Mark a rule that holds only in part as a lasting state with `[partial]` and state the limit in one sentence.
  Write remaining work as a separate planned rule. If a change only lifts that limit, write no planned rule: when it
  lands, remove `[partial]` and the limit sentence, so the rule ID stays.
- A test MAY name the rule it checks with `@pytest.mark.contract("<document ID>#<slug>")`; add one for a high-value
  invariant. No rule needs a test link, and `planned` and `partial` are the only markers.
- When the work lands, remove the marker, delete the rule it replaces, drop the `Replaces` sentence and give the
  replacement the replaced rule's name unless the change intends a new one, so the rule ID stays. If a model
  represents the replacement, keep its own name (`invariant-writing`).

## Rule IDs

A column-0 numbered item that opens with a bold name is a rule, and its ID is `<document ID>#<slug>`. Without an
explicit ID, the bold name is the source of the slug: code-span text kept without backticks, apostrophes (`'` and U+2019 `’`)
dropped, accents folded to ASCII and other non-ASCII characters dropped, the name lower-cased, every other run of
characters outside `a-z` and `0-9` turned into one `-`, and `-` trimmed at both ends. `` **Use `--force` now** ``
gives `use-force-now`.

- Keep each bold name short and unique within the document; `RULE-capability-rule-ids` reports a slug two rules
  share or a name that yields none.
- If a bold name has no ASCII letter or digit (a name in Korean, Japanese or another script), write an explicit ID
  right after the closing `**`, before any colon or marker: `1. **장비 강화** {#equipment-upgrade}: ...`. Write it in
  lower-case ASCII letters and digits joined by single `-`, short and unique within the document; it replaces the
  derived slug, so the rule is cited as `<document ID>#equipment-upgrade`.
- Write no explicit ID on a rule whose name yields a unique slug, unless a shared slug must be resolved without a
  rename.
- Before citing a rule, read its item line: use its explicit ID when it has one, else derive the slug from its name.
- Put any marker or note after the closing `**` and the explicit ID: other text after the bold span never changes the
  ID.
- Cite a rule as `` `<document ID>#<slug>` `` in a code span, never by its number.
- Append a new rule at the end of its section's numbered list unless the change requires another position; inserting
  one renumbers every later rule, and no citation depends on a number.
- Give an unnamed numbered item a bold name when something must point at it; bullets and nested items are never
  rules.
- When renaming a rule without an explicit ID, or adding, changing or removing an explicit ID, update every citation
  of its old ID in the same change: the ID changes and no alias keeps the old one. Renaming a rule that has an
  explicit ID keeps its ID. Search the old `<document ID>#<slug>` across the repository, because `RULE-document-reference` reports a
  stale citation only in documents, background files and quick references, not in bundle assets, source comments or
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
