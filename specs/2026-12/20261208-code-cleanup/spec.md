---
id: SPEC-code-cleanup
title: Code cleanup from the code-sweep audit
summary: Apply the verified code-sweep findings outside the viewer, removing dead code, duplicates and compatibility surfaces without other behavior change.
status: in-progress
created: 2026-12-08
related_capabilities: [CAP-DIST-sync-and-transactions]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-code-cleanup] code-cleanup

## 1. Problem Statement & Motivation

A code-sweep audit of the whole repository (main 89d5fe4d2, MCP excluded; rechecked after the MCP removal landed at
640cebe0e) found about 100 maintainability findings: dead or test-only code, duplicated helpers and constants,
hard-coded strings that already have a named constant, private names used across modules as API, compatibility
aliases the no-shims decision forbids, and undeclared direct package dependencies. Each finding was confirmed by an
independent verifier. They make the code harder to change safely and give agents two names for one thing.

Agreed intent (user): apply the findings as recommended, behavior preserved except where a decision below removes a
public flag or alias. The viewer findings (`V*`) are excluded: a separate unit reduces the viewer's features and
handles them there. The finding list, with file:line evidence, is `materials/findings.md` of this unit.

### Decisions (Do not re-ask; decided by: user, "as recommended")

1. **Apply without asking (auto)**: S7, S8, SP4 (partial: keep the `target is None` guard at
   `handoff.py:1372`, drop only the source-None and depends_on duplicates), SP6, SP7, SP8, SP9 (redundant local
   import and kind test), SP12, D8, D12 (as an import alias), DI6, DI7, DI8, DI9, DI10, R1, R2, A4 (compare through
   the class `.code`), A7, A11, X2 (including `related.py:91` prose), X3 (constants only).
2. **Delete unused or test-only code** (with the tests that only exercise it): SP1, SP2, SP3, SP5, DI2, DI3, D1,
   D2, D4, R8, S5, A10, H1 (only the `start`/`_prepare` `before_step` hook; `finish(before_step)` stays), H2.
3. **Remove compatibility surfaces with their docs, guides and bundle text, no shim**: S6 (`affected_tests --e2e`
   alias), DI5 (`config show --effective` flag), S4 (`NestingDepth` / `ADAPTIVE_NESTING_DEPTH`).
4. **Consolidate in-package duplication**: SP9 (config read hoisted out of the loop), SP10, SP11, SP13, SP14,
   SP15, D6 with X4, D7, D9, D10, D11, R5, R7, R9, R10, A5, A6, DI1 (the bare `devkit sync` advisory fixes use the
   `uv run` form; prose in `guidance_block.py:59,62` stays), S1, S2. Skip R3 and R4.
5. **Make private-as-API names public**: D5, SP16, SP17 (the use case returns the source SHA; the CLI stops
   computing it), A2 = SP19, A9.
6. **One invocation constant**: X1 with DI9 — move `AGENT_INVOCATION` / `devkit_command` to `devkit_dist.base` and
   import it everywhere (about 44 files); delete the copies in `devkit_docs.base.errors` and
   `devkit_spec.base.errors` and their equality tests.
7. **Declare direct dependencies**: X6 / S3 — `devkit-docs`, `devkit-spec` and `devkit-adaptive` declare
   `devkit-dist` and `devkit-advisory` in `[project] dependencies` where their source imports them.


## 2. User Stories

- **US-1**: As an agent changing devkit, I want one definition for each helper, constant and predicate, so that a
  change lands in one place and I never pick the wrong one of two names.
- **US-2**: As a maintainer, I want dead, test-only and compatibility code gone, so that the remaining code and its
  documentation describe only what runs.
- **US-3**: As a package consumer, I want every direct import declared and every name another module uses public, so
  that a refactor of a private name or a transitive dependency cannot break another package silently.

## 3. Non-Goals

1. **Viewer is out**: `packages/devkit-viewer/` (findings V1–V13, V10's dependency part of X6, X7) belongs to the
   viewer-reduction unit.
2. **Report-only findings stay as they are**: R12/A3 (documented facades), D3 (a capability change), R6, R11, A8,
   DI4, A1 with X5, SP18, R13, S9, X7; R3 and R4 are skipped.
3. **`CAP-INT-mcp-services` keeps its ID**: the rename waits until the open feedback citing it is closed.
4. **No behavior change** beyond decision 3's removed flags and alias; no new feature, rule or check.
5. **No unrelated refactor**: renames for taste, rewording and reordering are out.

## 4. Acceptance Criteria & Behavioral Contracts

Each AC names the findings of `materials/findings.md` it covers. "Behavior preserved" means the existing tests of kept
behavior pass unchanged; it never covers decision 3's removed surfaces.

### [AC-01] Kept behavior is preserved
- **Given** the cleanup of every finding in decisions 1, 2, 4 and 5 applied
- **When** `just test-affected --base 640cebe0e` runs (with its `mode=full` fallback)
- **Then** it exits 0, and no test that covers kept behavior was deleted, weakened, skipped or suppressed; only tests
  that exercised deleted code go with it

### [AC-02] Unused and test-only code is gone
- **Given** decision 2's findings SP1, SP2, SP3, SP5, DI2, DI3, D1, D2, D4, R8, S5, A10, H1 and H2
- **When** the sources are searched for each named symbol, parameter or placeholder
- **Then** none remains defined: `SPEC_DIR`, `Record.public_dict`, the `setup` attribute of the plan-accept use case,
  the legacy supersedes placeholder, `READER_MODULES`, the `list_live` generality, `CONTRACT` of the evidence marks,
  `capability_rules`, the unused `ctx` parameter, `fenced_lines`, `project_version`, the `GhRunner` alias, the
  `before_step` parameter of worktree `start`/`_prepare` and the `before_registration` parameter of the handoff use
  case; `finish(before_step=...)` still runs its callback as `CAP-WT-task-worktrees` states

### [AC-03] `config show --effective` is removed
- **Given** decision 3's DI5
- **When** an agent runs `uv run devkit config show --effective`
- **Then** it exits 2 with Click's `No such option '--effective'` usage error, `uv run devkit config show` prints the same JSON object as
  before, and no document, guide or bundle text names the flag

### [AC-04] The `--e2e` alias of `test-affected` is removed
- **Given** decision 3's S6
- **When** `uv run python scripts/affected_tests.py --help` runs
- **Then** it lists no `--e2e` option, `--tier all` selects E2E tests as before, and `select()` takes no
  `include_e2e` argument; the justfile and `docs/development/reference/exec.md` name no `--e2e`

### [AC-05] `NestingDepth` is removed
- **Given** decision 3's S4
- **When** `devkit_adaptive.base.errors` is imported
- **Then** it defines neither `NestingDepth` nor the code `ADAPTIVE_NESTING_DEPTH`, and the adaptive reference no
  longer mentions them

### [AC-06] One agent invocation constant
- **Given** decision 6 (X1 with DI9)
- **When** the sources are searched for the agent invocation
- **Then** `AGENT_INVOCATION` and `devkit_command` are defined once, in `devkit_dist.base`, every user imports them
  from there, the module `devkit_dist.features.project.models.invocation` and the `DEVKIT = "uv run devkit"` copies in
  `devkit_docs.base.errors` and `devkit_spec.base.errors` (with their equality tests) are gone, and every advisory
  text that named `uv run devkit ...` renders the same string

### [AC-07] Advisory fixes name the `uv run` form through the constant
- **Given** DI1, DI9 and X2
- **When** an advisory fix suggests `devkit sync` or another devkit command from the modules those findings cite
- **Then** the text is built by `devkit_command` and reads `uv run devkit <arguments>`; the prose of
  `guidance_block.py` that describes the bare command stays

### [AC-08] Duplicates have one definition
- **Given** decision 4's findings (SP9, SP10, SP11, SP13, SP14, SP15, D6 with X4, D7, D9, D10, D11, R5, R7, R9,
  R10, A5, A6, DI1, S1, S2)
- **When** the former copies are read
- **Then** each duplicated helper, constant or predicate has one definition its former copies import or call,
  `S2`'s `selected()` no longer mutates its argument, `S1`'s untested prefix names only an existing path, and
  `uv run devkit rules check --ci --base 640cebe0e` reports no violation (no new cross-feature edge)

### [AC-09] Names used across modules are public
- **Given** decision 5's D5, SP16, SP17, A2 = SP19 and A9
- **When** the importing modules are read
- **Then** none imports an underscore-prefixed name of another module for those sites, the spec handoff CLI takes the
  source SHA from the use case result instead of computing it, and the `type: ignore` of A9 is gone

### [AC-10] Direct dependencies are declared
- **Given** decision 7 (X6 / S3)
- **When** `packages/devkit-docs`, `packages/devkit-spec` and `packages/devkit-adaptive` `pyproject.toml` are read
- **Then** each lists `devkit-dist` and `devkit-advisory` in `[project] dependencies` where its source imports them,
  and `uv lock --check` exits 0

### [AC-11] Automatic fixes keep the checks green
- **Given** decision 1's findings applied
- **When** `just lint-check`, `just check` and `uv run devkit generated check` run
- **Then** each exits 0
