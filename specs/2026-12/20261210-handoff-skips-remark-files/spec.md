---
id: SPEC-handoff-skips-remark-files
title: Proposal handoff skips volatile remark files
summary: "Proposal handoff no longer rewrites links or handed-off IDs inside volatile remark files, so only devkit docs remarks and authored edits change them."
status: in-progress
created: 2026-12-10
related_capabilities: [CAP-DOCS-volatile-remarks, CAP-DLV-proposal-handoff]
related_usecases: []
workflow: sdd-spec-bugfix
---

# [SPEC-handoff-skips-remark-files] Proposal handoff skips volatile remark files

## 1. Problem Statement & Motivation

`ADR-volatile-remark-store` decides that a remark file changes only by an authored edit or by `devkit docs remarks`.
`devkit spec proposal handoff` still scans the remark stores and rewrites a handed-off `PROP-<slug>` or a relative
link into the proposal inside a remark file, so `CAP-DOCS-volatile-remarks#authored-resolution` carries `[partial]`
with that limit. The handoff commit then changes remark files nobody authored.

## 2. Defect Characterization

- **Current behavior**: `markdown_files` in
  `packages/devkit-spec/src/devkit_spec/features/proposals/services/rewrite.py` walks every Markdown file under
  `docs/` and `specs/`, the remark stores `docs/remarks/` and `docs/packages/<name>/remarks/` included; the handoff
  then rewrites `[PROP-<slug>]` to `` `SPEC-<slug>` `` and relative links into the proposal in a remark file
  (evidence: the review-01 drift-lens probe of `SPEC-volatile-remarks-store`, recorded in
  `FB-handoff-rewrites-remark-files`).
- **Expected behavior and its basis**: no remark file is a rewrite candidate; a remark file keeps its bytes across a
  handoff (`CAP-DOCS-volatile-remarks#authored-resolution`, `ADR-volatile-remark-store`). Readers resolve a handed-off
  ID in a remark (`CAP-DOCS-volatile-remarks#handed-off-proposal-ids`).
- **Behavior to preserve**: the handoff rewrites IDs and links in every other scanned file, completed bundles' feedback
  included (`CAP-DLV-proposal-handoff#rewriting`; tests `test_rewrites_id_references_and_provenance`,
  `test_rewrites_links_into_the_bundle`, `test_leaves_completed_bundles_alone`).
- **Reproduction conditions**: a workspace with an accepted proposal with slug x and a remark file
  `docs/remarks/<area>/<remark-id>.md` (and one under `docs/packages/<name>/remarks/`) naming the proposal ID
  in brackets and linking to the proposal; run `handoff_proposal(root, "x")`.

## 3. Non-Goals

1. **Scope Excluded**: `RULE-markdown-link` keeps checking and fixing relative links in remark files. Rationale: the
   rule is a devkit-agt builtin, and devkit-agt does not depend on devkit-docs, which owns the remark-store layout; a
   skip there needs a new cross-package contract, not a narrow change. The `[partial]` limit keeps naming that gap.
   When to Reconsider: when a rule-level path exclusion owned by the docs bundle becomes available.
2. **Scope Excluded**: renewing or rewriting remark targets: `devkit docs remarks renew` owns that.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] A handoff leaves remark files byte-identical
- **Given** an accepted proposal with slug x and remark files under `docs/remarks/<area>/` and
  `docs/packages/<name>/remarks/<area>/` that name the proposal ID in brackets and link to the proposal
- **When** the proposal is handed off
- **Then** each remark file's bytes are unchanged and no rewritten or unresolved entry names a remark path

### [AC-02] Every other scanned file is still rewritten
- **Given** the same handoff with a non-remark document naming the proposal ID in brackets
- **When** the proposal is handed off
- **Then** that document names the spec ID in backticks and the existing rewriting tests pass unchanged

## Source feedback

- `FB-handoff-rewrites-remark-files`: the whole item (the handoff skip and its regression test).
