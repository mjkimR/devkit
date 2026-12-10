---
reconcile_id: REC-handoff-skips-remark-files
status: resolved
targets:
  - file: docs/capabilities/documents/CAP-DOCS-volatile-remarks.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-handoff.md
    resolution: modified
formal_docs:
  design: "none: no design document covers the proposal handoff's scan set; CAP-DLV-proposal-handoff section 4.3 owns it"
  domain: "none: no domain term is introduced or renamed; the remark store is already defined by CAP-DOCS-volatile-remarks"
  operations: "none: no operating procedure changes; the handoff command, its output and codes are unchanged"
---

# Reconcile: `SPEC-handoff-skips-remark-files`

## Reflection

- `CAP-DOCS-volatile-remarks#authored-resolution`: the Limit no longer names the proposal handoff, which now leaves
  remark files untouched. The `[partial]` marker stays, because the `RULE-markdown-link` fix still rewrites a broken
  relative link in a remark file (spec Non-Goal 1: the rule is a devkit-agt builtin and devkit-agt does not depend on
  devkit-docs, which owns the remark-store layout). The Scope Excluded bullet on ID checks and rewrites, which already
  says the rule checks and fixes links in remark files, stays accurate.
- `CAP-DLV-proposal-handoff#rewriting` (section 4.3): the remark stores join the files the handoff does not scan,
  matching `markdown_files` in `packages/devkit-spec/src/devkit_spec/features/proposals/services/rewrite.py`.
  This file is a recorded scope extension of Task 1.
- Planned direction: neither target has a `[planned]` rule or `status: planned` frontmatter this change delivers.
- Entrypoints: `CAP-DOCS-volatile-remarks` lists `packages/devkit-docs/src/devkit_docs/features/remarks/`; the fix
  lies in the devkit-spec proposals feature, which `CAP-DLV-proposal-handoff` already covers, so no entrypoint changes.
- Use cases, architecture and glossary: unaffected; no flow, structure or term changes.

## Source feedback

- `FB-handoff-rewrites-remark-files`: `resolved` with a Disposition naming this spec, the regression test and the
  review. Its proposed removal of `[partial]` applies only in part: the marker stays for the separate
  `RULE-markdown-link` gap named above.

## Deferred work

- The `RULE-markdown-link` fix writing remark files stays as the `[partial]` Limit; no feedback is opened, since the
  capability's Limit already records it and the spec's Non-Goal names when to reconsider.
