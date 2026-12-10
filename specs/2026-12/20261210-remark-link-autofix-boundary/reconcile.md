---
reconcile_id: REC-remark-link-autofix-boundary
status: resolved
targets:
  - file: docs/capabilities/documents/CAP-DOCS-volatile-remarks.md
    resolution: modified
  - file: docs/development/reference/rules.md
    resolution: modified
formal_docs:
  design: "none: no design document covers RULE-markdown-link or the remark-store path rule; the rule's guide.md and CAP-DOCS-volatile-remarks own the behavior"
  domain: "none: no domain term is introduced or renamed; the remark store is already defined by CAP-DOCS-volatile-remarks"
  operations: "none: no operating procedure changes; devkit rules check and fix keep their commands, output fields and codes"
---

# Reconcile: `SPEC-remark-link-autofix-boundary`

## Reflection

- `CAP-DOCS-volatile-remarks#authored-resolution`: `[partial]` and its Limit sentence are removed, since the
  `RULE-markdown-link` fix no longer writes a file under a remark store (`_written_in_remark_store` and
  `BrokenLink.repairable` in `packages/devkit/src/devkit_agt/features/rules/services/builtins/markdown_link/rule.py`);
  the rule text is otherwise unchanged and keeps its ID. The new engine test
  `test_the_fix_leaves_remark_store_files_byte_identical` carries its contract marker.
- `CAP-DOCS-volatile-remarks` section 2 Out-of-Scope, "ID checks and rewrites of remark files": the
  `RULE-markdown-link` sentence now says the rule reports a broken remark link as not fixable, never rewrites a file
  under a remark store, and the change that breaks the link repairs it by hand (D2).
- `docs/development/reference/rules.md`, `RULE-markdown-link` row: the autofix clause gains "outside remark stores".
- Non-Living-Spec: the rule's `guide.md` (Remediation adds a "Remark files" item; Exceptions says remark files are
  checked but never fixed and still count as existing targets), within Task 3's boundary.
- Planned direction: neither target has a `[planned]` rule or `status: planned` frontmatter; the change removes only
  the `[partial]` marker named in `PROP-remark-link-autofix-boundary-target`.
- Architecture: `docs/architecture/` searched for "remark", "markdown_link", "markdown-link" and "in_remark_store".
  `ARCH-05-2-components` keeps the remark store with `devkit_docs.features.remarks` and its entry-point group list is
  unchanged; devkit-agt holds a read-side copy of the path rule with no new edge, checked by
  `packages/devkit-docs/tests/unit/features/documents/test_remark_store_parity.py` (D3).
- Use cases and glossary: unaffected; no flow or term changes.
- Entrypoints: unchanged. `devkit spec entrypoints derive` offered the markdown-link `rule.py`, `guide.md` and the two
  test files for `CAP-DOCS-volatile-remarks`; all rejected: tests and guides are no doorways, and `rule.py` is a
  devkit-agt builtin shared by every Markdown file, whose doorway is the rules engine, not the remark capability,
  which keeps `packages/devkit-docs/src/devkit_docs/features/remarks/`.

## Source feedback

- None carried. `FB-partial-marker-removal-draft-form` (Planning friction about the blueprint form) stays open in
  this bundle for the Host; this spec does not change `planning.md`.

## Deferred work

- None. D1 established that the markdown-link fix was the only devkit-agt writer reaching a remark store.
