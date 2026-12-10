---
id: SPEC-active-work-owns-resolution
title: Active work resolves boundaries.owns entries like RULE-proposal-boundaries
summary: The active-work provider resolves each boundaries.owns entry of an active proposal in the order RULE-proposal-boundaries uses, so docs-root-relative and capability-area file entries map as via=owns.
status: in-progress
created: 2026-12-10
related_capabilities: [CAP-DLV-proposal-planning]
related_usecases: []
workflow: sdd-spec-bugfix
---

# [SPEC-active-work-owns-resolution] Active work resolves boundaries.owns entries like RULE-proposal-boundaries

## 1. Problem Statement & Motivation

A `reviewing` or `accepted` proposal's owned documents should carry its active work in `devkit docs show`,
`devkit docs list --active-work` and the blockers overlay. Proposals write `boundaries.owns` entries docs-root-relative
(`capabilities/<area>/...`), as the proposal template and `RULE-proposal-boundaries` direct, but the provider keeps only
entries starting with `docs/`, so `owns` contributes no path for current proposals.

## 2. Defect Characterization

- **Current behavior**: `_proposal_paths` in `packages/devkit-spec/src/devkit_spec/features/scope/services/active_work.py`
  normalizes each `boundaries.owns` entry and drops it unless it starts with `docs/`. An accepted proposal owning
  `capabilities/a/CAP-A-y.md` (an existing `docs/capabilities/a/CAP-A-y.md`) reports only its `target-docs.md` targets.
- **Expected behavior and its basis**: `CAP-DLV-proposal-planning#active-proposals` maps each file entry of
  `boundaries.owns` as `via=owns`; the owns entry form is the one `RULE-proposal-boundaries` checks, which resolves an
  entry relative to the repository root, then the proposal's namespace docs root (`docs/packages/<name>/`, when
  `namespace` names a registered namespace), then `docs/`, then as a capability area under the namespace's and the global
  `capabilities/`. The provider resolves each entry in that order and maps the first existing candidate when it is a
  file under `docs/`. The capability rule is reworded to state that resolution (decision by the user).
- **Behavior to preserve**: repository-relative `docs/` entries naming an existing file still map as `via=owns`
  (a deliberate change: an entry naming no existing path in the source's tree, a `docs/` one included, now contributes
  nothing, since resolution takes the first existing candidate); a directory entry (trailing
  `/` or resolving to a directory) and an entry resolving outside `docs/` (`src/code.py`) contribute nothing; a file
  under both `targets` and `owns` stays `via=targets`; branch sources resolve in the branch's pinned tree. Covered by
  `test_sources_are_the_checkout_and_local_activity_branches` and the other tests of
  `packages/devkit-spec/tests/integration/features/scope/test_active_work.py` and `test_blockers.py`.
- **Reproduction conditions**: a Git fixture whose accepted checkout proposal and reviewing `plan-*` branch proposal
  list docs-root-relative, capability-area and namespace-docs-root file entries in `boundaries.owns`; call
  `active_work(root, documents)`.

## 3. Non-Goals

1. **Scope Excluded**: changing `RULE-proposal-boundaries`, the proposal template, `boundaries.excludes`, spec unit
   path mapping or the `ADR-blockers-overlay` risk wording (a follow-up for the Host); requiring a `docs/` prefix.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Docs-root-relative and capability-area owns files map as via=owns

- **Given** an active proposal whose `boundaries.owns` lists `capabilities/a/CAP-A-y.md` or `a/CAP-A-y.md` for an
  existing `docs/capabilities/a/CAP-A-y.md`, at the checkout or at a local `plan-*` branch tip
- **When** `active_work` runs
- **Then** the proposal's item lists `docs/capabilities/a/CAP-A-y.md` with `via=owns` exactly once

### [AC-02] The namespace docs root is tried before docs/

- **Given** an active proposal with `namespace` naming a registered namespace `pkg` and an owns entry
  `capabilities/b/CAP-B-z.md` that exists under `docs/packages/pkg/` and under `docs/`
- **When** `active_work` runs
- **Then** the item lists `docs/packages/pkg/capabilities/b/CAP-B-z.md` with `via=owns` and not the `docs/` copy

### [AC-03] Existing owns mapping is preserved

- **Given** owns entries `docs/capabilities/a/CAP-A-y.md`, `docs/capabilities/`, `capabilities/a` (no slash) and
  `src/code.py`, and a file under both `target-docs.md` and `owns`
- **When** `active_work` runs
- **Then** only the `docs/` file maps as `via=owns`, the directories, the non-`docs/` file and an entry naming no
  existing path (`docs/capabilities/a/CAP-A-missing.md`) contribute nothing, and
  the shared file is `via=targets`

## Source feedback

- `FB-active-work-drops-docs-root-relative-owns`: active work drops docs-root-relative `boundaries.owns` entries; this
  spec resolves them in `RULE-proposal-boundaries` order (the feedback's first suggested form).
