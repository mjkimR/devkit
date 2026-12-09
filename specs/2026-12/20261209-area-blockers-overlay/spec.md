---
id: SPEC-area-blockers-overlay
title: Area Blockers Overlay for devkit docs area
summary: Adds a typed devkit.docs.blockers entry-point group, called only by devkit docs area --blockers, and a devkit-spec provider that reports pending questions, unresolved problems, unfinished dependencies and blocking feedback on an area's documents.
status: in-progress
created: 2026-12-09
depends_on:
  - SPEC-area-status-rollup-and-adr-traces
related_capabilities:
  - CAP-DOCS-document-lookup
  - CAP-DLV-proposal-planning
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-area-blockers-overlay] Area Blockers Overlay for devkit docs area

## 1. Problem Statement & Motivation

Handed off from proposal PROP-area-blockers-overlay on 2026-12-09.
- **Preserved Materials**: `docs/materials/2026-12/20261209-area-blockers-overlay`
- Target Docs Blueprint: `PROP-area-blockers-overlay-target` (Living Spec targets for this plan and reconcile.md)
- Decision: `ADR-blockers-overlay`.

The user deferred the blockers layer of `SPEC-area-status-rollup-and-adr-traces` to this work; that SPEC landed
`devkit docs area` with `--with-evidence` and `--active-work` and no blockers. Planning rechecked the evidence at HEAD
`269ee7dae` (historical Git `dc394f293eff5181eee2dde8270cb7d6afe11837:docs/proposals/PROP-area-blockers-overlay/envelopes/scout-01.yaml` to `scout-03.yaml`,
`docs/materials/2026-12/20261209-area-blockers-overlay/20261209-area-blockers-overlay-evidence.md`) and settled the
source choice.

### 1.1 Blockers are delivery state outside devkit-docs

An area rollup that shows what holds its documents up (a question waiting for the user, a recorded problem nobody
resolved, a prerequisite that has not landed, feedback filed as blocking) saves an agent from reading envelopes and
dependency lists unit by unit. That state belongs to devkit-spec and devkit-agt. devkit-docs must not import
devkit-spec (`ARCH-05-2-components`) and reads no work status or branch itself
(`CAP-DOCS-document-lookup#no-overlay-without-a-provider`); delivery state reaches `devkit docs` only through
entry-point groups (`ADR-active-work-overlay`, `ADR-area-rollup`). Both rules stay, and no markdown output is offered.

### 1.2 Evidence at the Planning head

- **Only the branch pass sees anything today.** No feedback has ever used severity `critical` or `blocked`, and every
  `depends_on` at HEAD names a completed SPEC; an index-only source reports nothing. The active-work branch pass
  reaches units whose envelopes hold pending questions.
- **The pieces exist.** The active-work provider already discovers active units on the checkout and local `plan-*` and
  `dev-*` tips within 5 seconds and maps each to document paths (`CAP-DLV-proposal-planning#active-work-sources`,
  `CAP-DLV-proposal-planning#bounded-discovery`, `CAP-DLV-spec-bundles#active-spec-units`). Envelope hold state is
  computed by `collect_envelopes(...).hold()` in the public module `devkit_agt.features.workflow.services.envelope`,
  which accepts lazy file loaders, so `git show` reads of a branch tip need no checkout. An unresolved `depends_on`
  is computed nowhere today.
- **Extending active work would change existing output.** A blocker kind on active-work items would change
  `devkit docs show` and `devkit docs list --active-work`; a text field through `devkit.docs.status_overlay` is
  untyped and paid on every `list` call.

### 1.3 Hypothesis

A typed `devkit.docs.blockers` entry-point group, called only by `devkit docs area --blockers`, with a devkit-spec
provider that reuses the active-work unit discovery, surfaces an area's blockers without devkit-docs importing
devkit-spec or reading branches, and without changing `show`, `list` or the default `area` lines other than one
trailing `blockers=-` summary field.

## 2. User Stories

- **US-1**: As an agent reviewing a capability area, I want `devkit docs area AREA --blockers` to list the pending
  questions, unresolved problems, unfinished dependencies and blocking feedback on the area's documents, so that I
  see what holds the area up without reading envelopes and frontmatter unit by unit.
- **US-2**: As a maintainer of devkit-docs, I want blockers to arrive only through a typed provider group, so that
  devkit-docs stays workflow-neutral and `show` and `list` stay unchanged.

## 3. Non-Goals

1. **Scope Excluded**: `devkit docs show`, `list`, `resolve`, `refs`, `search` and the rules never compute blockers;
   no markdown output; no `severity` field and no per-row blocker counts on `AREA_CAP` or `AREA_DOC`.
2. **Scope Excluded**: feedback is never read from a branch; the docs-root-relative `boundaries.owns` mapping limit
   (`FB-active-work-drops-docs-root-relative-owns`) is inherited unchanged.
3. **Scope Excluded**: no viewer change (`PROP-viewer-area-status-view` excludes Git-reading layers) and no shared
   discovery result between the active-work and blockers providers (`ADR-blockers-overlay` follow-up).

## 4. Acceptance Criteria & Behavioral Contracts

### Scenario 1 [AC-01]: Blockers layer with one provider

- **Given** an index whose area `a` holds documents CAP-A-x and CAP-A-y and one fake provider registered in
  `devkit.docs.blockers` that reports blocker B1 on CAP-A-x's path, blocker B2 on both paths and blocker B3 on a path
  no indexed document has.
- **When** `devkit docs area a --blockers` runs, in text and with `--format json`.
- **Then** it exits `0`, prints exactly three `AREA_BLOCKER` lines after the `AREA_OPS` lines, ordered by document ID
  then blocker ID (CAP-A-x B1, CAP-A-x B2, CAP-A-y B2), each with `kind=`, `doc=`, `source=` and `summary=`;
  `AREA_SUMMARY` ends with `blockers=2`; JSON `summary.blockers` is `2` and the top-level `blockers` is a list of two
  `{"id", "kind", "summary", "source", "documents"}` records ordered by ID, B2 with both document IDs.
- **And** a blocker ID that a second provider also reports is kept once, from the provider loaded first.
- **And** without `--blockers` the fake provider is never called, `AREA_SUMMARY` ends with `blockers=-`, no
  `AREA_BLOCKER` line is printed and JSON `summary.blockers` and `blockers` are `null`.

### Scenario 2 [AC-02]: Provider failure, skipped sources and no provider

- **Given** the area of AC-01.
- **When** `devkit docs area a --blockers` runs with a provider that fails to load, one that raises and one that
  returns a malformed result (a non-mapping, an unknown `kind`, a non-list `paths`).
- **Then** each such provider's whole result is left out with one `DOCS_OVERLAY_FAILED` warning naming it
  (`extension: <name>`), the other providers still apply, and the exit code is `0`, or `1` under `--strict`.
- **And** a provider that reports skipped sources adds one `DOCS_BLOCKERS_PARTIAL` notice whose detail lists each
  `<source>: <reason>`, and the exit code stays `0` also under `--strict`.
- **And** with no provider registered the layer is empty: `blockers=0`, an empty JSON `blockers` list and no notice.

### Scenario 3 [AC-03]: show and list unchanged

- **Given** a blocker provider registered in `devkit.docs.blockers` that records its calls.
- **When** `devkit docs show <ID>`, `devkit docs list` and `devkit docs list --active-work` run.
- **Then** the provider is never called and their output is byte-identical to the output without the group
  registered; the existing `show` and `list` tests stay green.

### Scenario 4 [AC-04]: devkit-spec provider on a fixture repository

- **Given** a Git fixture repository whose checkout indexes CAP-A-x and CAP-A-y, an open feedback document with
  severity `blocked` whose `target` is CAP-A-y#rule and another open one with severity `workaround`, and a local
  `plan-q` branch whose reviewing proposal PROP-q targets CAP-A-x and holds a `worker` envelope with one pending
  question, a `worker` envelope with an unresolved problem and `depends_on` naming SPEC-unlanded (not a completed SPEC
  in the checkout).
- **When** the registered provider `devkit_spec.features.scope.services.blockers:blockers` is called with the
  workspace root and its indexed documents.
- **Then** it returns exactly four items: a `question`, a `problem` and a `dependency` on CAP-A-x's path with IDs
  `PROP-q:<envelope file>#<question id>`, `PROP-q:<envelope file>` and `PROP-q:depends_on:SPEC-unlanded`, and a
  `feedback` item with the feedback ID on CAP-A-y's path; and `skipped` is empty.
- **And** the repository's working tree status, its refs and their targets are unchanged after the call.
- **And** a malformed `worker` envelope is reported as a `problem`, a unit whose envelopes cannot be read at its
  source is a skipped source, and a `depends_on` naming a completed SPEC of the checkout yields no item.

### Scenario 5 [AC-05]: Documents and architecture checks

- **Given** the Living Spec edits of `PROP-area-blockers-overlay-target` and the new feature edge
  `devkit_spec.features.scope` to `devkit_agt.features.workflow` in `.devkit/architecture.toml`.
- **When** `uv run devkit rules check`, `just check` and the architecture tests run.
- **Then** each exits `0` with no violation on the changed documents or the new import.

## 5. Assumptions

1. **Envelope file in item IDs**: `<envelope file>` in a question or problem ID is the envelope's file name
   (`worker-02.yaml`), not its `envelopes/` path; the `source` field carries the full path.
2. **Sources**: a unit blocker's `source` is `<ref>:<unit>/envelopes/<file>` for a branch read and the
   workspace-relative envelope path for the checkout; a dependency's source is the unit's anchor (`spec.md` or
   `proposal.md`) in the same form; a feedback item's source is the feedback document's path.
3. **Summaries**: a question's summary is its title, a problem's its cause, a malformed worker envelope's
   `malformed worker envelope: <reason>`, a dependency's `depends on <ID> (<status>)` with `not indexed` for an ID the
   checkout does not index, and feedback's its title.
4. **Dependencies of proposals**: an active proposal's anchor `depends_on` is read like a spec's; a target matches an
   indexed document's declared ID exactly.
5. **JSON placement**: the top-level `blockers` key follows `operations` and precedes `notices`; `summary.blockers`
   follows `ops`.
