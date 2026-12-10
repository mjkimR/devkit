---
id: SPEC-remark-link-autofix-boundary
title: Remark-aware markdown link autofix
summary: 'The RULE-markdown-link fix leaves remark-store files byte-identical and reports their broken links as not fixable, closing the CAP-DOCS-volatile-remarks authored-resolution limit without a devkit-agt dependency on devkit-docs.'
status: in-progress
created: 2026-12-10
related_capabilities: [CAP-DOCS-volatile-remarks]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-remark-link-autofix-boundary] Remark-aware markdown link autofix

## 1. Problem Statement & Motivation

Handed off from proposal PROP-remark-link-autofix-boundary on 2026-12-10.
- **Preserved Materials**: `docs/materials/2026-12/20261210-remark-link-autofix-boundary`
- Target Docs Blueprint: `PROP-remark-link-autofix-boundary-target` (Living Spec targets for this plan and reconcile.md)

`CAP-DOCS-volatile-remarks#authored-resolution` is `[partial]`: among devkit commands only `devkit docs remarks` may
write a remark file, but the `RULE-markdown-link` fix (devkit-agt) still rewrites a broken relative link inside a
remark file. `SPEC-handoff-skips-remark-files` closed the same gap for the proposal handoff, which could import
`in_remark_store` because devkit-spec already depends on devkit-docs. devkit-agt has no such dependency.

The accepted Planning decisions settle the change:

- **D1 (one writer)**: the `RULE-markdown-link` fix is the only devkit-agt writer that reaches a remark store;
  `relocate_links` and generated artifacts stay unchanged.
- **D2 (report, never rewrite)**: a broken relative link in a file under a remark store stays an ERROR finding with
  `fixable=False` (status `open`); its remediation asks whoever commits the breaking change to edit the remark by hand
  and names the unique repair candidate when one exists. Check and fix use the same predicate, applied to the on-disk
  workspace-relative path the fix would write, so a file reached through a symlinked directory or named in another
  letter case is still recognized. The whole store counts: everything under `docs/remarks/` and
  `docs/packages/<name>/remarks/`. A remark file still counts as an existing link target.
- **D3 (predicate home, user answer (a))**: devkit_docs stays the owner of the remark-store location rule. The
  `markdown_link` rule module keeps its own copy of the path rule, and a devkit-docs test compares it with
  `in_remark_store`. No package edge, entry-point group or architecture change.
- **D4 (outcome test)**: a test through the rule engine with fixing on pins byte identity for a root store and a
  namespace store, each with a unique-basename repair candidate, while an ordinary document is still fixed.

## 2. User Stories

- **US-1**: As a developer or agent running `devkit rules fix`, I want the fix to leave remark files untouched and
  report their broken links for a hand edit, so that only authored changes and `devkit docs remarks` change a remark.
- **US-2**: As a maintainer of the remark-store layout, I want a test to fail when the devkit-agt copy of the path
  rule drifts from `in_remark_store`, so that one layout change cannot silently leave the fix rewriting remarks.

## 3. Non-Goals

1. **Scope Excluded**: `relocate_links`, generated artifacts and the rule fixers of devkit-docs and devkit-spec are
   unchanged; none writes under a remark store (D1).
2. **Scope Excluded**: no new package edge, entry-point group, rule setting or architecture document; `in_remark_store`
   keeps its definition (D3).
3. **Scope Excluded**: no edit subcommand for `devkit docs remarks`; the remediation names the hand edit only.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] The fix leaves remark-store files byte-identical
- **Given** a workspace with a broken relative link in `docs/remarks/<area>/<id>.md` and in
  `docs/packages/<name>/remarks/<area>/<id>.md`, each with exactly one Markdown file of the link's basename, and the
  same broken link in an ordinary document
- **When** the rule engine evaluates `RULE-markdown-link` with fixing on
- **Then** both remark files keep their bytes, the ordinary document's link is rewritten and its finding is `fixed`

### [AC-02] A broken remark link is reported open with an authored-edit remediation
- **Given** the workspace of AC-01
- **When** the rule is checked, and again after the fix
- **Then** each remark finding is `error` severity, `fixable=False`, `fixed=False` (status `open`) and blocking, and
  its remediation asks for a hand edit of the remark in the change that broke the link and names the candidate path;
  without a unique candidate it names the hand edit and the unresolved path

### [AC-03] The on-disk path decides, for check and fix alike
- **Given** a remark file named through a symlinked directory, or as an explicit target in another letter case on a
  case-insensitive file system
- **When** the rule is checked and fixed for that target
- **Then** the finding is `fixable=False` and the remark file keeps its bytes

### [AC-04] The devkit-agt path rule matches `in_remark_store`
- **Given** the root store, a namespace store, both trailing-slash forms (`docs/remarks/`,
  `docs/packages/<name>/remarks/`) and near-miss paths (`docs/remarks`, `docs/remarksx/a.md`,
  `docs/capabilities/remarks/x.md`, `specs/remarks/a.md`, `docs/packages/p/remarks`, `docs/packages/remarks/a.md`)
- **When** the devkit-docs parity test evaluates both predicates
- **Then** they agree on every path, and the root and namespace store files are inside a store

### [AC-05] The Living Spec drops the limit
- **Given** the change has landed
- **When** `devkit docs show CAP-DOCS-volatile-remarks#authored-resolution` is read
- **Then** the rule has no `[partial]` marker and no Limit sentence, the capability's Out-of-Scope line, the
  `RULE-markdown-link` row of `docs/development/reference/rules.md` and the rule's `guide.md` say the fix never
  rewrites a file under a remark store, and `devkit rules check` passes

## 5. Risks

- The devkit-agt copy is a second statement of the store path rule; the parity test catches drift only on the cases
  it lists, so a layout change edits both places and the test fails until they match.
- devkit-agt installed without devkit-docs also skips fixes under `docs/remarks/`, a path no other owner uses.
