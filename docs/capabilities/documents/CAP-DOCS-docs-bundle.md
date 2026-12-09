---
id: CAP-DOCS-docs-bundle
title: Docs Bundle
summary: "The auto-selected docs:core bundle of devkit-docs ships the shared writing instructions, document rule assets, templates, orchestration skill, generic subagents and doc-writer role, and the opt-in docs-skeleton preset seeds absent document files, without SDD obligations."
area: documents
status: active
created_at: 2026-12-09
usecases:
  - UC-adopt-in-an-existing-repository
entrypoints:
  - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml
  - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/skills/orchestration/
  - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/roles/doc-writer.md
  - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/
  - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/seed/docs/
---

# [CAP-DOCS-docs-bundle] Docs Bundle

## 1. Summary

The `docs` bundle is the half of devkit-docs an agent reads: the shared writing instructions, the document rule
assets, the document templates, the steering context, the `orchestration` skill and the generic development
subagents with the `doc-writer` role file. Its `core` preset is auto-selected; its `docs-skeleton` preset seeds an
absent `docs/` tree only when a project selects it. The bundle works under either development approach
(`ADR-document-system`).

## 2. Scope & Boundary

- **In-Scope**: the `docs:core` and `docs:docs-skeleton` assets, the writing instructions' headers and ownership,
  reading the root and namespace steering registers, the template conventions, the seeded skeleton, the `doc-writer`
  role and the `orchestration` skill.
- **Out-of-Scope**:
  - Document identity, references, indexing and status semantics: `CAP-DOCS-document-model`.
  - What the document rules check: `CAP-GOV-spec-rules`.
  - Generic subagent projection: `CAP-DIST-agent-projections`; context loading: `CAP-DIST-context-and-playbooks`.
  - The spec bundle, its guidance pointer and the `authoring` bundle's `agent-asset-writing` authoring guidance:
    `CAP-HARN-agent-guidance`.

## 3. Business Rules & Policies

### 3.1 Bundle assets

The devkit-docs wheel MUST register the auto-selected `docs:core` bundle. It owns the writing instructions, the
document rule assets, the formal templates, the reference page template, the docs-pointer, the model-invocable
`orchestration` skill, the generic development subagents `role-worker`, `scout`, `reviewer` and `implementer`, the
`moonshot` subagent (`CAP-DIST-agent-projections`) and the `doc-writer` role file. The reference page template has no
frontmatter or ID and gives code tables the columns `Code | Level | Condition | Fix`; it applies to new reference
pages and new code tables, and existing pages are not migrated. Only docs declares the `docs/steering` context
directory and registers the `devkit.context_documents` provider that adds a registered namespace's steering
directory for the working directory. `devkit get-context docs` lists steering summaries and document instructions.
`docs:docs-skeleton` seeds absent files only when selected; seeded files remain project-owned.
The bundle introduces no SDD entry, approval, immutable ADR history or completed-artifact retention obligations.
The selected development approach owns those policies (`ADR-document-system`).
A clean document-only installation omits devkit-spec; deselecting spec assets does not disable installed extensions.
Tests: `packages/devkit-docs/tests/integration/bundles/docs/` and `packages/devkit-docs/tests/e2e/bundles/docs/`.

1. **Doc-writer role**: The `docs` bundle MUST ship a `doc-writer` role file for `implementer` that directs the child
   to load `devkit get-context docs`, read the writing instruction and template of the document kind it writes, and
   work from a brief naming purpose, reader, settled decisions and non-goals; critique of the written document stays
   the caller's choice.
   `packages/devkit-docs/tests/integration/bundles/docs/test_generic_subagents.py`.
2. **Doc-writer route**: The `document-writing` instruction MUST tell an agent that delegates a document draft to spawn
   `implementer` with the `doc-writer` role file.
   `packages/devkit-docs/tests/integration/bundles/docs/test_generic_subagents.py`.
3. **Orchestration skill**: WHEN a project syncs the `docs` bundle's `core` preset, devkit MUST project the
   `orchestration` skill with `auto` invocation and `context_prerequisite = false`
   (`CAP-DIST-manifest-spec#skill-context-switch`) for each selected agent, with or without the `spec` or
   `adaptive-dev` bundle, so its managed and projected copies carry no context prerequisite, and MUST add no line
   naming it to the root `AGENTS.md` guidance block.
   `packages/devkit-docs/tests/integration/bundles/docs/test_orchestration_skill.py`.
4. **Orchestration skill wording**: The `orchestration` skill MUST name no other skill and use no spec term (Unit,
   wave, envelope). Its body MUST contain these anchor phrases: "keep the plan and decisions", "delegate exploration,
   edits, tests, research and review to subagents", "launch independent tasks together", "conclusions, not file
   dumps", "as finely as disjoint write scopes allow", "never share a file to modify" and "wait for its result". Its
   description MUST name large or multi-part work and the user's request to orchestrate as its triggers.
   `packages/devkit-docs/tests/integration/bundles/docs/test_orchestration_skill.py`.
5. **Orchestration skill scope**: The `orchestration` skill MUST state, before its stance, that an agent another agent
   started follows its assignment and contract: it delegates only where they allow it, orchestrates only when they
   make it split and dispatch work, and keeps every sequencing, scope, delegation and depth limit they state over the
   stance. Only an agent working with the user directly orchestrates by default. It MUST contain the anchor phrases
   "If another agent started you", "follow your assignment and contract", "make you split and dispatch work" and
   "their limits bind over this stance".
   `packages/devkit-docs/tests/integration/bundles/docs/test_orchestration_skill.py`.

### 3.2 Shared writing instructions

Agents SHOULD read the global glossary and UX object register together with the selected registered namespace's
`docs/packages/<name>/steering/glossary.md` and `ux-objects.md` when they exist. Local glossary definitions apply
only to that namespace. Shared object rows stay global, local rows stay in that namespace, and registers are created
only when their rows are needed; global content is never copied into every namespace (`ADR-namespace-steering-registers`).
Agents SHOULD check object representations and calls to action against both registers during UX review; the link
and coverage rules do not parse those registers or enforce their vocabulary semantics.

The docs bundle's writing instructions belong to docs:core: its `core` preset in
`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml` lists them, and each instruction's `description`
names when to read it. SDD decision supersession, completed-spec preservation and Planning-only UX timing belong to
the spec constitution.

- **Instruction headers**: every writing instruction of the docs bundle and the `authoring` bundle's
  `agent-asset-writing` MUST have a `description` that starts with `Read before` and stays within 300 characters.
  Check: `packages/devkit-docs/tests/integration/bundles/docs/test_writing_guidance.py` (docs bundle) and
  `packages/devkit/tests/integration/bundles/authoring/test_bundle.py` (the `Read before` prefix only).
- **One owner per writing rule**: a writing rule MUST be stated in only one writing instruction of the docs bundle;
  the per-kind instructions add to `document-writing` instead of restating it. Rationale:
  `ADR-writing-and-terminology-guidance`.

## 4. Interfaces & Data Contracts

### 4.1 Templates

`.devkit/managed/docs/templates/{capability,usecase,ux,decision,milestone,design,domain,operations}.md` and
`.devkit/managed/spec/templates/proposal.md`: frontmatter with a required English
`summary`, the H1 `# [<ID>] <Title>` convention and the section skeleton of each document kind (`devkit spec proposal
new` and `padr` write the proposal and PADR shapes themselves; `CAP-DLV-proposal-planning`).
`.devkit/managed/docs/templates/reference.md` shapes a reference page without frontmatter or ID
(`CAP-DOCS-document-model`).

### 4.2 Docs Skeleton

The docs bundle's `docs-skeleton` asset seeds `docs/`, each file written once where absent and then project-owned:

```text
docs/
├── README.md                                  # entry
├── steering/glossary.md, glossary.yaml        # steering documents: terms, search synonyms
├── architecture/                              # README.md and arc42 chapters ARCH-01, 03, 05-1, 05-2, 06, 07, 08
├── capabilities/README.md, usecases/README.md, decisions/README.md, materials/README.md, ux/README.md
└── development/setup.md, workflow.md, ci-cd.md
```

The directory READMEs describe document authoring without SDD entry obligations. SDD proposal and roadmap catalog
guidance stays in the spec skill references. Existing seeded bytes stay project-owned.

The seeded `steering/glossary.md` (steering frontmatter `title` and `summary`) table is `Term | Definition | Owner | Avoid | Code identifiers` (`ADR-writing-and-terminology-guidance`):
the definition also states what a term excludes, `Owner` is the defining document ID or owning component, `Avoid` lists
rejected synonyms (also synonyms of the term's cluster in `glossary.yaml`) and `Code identifiers` the matching fields,
types and paths. Its "Avoided Generic Nouns" section holds the project's additions to the `living-spec-writing` default
list and its accepted exceptions, and the file points to that instruction. A project-owned glossary with older columns
is not migrated; the instruction's fallback records the same fields in its existing cells.

Every seeded ID-bearing document MUST parse without document-index problems and resolve by its declared ID.
The package regression test verifies all seeded architecture IDs and preservation of customized content. The
consumer wheel smoke installs devkit-spec after the base-only checks, verifies its command mount, and checks
opt-in docs seeding and discovery in the installed package.
