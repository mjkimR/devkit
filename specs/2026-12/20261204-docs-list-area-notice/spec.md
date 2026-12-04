---
id: SPEC-docs-list-area-notice
title: Notice when devkit docs list --area matches no area
summary: 'devkit docs list --area returns an empty result silently when its text matches no document area; add a notice naming the existing area values, as devkit docs evidence does (Source feedback: FB-docs-list-area-no-match-silent).'
status: in-progress
created: 2026-12-04
related_capabilities: [CAP-DOCS-document-lookup]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-docs-list-area-notice] Notice when devkit docs list --area matches no area

## 1. Problem Statement & Motivation

`devkit docs list --area <text>` keeps the documents whose frontmatter `area` contains the text
(`CAP-DOCS-document-lookup` section 3.4 rule 2). Agents often pass a capability ID area prefix such as `WT`, which
matches no frontmatter `area`. The command then prints `[PAGE: total=0 ...]` with no notice, which reads like an area
without documents. `SPEC-evidence-area-notice` added the `EVIDENCE_AREA_NO_MATCH` notice to `devkit docs evidence`
and left `list` out; this change gives `list` the same notice.

## 2. Source feedback

- `FB-docs-list-area-no-match-silent`: the whole feedback, with its suggestion (a `NOTICE` with a stable code naming
  the existing areas in its fix, the match unchanged).

## 3. User Stories

- **US-1**: As an agent browsing documents by area, I want `devkit docs list --area` to tell me when its text
  matches no area of the selected documents and which area values exist, so that I can rerun with a correct value
  instead of reading an empty page as an empty area.

## 4. Non-Goals

1. **Scope Excluded**: matching the capability ID area prefix (`CAP-<AREA>-`) or changing the case-insensitive
   substring match of `--area` in any other way.
2. **Scope Excluded**: an error or a nonzero exit for an unmatched `--area`; an empty page stays a produced result.
3. **Scope Excluded**: a notice for an `--area` that matches a selected document which another rule hides, such as
   the default history hiding; the page's `hidden` count already reports it.

## 5. Acceptance Criteria & Behavioral Contracts

The fixture project has CAP-CORE-a (capability, area `core`), UC-b (use case, area `core`), UC-c (use case, area
`ops`, status `proposed`) and SPEC-open (spec, no area).

### [AC-01] An unmatched area reports a notice naming the existing areas

- **Given** the fixture project
- **When** an agent runs `devkit docs list --area WT`
- **Then** stdout is exactly `[PAGE: total=0 offset=0 limit=20 count=0 next=- hidden=0]`, stderr holds one
  `[NOTICE]` block with code `DOCS_LIST_AREA_NO_MATCH` whose text names `--area WT` and whose `[FIX]` ends with
  `core, ops`, and the exit code is `0`

### [AC-02] The notice is data in JSON and never changes the exit

- **Given** the fixture project
- **When** an agent runs `devkit docs list --area WT --format json --strict`
- **Then** the exit code is `0`, `total` is `0`, and `notices` holds exactly one object with `code`
  `DOCS_LIST_AREA_NO_MATCH` and `level` `NOTICE`

### [AC-03] Matching semantics are unchanged

- **Given** the fixture project
- **When** an agent runs `devkit docs list --area OP --format json` and then `devkit docs list --area CAP-CORE
  --format json`
- **Then** the first run lists UC-c with no `DOCS_LIST_AREA_NO_MATCH` notice, and the second has `total` `0` with
  the `DOCS_LIST_AREA_NO_MATCH` notice, because a capability ID prefix is not matched

### [AC-04] The notice names the areas of the selection before the area filter

- **Given** the fixture project
- **When** an agent runs `devkit docs list usecase --status proposed --area core --format json`
- **Then** the exit code is `0`, `total` is `0`, and the `DOCS_LIST_AREA_NO_MATCH` notice's fix names `ops` and not
  `core`

### [AC-05] A selection without areas says so

- **Given** the fixture project
- **When** an agent runs `devkit docs list spec --area core --format json`
- **Then** the exit code is `0`, `total` is `0`, and the `DOCS_LIST_AREA_NO_MATCH` notice's fix says that no
  selected document has an area

## 6. Assumptions

- The notice level is `NOTICE`, as for `DOCS_LIST_STATUS_UNKNOWN` and `EVIDENCE_AREA_NO_MATCH`.
  `ARCH-08-1-agent-output` section 6 states that `--strict` counts warnings only and notices never change the exit
  code, so the exit stays `0` under `--strict`.
- "The selection before `--area`" is the documents every other filter keeps (`KIND`, `--status`, `--where`,
  `--file` and the namespace selection), historical documents included: an area that only historical documents carry
  is a match the `hidden` count reports, not a no-match. The feedback's caution that a merely empty combination must
  not trigger the notice holds within this reading: the notice fires only when no document of that selection has
  a matching area, and its fix lists the areas the selection does have.
- `--area ""` applies no filter (unchanged) and emits no notice.
