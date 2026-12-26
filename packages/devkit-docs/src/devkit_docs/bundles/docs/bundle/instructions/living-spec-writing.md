---
name: living-spec-writing
description: Read before authoring, editing or reviewing docs/ or specs/ documents. Defines current-state writing and retirement, decision placement, fact-type ownership, the steps formal design, domain and operations documents share, traceability, terminology and the glossary.
---

# Living Spec Writing

## Current State and History

- Give capabilities, use cases, UX, architecture, designs, domain and operations one lowercase `status`.
- In `active` documents state only current behavior or structure. Review this yourself.
- Describe unbuilt behavior only in a `[planned]` capability rule (`capability-writing`) or a separate
  `status: planned` document. Omit future-tense prose, open issues and "not implemented" notes.
- Keep work unit drafts in `target-docs.md` or `spec.md`. Reserve planned documents in `docs/` for
  Doc-first authoring outside work units. Set them `active` when built.
- To retire a document, keep it with `status: retired`. Its ID still resolves but default lists, search
  and evidence hide it. In the same commit move it to its docs root's archive:
  1. Use `<docs-root>/_archive/<kind-directory>/<remainder>`, preserving the path below the kind directory.
     Use the document's root (`docs/` or `docs/packages/<name>/`). Move a whole `DESIGN-<slug>/` bundle
     or include the domain or operations file's `<ID>/artifacts/` subtree.
  2. If the destination exists, stop without moving. Otherwise create its parent directory and run
     `git mv <source> <destination>`.
  3. Repair the relative links that cross the moved boundary in both directions. Leave completed specs,
     done and dropped milestones and materials intact. Fix source links by hand.
  4. Run `devkit rules check` and fix `RULE-id-convention` and `RULE-markdown-link` findings until it passes.
- To restore a retired document, set `status: planned` or `active` and move it back out of the archive
  by the same steps.
- Rewrite changed behavior or decisions in place. Cite the source ID (ADR, MAT, SPEC) where reasons matter.
  Omit dated headings, correction notes and history sections.
- Keep checklists and task lists in the approach's work records.

## Decision Placement

- Record decisions and reasons in ADRs. Link by ID elsewhere.
- Keep decisions and ADR links out of always-loaded guidance (constitutions, guidance blocks).
  Include only a minimum operational rule needed before decision search to avoid a named failure.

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

- Assign each normative statement one owner. Route each fact by its type to the owner in this table; a fact with two
  parts splits between the owners named:

  | Fact type | Owner |
  | --- | --- |
  | Behavior, validity, safety, limit, output order or tie-break a consumer can observe | Capability |
  | That a code is raised, and when, as a guarantee | Capability rule; trigger condition, level and fix in a reference code table |
  | Command, flag, API, configuration key or payload field syntax | Reference; the capability lists the interface |
  | Data that a later run, another process or another tool reads back: location pattern, encoding, fields, example | Design datasheet; a format consumers author or parse is also a capability interface |
  | How an ID, key, hash, token or name is derived | Design; what the identity means belongs to the domain model |
  | Local mechanism, internal processing order, algorithm, pseudocode or worked example | Design, or the source alone |
  | Concept meaning, identity, relationships and lifecycle | Domain model; glossary for terms |
  | Enduring choice, rationale and rejected options | ADR |
  | Priority, accepted cost and open choices of a settled trade-off that recurs | Intent record, which follows the decision it cites; the reasons stay in the ADR, the rules with their owners |
  | Measurement, experiment or assumption | Materials |
  | Actor goal, scenario and success contract | Use case |
  | Human interface element and interaction | UX |
  | System structure, interactions, deployment and architectural constraints | Architecture |
  | Symptom and evidence routed to an existing action owner, and normal-state observation | Operations |
  | Executable recovery steps and permissions | The existing instruction, playbook, advisory or executable owner |
  | Contributor development activity | Development guide |

- Keep domain meaning, implementation design and operations distinct with no fixed authoring order.
- On transfer, move a subject's rules with their bases, replace the old normative text in the same change,
  name the receiving owner and repair references. Elsewhere use a brief summary citing the owner.
- Put usage examples in the README or guide. Link the capability for guarantees and reference for syntax.
- Choose by responsibility, not length or numerical detail.

For design, domain or operations, read the corresponding `design-writing.md`, `domain-writing.md` or
`operations-writing.md` and use its template in `../templates/`.

1. Settle one reader question before writing. Split multiple questions and drop documents with none.
2. Open under the H1 with an unheaded lead containing at most one question. Omit question labels and sections.
3. Use full-ID links or typed `related_*` lists where useful. Require no reciprocal links, whole-layer
   reading or reading order. Reserve `aliases` for same-prefix identity.
4. Give independently maintained Markdown detail its own formal peer ID; give parent-owned support no ID, link it
   from the parent and name the parent in it. Regenerate a support artifact only when its actual source changed.
   Before moving or removing a support file, inspect its other users; keep every retained artifact under one live
   or retired canonical parent, or in historical materials with its provenance.
5. On a rename or root move, move the document with its support and repair ordinary links; on a rename, also keep
   the old ID in `aliases`. On an area move, keep the ID and update `area`. On a split or reclassification, give each artifact one
   canonical parent and keep a cross-kind predecessor retired with its successor named. On a retirement, keep the
   source provenance and write removed source coordinates only in explicitly historical prose with the source commit.
6. To fold a document into another of the same kind, move the sentences only it holds into the receiving document,
   delete the folded document and add its ID to the receiving document's `aliases`.
7. Run `devkit rules check` and fix what it reports; review owner uniqueness, source agreement and link
   destinations yourself.

## Completed Specs and Traceability

- Link each use case and the capabilities it relies on both ways by full ID in YAML `capabilities:`
  and `usecases:`. Keep the documents separate.

## Summaries

- State subject and boundary in one or two double-quoted English sentences in `summary`.
  Revise it on contract changes. See `devkit rules explain RULE-document-summary`.

## References

- For full IDs, field IDs and ordinary links, see `devkit rules explain RULE-document-reference`.
- To rename a document with a path-derived ID, move it, update the ID and keep the old one in
  `aliases` on each renamed file. Follow the selected approach for accepted decisions.
  Run `devkit rules fix` to update current references.

## Steering documents

- Put project-wide background in `docs/reference/background/` and a registered namespace's package background in
  `docs/packages/<name>/reference/background/`: one Markdown file per topic with only `title` and a one-sentence English
  `summary` saying when an agent reads it, and no `id`; `devkit rules explain RULE-steering-documents` gives the
  placement, caps and checks.

## Glossary

- Terms are defined in `docs/reference/background/glossary.md`. A package's documents (`docs/packages/<name>/`) may keep
  `docs/packages/<name>/reference/background/glossary.md`, read together with the root glossary. A package redefinition applies
  to that package's documents only; keep shared definitions in the root glossary.
- If the package still has `docs/packages/<name>/glossary.md`, move its content into `reference/background/glossary.md` before
  using it; merge with an existing canonical file and preserve `title` and an English `summary` frontmatter.
- Create a package glossary only when it has local terms; never copy the global glossary.
- Search reads global plus selected namespace `reference/background/glossary.yaml` files; `--namespace global` reads only global,
  while all-namespace selection adds registered namespaces in name order.
- Check the glossary while naming a domain concept or registering a term. No check enforces these rules.

1. Do not name a new domain concept with a bare generic noun (target, resource, scope, context, state, status,
   revision, data, item); add a qualifier that shows what it applies to, who owns it or where it ends. Project
   additions and exceptions live in a section of `docs/reference/background/glossary.md`.
2. Use the full registered term in titles, headings, table cells and sentences meant to stand alone.
3. One concept, one term. Record rejected synonyms in the Avoid column; where the owning synonyms file (`docs/reference/background/glossary.yaml` or the namespace's
   `reference/background/glossary.yaml`) exists, also add each Avoid entry as a synonym of the term's cluster.
4. Register the same spelling with a different owner or meaning separately, with its owner; never bulk-replace a word
   across contexts.
5. Quote existing API fields, types, paths and JSON exactly and map them to the term ("approval subject (`target`
   field)"). This guidance does not authorize renaming code, APIs or schemas; a rename is its own spec.
6. Before registering a term, check overlap with existing rows and record its owner and what it excludes.

A glossary without the `Owner`, `Avoid` and `Code identifiers` columns records them in its remarks or
definition cells.
