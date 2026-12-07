---
id: SPEC-living-spec-status-unification
title: Unify Living Spec frontmatter statuses and terminal handling
summary: Unify Living Spec frontmatter lifecycle/readiness statuses (planned | active | retired, draft folded into planned) and retired terminal handling across all seven Living Spec kinds, enforce them in RULE-spec-format, and keep execution-workflow statuses restricted to work documents.
status: in-progress
created: 2026-12-07
decomposed_from: PROP-living-spec-status-simplification
related_capabilities:
  - CAP-DOCS-document-model
  - CAP-DOCS-contract-evidence
  - CAP-DOCS-document-lookup
  - CAP-GOV-spec-rules
  - CAP-TRACE-code-entrypoints
  - CAP-DLV-release-handbook
  - CAP-VIEW-repository-viewer
related_usecases:
  - UC-find-the-right-documents
workflow: sdd-spec-feature
---

# [SPEC-living-spec-status-unification] Unify Living Spec frontmatter statuses and terminal handling

## 1. Problem Statement & Motivation

Handed off to Development on 2026-12-07.
- **Preserved Materials**: `docs/materials/2026-12/20261207-living-spec-status-unification`
- Target Docs Blueprint: `PROP-living-spec-status-unification-target` (Living Spec targets for this plan and reconcile.md)
- Decision: `ADR-living-spec-lifecycle-status`.

The seven Living Spec kinds (capability, use case, UX, architecture, design, domain, operations) declare three
status vocabularies, and `RULE-spec-format` checks only the design, domain and operations one; architecture
documents are not checked at all. Only design, domain and operations have a terminal status, so a retired capability
or use case stays in default `devkit docs list`, search and `devkit docs evidence`. No governance rule reads a
Living Spec status, so a document describing behavior not built yet fails the liveness checks of current behavior
(entrypoint existence, cited `devkit` commands, use case and screen agreement), and a planned capability's rules are
reported as `unverified` instead of `planned`.

This spec gives all seven kinds one validated `planned | active | retired` vocabulary (`draft` folded into
`planned`), makes `retired` terminal for every kind, lifts exactly the liveness checks whose premise a status makes
false, gives every rule of a `planned` capability the planned status, and aligns the viewer, the release handbook
coverage, the bundle templates and the guidance. `UC-find-the-right-documents` extension 1f covers every Living Spec
kind afterwards.

## 2. User Stories

- **US-1**: As an agent reading any Living Spec document, I want one status vocabulary with one meaning per value, so
  that I can tell built, unbuilt and historical documents apart without knowing the kind.
- **US-2**: As an author doing Doc-first design, I want a whole `status: planned` document to pass the liveness
  checks that only built behavior can satisfy, while structure and references stay checked.
- **US-3**: As an agent browsing documents, I want retired documents of every Living Spec kind hidden from default
  list, search, evidence and viewer navigation and still resolvable.
- **US-4**: As a consumer project maintainer, I want legacy values reported with a deterministic remediation and the
  safe ones rewritten by the fix.

## 3. Non-Goals

1. **Scope Excluded**: Changing contract evidence link-presence tokens (`implemented`/`unverified`), retiring
   `[review]` markers or turning contract-marker validation into warnings; those belong to a parallel change. The
   evidence change here is only the planned capability inheritance, written against the current token names.
2. **Scope Excluded**: Decoupling `[planned]` markers from work IDs, and any non-blocking drift notice for a planned
   document with live entrypoints.
3. **Scope Excluded**: Redesigning the viewer beyond its retired filter and status labels; deleting existing ADRs or
   rewriting completed `specs/`.
4. **Scope Excluded**: Cross-cutting guidance outside the `docs` bundle (spec constitution, harness, adaptive-dev,
   glossary, other packages' READMEs).
5. **Scope Excluded**: A capability section that owns `RULE-cli-contract` (recorded as
   `FB-cli-contract-has-no-owning-capability`); its skip is stated in the rule's guide and the rules reference.

## 4. Acceptance Criteria & Behavioral Contracts

Fixture IDs below (CAP-A-x, UC-a, UX-a, ARCH-01-x) are plain text.

### [AC-01] Living Spec status vocabulary
- **Given** a capability, use case, UX, architecture, design, domain and operations document each with `status`
  `planned`, `active` or `retired`, and others with `draft`, `proposed`, `completed`, `deprecated` or `Active`
- **When** `devkit rules check` runs `RULE-spec-format` on them
- **Then** the three exact lower-case values produce no `RULE-spec-format` violation, and each other value produces
  exactly one violation whose remediation names `planned`, `active` and `retired`
- **And** for `draft` and `proposed` (trimmed, any case) the remediation names `planned` for unbuilt and `active`
  for built behavior and the violation is not fixable; `deprecated` and `Active` are fixable

### [AC-02] Legacy status fix
- **Given** Living Spec documents whose `status` is `deprecated`, `Active`, ` RETIRED` (quoted with a space),
  `draft`, `proposed` and `completed`
- **When** `devkit rules fix` runs `RULE-spec-format`
- **Then** only the value of the top-level `status:` line changes: `deprecated` becomes `retired`, `Active` becomes
  `active`, ` RETIRED` becomes `retired`, and every other byte of the file is unchanged
- **And** `draft`, `proposed` and `completed` are left as written and still reported

### [AC-03] Default status
- **Given** a Living Spec document of each kind with no `status`, and a milestone, a proposal anchor and a proposal
  feedback file with no `status`
- **When** `devkit rules fix` runs `RULE-spec-format`
- **Then** every Living Spec document gets `status: planned`; the milestone gets `planned`, the feedback `open` and
  the proposal `draft`
- **And** every row of the kind table with `living_spec=True` has `default_status == "planned"`

### [AC-04] Architecture documents in scope
- **Given** `docs/architecture/` and a namespace docs root's `architecture/` holding a document without a
  frontmatter block, one without `title`, one with `status: draft`, one with an unquoted `summary`, and a `README.md`
- **When** `devkit rules check` runs `RULE-spec-format`
- **Then** the first three are reported and the unquoted summary and `README.md` are not (no formal role check)
- **And** `uv run devkit rules check docs/architecture` exits `0` on this repository's 14 architecture documents

### [AC-05] Retired is terminal for every Living Spec kind
- **Given** a capability, use case, UX and architecture document with `status: retired` (also ` Retired ` quoted)
  beside active ones
- **When** `devkit docs list`, `devkit docs search` and `devkit docs evidence` run without `--history`
- **Then** the retired documents are not listed, searched or counted; with `--history` (or `list --status retired`)
  they are, and `devkit docs resolve` and `devkit docs refs` still find them
- **And** the CAP, UC, UX and ARCH rows of the kind table hold `terminal_statuses == {"retired"}`

### [AC-06] Every rule of a planned capability is planned
- **Given** a capability with `status: planned` whose rules are unmarked with a counted test, marked `[partial]`,
  marked `[review]`, and unmarked without a test, beside an active capability with the same rules
- **When** `devkit docs evidence` and `devkit docs show` report them
- **Then** every rule of the planned capability has status `planned`, its `marker` is reported as written and its
  test counts stay beside the status; the active capability's rules keep their computed statuses
- **And** a capability status ` Planned ` (trimmed, any case) has the same effect; `devkit docs show` without a
  collection also reports `planned`

### [AC-07] Planned entrypoints
- **Given** a capability with `status: planned` declaring an entrypoint that does not exist, one that a snapshot
  diff deletes, a non-string item and a glob path, and a retired capability declaring a missing entrypoint
- **When** `RULE-code-entrypoints` runs (workspace and `--staged` runs)
- **Then** the planned document's missing and deleted paths are not reported, its non-string item and glob path are
- **And** the retired document's missing path is reported as `Dead code entrypoint`

### [AC-08] CLI citations in planned and retired documents
- **Given** targeted Markdown files citing an unknown `devkit` command: one with frontmatter `status: planned`, one
  with ` Retired `, one with `status: active`, one with malformed frontmatter (the usecase template's placeholder
  form), one with a non-string status and one without frontmatter
- **When** `RULE-cli-contract` runs
- **Then** the planned and retired files report nothing; every other file reports the unknown command
- **And** the rule module imports no `devkit_docs`

### [AC-09] Retired links need no reverse link
- **Given** a use case listing a capability that does not list it back, once with the capability `retired`, once
  with the use case `retired`, and once with both `planned`
- **When** `RULE-traceability-link` checks and fixes them
- **Then** the two pairs with a retired end are neither reported nor fixed; the planned pair is reported and fixed

### [AC-10] UX agreement by status
- **Given** a UX document whose Step cell names a use case step that does not cite it and that is not reachable or
  terminal, once with the UX document `planned` and the use case `active`, once with either `retired`, and once with
  both `active`
- **When** `RULE-ux-links` runs
- **Then** with differing statuses or a retired end the step-citation, terminal and reachability reports are absent;
  a Step pair naming a missing step and an `active` use case step citing a UX document that does not list it stay
  reported; with both `active` every report appears as today

### [AC-11] UX coverage by status
- **Given** an `active` use case with an uncited step listed only by a `planned` UX document, the same listed by an
  `active` UX document, and a `retired` use case listed by an `active` UX document
- **When** `RULE-ux-coverage` runs
- **Then** step reports appear only for the use case listed by the `active` UX document; Interactions row reports of
  every UX document appear whatever its status

### [AC-12] Release handbook coverage by status
- **Given** a handbook with no English page citing a `planned` capability, a `retired` use case and an `active` use
  case
- **When** `scripts/handbook.py status` runs
- **Then** only the `active` use case is a `HANDBOOK_GAP`

### [AC-13] Viewer retired filter and status labels
- **Given** the viewer's chapter list with retired and active documents of every Living Spec kind
- **When** Include retired is off, then on
- **Then** retired documents of every Living Spec kind are hidden while it is off and shown while it is on
- **And** every Living Spec chapter entry and frontmatter header shows its status, with a distinct label style for
  each of `planned`, `active` and `retired`

### [AC-14] Templates and guidance
- **Given** the `docs` bundle's capability, use case, UX, design, domain and operations templates and the
  architecture seed README
- **When** they are read
- **Then** each writes `status: planned  # planned | active | retired`
- **And** the bundle's constitution, `living-spec-writing`, `capability-writing` and the kind writing instructions
  name the three statuses, admit `status: planned` documents and state that an `active` non-capability body
  describes current state only

## 5. Source feedback

- `FB-cli-contract-has-no-owning-capability` (unit feedback, open): out of scope here; kept for a later capability
  owner decision.
