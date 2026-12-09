---
id: SPEC-docs-drift-sweep
title: Documentation drift cleanup from the code-sweep docs audit
summary: Corrects documentation, agent assets and help text that disagree with the code, aligns the viewer dashboard with the producer status vocabularies and drops the viewer's unused devkit-agt dependency.
status: in-progress
created: 2026-12-09
related_capabilities: [CAP-VIEW-repository-viewer]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-docs-drift-sweep] Documentation drift cleanup from the code-sweep docs audit

## 1. Problem Statement & Motivation

A code-sweep docs-drift audit (main f5caad3c5) read the Living Spec, architecture and steering documents, READMEs,
guides, development references, use cases, UX documents and every bundle's agent-facing assets against the code. It
found 69 verified drifts (8 P1, 61 P2): documented entry-point groups the code never reads, a removed library function
(`run_hook`), release commands missing the now-required `--baseline`, wrong retry-mode and rule-phase vocabularies, a
wrong worktree path, stale command and asset lists (`exec`, `maintenance`, `wave`, `settle-conflicts`, five
maintenance playbooks, config tables), removed commands still documented (`workflow requests`, `bundle build`, plugin
checks) and stale help text and docstrings. Every finding was confirmed by an independent verifier that read both the
document line and the code line. `materials/findings.md` lists each finding (IDs D, A, R, G, H, B, K, U, W, S, X) with
both citations, the verifier verdicts and adjustments, and the fix groups that share one fact across files.

### Decisions (Do not re-ask; decided by: user)

1. **Apply every passed and adjusted finding as recommended** (fix-doc, add-doc, help-string and docstring fixes), using
   each verifier adjustment instead of the finder's original wording (A9, R1, R4, G2, H3, W2, W4, S5). B2 is refuted and
   stays. U3 is merged into W4. Fix each cross-batch group in one change so the same fact reads the same everywhere.
2. **G8/G9, viewer vocabulary (fix code)**: the dashboard uses the producer vocabularies. Proposal status `reviewing`
   replaces `review` in the order map, active filter and badge class. Feedback severity order is critical, blocked,
   workaround, noise; a missing severity sorts as unknown, not `friction`. Update the viewer tests and CAP-VIEW §4.1 to
   match.
3. **Q-A, viewer dependency (fix code)**: drop `devkit-agt` from `packages/devkit-viewer/pyproject.toml` dependencies
   and `[tool.uv.sources]` (no viewer source imports it), relock `uv.lock` once at the orchestrator, update ARCH-05-1-containers
   (:59 diagram edge, :154 dependency list) and record that the viewer ADR's rationale is superseded with a new note,
   never by editing the old ADR. The `viewer` release install variant then no longer brings in the harness: check
   `scripts/releases/install.py` and its tests for an assumption that it does.
4. **R1, release order**: `docs/development/ci-cd.md` §3 drops its copy of the release command order and points to the
   README "Releasing" section; keep any CI-specific facts that only ci-cd.md states, corrected (tag matches root
   VERSION; only changed distributions build).

## 2. User Stories

- **US-1**: As an agent reading the Living Spec, architecture, references, READMEs, guides or bundle assets, I want
  every cited command, flag, code, path, entry-point group and vocabulary to match the code, so that I act on the
  current interface instead of a removed or renamed one.
- **US-2**: As a developer viewing the dashboard, I want proposals under review and feedback of every producer severity
  to appear in the documented order, so that no reviewing proposal or `noise` feedback is hidden or misordered.
- **US-3**: As an installer of the `viewer` release variant, I want the viewer wheel to require only the packages it
  imports, so that installing it does not bring in the harness.

## 3. Non-Goals

1. **No other behavior change**: only G8/G9 and Q-A change code; every other fix edits documents, agent assets, help
   strings, comments or docstrings to match the code.
2. **Out of scope, report-only**: renaming the `CAP-INT-mcp-services` ID; the cli-tool bundle's generic `mcp` layer;
   widening the drift-reconciliation playbook beyond devkit-spec repositories (B2); a deprecation note for the removed
   `run_hook`; the `tests/e2e/smoke.sh` harness loop missing `exec` and `maintenance` (a test gap).
3. **No compression or rewriting**: each fix stays on the drifted lines; ADRs under docs/decisions/ are never edited.

## 4. Acceptance Criteria & Behavioral Contracts

Finding IDs refer to `materials/findings.md`; "the documented fact" is the code fact its citation names, in the
verifier's adjusted wording where one is given.

### [AC-01] Entry-point groups and removed library APIs are documented as the code reads them
- **Given** findings R2, R3, K1, K2, H6, W2 and X5
- **When** `rg -n '\brun_hook\b|load_plugin_checks|\bPluginError\b' docs/capabilities docs/development` and a search for the
  old shared and host entry-point group names run on the final tree
- **Then** each finds no stale use (0 matches outside history), the shared group reads `devkit.shared.adapters` and the
  host group `devkit.host.handlers` identically in every touched file, and commit gates are documented through
  `RunHookUseCase().execute`

### [AC-02] Command, mount, playbook and configuration lists match the code
- **Given** findings D1, D2, D3, X1, A6, A7, A8, A10, H1, H2, H3, H4, K4, K5, K6, K7, R6, R7, R8, R9, R10, R11, R12,
  R14, W1, W3, X2, X3, X4 and U1
- **When** each touched list is compared with its code source (`HARNESS_COMMANDS`, `devkit-agt` entry points, the
  `devkit.config_tables` registrations, bundle manifests and the click command definitions)
- **Then** the harness mounts read `exec`, `rules`, `workflow`, `gate`, `worktree`, `generated`, `integration`, `run`
  and `maintenance` everywhere they are listed, the maintenance bundle reads five playbooks with the `testing` preset,
  `devkit-agt`'s reserved tables read `gates`, `maintenance`, `workflow` and `worktree`, and no touched document names
  a removed command (`workflow requests`, `bundle build`) or omits `proposal settle-conflicts`, `spec wave` or
  `envelope worker --scope-extensions-file` where it lists their siblings; `discovery` is described as an
  explicit-only skill, never as a suggestion

### [AC-03] Architecture and steering vocabularies match the code
- **Given** findings A1, A2, A3, A4, A5, A9 and A11
- **When** `docs/architecture/` and `docs/steering/glossary.md` are compared with `Retry`, `Phase`, the worktree path
  derivation, the `SYNC` sentinel and `.devkit/architecture.toml`
- **Then** retry modes read `SAFE`, `AFTER_FIX` and `UNSAFE`, rule phases read `linter` and `hygiene` in execution
  order, the worktree path reads `<base>-wt-<branch>`, the components table has `isolated_execution` and
  `maintenance_history` rows, and projections name `.agents/skills/` with `.codex/agents/`

### [AC-04] Release and CI documentation points to one release order
- **Given** findings R1, R4 and R13
- **When** `docs/development/ci-cd.md` §3 is read
- **Then** it holds no copy of the release command order and links to the README "Releasing" section, keeps only the
  CI-specific facts (the tag matches root `VERSION`; only changed distributions build), names
  `tests/e2e/smoke_integration.py` instead of `scripts/smoke*.py` while `scripts/smoke.sh` stays, and every documented
  `just test-affected` and `just test-e2e` usage matches the justfile

### [AC-05] Help strings, comments and docstrings match the code
- **Given** findings D4, W4 (with U3), X2, X4 and the H5 docstring
- **When** `devkit adaptive ... new --help` output and the touched module docstrings and comments are read
- **Then** `--parent` no longer says "top-level", `base/errors.py` names no plan-intent gate, the proposals CLI
  docstring names `verification=` and `handoff=not_started` (keeping `commit=` for `handoff --effort`), the dist CLI
  docstring and config comment list the current mounts and reserved tables, and the registry docstring names
  `-m devkit_dist`; no runtime behavior changes (`just test-affected` passes)

### [AC-06] The dashboard lists reviewing proposals
- **Given** a proposal whose frontmatter `status` is `reviewing`
- **When** the dashboard proposal section loads
- **Then** the proposal is listed as active, sorted before `draft` and `accepted`, with the reviewing badge class, and
  no `review` status key remains in the order map, active filter or badge class; `just viewer test` passes

### [AC-07] The dashboard orders feedback by producer severities
- **Given** open feedback with severities `critical`, `blocked`, `workaround`, `noise` and one with no severity
- **When** the dashboard feedback section loads
- **Then** the cards read critical, blocked, workaround, noise, then the missing severity as `unknown`, and
  `CAP-VIEW-repository-viewer` §4.1 states the same order; `just viewer test` passes

### [AC-08] The viewer wheel no longer depends on devkit-agt
- **Given** `packages/devkit-viewer/pyproject.toml` and no viewer source importing `devkit_agt`
- **When** the dependency and its `[tool.uv.sources]` entry are removed and `uv.lock` is relocked once
- **Then** `uv lock --check` exits 0, `uv sync` succeeds, the viewer tests pass, `ARCH-05-1-containers` drops the
  viewer-to-harness edge and lists the remaining dependencies, a new decision records that the old viewer ADR's
  `devkit-agt` rationale no longer holds without editing any existing ADR, and `scripts/releases/install.py` needs no
  change unless its tests assume the viewer variant installs the harness

### [AC-09] Bundle assets match the code and synchronize
- **Given** findings B1, B3, S1, S2, S3, S4 and S5
- **When** the bundle sources are edited and `devkit sync` runs at the orchestrator
- **Then** `devkit sync --check` exits 0, `test_moved_target_guidance.py` passes with the `INTEGRATION_GENERATED_SEEDED`
  token order it pins, and B2's drift-reconciliation condition is unchanged

### [AC-10] Remaining document fixes hold and every touched document stays valid
- **Given** findings G1, G2, G3, G4, G5, G6, G7, K3 and U2
- **When** `devkit rules check --ci --base 09c091a33`, `devkit generated check` and the docs-drift mechanical checks
  (links resolve; cited commands, flags, codes and paths exist) run on the final tree
- **Then** each exits 0 or reports no finding in a touched file, and each fixed line states its documented fact
