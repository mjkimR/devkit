---
id: PROP-remark-link-autofix-boundary
title: Remark-aware markdown link autofix
summary: 'Close the CAP-DOCS-volatile-remarks authored-resolution limit: the RULE-markdown-link autofix in devkit-agt rewrites broken relative links inside remark files, which needs a cross-package way to recognize the remark store without devkit-agt depending on devkit-docs.'
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-10
target_area: documents/
priority: low                         # critical | high | medium | low
size: S                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: low                       # low | medium | high (hint for Development)
boundaries:
  owns:
    - documents/
  excludes:
    - docs/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-remark-link-autofix-boundary] Remark-aware markdown link autofix

## 1. Background & Hypothesis

`CAP-DOCS-volatile-remarks#authored-resolution` is `[partial]`: among devkit commands only `devkit docs remarks` may
write a remark file, but the `RULE-markdown-link` fix (devkit-agt) still rewrites a broken relative link inside a
remark file. `SPEC-handoff-skips-remark-files` closed the same gap for the proposal handoff rewrite, which could
import `in_remark_store` because devkit-spec already depends on devkit-docs. devkit-agt has no such dependency, so the
link rule cannot use that predicate today.

Hypothesis: a remark-store predicate that devkit-agt can read without a new package edge lets the link fix leave
remark files byte-identical (reporting their broken links only), so the rule can drop its `[partial]` marker.

## 2. Technical Spike Questions

- **Q1 (where the predicate lives)**: move or mirror the remark-store path rule into a package both sides already
  depend on (`devkit-core`), expose it through an existing extension point, or let devkit-agt depend on devkit-docs?
  Check `.devkit/architecture.toml` and `ARCH-05-2-components` before choosing.
- **Q2 (fix behavior)**: should the fix skip remark files entirely, or still report the broken link with a hint to
  run `devkit docs remarks` or edit the remark by hand?
- **Q3 (other writers)**: does any other devkit-agt autofix (relocation in `rules/repositories/workspace/relocation.py`
  or another rule) write under `remarks/`? Close every writer the rule's limit would otherwise still name.

## 3. Proposed Design & Impact

- The `RULE-markdown-link` fix leaves files under a remark store unchanged; the check still reports their broken
  links.
- `CAP-DOCS-volatile-remarks#authored-resolution` drops `[partial]` and its Limit sentence.
- Affected code: `packages/devkit/src/devkit_agt/features/rules/services/builtins/markdown_link/`, the predicate's
  new home, and `packages/devkit-docs/src/devkit_docs/features/documents/repositories/index.py` (`in_remark_store`).

### Risks

- A mirrored predicate can drift from the devkit-docs definition; a shared owner or a parity test avoids that.

## 4. Lifecycle & Retirement Criteria

- On Acceptance: recorded with `devkit spec proposal accept-plan` after Planning, or `--direct` for an eligible draft
  in Backlog; handed off to a spec bundle on `dev-remark-link-autofix-boundary`.
- On Rejection: one base commit deletes the proposal, with the user's decision and reason in its message; the
  `[partial]` limit stays documented.
