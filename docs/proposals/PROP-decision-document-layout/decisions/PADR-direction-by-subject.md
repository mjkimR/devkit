---
id: PADR-direction-by-subject
title: Group direction by subject at each docs root
summary: "For project and package decisions, we group direction by subject and derive passage links from owners, to keep related choices discoverable without duplication, accepting explicit adoption links and a separate background directory."
proposal: PROP-decision-document-layout
supersedes: [ADR-steering-documents, ADR-namespace-steering-directories, ADR-namespace-steering-registers, ADR-ux-screens, ADR-writing-and-terminology-guidance, ADR-document-system]
status: draft
created_at: 2026-12-25
---

# [PADR-direction-by-subject] Group direction by subject at each docs root

## 1. Context & Problem Statement

A maintainer starting at delegation can encounter two different promises about who handles a
small fix. A glossary is background. Neither a common path nor a citation establishes the scope
of the promise. `MAT-decision-layout-trials` shows both the missing link and the cost of reading
whole owners to answer a narrow question.

## 2. Decision Drivers

- Find each applicable choice at one owner even when consumers move.
- Keep a package's additional choice visible only in that package.
- Minimize ongoing reading and maintenance, excluding the cost of migration.

## 3. Considered Options

- **Keep background in steering and use citations.** Two meanings compete for the name.
  Ordinary references miss the scope of adoption.
- **Group by kind.** Easy to browse every Steering record. A person inspecting one subject
  visits separate directories for values and trade-offs.
- **Group by subject with a derived query (selected).** Bounded passage reads tie in the
  comparison. One directory brings the two questions about a subject together.
- **Separate editable register.** A reader can start there, but every changed choice then
  requires updating another statement or checking it for drift.

## 4. Decision Outcome

- Each docs root groups direction by the subject's owning area and stable key. This keeps
  the subject together when a feature moves. → `CAP-DOCS-document-model` the **Direction placement** draft (MUST).
- Descriptive files have a separate background directory at each root.
  → `CAP-DOCS-document-model` the **Background at each docs root** draft (MUST).
- The query derives applicable passages from owners and scoped adoption.
  → `CAP-DOCS-document-lookup` the **Choice selection** draft (MUST).
- Search reads synonyms from the same scoped background directories.
  → `CAP-DOCS-document-search` the **Background synonyms** draft (MUST).

Supersedes in part `ADR-steering-documents`: the project background directory name, glossary paths and docs context directory declaration.

Supersedes in part `ADR-namespace-steering-directories`: the package background directory name and its mirrored paths.

Supersedes in part `ADR-namespace-steering-registers`: the directory paths for glossary, synonyms and UX registers at either root.

Supersedes in part `ADR-ux-screens`: the root UX register path used by authors and synchronization.

Supersedes in part `ADR-writing-and-terminology-guidance`: the locations for project glossary exceptions and search synonyms.

Supersedes in part `ADR-document-system`: the seeded glossary synonym path.

## 5. Consequences

A second consumer adds a link. A decision edit changes one passage. The location of a
subject carries no authority. Authors maintain each new adoption, and reviewers check for
missing links that no index can detect. Browsing all project values now crosses subject
directories unless the reader uses the query.

## 6. Confirmation

Replay `MAT-decision-layout-trials` at both roots. Check scope and passage equality after moves.
Run the context, search, handbook and registration checks in the proposal blueprint.
Review only for omissions of intended commitments and the interpretation of authority.
