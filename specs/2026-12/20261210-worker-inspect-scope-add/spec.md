---
id: SPEC-worker-inspect-scope-add
title: Additive scope paths for devkit spec worker inspect
summary: Add an additive --scope-add option to devkit spec worker inspect so a Host can admit orchestrator-owned sync outputs of a wave graph without replacing the derived scope, and point the worker validation guidance at it.
status: in-progress
created: 2026-12-10
related_capabilities:
  - CAP-DLV-delivery-roles
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-worker-inspect-scope-add] Additive scope paths for devkit spec worker inspect

## 1. Problem Statement & Motivation

A Development worker that orchestrates a wave graph and edits a bundle source runs `devkit sync`, which rewrites
tracked orchestrator-owned outputs such as `.devkit/installation.json`. `devkit spec wave check` refuses those
outputs on a leaf `_Boundary:` (`SPEC_WAVE_RESERVED_OUTPUT`), so the worker records them in wave handoff item 1 and
its `worker` envelope summary instead. `devkit spec worker inspect` derives its scope only from the Unit, boundaries,
materials, reconciliation targets and source feedback, so the same path fails with `SPEC_WORKER_SCOPE_OUTSIDE`.

Today the Host's only way to admit the verified output is a complete replacement scope (`--scope` or `--scope-file`):
it must copy every derived entry and append the sync paths, which loses the derived source labels and invites
omissions. `FB-wave-sync-output-fails-worker-inspect-scope` records this friction.

## 2. User Stories

- **US-1**: As the Host validating a wave-graph worker range, I want to add the exact sync outputs I verified to the
  derived inspection scope, so that I keep the derived entries and their provenance and only name what I checked.
- **US-2**: As the Host, I want the worker validation guidance to tell me when to use the additive option and which
  provenance checks come first, so that orchestrator-owned outputs stay off leaf boundaries.

## 3. Non-Goals

1. **Scope Excluded**: inspection does not admit wave handoff `(sync output)` paths or the worker summary's sync list
   by itself. The Host keeps the provenance checks and decides what to add.
   - **Rationale**: an automatic admission would turn worker-written records into scope authority (decision by the
     user).
2. **Scope Excluded**: `--scope` and `--scope-file` keep their full-replacement meaning and help text; no union with
   derived scope is introduced for them.
3. **Scope Excluded**: `devkit spec wave check` keeps refusing reserved outputs on leaf boundaries
   (`SPEC_WAVE_RESERVED_OUTPUT`); `spec-tasks` and the exit-check wording of the `spec-orchestrate` waves reference are
   unchanged.
4. **Scope Excluded**: no file form of the additive option (`--scope-add` only, repeatable).

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Added paths extend the derived scope with their own source
- **Given** a committed Development range whose only outside path is `.devkit/installation.json`
- **When** the Host runs `devkit spec worker inspect --scope-add .devkit/installation.json --format json`
- **Then** the command exits `0`, `scope` holds every derived entry unchanged followed by
  `{"path": ".devkit/installation.json", "source": "host-added"}`, `outside_scope` is empty and `checks.scope.status`
  is `pass`

Text output prints `[SCOPE_ENTRY: .devkit/installation.json source=host-added]` after the derived entries. The option
repeats; each value adds one entry in the given order.

### [AC-02] Added paths admit only what they name
- **Given** a committed range with two outside paths, `.devkit/installation.json` and `extra/file`
- **When** the Host runs inspect with `--scope-add .devkit/installation.json` only
- **Then** the command exits `1`, `outside_scope` is `["extra/file"]` and the scope advisory is
  `SPEC_WORKER_SCOPE_OUTSIDE`

A literal added path matches itself and its descendants at path-component boundaries, as other scope entries do.

### [AC-03] Invalid added paths and combinations are input errors
- **Given** any committed range
- **When** the Host passes `--scope-add` with an absolute path, a `..` component, a glob character, an empty value or
  `.`
- **Then** the command exits `2` with `SPEC_WORKER_SCOPE_UNRESOLVED` and `[TARGET]` `--scope-add`, and no check runs
- **When** the Host combines `--scope-add` with `--scope` or `--scope-file`
- **Then** the command exits `2` with `ARGUMENT_INVALID` naming the conflicting flags, because a replacement scope
  already lists every authorized path

### [AC-04] Derived-scope failures stay not-run
- **Given** a Unit whose scope cannot be derived (for example an unsupported `workflow` in `spec.md`)
- **When** the Host passes `--scope-add`
- **Then** `checks.scope.status` stays `not-run` with its `SPEC_WORKER_SCOPE_UNRESOLVED` cause; added paths never
  replace an underivable scope

`--scope-add` changes neither `scope_extensions` nor `checks.scope_extensions`: an added path is not an extension.

### [AC-05] Host guidance adds verified sync outputs instead of replacing scope
- **Given** the `spec-delegate` worker validation reference
- **When** a Host validates a wave-graph range whose orchestrator-owned sync outputs lie outside the derived scope
- **Then** it states that the Host first verifies each output by the three provenance checks and the handoff item 1
  and worker summary match, then reruns `devkit spec worker inspect --format json` with each verified path as
  `--scope-add`, keeps those outputs out of leaf `_Boundary:` declarations and requires passing scope and extension
  checks

### [AC-06] Living Spec and reference docs describe the option
- **Given** `CAP-DLV-delivery-roles` §4.2 and the `devkit-spec` README
- **When** they describe worker inspection inputs
- **Then** they name `--scope-add` as additive with source `host-added`, state that it is exclusive with the
  replacement options, and state that inspection itself still widens nothing on its own

## 5. Assumptions

- The source label is `host-added`, as the user's decision suggests; it distinguishes Host additions from
  replacement `argument` entries.
- Combining `--scope-add` with a replacement scope is refused rather than unioned: the replacement contract says the
  list is complete, and refusing keeps both meanings unambiguous.
- `.` is refused for `--scope-add` because it would admit every path and void the scope check; a Host that means the
  whole repository can still pass `--scope .`.

## Source feedback

- `FB-wave-sync-output-fails-worker-inspect-scope`: addressed by the additive option and the Host guidance; its
  suggested automatic admission is rejected by the user.
