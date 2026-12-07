---
name: document-writing
description: Read before writing or editing any document (Living Spec, specs, guides, READMEs). Defines the sentence-level baseline every document follows; the per-kind writing instructions add to it.
---

# Document Writing

An agent reads every document here before a person does. Write for a reader who knows the language, the tools and
the domain basics, and lacks only this repository's facts.

## Sentences

- State one directive or one claim per sentence. Split a sentence that stacks a condition, an action, an exception
  and a cross-reference into one list item each.
- Put the condition before the action: "If the bundle has no skeleton, create `plan.md`."
- Pair a prohibition with what to do instead when an alternative exists: "Edit the bundle source, not
  `.devkit/managed/`." A prohibition whose alternative is to do nothing stands alone.
- Give a reason in one clause when it changes how the reader applies the rule: "..., because the file is shared in
  the PR." Link background, history and rejected options by ID (ADR, MAT, SPEC) instead of retelling them.
- Write directives without hedges ("likely", "might", "probably"); state the condition under which they apply.
- Keep capitals for defined keywords (RFC 2119, and the keywords a per-kind instruction defines, such as EARS). A
  rule gets its force from its condition and reason, not from "CRITICAL", "ALWAYS" or bold text.

## Content

- Leave out what the reader already has: general language or tool knowledge, the title restated, text the same
  reader has just loaded from another document.
- Offer one default and the condition for its exception instead of a list of equal options.
- Show one concrete example per pattern (an exact command, output line or snippet) rather than an abstract
  description.
- Name exact identifiers in backticks: commands with their flags, codes, paths and IDs.
- Write no time-relative words ("recently", "the new X", "as of now"); name the version, date or ID instead.

## Layout

Order content by when the reader needs it: purpose, constraints, procedure, completion check, references.

## Templates

When starting from a template in `../templates/`, delete every HTML comment before `devkit rules check`: agents read
the raw Markdown, where comments stay visible.

## Reference Pages

A reference page lists exact syntax: commands, flags, configuration keys, payload fields and codes. Start a new page
from `../templates/reference.md`; it has no frontmatter or ID.

- Open with one purpose line naming the capability that owns the behavior, by full ID.
- Order the sections usage, configuration, codes; drop a section the subject lacks.
- Write each code table with the columns `Code | Level | Condition | Fix`: Condition states the observable trigger,
  Fix the reader's next action.
- When adding a row to an existing code table, state its trigger condition even if the table has other columns.

## YAML Frontmatter

- Devkit reads Markdown frontmatter with PyYAML's LibYAML safe parser. Keep frontmatter valid for that parser and use
  the owning devkit validation command to check it.

## Delegated Drafts

If you delegate a document draft, spawn the `implementer` subagent with the absolute path of the `doc-writer` role
file (`../roles/doc-writer.md`) and a brief naming the purpose, reader, settled decisions and non-goals.

## Related Instructions

- Read `contract-authoring` when a document states a contract: normative keywords, measurable criteria, Non-Goals.
- Read `living-spec-writing` when writing under `docs/` or `specs/`: placement, history, summaries, references,
  terminology.
- Read `decision-writing`, `capability-writing`, `usecase-writing`, `architecture-writing`, `design-writing`, `domain-writing` or `operations-writing` when writing that
  document kind.
