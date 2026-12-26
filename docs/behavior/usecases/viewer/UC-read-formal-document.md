---
id: UC-read-formal-document
title: Read a formal document and its supporting context
summary: "A developer opens a design, domain, operations or invariant document in Files, or a bundle document in the Proposals or Specs tab, follows current or historical context and reads supporting files without losing the selected source."
area: viewer
primary_actor: Developer reading repository
supporting_actors: []
status: active
capabilities: [CAP-VIEW-repository-viewer]
entrypoints:
  - extensions/devkit-viewer/frontend/src/SddViewer.svelte
  - extensions/devkit-viewer/frontend/src/features/knowledge/KnowledgeViews.svelte
---

# [UC-read-formal-document] Read a formal document and its supporting context

## 1. Goal

- **Goal**: Reach the intended formal node or support file and understand its authority and source.
- **Scope**: Repository viewer reading.
- **Trigger**: A developer needs implementation, conceptual or operational context.
- **Preconditions**: A repository is selected.

## 2. Main Success Scenario

1. The reader browses the repository tree in Files, or selects a bundle in the Proposals or Specs tab (`CAP-VIEW-repository-viewer`, `UX-browse-formal-documents`).
2. The reader opens the needed design, domain, operations or invariant document, or a document declaring typed formal relations (`CAP-VIEW-repository-viewer`, `UX-browse-formal-documents`).
3. The viewer displays the rendered document with its canonical identity, status and source context (`CAP-VIEW-repository-viewer`, `UX-browse-formal-documents`).
4. The reader inspects current references and historical origin, following a useful target (`CAP-VIEW-repository-viewer`, `UX-formal-document-relations`, `UX-browse-formal-documents`).
5. The reader opens an independent detail or selects a parent-linked supporting file from its inventory or body (`UX-formal-document-relations`, `CAP-VIEW-repository-viewer`, `UX-browse-formal-documents`, `UX-read-supporting-artifact`).
6. The reader returns to the prior reading context (`CAP-VIEW-repository-viewer`, `UX-browse-formal-documents`, `UX-formal-document-relations`, `UX-read-supporting-artifact`).

## 3. Extensions

- **2a.** The Proposals or Specs list shows no entry for its filters, so no document can be opened: the viewer keeps the filters visible; the reader clears or changes them and resumes at step 1 (`UX-browse-formal-documents`).
- **3a.** The document is retired: the viewer shows it with its retired status label; reading continues at step 4 (`UX-browse-formal-documents`).
- **3b.** The document cannot be read: the viewer shows the read error; the reader returns to the tree or list at step 1 (`UX-browse-formal-documents`).
- **4a.** Index reads or known metadata are incomplete: the body and successful rows remain readable; reload resumes at step 4 (`UX-formal-document-relations`).
- **4b.** A related identity cannot resolve: the written target has no arbitrary link; reading continues at step 3 (`UX-formal-document-relations`).
- **5a.** A file is missing or unsupported: the viewer retains path/source and explanation, with available raw/download and Retry/Back; Retry resumes at step 5 and Back at step 3 (`UX-read-supporting-artifact`).
- ***a.** The source changes: old reads and assets are cancelled/disposed; the selected source is shown and the reader resumes at step 1 (`UX-browse-formal-documents`, `UX-read-supporting-artifact`).

## 4. Postconditions

- **Success guarantee**: The reader reaches the intended identified node/file with source and authority context.
- **Minimal guarantee**: The repository is unchanged and missing or incomplete evidence remains explicit.

## 5. Acceptance Criteria (Given / When / Then)

### Scenario 1: Three formal roles and details

- **Covers**: main success scenario
- **Given**: Global/package DESIGN, DOMAIN and OPS documents, aliases, detail and a supporting datasheet.
- **When**: The reader opens a document in Files, inspects references, opens the file and returns.
- **Then**: The canonical context, file bytes and prior reading context remain available.

### Scenario 2: Filtered list and retired document

- **Covers**: 2a, 3a
- **Given**: A Proposals list filter that matches no entry, and a retired DOMAIN document.
- **When**: The reader changes the filter, then opens the retired document in Files.
- **Then**: The empty list retains its filters; the retired document renders with its retired status label.

### Scenario 3: Unreadable document and unresolved identities

- **Covers**: 3b, 4b
- **Given**: A path that cannot be read, and a missing or ambiguous canonical/alias target.
- **When**: The reader opens the path, then inspects the relation.
- **Then**: The read error is shown with a way back to the tree; the written ID remains visible without arbitrary
  navigation.

### Scenario 4: Incomplete source and reload

- **Covers**: 4a
- **Given**: A readable subject and a failed peer read or malformed known metadata.
- **When**: Reference context is shown and reloaded after recovery.
- **Then**: Body/partial rows remain readable, uncertainty is explicit and retry replaces peer context.

### Scenario 5: Supporting file failures

- **Covers**: 5a
- **Given**: Missing or unsupported bytes beside a supported image/CSV/Markdown example.
- **When**: The reader opens each file.
- **Then**: Safe supported content appears; other states retain source/path, supported actions and Back.

### Scenario 6: Source replacement

- **Covers**: *a
- **Given**: A pending old-source artifact or index read.
- **When**: The repository/branch changes.
- **Then**: Old results cannot publish and old object URLs are disposed.


### Scenario 7: Delivered bundle support

- **Covers**: Main success scenario 2–6.
- **Given**: DESIGN bundles and DOMAIN files in multiple areas, with nested parent-owned support and a peer bundle.
- **When**: The reader opens the canonical bundle anchor in Files and a supporting-list file.
- **Then**: The canonical ID identifies the parent; support opens in the same source and Back restores the parent.
  Support, nested stray identities and orphan files never appear as canonical documents.
