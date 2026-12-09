---
id: UX-area-status
title: Area status
summary: "Read one capability area's computed status in the Areas tab and open its documents."
area: viewer
element: screen
status: active
usecases: [UC-read-area-status]
capabilities: [CAP-VIEW-repository-viewer]
---

# [UX-area-status] Area status

## 1. Purpose

Read one area's status and open its documents.

## 2. Content

The primary region is the selected area's status; secondary navigation is the area list, as in Proposals and Specs.
A tab-level Refresh sits above the primary region in every state but loading.

- Area list: each area name; the selected one marked.
- Primary region, in this order; Summary is headed by its label and lists each value, every other section is headed
  by its label and count (the summary's count where it carries one, else the number of rows); an empty section reads
  "None":
  - Summary: Capabilities (`caps`), Active capabilities (`active`), Planned capabilities (`planned`), Rules (`rules`),
    Planned rules (`planned_rules`), Partial rules (`partial_rules`), Documents (`docs`), Decisions (`adrs`),
    Operations guides (`ops`).
  - Notices: one line each.
  - Capabilities: full ID, Status, Rules, Planned rules, Partial rules, Entrypoints (a count).
  - Other documents: full ID, Kind, Status.
  - Decisions: full ID, Traces, Planned traces, Stale traces.
  - Operations guides: full ID, Status.
- Each row's full ID is the link that opens it; decision rows open a decision, other rows a document.
- An area whose every count is zero says that no current document carries it, only historical ones.
- In Files after an Areas open: a Back control labelled "Back to area <name>".

Existing viewer component/styles own visual treatment; this element adds no separate style system.

## 3. States

| State | Representation and next action |
| --- | --- |
| loading | List or rollup progress; the previous rollup is not shown; tabs stay available. |
| unselected | The list is loaded and no area is selected; the primary region asks the reader to select an area. |
| populated | The selected area's sections; open a document, select another area or refresh. |
| empty | The repository has no area; the other tabs remain. |
| error | Unknown area: the area is named and Refresh reloads the list. Unavailable: the cause and its code, and for a missing extra the extra `devkit-viewer[docs]`, the `viewer-docs` release variant and the viewer README; the other tabs stay usable. |

## 4. Interactions

| Trigger | Step | From | To | Target | Capability | Feedback |
| --- | --- | --- | --- | --- | --- | --- |
| Open Areas | `UC-read-area-status` 1 | populated | loading |  | `CAP-VIEW-repository-viewer` | List progress, then the unselected prompt |
| No area in repository | `UC-read-area-status` 1a | loading | empty |  | `CAP-VIEW-repository-viewer` | Empty explanation |
| Area status unavailable | `UC-read-area-status` 1b | loading | error |  | `CAP-VIEW-repository-viewer` | Cause and code; install pointer for a missing extra |
| Select area | `UC-read-area-status` 2 | unselected | loading |  | `CAP-VIEW-repository-viewer` | Selected area marked; rollup progress |
| Rollup shown | `UC-read-area-status` 3 | loading | populated |  | `CAP-VIEW-repository-viewer` | Section headings with counts |
| Open document | `UC-read-area-status` 4 | populated | populated | `UX-browse-formal-documents` | `CAP-VIEW-repository-viewer` | Document in Files with "Back to area <name>" |
| Back to area | `UC-read-area-status` 5 | populated | loading | back | `CAP-VIEW-repository-viewer` | Same area marked; rollup progress |
| Refresh | `UC-read-area-status` 3a | error | loading |  | `CAP-VIEW-repository-viewer` | List progress; unselected with a gone-area note if the area vanished |
| Repository change | `UC-read-area-status` *a | populated | loading |  | `CAP-VIEW-repository-viewer` | Pending reads cancelled; list progress |
