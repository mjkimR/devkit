---
id: SPEC-remark-link-autofix-boundary
title: Remark-aware markdown link autofix
summary: 'Close the CAP-DOCS-volatile-remarks authored-resolution limit: the RULE-markdown-link autofix in devkit-agt rewrites broken relative links inside remark files, which needs a cross-package way to recognize the remark store without devkit-agt depending on devkit-docs.'
status: planned
created: 2026-12-10
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-remark-link-autofix-boundary] Remark-aware markdown link autofix

## 1. Problem Statement & Motivation

Handed off from proposal PROP-remark-link-autofix-boundary on 2026-12-10.
- **Preserved Materials**: `docs/materials/2026-12/20261210-remark-link-autofix-boundary`
- Target Docs Blueprint: `PROP-remark-link-autofix-boundary-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

`CAP-DOCS-volatile-remarks#authored-resolution` is `[partial]`: among devkit commands only `devkit docs remarks` may
write a remark file, but the `RULE-markdown-link` fix (devkit-agt) still rewrites a broken relative link inside a
remark file. `SPEC-handoff-skips-remark-files` closed the same gap for the proposal handoff rewrite, which could
import `in_remark_store` because devkit-spec already depends on devkit-docs. devkit-agt has no such dependency, so the
link rule cannot use that predicate today.

Hypothesis: a remark-store predicate that devkit-agt can read without a new package edge lets the link fix leave
remark files byte-identical (reporting their broken links only), so the rule can drop its `[partial]` marker.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Remark-aware markdown link autofix so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

- **Q1 (where the predicate lives)**: move or mirror the remark-store path rule into a package both sides already
  depend on (`devkit-core`), expose it through an existing extension point, or let devkit-agt depend on devkit-docs?
  Check `.devkit/architecture.toml` and `ARCH-05-2-components` before choosing.
- **Q2 (fix behavior)**: should the fix skip remark files entirely, or still report the broken link with a hint to
  run `devkit docs remarks` or edit the remark by hand?
- **Q3 (other writers)**: does any other devkit-agt autofix (relocation in `rules/repositories/workspace/relocation.py`
  or another rule) write under `remarks/`? Close every writer the rule's limit would otherwise still name.

### 3. Proposed Design & Impact

#### Planning decisions

Evidence: `docs/materials/2026-12/20261210-remark-link-autofix-boundary/20261210-remark-link-autofix-boundary-evidence.md` (scouts historical Git `2aa2d30bdc21bd65f5d28b528d06c2c804fbcb63:docs/proposals/PROP-remark-link-autofix-boundary/envelopes/scout-01.yaml`,
historical Git `2aa2d30bdc21bd65f5d28b528d06c2c804fbcb63:docs/proposals/PROP-remark-link-autofix-boundary/envelopes/scout-02.yaml`).

- **D1 (Q3, one writer)**: the `RULE-markdown-link` fix is the only devkit-agt writer that reaches a remark store.
  `relocate_links` writes only the files its caller passes, and its sole caller (the proposal handoff) already prunes
  remark stores (`SPEC-handoff-skips-remark-files`); generated artifacts write only declared paths, none under a
  remark store. The rule fixers of devkit-docs and devkit-spec are scoped to indexed documents, kind directories or
  spec bundles and miss remark stores (evidence section 3). The change touches the markdown-link rule only;
  `relocate_links` stays unchanged.
- **D2 (Q2, report, never rewrite)**: a broken relative link in a file under a remark store stays an ERROR finding of
  `RULE-markdown-link` with `fixable=False` (status `open`), and its remediation asks for a hand edit of the remark
  in the change that broke the link, naming the unique candidate path when one exists; the fix leaves every file
  under a remark store byte-identical. Check and fix use the same predicate (the fix today ignores the per-finding
  flag), applied to the on-disk workspace-relative path the fix would write, so a target spelled through a symlinked
  directory or in another letter case is still recognized. Deciding driver:
  the proposal's design ("the check still reports their broken links") and the existing "report, no repair" state
  (`fixable=False`, used for `file:` links), which needs no new output field or severity. `devkit docs remarks` has
  no edit subcommand, so the remediation names the hand edit only. A remark file still counts as an existing link
  target. Who edits: "an authored change of its file committed by its author" in
  `CAP-DOCS-volatile-remarks#authored-resolution` names the author of the change, not the remark's first author (the
  rule contrasts authored changes with devkit commands, as `ADR-volatile-remark-store` does), so whoever commits the
  breaking change, person or agent, repairs the remark link by hand. Whole store: the predicate is `in_remark_store` (everything under `docs/remarks/` and
  `docs/packages/<name>/remarks/`), as for the document index and the handoff walk.
- **D3 (Q1, predicate home; `q1` answered (a) by the user)**: devkit_docs stays the owner of the remark-store location
  rule (`ARCH-05-2-components`, `devkit_docs.features.remarks`); devkit-agt gains no package edge. Moving the rule into
  devkit-core or making devkit-agt its owner conflicts with that ownership and with devkit-core's "generic primitives"
  scope, and a typed `RULE-markdown-link` setting listing the store globs is a third, user-editable statement of the
  path rule, so all three are out. The `markdown_link` rule module in `devkit_agt.features.rules.services.builtins`
  keeps its own copy of the path rule (everything under `docs/remarks/` and `docs/packages/<name>/remarks/`), and a
  devkit-docs test (devkit-docs already depends on devkit-agt) compares it with `in_remark_store` over the root store,
  a namespace store, both trailing-slash shapes and near-miss paths. No entry-point group is added and no architecture
  document changes.
- **D4 (from `moonshot`, adopted)**: Development pins the outcome with a byte-identity test run through the rule
  engine with fixing on: broken links in a root remark store and a namespace remark store, each with a unique-basename
  repair candidate (without one the fix skips them today too), stay byte-identical and are reported `fixable=False`,
  `fixed=False`, status `open` and blocking, while the same broken link in an ordinary document is fixed. A rule test
  adds a case-variant target of a remark file. The engine test carries
  `@pytest.mark.contract("CAP-DOCS-volatile-remarks#authored-resolution")`.

#### Change

- The `RULE-markdown-link` check reports broken links in remark-store files as not fixable with an authored-edit
  remediation; its fix leaves those files unchanged.
- `CAP-DOCS-volatile-remarks#authored-resolution` drops `[partial]` and its Limit sentence; the Out-of-Scope line on
  `RULE-markdown-link` and the `RULE-markdown-link` row of `docs/development/reference/rules.md` say the fix skips
  remark stores (`target-docs.md`).
- Affected code: `packages/devkit/src/devkit_agt/features/rules/services/builtins/markdown_link/` (rule with the
  path-rule copy, `guide.md`, tests) and a parity test under `packages/devkit-docs/tests/` (D3). `in_remark_store` in
  `packages/devkit-docs/src/devkit_docs/features/documents/repositories/index.py` keeps its definition.

#### Risks

- The devkit-agt copy is a second statement of the store path rule; the parity test catches a drift only on the cases
  it lists, so it pins the root store, a namespace store, both trailing-slash shapes and near-miss paths. A layout
  change edits both places, and the test fails until they match.
- devkit-agt installed without devkit-docs also skips fixes under `docs/remarks/`, a path no other owner uses.

### 4. Lifecycle & Retirement Criteria

- On Acceptance: recorded with `devkit spec proposal accept-plan` after Planning, or `--direct` for an eligible draft
  in Backlog; handed off to a spec bundle on `dev-remark-link-autofix-boundary`.
- On Rejection: one base commit deletes the proposal, with the user's decision and reason in its message; the
  `[partial]` limit stays documented.

