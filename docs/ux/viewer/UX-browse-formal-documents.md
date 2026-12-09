---
id: UX-browse-formal-documents
title: Formal document reading
summary: "Open a formal document in Files or a Proposals or Specs bundle and retain its source context."
area: viewer
element: screen
status: active
usecases: [UC-read-formal-document]
capabilities: [CAP-VIEW-repository-viewer]
---

# [UX-browse-formal-documents] Formal document reading

## 1. Purpose

Open a formal document in Files or a Proposals or Specs bundle and retain its source context.

## 2. Content

The primary region is the selected rendered document; secondary navigation is the Files tree or the Proposals or
Specs list with its filters.

- Selected repository/branch.
- Files tree of the working tree, or the Proposals or Specs list with its filters:
  - Scope selector: All, Global or a namespace with Global.
  - `Search title or ID` and status.
  - Proposals only: priority, size and target area.
  - Specs only: Include completed.
- Frontmatter header with canonical ID, title and status; Living Spec statuses use one label style each.
- Formal body or original raw source; `UX-formal-document-relations` below the header.
- Independent detail/support links and Back to previous document.

Existing viewer component/styles own visual treatment; this element adds no separate style system.

## 3. States

| State | Representation and next action |
| --- | --- |
| loading | Source-labelled progress; switch/back remains available. |
| populated | Canonical document/body; inspect, follow or return. |
| empty | No list entries match the filters; change filters. |
| error | Read failure stays explicit; return to the tree or list. |
| raw | Exact source; Rendered returns in place. |

## 4. Interactions

| Trigger | Step | From | To | Target | Capability | Feedback |
| --- | --- | --- | --- | --- | --- | --- |
| Browse tree or select bundle | `UC-read-formal-document` 1 | populated | populated |  | `CAP-VIEW-repository-viewer` | Directory listing or bundle files |
| Clear empty filters | `UC-read-formal-document` 2a | empty | populated |  | `CAP-VIEW-repository-viewer` | Changed list entries |
| Open document | `UC-read-formal-document` 2 | populated | loading |  | `CAP-VIEW-repository-viewer` | Document read progress |
| Document rendered | `UC-read-formal-document` 3 | loading | populated |  | `CAP-VIEW-repository-viewer` | Canonical identity and status |
| Read retired document | `UC-read-formal-document` 3a | populated | populated |  | `CAP-VIEW-repository-viewer` | Retired status label |
| Return after read error | `UC-read-formal-document` 3b | error | populated | back | `CAP-VIEW-repository-viewer` | Tree or list restored |
| Inspect references | `UC-read-formal-document` 4 | populated | populated | `UX-formal-document-relations` | `CAP-VIEW-repository-viewer` | Direction/source context |
| Follow detail | `UC-read-formal-document` 5 | populated | populated |  | `CAP-VIEW-repository-viewer` | Independent canonical detail |
| Open supporting file | `UC-read-formal-document` 5 | populated | loading | `UX-read-supporting-artifact` | `CAP-VIEW-repository-viewer` | Path/source context |
| Raw / Rendered | global: inspect original source | populated | raw |  | `CAP-VIEW-repository-viewer` | Exact source or body |
| Source change | `UC-read-formal-document` *a | populated | loading |  | `CAP-VIEW-repository-viewer` | Old reads cancelled; selected source shown |
| Back | `UC-read-formal-document` 6 | populated | populated | back | `CAP-VIEW-repository-viewer` | Prior reading position restored |
