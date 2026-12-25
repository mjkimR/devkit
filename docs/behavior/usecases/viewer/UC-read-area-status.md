---
id: UC-read-area-status
title: Read a capability area's status
summary: "A developer opens the Areas tab, selects a capability area and reads its computed status (capabilities with rule counts, other documents, related decisions and operations guides), opening a listed document and returning to the area."
area: viewer
primary_actor: Developer reading repository
supporting_actors: []
status: active
capabilities: [CAP-VIEW-repository-viewer]
entrypoints:
  - extensions/devkit-viewer/frontend/src/features/areas/
  - extensions/devkit-viewer/src/devkit_viewer/features/browse/usecases/area.py
---

# [UC-read-area-status] Read a capability area's status

## 1. Goal

- **Goal**: Learn one capability area's current status, with the numbers devkit-docs' area rollup computes, and reach
  its documents.
- **Scope**: Repository viewer reading.
- **Trigger**: A developer wants to know where an area stands.
- **Preconditions**: A repository is selected.

## 2. Main Success Scenario

1. The reader opens Areas and sees the area list (`CAP-VIEW-repository-viewer`, `UX-area-status`).
2. The reader selects an area (`CAP-VIEW-repository-viewer`, `UX-area-status`).
3. The viewer shows its summary, capabilities with rule counts by status, other documents, related decisions and
   operations guides (`CAP-VIEW-repository-viewer`, `UX-area-status`).
4. The reader opens a listed document in Files (`CAP-VIEW-repository-viewer`, `UX-area-status`).
5. The reader returns to the area (`CAP-VIEW-repository-viewer`, `UX-area-status`).

## 3. Extensions

- **1a.** The repository has no area: the list says so; the other tabs remain (`UX-area-status`).
- **1b.** The area status is unavailable (no `devkit-docs`, refused index): the tab shows the cause, and for a missing
  extra how to install it; the other tabs stay usable (`CAP-VIEW-repository-viewer`, `UX-area-status`).
- **3a.** The area is no longer known (documents changed since the list loaded): the error names the area; Refresh
  reloads the list, leaves no area selected and resumes at step 2 (`CAP-VIEW-repository-viewer`, `UX-area-status`).
- ***a.** The repository changes: pending reads are cancelled and step 1 resumes (`CAP-VIEW-repository-viewer`,
  `UX-area-status`).

## 4. Postconditions

- **Success guarantee**: The reader sees the area's status exactly as devkit-docs' area rollup computes it over every
  namespace of the working tree, and reaches its documents.
- **Minimal guarantee**: The repository is unchanged, and an unavailable or unknown area is explained.

## 5. Acceptance Criteria (Given / When / Then)

### Scenario 1: Read an area and return from a document

- **Covers**: main success scenario
- **Given**: A repository whose documents carry areas, and the viewer installed with its `docs` extra.
- **When**: The reader opens Areas, selects an area, opens a capability and selects Back to area.
- **Then**: The sections show the endpoint's counts, the capability opens in Files and Back shows the same area again.

### Scenario 2: No area and unavailable status

- **Covers**: 1a, 1b
- **Given**: A repository with no area, then a viewer without the `docs` extra.
- **When**: The reader opens Areas.
- **Then**: The tab says the repository has no area, then shows the unavailable cause with the install pointer; the
  other tabs work.

### Scenario 3: Area gone and repository change

- **Covers**: 3a, *a
- **Given**: A selected area whose documents were removed, then a pending area read.
- **When**: The reader selects Refresh, then changes the repository.
- **Then**: No area is selected and the gone area is named; the pending read is cancelled and the new list loads.
