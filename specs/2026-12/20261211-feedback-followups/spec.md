---
id: SPEC-feedback-followups
title: Feedback follow-ups of the 2026-12-11 batch
summary: Resolve the seven open feedback records the 2026-12-11 batch left outside its write scopes, adding target-docs.md to an existing proposal bundle, a workspace dependency closure for installed-consumer wheels and the user-global advisory ADR.
status: in-progress
created: 2026-12-11
related_capabilities:
  - CAP-DLV-proposal-authoring
  - CAP-DLV-proposal-planning
  - CAP-DIST-global-scope
  - CAP-DIST-context-and-playbooks
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-feedback-followups] Feedback follow-ups of the 2026-12-11 batch

## 1. Problem Statement & Motivation

The 2026-12-11 batch (SPEC-review-plan-completeness, SPEC-essential-package, SPEC-dist-global-scope,
SPEC-dispatch-package) left seven open feedback records whose fixes fell outside those units' write scopes. The user
asked to clear them as one follow-up unit after the batch landed.

### Source feedback

Agreed scope (Host intent; the user asked for the feedback work and follow-ups to proceed):

- `FB-dist-test-docstring-names-docs-bundle`: name the `essential` bundle in the devkit-dist test docstring.
- `FB-roadmap-names-retired-sweep-playbook`: replace the retired `sweep` playbook mentions in
  `MS-living-spec-status-simplification` with the `code-sweep` skill's docs drift area (wording only).
- `FB-reconcile-waiver-key-unnamed`: show a waived target with its `rationale:` key in the spec-sync step 2 example
  (edit the source bundle, not `.devkit/managed/`).
- `FB-e2e-wheel-lists-miss-new-pins`: let the installed-consumer e2e wheel helper add the workspace dependency closure
  of the named packages, so a test names only the packages under test.
- `FB-target-docs-scaffold-for-existing-proposal`: let `devkit spec proposal new <slug> --with-target-docs` (or a
  small subcommand) add only `target-docs.md` to an existing bundle, with capability/reference docs in step.
- `FB-global-scope-adr-follow-up`: item 1 was done by SPEC-dispatch-package (reference repair of
  `ADR-dist-global-scope-root`); item 2 records the user-global advisory exception (bare `devkit ... --global`) as a
  partial supersession of `ADR-keep-uv-run-as-the-agent-facing-devkit-invocation`, limited to user-global
  installations. This matches decision D1 already accepted in SPEC-dist-global-scope and
  `CAP-DIST-global-scope#global-advisory-commands`; no new decision.
- `FB-dispatch-adr-global-advisory-exception`: narrow the two sentences of `ADR-global-tool-dispatch-invocation` so
  they name the user-global advisory exception (same decision as above).

### Assumptions

1. The user-global exception is recorded in a new ADR (ADR-user-global-advisory-invocation) that supersedes
   `ADR-keep-uv-run-as-the-agent-facing-devkit-invocation` in part, limited to user-global installations, rather
   than by editing `ADR-dist-global-scope-root`: the repository records a changed decision as a new ADR with
   `supersedes`, and the dispatch exception set the same precedent. Its decision is D1 of SPEC-dist-global-scope.
2. Adding `target-docs.md` to an existing bundle extends `new --with-target-docs` instead of adding a subcommand: the
   planning reference already names that command, and the existing-bundle case is detected without new syntax.
   Creation-only options cannot apply to an existing bundle, so they are refused rather than silently ignored.
3. The closure follows only the runtime `[project] dependencies` of each named package (not optional extras or
   dependency groups) and keeps only names that are workspace members.

## 2. User Stories

- **US-1**: As a Planning agent on a proposal drafted without `target-docs.md`, I want the documented scaffold command
  to add the file, so that I do not copy the template by hand.
- **US-2**: As a maintainer of installed-consumer e2e tests, I want each test to name only the packages under test, so
  that a new pinned workspace dependency needs no edit across test files.
- **US-3**: As a reader of the accepted decisions, I want them to state the user-global advisory exception, so that I
  do not rewrite global advisories back to `uv run devkit`.
- **US-4**: As an agent following the spec-sync skill, a milestone or a test docstring, I want them to name the
  current keys, mechanisms and bundles.

## 3. Non-Goals

1. **Scope Excluded**: no change to the decision of any ADR; `ADR-dist-global-scope-root` is not edited (its item 1
   repair already landed). No change to `CAP-DIST-global-scope` rules or the advisory output of global commands.
2. **Scope Excluded**: no new `devkit spec proposal` subcommand and no change to `new` for a bundle that does not
   exist. No `target-docs.md` for a single-file proposal.
3. **Scope Excluded**: e2e tests other than the six installed-consumer tests named by
   `FB-e2e-wheel-lists-miss-new-pins` keep their wheel lists; the release smoke scripts are unchanged.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] The devkit-dist guide-bundle test names the essential bundle
- **Given** `packages/devkit-dist/tests/integration/features/distribution/test_guide_bundle.py`
- **When** its module docstring is read
- **Then** it places the generic development subagents in devkit-essential's `essential` bundle, cites
  `ADR-essential-delegation-package`, and `rg -n "devkit-docs' \`\`docs\`\` bundle"` on the file matches 0 lines

### [AC-02] The milestone names the code-sweep docs drift area
- **Given** `MS-living-spec-status-simplification`
- **When** `rg -n "sweep\` playbook" docs/roadmap/MS-living-spec-status-simplification.md` runs
- **Then** it matches 0 lines, and the three former mentions name the `code-sweep` skill's docs drift area of the
  `essential` bundle, with no other wording changed

### [AC-03] The spec-sync step 2 example shows the waiver key
- **Given** the spec-sync skill source in the spec bundle
- **When** its step 2 `reconcile.md` example is read
- **Then** it shows a target with `resolution: waived` and a `rationale:` key, and after `devkit sync` the managed
  copy matches the source (`devkit sync --check` exits 0)

### [AC-04] The wheel helper adds the workspace dependency closure
- **Given** a workspace root whose members declare `[project] dependencies` on other members
- **When** the closure helper is called with the directories of the packages under test and optional exclusions
- **Then** it returns those directories plus every workspace member reachable through runtime dependencies, each
  once, in a deterministic order, omitting every excluded member and non-workspace requirement; an unknown name in
  the request or exclusions raises `ValueError`

### [AC-05] Installed-consumer tests name only the packages under test
- **Given** the six installed-consumer tests of devkit-catalog, devkit-docs and devkit-adaptive
- **When** they build wheels through `workspace_wheels`
- **Then** each names only the packages under test (closure members such as devkit-essential appear in no list), a
  test asserting a package's absence keeps it out explicitly, and all six pass under `just test-e2e`

### [AC-06] `new --with-target-docs` adds target-docs.md to an existing bundle
- **Given** an existing proposal bundle `docs/proposals/PROP-<slug>/` without `target-docs.md`
- **When** `uv run devkit spec proposal new <slug> --with-target-docs` runs
- **Then** it exits 0, writes only `target-docs.md` (from the same template as creation, titled from `proposal.md`),
  leaves every other file of the bundle byte-identical and prints one `[PROPOSAL: ...]` line whose `target_docs=`
  names the new file

### [AC-07] An existing target-docs.md is refused
- **Given** an existing proposal bundle that already holds `target-docs.md`
- **When** `uv run devkit spec proposal new <slug> --with-target-docs` runs
- **Then** it exits 2 with `SPEC_PROPOSAL_EXISTS`, `[TARGET]` naming `target-docs.md`, and writes nothing

### [AC-08] Creation-only options are refused for an existing bundle
- **Given** an existing proposal bundle without `target-docs.md`
- **When** `new <slug> --with-target-docs` also passes a creation-only option (for example `--title` or
  `--task-kind`)
- **Then** it exits 2 with `ARGUMENT_INVALID` naming the option in `[TARGET]` and writes nothing; `new` without
  `--with-target-docs` on an existing bundle keeps its `SPEC_PROPOSAL_EXISTS` refusal

### [AC-09] A proposal in Planning elsewhere is refused
- **Given** an existing proposal bundle without `target-docs.md` whose `plan-<slug>` branch exists while the checkout
  is on another branch
- **When** `new <slug> --with-target-docs` runs
- **Then** it exits 2 with `SPEC_PROPOSAL_IN_PLANNING`, the same refusal `padr` gives, and writes nothing

### [AC-10] The capability and planning references describe the addition
- **Given** `CAP-DLV-proposal-authoring`, `CAP-DLV-proposal-planning` and the spec bundle's planning and proposals
  catalog references
- **When** they are read
- **Then** they state that `new --with-target-docs` adds `target-docs.md` to an existing bundle that lacks it, with
  the refusals of AC-07 to AC-09, and `uv run devkit rules check` passes

### [AC-11] A new ADR records the user-global advisory exception
- **Given** the decisions under `docs/decisions/`
- **When** ADR-user-global-advisory-invocation is read
- **Then** it is `accepted`, supersedes `ADR-keep-uv-run-as-the-agent-facing-devkit-invocation` in part (only the
  agent-facing form of the user-global installation's advisories: bare `devkit <verb> --global ...`), cites
  `CAP-DIST-global-scope#global-advisory-commands` and SPEC-dist-global-scope decision D1, and
  `ADR-keep-uv-run-as-the-agent-facing-devkit-invocation` announces the partial supersession

### [AC-12] The dispatch ADR names the user-global exception
- **Given** `ADR-global-tool-dispatch-invocation`
- **When** its section 4 bullet on other invocations and its "replaced clause continues to hold" sentence are read
- **Then** both name the user-global advisory exception (citing the new ADR) beside the `orchestrate-codex`
  exception, the ADR's decision is otherwise unchanged and `uv run devkit rules check` passes
