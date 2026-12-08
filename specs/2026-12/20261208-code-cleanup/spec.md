---
id: SPEC-code-cleanup
title: Code cleanup from the code-sweep audit
status: planned
created: 2026-12-08
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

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

- **US-1**: As a developer/agent, I want to implement code-cleanup so that system capabilities are extended.

## 3. Non-Goals

1. **Viewer is out**: `packages/devkit-viewer/` (findings V1–V13, V10's dependency part of X6, X7) belongs to the
   viewer-reduction unit.
2. **Report-only findings stay as they are**: R12/A3 (documented facades), D3 (a capability change), R6, R11, A8,
   DI4, A1 with X5, SP18, R13, S9, X7; R3 and R4 are skipped.
3. **`CAP-INT-mcp-services` keeps its ID**: the rename waits until the open feedback citing it is closed.
4. **No behavior change** beyond decision 3's removed flags and alias; no new feature, rule or check.
5. **No unrelated refactor**: renames for taste, rewording and reordering are out.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>
