---
id: PLAN-handoff-skips-remark-files
spec: SPEC-handoff-skips-remark-files
---

# [PLAN-handoff-skips-remark-files] Proposal handoff skips volatile remark files

## 1. Constitution & Invariant Review

None. The fix aligns the handoff with `ADR-volatile-remark-store` and `CAP-DOCS-volatile-remarks#authored-resolution`.
The feature edge `devkit_spec.features.proposals` -> `devkit_docs.features.documents` is already declared in
`.devkit/architecture.toml` (`feature_dependencies.proposals`), so no edge is added.

## 2. Architecture Overview & Impact

- `devkit_spec.features.proposals.services.rewrite.markdown_files` (AC-01, AC-02): drop every path for which
  `devkit_docs.features.documents.in_remark_store` holds, testing the workspace-relative POSIX path of each
  directory, so a remark store is never walked; every remark file lies under one, so no file-level test is needed.
  The candidate list feeds both the link rewrite
  (`rewrite_links`) and the ID rewrite (`rewrite_ids`), so one skip covers both. The module docstring names the
  remark stores among the skipped files.
- Choice: skip in `markdown_files` instead of filtering in each rewriter, because it is the single candidate source,
  and reuse `in_remark_store` instead of restating the store layout, because devkit-docs owns that layout.
- Not changed: `RULE-markdown-link` (devkit-agt) still fixes relative links in remark files; devkit-agt does not depend
  on devkit-docs, so a skip there is no narrow change (spec Non-Goal 1). The `[partial]` limit of
  `CAP-DOCS-volatile-remarks#authored-resolution` keeps naming only that gap.
- Living Spec impact: `CAP-DOCS-volatile-remarks#authored-resolution` (Limit narrowed to the rule's fix) and
  `CAP-DLV-proposal-handoff` §4.3 (remark stores join the unscanned files). Design, domain and operations documents
  are unaffected: no structure, term or procedure changes beyond the scan set.

## 5. Error Handling & Edge Cases

- A namespace docs root `docs/packages/<name>/remarks/` is skipped as well as `docs/remarks/`; `in_remark_store`
  covers both.
- A file named `remarks` elsewhere (for example `docs/capabilities/remarks/...`) stays scanned: the predicate
  matches only the two store roots.

## 6. Verification & Test Plan

- Regression test (Red before the fix, Green after) in
  `packages/devkit-spec/tests/integration/features/proposals/test_proposal_handoff.py`: remark files under both
  stores stay byte-identical and absent from `rewritten` and `unresolved`, while a sibling document is rewritten.
- Existing handoff rewriting tests preserve AC-02.
- `just check`, ruff, `just test-affected`, `devkit rules check`, `devkit sync --check`, `devkit generated check`.
