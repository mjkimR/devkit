---
id: CAP-DOCS-docs-bundle
title: Docs Bundle
summary: "The docs:core bundle guides agents through Knowledge search with two English rewrites, source verification, assessment of benefits and harms for the task, and authorized curation. It ships writing instructions, rules, templates and the doc-writer role, with optional seeding through docs-skeleton."
area: documents
status: active
created_at: 2026-12-09
usecases:
  - UC-adopt-in-an-existing-repository
entrypoints:
  - packages/devkit-docs/src/devkit_docs/features/documents/cli/skeleton.py
  - packages/devkit-docs/src/devkit_docs/features/governance/usecases/docs_entrypoint.py
  - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/AGENTS.md
  - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/knowledge-usage.md
  - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/knowledge-writing.md
  - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml
  - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/roles/doc-writer.md
  - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/
  - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/seed/docs/
  - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/ux-writing.md
---

# [CAP-DOCS-docs-bundle] Docs Bundle

## 1. Summary

The `docs` bundle is the half of devkit-docs an agent reads: Knowledge usage, shared writing instructions, the document rule
assets, the document templates, the steering context and the `doc-writer` role file for the `essential` bundle's
`implementer` subagent. Its `core` preset is auto-selected; its `docs-skeleton` preset seeds an absent `docs/` tree
only when a project selects it. The bundle works under either development approach (`ADR-document-system`). The
generic subagents and the orchestration stance belong to the `essential` bundle of devkit-essential, which devkit-docs
requires (`ADR-essential-delegation-package`).

Scope: all
Applies: global/intent/documents-in-development

Scope: all
Applies: global/intent/docs-knowledge

Scope: all
Applies: global/intent/english-search

## 2. Scope & Boundary

- **In-Scope**: the `docs:core` and `docs:docs-skeleton` assets, Knowledge lookup and curation, instruction headers and ownership,
  reading the root and namespace steering registers, the template conventions, the seeded skeleton and the
  `doc-writer` role.
- **Out-of-Scope**:
  - Document identity, references, indexing and status semantics: `CAP-DOCS-document-model`.
  - What the document rules check: `CAP-GOV-spec-rules`.
  - The generic subagents, the orchestration stance and the `essential` bundle that ships them:
    `CAP-DIST-essential-bundle`; generic subagent projection: `CAP-DIST-agent-projections`; context loading:
    `CAP-DIST-context-and-playbooks`.
  - The development bundle, its guidance pointer and the `authoring` bundle's `agent-asset-writing` authoring guidance:
    `CAP-HARN-agent-guidance`.

## 3. Business Rules & Policies

### 3.1 Bundle assets

The devkit-docs wheel MUST register the auto-selected `docs:core` bundle. It owns `knowledge-usage`, `knowledge-writing`, the other writing instructions, the
document rule assets including `RULE-knowledge-reference-change`, the formal templates, the reference page template, the docs-pointer and the `doc-writer` role
file for the `implementer` subagent. The devkit-docs wheel MUST require devkit-essential with an exact version pin, so
every devkit-docs installation also receives `essential:subagents` with the generic subagents and the orchestration
stance (`CAP-DIST-essential-bundle`, `ADR-essential-delegation-package`). The reference page template has no
frontmatter or ID and gives code tables the columns `Code | Level | Condition | Fix`; it applies to new reference
pages and new code tables, and existing pages are not migrated. Only docs declares the `docs/reference/background` context
directory and registers the `devkit.context_documents` provider that adds a registered namespace's background
directory for the working directory. `devkit get-context docs` lists background summaries and document instructions.
Project Steering is read directly under `CAP-HARN-agent-guidance#project-reading-scope`.
The writing instruction distinguishes free-form topics from scoped declarations
(`CAP-DOCS-document-model#project-steering-topics`).
`docs:docs-skeleton` seeds absent files only when selected; seeded files remain project-owned.
The bundle introduces no SDD entry, approval, immutable ADR history or completed-artifact retention obligations.
The selected development approach owns those policies (`ADR-document-system`).
A clean document-only installation omits devkit-development; deselecting development assets does not disable installed extensions.
Tests: `packages/devkit-docs/tests/integration/bundles/docs/` and `packages/devkit-docs/tests/e2e/bundles/docs/`.

1. **Doc-writer role**: The `docs` bundle MUST ship a `doc-writer` role file for `implementer` that directs the child
   to load `devkit get-context docs`, read the writing instruction and template of the document kind it writes, and
   work from a brief naming purpose, reader, settled decisions and non-goals; critique of the written document stays
   the caller's choice.
   `packages/devkit-docs/tests/integration/bundles/docs/test_generic_subagents.py`.
2. **Doc-writer route**: The `document-writing` instruction MUST tell an agent that delegates a document draft to spawn
   `implementer` with the `doc-writer` role file.
   `packages/devkit-docs/tests/integration/bundles/docs/test_generic_subagents.py`.

3. **Missing documentation guides**: WHEN a starter README is absent in an area containing Markdown
   beyond READMEs, `RULE-docs-entrypoint` MUST warn without writing. Core checks the project docs root
   and the supplied area guides, excluding archived roots, hidden paths and package docs. With
   `docs:docs-skeleton` the warning covers every missing starter. Rule exclusions and the evaluated
   snapshot apply. Steering stays project-authored.
4. **Restore missing guides**: WHEN the project uses core alone, `devkit docs skeleton --fix` MUST
   create only absent eligible READMEs from the installed package without following project links.
   With the full skeleton, use plain sync under `CAP-DIST-workspace-ownership#seeded-files-write-once-scaffolding`.
5. **Compare starters**: WHEN a maintainer runs `devkit docs skeleton`, the command MUST compare regular
   project files offline with the installed defaults and any recorded original, preserving existing content.
   Only `--diff` includes the local-to-installed text differences. A difference without an original remains
   unknown. Manual merge guidance accompanies differences.

### 3.2 Shared writing instructions

Agents SHOULD read the global glossary and UX object register together with the selected registered namespace's
`docs/packages/<name>/reference/background/glossary.md` and `ux-objects.md` when they exist. Local glossary definitions apply
only to that namespace. Shared object rows stay global, local rows stay in that namespace, and registers are created
only when their rows are needed; global content is never copied into every namespace (`ADR-namespace-steering-registers`).
Agents SHOULD check object representations and calls to action against both registers during UX review; the link
and coverage rules do not parse those registers or enforce their vocabulary semantics.

The docs bundle's writing instructions belong to docs:core: its `core` preset in
`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml` lists them, and each instruction's `description`
names when to read it. SDD decision supersession, completed-spec preservation and Planning-only UX timing belong to
the SDD context in `.devkit/managed/development/context/sdd.md`, selected through the common development constitution.

- **Instruction headers**: every writing instruction of the docs bundle and the `authoring` bundle's
  `agent-asset-writing` MUST have a `description` that starts with `Read before` and stays within 300 characters.
  Check: `packages/devkit-docs/tests/integration/bundles/docs/test_writing_guidance.py` (docs bundle) and
  `packages/devkit-agt/tests/integration/bundles/authoring/test_bundle.py` (the `Read before` prefix only).
- **One owner per writing rule**: a writing rule MUST be stated in only one writing instruction of the docs bundle;
  the per-kind instructions add to `document-writing` instead of restating it. Rationale:
  `ADR-writing-and-terminology-guidance`.

1. **Content authoring example**: The UX writing instruction SHOULD show how to associate a repeated action with its source content item using an optional local key.
2. **Intent writing**: The `docs` bundle MUST ship an `intent-writing` instruction and an `intent` template that cover
   drafting from sources, acting on a record and keeping a new answer.
   `packages/devkit-docs/tests/integration/bundles/docs/test_intent_guidance.py`.
3. **Invariant writing**: The `docs` bundle MUST ship an `invariant-writing` instruction and an `invariant` template.
   They cover the subject and its states, the numbered rules, when a subject gets a model and which rules it
   represents, the steps for moving a subject, and the comparison with any instruction that states the same rules. An
   open case or disagreement is settled from the human decisions in force first; only what they leave open and
   `CAP-DOCS-documentation-ownership#reasons-to-ask` names goes to the user, and no plausible rule fills a gap. A
   planned replacement that a model represents keeps its own name on delivery, and the citations of the old rule move
   to it.
4. **Read followed invariants**: The `docs` context MUST tell agents to read the invariant documents that a capability
   follows before they change behavior the capability covers.

5. **Knowledge templates**: The docs bundle MUST ship unseeded `knowledge.md` and `knowledge-glossary.md`
   in `.devkit/managed/docs/templates/` with shared fields, type prompts and evidence rows for
   `CAP-DOCS-document-model#knowledge-header`.

6. **Knowledge cue**: The docs context MUST direct readers with an open question about an internal or external finding
   to read-only Knowledge search before broad file scans and authors to `knowledge-writing` for curation only on user request or at a workflow step
   that explicitly enables automatic curation.
   Without either trigger, lookup and reuse produce neither Knowledge edits nor unsolicited curation candidates.
   Test: `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py`.
7. **Knowledge lookup guidance**: For discovery within scope, the docs context and `knowledge-usage` MUST
   show a Knowledge-only search with two agent-written English queries by default, explanations
   and a limit of five hits. Even for English input, follow a neutral rewrite with a distinct
   formulation of the same question using different terms or a different perspective.
   Only when exact wording helps and disclosure is permitted, the agent may append the relevant
   original fragment as another query (`ADR-knowledge-english-queries`).
   Discovery includes prior observations and experiments within a repository-only assignment.
   Settled questions, direct checks of current state and known addresses need no discovery search.
   Project choices follow owner metadata and references even on retry.
   Test: `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py`.
8. **Sense selection**: WHEN a spelling has several meanings, `knowledge-usage` MUST direct
   readers to compare accessible meanings before narrowing by topic and following the selected address.
   Test: `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py`.
9. **Source applicability**: WHEN an agent applies an explanation, `knowledge-usage` MUST direct
   it to check the supporting passage, version, assumptions and exceptions against the task.
   For Material citations, resolve the exact Knowledge address and cited IDs together under
   `CAP-DOCS-document-lookup#knowledge-reads`. Check the evidence row to establish the citation.
   Test: `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py`.
10. **Evidence gaps**: IF a Knowledge claim is missing, disputed or stale, THEN `knowledge-usage`
   MUST distinguish what the available sources support from what remains to investigate within scope.
   If lookup is unavailable or results remain empty, report the gap and continue permitted independent work.
    Test: `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py`.
11. **Knowledge placement**: WHEN curation is requested or explicitly enabled, `knowledge-writing` MUST direct
    authors to search permitted namespaces and topics for a matching sense to update in place before
    choosing a short glossary entry or typed page for a new sense.
    Test: `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py`.
12. **Claim refresh**: WHEN an author has authority to correct a changed claim, `knowledge-writing` MUST direct the author to revise
   only the affected claims with separate evidence and limits for each applicable version.
    Test: `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py`.
13. **Reuse check**: WHEN a finding changes, `knowledge-writing` MUST direct authors to verify rules,
    affected references, retrieval by different wording and exact address resolution through to the evidence.
    Test: `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py`.
14. **Curation eligibility**: During authorized curation, `knowledge-writing` MUST limit additions to independently
    explainable findings, support or limits verified against accessible evidence under their actual conditions.
    Routine passes, raw logs, repeats and unverified inferences do not qualify.
15. **Additive updates**: Within the authorized request or workflow step, `knowledge-writing` MUST direct authors
    to save and report verified nonconflicting additions or supplements preserving existing claims, limits and
    actions without another approval.
16. **Curation decisions**: `knowledge-writing` MUST reserve conflicts, changed judgments, adoption and procedure
    changes for authorized resolution.
17. **Incomplete curation**: IF lookup, evidence or authority for the entire requested or enabled change is missing,
    THEN `knowledge-writing` MUST direct authors to return an unsaved candidate with the proposed change,
    destination, permitted source, limits and gap without partial edits.
    Test: `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py`.
18. **Effectiveness claims**: WHEN an authorized writer describes a benefit, harm or comparative advantage,
    `knowledge.md` and `knowledge-writing` MUST prompt the writer to explain beside the claim how strongly
    the evidence supports it under the tested conditions.
    The instruction covers the actual comparison or its absence, observed outcomes, known costs, contrary
    results and unmeasured effects. Claims can share an explanation when support and limits coincide.
    Test: `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py`.
19. **Transfer to the task**: WHEN a reader considers a finding as grounds for recommending a method,
    `knowledge-usage` MUST direct the reader to explain how far the evidence supports the intended outcome
    given the available alternative and fixed constraints.
    Separate observations from local predictions. Identify unchecked assumptions and the smallest comparison
    that could resolve a gap affecting the recommendation. Adoption stays with the project owner under
    `CAP-DOCS-documentation-ownership#adoption-boundary`.
    Test: `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py`.

### 3.3 Installed layout

1. **Root selection**: Readers and writers MUST use the grouped paths of
   `CAP-DOCS-document-model#purpose-groups` in every live project and package. `ADR-grouped-docs-only`
2. **Conflicting roots**: IF a required root contains files under a previous kind prefix, THEN
   the write preflight MUST name an old path and direct the owner to move it manually.
3. **Conflicting writes**: IF previous files remain, alone or alongside grouped files, THEN
   writers MUST refuse dependent changes before writing. `CAP-DIST-sync-and-transactions#pre-flight`
4. **Register destination**: WHEN seeding or editing registers, writers MUST use `reference/background/`
   under the owning docs root.

Check project and package roots independently. A targeted reference fix checks the roots of
its targets. A full reference fix checks the project, registered packages and any unregistered
package whose documents it can rewrite.

Previous prefixes include archived kind directories,
`steering/`, dated `decisions/<YYYY-MM>/` and `materials/`. Ignore empty directories, root README,
remarks and other roots. A bare decisions directory contains no record. Historical evidence and
pinned release inputs keep their source paths.

## 4. Interfaces & Data Contracts

### 4.1 Templates

`.devkit/managed/docs/templates/{capability,invariant,usecase,ux,decision,intent,milestone,design,domain,operations,knowledge,knowledge-glossary}.md` and
`.devkit/managed/development/templates/proposal.md`: frontmatter with a required English
`summary`, the H1 `# [<ID>] <Title>` convention and the section skeleton of each document kind (`devkit spec proposal
new` and `padr` write the proposal and PADR shapes themselves; `CAP-DLV-proposal-planning`). The `intent` template has
no ID, because an Intent record has none (`CAP-DOCS-document-model#intent-record-form`).
`.devkit/managed/docs/templates/reference.md` shapes a reference page without frontmatter or ID (section 3.1).

### 4.2 Docs Skeleton

Core repair and full sync share `.devkit/docs-skeleton.json` (`DESIGN-starter-origins`).
Comparison MUST prefer the shared original hash and use a matching docs skeleton receipt hash only
when the shared entry is absent. Comparison reports paths in lexical order. Equal bytes are current, otherwise the
original distinguishes a package update, a project edit or changes on both sides. For absent paths,
a full starter without a previous entry is new. Other eligible absences are missing.
See the [command reference](../../../reference/development/reference/docs.md#compare-documentation-starters)
for the status names, repair commands and error handling.

The docs bundle's `docs-skeleton` asset seeds `docs/`, each file written once where absent and then project-owned:

```text
docs/
├── README.md                                  # entry
├── behavior/{capabilities,usecases,ux}/README.md
├── direction/decisions/README.md
├── reference/materials/README.md
├── reference/background/                     # glossary.md and glossary.yaml
├── reference/development/                    # setup.md, workflow.md and ci-cd.md
└── system/architecture/                      # README.md and arc42 chapters 01, 03, 05-1, 05-2, 06, 07, 08
```

The directory READMEs describe document authoring without SDD entry obligations. SDD proposal and roadmap catalog
guidance stays in the spec skill references. Existing seeded bytes stay project-owned.

The seeded `reference/background/glossary.md` (steering frontmatter `title` and `summary`) table is `Term | Definition | Owner | Avoid | Code identifiers` (`ADR-writing-and-terminology-guidance`):
the definition also states what a term excludes, `Owner` is the defining document ID or owning component, `Avoid` lists
rejected synonyms (also synonyms of the term's cluster in `glossary.yaml`) and `Code identifiers` the matching fields,
types and paths. Its "Avoided Generic Nouns" section holds the project's additions to the `living-spec-writing` default
list and its accepted exceptions, and the file points to that instruction. A project-owned glossary with older columns
is not migrated; the instruction's fallback records the same fields in its existing cells.

Every seeded ID-bearing document MUST parse without document-index problems and resolve by its declared ID.
The package regression test verifies all seeded architecture IDs and preservation of customized content. The
consumer wheel smoke installs devkit-development after the base-only checks, verifies its command mount, and checks
opt-in docs seeding and discovery in the installed package.
