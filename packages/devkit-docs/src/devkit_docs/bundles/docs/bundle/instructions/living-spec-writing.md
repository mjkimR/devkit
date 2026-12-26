---
name: living-spec-writing
description: Read before authoring, editing or reviewing docs/ or specs/ documents. Defines current-state writing and retirement, decision placement, fact-type ownership, the steps formal design, domain and operations documents share, traceability, terminology and the glossary.
---

# Living Spec Writing

## Current State and History

- Use one lowercase `status` for capabilities, invariant documents, use cases, UX, architecture, designs,
  domain and operations. Check that `active` documents describe only current behavior or structure.
- Describe unbuilt behavior only in a capability or invariant document's `[planned]` rule
  (`capability-writing`) or a `status: planned` document. Omit future tense, open issues and "not implemented" notes.
- Keep work unit drafts in `target-docs.md` or `spec.md`. Reserve planned documents in `docs/` for
  Doc-first authoring outside work units. Set them `active` when built.
- To retire a document, keep it with `status: retired`. Its ID still resolves but default lists, search
  and evidence hide it. In the same commit move it to its docs root's archive:
  1. Use `<docs-root>/_archive/<kind-directory>/<remainder>`, preserving the path below the kind directory.
     Use the document's root (`docs/` or `docs/packages/<name>/`). Move a whole `DESIGN-<slug>/` bundle
     or include the domain or operations file's `<ID>/artifacts/` subtree or an invariant document's `<ID>/`.
  2. If the destination exists, stop without moving. Otherwise create its parent directory and run
     `git mv <source> <destination>`.
  3. Repair the relative links that cross the moved boundary in both directions. Leave completed specs,
     done and dropped milestones and materials intact. Fix source links by hand.
  4. Run `devkit rules check` and fix `RULE-id-convention` and `RULE-markdown-link` findings until it passes.
- To restore a retired document, set `status: planned` or `active` and move it back out of the archive
  by the same steps.
- Update behavior and decisions in place. Omit dated headings, correction notes and history sections.
- Keep checklists and tasks in the approach's work records.

## Decision Placement

- Record decisions and reasons in ADRs. Link by ID elsewhere. Cite sources (ADR, MAT, SPEC) where reasons matter.
- Keep decisions and ADR links out of always-loaded guidance (constitutions, guidance blocks).
  Include only the minimum operational rule needed before decision search to prevent a named failure.

## Who can change a commitment?

- For a Steering value, state who sets the priority, its scope, precedence and delegated risk and cost.
  Background summaries, glossaries and UX registers can point to a decision but grant no authority.
- Check the project grant before applying a package restriction. A package can narrow a delegated
  budget, never a protected freedom.
- Assess each commitment regardless of document kind or location. Where the basis is unclear,
  explain the choice, delegated limit or premise at the statement's owner. A full decision ID and clause
  or a stable reference to explicit human instructions can suffice. No label is required.
- Compare cumulative effects since the last applicable human decision. Preserve protected outcomes
  and freedoms unless the responsible person explicitly authorized that effect and extent.
  A standing decision can suffice. Approving delegation twice leaves a protected option to act directly.
  Gate policy and passing models grant no consent.
- Choose or revise reversible means within the task, commitments and delegated exposure.
- Before you ask about or record a trade-off that recurs, read `intent-writing`.
- Show why a consequence follows and reassess it when premises change. If each open attempt owns
  the request exclusively, a validated successor owning it proves the previous attempt ended.
  This grants no repair rights.
  A person's requirement to confirm transfers is separate because silent transfers also allow one owner.
- If evidence conflicts or falls short, preserve the commitment and continue independent work.
  Refer only the unresolved effect to the responsible person with limits, affected parties,
  costs including renewals and reversal options.
- Record and apply one-off exceptions only for the approved task, effect and duration. For one recovery,
  record payer, cap, expiry and teardown with the task. A nonrenewing charge does not lift the next
  recovery's no-charge limit or make spent funds reversible.
- Only when explicit authorization covers future work, revise the governing choice and affected contracts
  at their owners under the project's revision procedure (see `decision-writing`). Keep any required ADR even for
  a one-off exception to a MUST.

## Responsibility and design navigation

- Give each normative statement one owner by fact type. Split mixed facts between owners.

  | Fact type | Owner |
  | --- | --- |
  | Which states, results or changes are allowed: conditions, precedence, defaults, limits, order or tie-break | Invariant document of the subject; without one, the capability |
  | Purpose and scope of a feature, its interface and how it presents a result | Capability |
  | That a code is raised, and when, as a guarantee | Capability rule; trigger condition, level and fix in a reference code table |
  | Command, flag, API, configuration key or payload field syntax | Reference; the capability lists the interface |
  | Data that a later run, another process or another tool reads back: location pattern, encoding, fields, example | Design datasheet; a format consumers author or parse is also a capability interface |
  | How an ID, key, hash, token or name is derived | Design; what the identity means belongs to the domain model |
  | Local mechanism, internal processing order, algorithm, pseudocode or worked example | Design, or the source alone |
  | Concept meaning, identity and relationships, and what each lifecycle state means | Domain model; glossary for terms |
  | Enduring choice, rationale and rejected options | ADR |
  | Priority, accepted cost and open choices of a settled trade-off that recurs | Intent record, which follows the decision it cites; the reasons stay in the ADR, the rules with their owners |
  | Measurement, experiment or assumption | Materials |
  | Actor goal, scenario and success contract | Use case |
  | Human interface element and interaction | UX |
  | System structure, interactions, deployment and architectural constraints | Architecture |
  | Symptom and evidence routed to an existing action owner, and normal-state observation | Operations |
  | Executable recovery steps and permissions | The existing instruction, playbook, advisory or executable owner |
  | Contributor development activity | Development guide |

- Choose by responsibility, regardless of length or detail. Keep domain, design and operations distinct in any order.
- On transfer (`invariant-writing`), move rules with their bases, replace the old rules, name the new owner
  and repair references in one change. Elsewhere summarize briefly and cite the owner.
- Put usage examples in the README or guide. Link to the capability for guarantees and the reference for syntax.

For design, domain or operations, read the corresponding `design-writing.md`, `domain-writing.md` or
`operations-writing.md` and use its template in `../templates/`.

1. Settle one reader question before writing. Split multiple questions and drop documents with none.
2. Open below the H1 with an unheaded lead of at most one question. Omit question labels and sections.
3. Use full-ID links or typed `related_*` lists where useful. Require no reciprocal links, whole-layer reading
   or reading order. Reserve `aliases` for same-prefix identity.
4. Give independently maintained Markdown detail its own formal peer ID. Give parent-owned support no ID,
   link it from its parent and name the parent in it. Regenerate a support artifact only when its actual source changed.
   Before moving or removing a support file, inspect its other users; keep every retained artifact under one live
   or retired canonical parent, or in historical materials with its provenance.
5. On a rename or root move, move support with the document and repair links. Keep the old ID in `aliases` on rename.
   On an area move, keep the ID and update `area`. On split or reclassification, give each artifact one
   canonical parent. Retire a cross-kind predecessor and name its successor. On a retirement, keep
   source provenance and cite removed source coordinates only in explicitly historical prose with the source commit.
6. To fold same-kind documents, move unique statements to the receiving document. Delete the folded document
   and add its ID to the receiving document's `aliases`.
7. Run `devkit rules check` and fix findings. Check owner uniqueness, source agreement and link destinations yourself.

## Completed Specs and Traceability

- Keep use cases and capabilities separate. Link each use case and the capabilities it relies on
  both ways by full ID in YAML `capabilities:` and `usecases:`.

## Summaries

- State subject and boundary in one or two double-quoted English sentences in `summary`.
  Revise it on contract changes. See `devkit rules explain RULE-document-summary`.

## References

- For full IDs, field IDs and ordinary links, see `devkit rules explain RULE-document-reference`.
- To rename a document with a path-derived ID, move it, update the ID and keep the old one in
  `aliases` on each renamed file. Follow the selected approach for accepted decisions.
  Run `devkit rules fix` to update current references.

## Steering documents

- Put short project goals, principles, design philosophy and non-goals directly in `docs/direction/steering/`.
  Use one ID-free Markdown file per topic. No header, summary, sections, link or declaration is required.
  For example, `access.md` can contain just “Keep checkout usable with a keyboard.”
- Keep local values in `direction/steering/<area>/` or under a registered package's own docs root.
  Keep one key per root and kind across areas. Preserve the original source and the project grant.
  A package refinement names the exact project passage it refines.
- For a governing value, follow “Who can change a commitment?” above.
  Keep recurring trade-offs, accepted costs and open choices in Intent. A link alone adopts no scope.
  Fence literal declaration examples so the reader of declared choices skips them.

```text
Subject: checkout
Owning area: payments
Scope: all
Choice: #access
Basis: The project owner requires keyboard access throughout checkout.

## Access
Keep every payment step usable without a pointer.
```


- Put project background in `docs/reference/background/` and package background for a registered namespace in
  `docs/packages/<name>/reference/background/`. Use one Markdown file per topic with only `title` and a one-sentence
  English `summary` saying when to read it, no `id`. See `devkit rules explain RULE-steering-documents`.

## Glossary

- Define shared terms in `docs/reference/background/glossary.md`. For local terms only, optionally add
  `docs/packages/<name>/reference/background/glossary.md`, read together with the root glossary.
  A package redefinition applies to that package's documents only. Never copy the global glossary.
- Before using `docs/packages/<name>/glossary.md`, move its content into `reference/background/glossary.md`.
  Merge with any existing file and preserve `title` and an English `summary` in frontmatter.

1. Qualify generic nouns (target, resource, scope, context, state, status, revision, data, item) when naming a domain concept
   by subject, owner or boundary. Keep project additions and exceptions in a section of
   `docs/reference/background/glossary.md`.
2. Use full registered terms in titles, headings, table cells and standalone sentences.
3. Use one term per concept. List rejected synonyms in the Avoid column.
   Only if `glossary.yaml` beside this glossary exists, add each Avoid entry as a synonym of its term's cluster
   there (`docs/reference/background/glossary.yaml` or the namespace's `reference/background/glossary.yaml`).
4. Register the same spelling separately for different owners or meanings. Never bulk-replace across contexts.
5. Quote API fields, types, paths and JSON exactly and map them to the term ("approval subject (`target` field)").
   This does not authorize renaming code, APIs or schemas. A rename needs its own spec.
6. Before registering a term, check for overlap and record its owner and exclusions.

A glossary without the `Owner`, `Avoid` and `Code identifiers` columns records them in its remarks or
definition cells.
