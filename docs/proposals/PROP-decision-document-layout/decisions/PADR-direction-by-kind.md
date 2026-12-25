---
id: PADR-direction-by-kind
title: Group direction by kind and derive scoped passage links
summary: "For project and package decisions, we group direction by kind and derive scoped links from owners, to keep area boundaries visible as features change, accepting separate directories for related values and trade-offs."
proposal: PROP-decision-document-layout
supersedes: [ADR-steering-documents, ADR-namespace-steering-directories, ADR-namespace-steering-registers, ADR-ux-screens, ADR-writing-and-terminology-guidance, ADR-document-system]
status: draft
created_at: 2026-12-25
---

# [PADR-direction-by-kind] Group direction by kind and derive scoped passage links

## 1. Context & Problem Statement

A maintainer starting at delegation can encounter two different promises about who handles a
small fix. A glossary is background. Neither a common path nor a citation establishes the scope
of the promise. `MAT-decision-layout-trials` shows both the missing link and the cost of reading
whole owners to answer a narrow question.

## 2. Decision Drivers

- Preserve area boundaries for scoped work as kinds and consumers change.
- Find each applicable choice at one owner even when consumers move.
- Keep a package's additional choice visible only in that package.
- Minimize ongoing reading and maintenance, excluding the cost of migration.

## 3. Considered Options

- **Keep background under steering and follow citations.** One name serves two purposes.
  A citation alone cannot identify adoption.
- **Group direction by subject.** Related records sit together. Browsing all values crosses
  subject directories.
- **Group direction by kind and query by subject (selected).** Keep direct area prefixes
  and bounded reads. Browsing one subject manually can cross directories.
- **Give all subjects permanent folders.** Reassignment preserves paths. Scoping all the
  contracts for an area then requires a derived set or explicit enumeration.
- **Group kinds by purpose.** Fewer top-level folders add a level to common paths.
- **Generate a tracked index.** It supports browsing in a repository but needs a freshness
  check after changes. The query reads current sources directly.

## 4. Decision Outcome

- Cross-area Steering has one home under `direction/steering/`.
  → `CAP-DOCS-document-model` the **Direction placement** draft (MUST).
- Area-specific guidance keeps the owning area inside the kind for direct scoping.
  → `CAP-DOCS-document-model` the **Area guidance** draft (MUST).
- Direction records keep their own identities when several address the same subject.
  → `CAP-DOCS-document-model` the **Direction ownership** draft (MUST).
- Descriptive files have a separate background directory at each root.
  → `CAP-DOCS-document-model` the **Background at each docs root** draft (MUST).
- The query derives applicable passages from owners and scoped adoption.
  → `CAP-DOCS-document-lookup` the **Choice selection** draft (MUST).
- Context includes the selected legacy project path even without registered packages.
  → `CAP-DOCS-namespaces` the **Background provider** draft (MUST).
- Register writes follow the same directory selection as reads during migration.
  → `CAP-DOCS-docs-bundle` the **Register destination** draft (MUST).
- Search reads synonyms from the same scoped background directories.
  → `CAP-DOCS-document-search` the **Background synonyms** draft (MUST).

Supersedes in part `ADR-steering-documents`: the project background directory name, glossary paths and docs context directory declaration.

Supersedes in part `ADR-namespace-steering-directories`: the package background directory name, mirrored paths and provider selection for background, including the empty namespace case.

Supersedes in part `ADR-namespace-steering-registers`: the directory paths for glossary, synonyms and UX registers at either root.

Supersedes in part `ADR-ux-screens`: the root UX register path used by authors and synchronization.

Supersedes in part `ADR-writing-and-terminology-guidance`: the locations for project glossary exceptions and search synonyms.

Supersedes in part `ADR-document-system`: the seeded glossary synonym path.

## 5. Consequences

A second consumer adds a link. A decision edit changes one passage. The location of a
subject carries no authority. Authors maintain each new adoption, and reviewers check for
missing links that no index can detect. Inspecting all the choices for a single
subject by hand can require two directories. A cross-area principle stays in place
when a consuming feature moves.

## 6. Confirmation

Replay `MAT-decision-layout-trials` at both roots. Exercise the split and transfer
cases in `MAT-decision-tree-options`. Check scope and passage equality after moves.
Run the context, search, handbook and registration checks in the proposal blueprint.
Review only for omissions of intended commitments and the interpretation of authority.
