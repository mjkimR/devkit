---
name: capability-writing
description: Read before writing or editing a capability (docs/capabilities/). Defines EARS sentence templates for business rules, references to enforcing checks, scope boundaries and interface contracts.
---

# Capability Writing

A capability is the contract of one feature area: what the system guarantees now, and on rules marked planned, what
it will guarantee. Start from the `capability`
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
- If the capability's `entrypoints` are too broad for a rule, end the rule with one indented line `Entrypoints:`
  followed by comma-separated code spans of the workspace-relative files that build it; omit the line otherwise.

## Planned, Partial and Review Rules

- Mark a rule that is not built yet with `[planned: <work ID>]` after its bold name and colon:
  `3. **Name**: [planned: PROP-<slug>] WHEN ...`. The work ID names the proposal or spec that delivers it. Never
  put a colon after the bracket: `[...]:` reads as a link label, not a marker.
- In a planned rule, cite only documents that exist; leave citations of documents still to be written to the
  work's own records.
- Write a changed rule as a planned rule under a new name whose first sentence is `Replaces **<current name>**.`;
  keep the current rule until the change lands.
- If the whole contract of a capability is not built yet, set the capability's `status: planned` instead of marking
  every rule; each of its rules then reports as planned whatever its marker.
- Mark a rule that holds only in part as a lasting state with `[partial]` and state the limit in one sentence.
  Write remaining work as a separate planned rule.
- Mark a rule verified by review instead of a test with a bare `[review]`: `3. **Name**: [review] <rule text>`. Use
  it only when checking the rule needs an agent or a human to act or judge (guidance or judgment no assertion can
  check); never on a rule any part of which a deterministic test of code, a command's output, an exit code or the
  structure of an index or shipped file can check, even when its text names review. Guidance wording in a bundle
  asset is no such part, and an agent-written report or record is not a shipped file.
- When `RULE_REVIEW_TESTED` names a rule, remove its `[review]` marker: a counted test now verifies it.
- When the work lands, remove the marker, delete the rule it replaces, drop the `Replaces` sentence and give the
  replacement the replaced rule's name unless the change intends a new one, so the rule ID stays.
- The marker is outside the bold name, so the rule ID does not change.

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
