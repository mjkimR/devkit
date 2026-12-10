---
id: PROP-remark-link-autofix-boundary-target
title: Target Living Spec Structure for PROP-remark-link-autofix-boundary
status: draft
proposal: PROP-remark-link-autofix-boundary
created_at: 2026-12-10
targets:
  - file: docs/capabilities/documents/CAP-DOCS-volatile-remarks.md
  - file: docs/development/reference/rules.md
---

# [Blueprint] PROP-remark-link-autofix-boundary: Target Living Spec Structure

Planning decisions D1 to D4 of `proposal.md` section 3 settle the behavior; `q1` (answered (a)) keeps a devkit-agt
copy of the remark-store path rule pinned by a devkit-docs parity test, with no architecture edit. Line numbers are at HEAD `20369a48c`.

## 1. System Capabilities Plan (docs/capabilities/)

### CAP-DOCS-volatile-remarks

#### Rule changes

- **Authored resolution** (`CAP-DOCS-volatile-remarks#authored-resolution`, lines 134-138): on landing,
  Development removes `[partial]` and the sentence "Limit: the `RULE-markdown-link` fix rewrites a broken relative link
  in a remark file."; the rule text is otherwise unchanged and keeps its ID, so no rule draft is needed.

#### Non-rule edits

- Section 2 Out-of-Scope, "ID checks and rewrites of remark files" (lines 37-40): "`RULE-markdown-link` checks and
  fixes relative links in remark files as in every Markdown file" becomes "`RULE-markdown-link` checks relative
  links in remark files as in every Markdown file and reports a broken one as not fixable; its fix never rewrites a
  file under a remark store; the change that breaks the link repairs it by hand" (D2).

## 2. Development reference

- `docs/development/reference/rules.md` rule table, `RULE-markdown-link` row (line 220): "autofix rewrites a broken
  link when exactly one Markdown file has its basename" gains "outside remark stores" (D2).

## 3. Non-Living-Spec changes

- `packages/devkit/src/devkit_agt/features/rules/services/builtins/markdown_link/guide.md` section 3 (Remediation)
  and section 5 (Exceptions): a broken link in a file under `docs/remarks/` or `docs/packages/<name>/remarks/` is
  reported `status=open` with an authored-edit remediation and never rewritten (D2). A bundle guide: Development runs
  `uv run devkit get-context authoring` before editing it.

## 4. Unaffected documents

- `CAP-DOCS-document-model#index-exclusions` and `#archive-link-repair`: the index exclusion of remark stores is
  unchanged; the archive move repairs links of current files, and remark files are no documents.
- `CAP-DLV-proposal-handoff`: its walk already skips remark stores (`SPEC-handoff-skips-remark-files`).
- `CAP-GOV-evaluation-lifecycle`: phase overrides and finding statuses are unchanged; a remark finding uses the
  existing `open` status.
- `CAP-DLV-release-handbook`: handbook pages are no remark files.
- `docs/architecture/`: searched for "remark", "markdown_link", "markdown-link", "in_remark_store" and "entry-point
  groups". `ARCH-05-2-components` gives the remark store to `devkit_docs.features.remarks` (line 215) and lists the
  entry-point groups (lines 130-136); `ARCH-04-1-ecosystem-boundaries` line 83 lists the hygiene providers. With
  `q1` (a) no normative line changes: devkit-docs stays the owner, devkit-agt holds a checked read-side copy with no
  new edge or entry-point group, and the parity test follows the existing devkit-docs dependency on devkit-agt.
- `docs/development/reference/rules-library.md` line 69 describes destination parsing, which is unchanged.
