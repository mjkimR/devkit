---
reconcile_id: REC-author-guidance-clarity
status: resolved
targets: []
formal_docs:
  design: "none: The scaffold comment creates no section or persisted field. The body classifier is unchanged."
  domain: "none: The prompts describe existing proposal sections and introduce no concepts or states."
  operations: "none: The guidance changes no diagnostics, recovery steps or permissions."
---

# Reconciliation for `SPEC-author-guidance-clarity`

## Contract comparison

Compared d9182c73a with cbbfd94c4. No Living Spec change is needed.

- `CAP-DLV-proposal-authoring#purpose-prompt` and `CAP-DLV-proposal-planning` §4.3 still match
  `scaffold.py`. Purpose stays first, the generated proposal keeps all four headings and the annotated
  template retains its separate conditional Source feedback heading. Both carry the same comment in design.
  `CAP-HARN-agent-guidance#templates-by-path` keeps the template in the development bundle.
  `PROP-decision-handoff` concerns acceptance criteria, which the hint leaves untouched.
- `CAP-DLV-proposal-handoff` §4.2 and the worked example in `DESIGN-proposal-handoff` match
  `features/proposals/services/body.py`. An H2 exclusion reaches spec Non-Goals. An H3 under design
  becomes H4 in notes. Omitting exclusions keeps the placeholder. The handoff integration tests verify
  all three routes. No change to pickup under `INV-request-ownership`.
- `CAP-DOCS-documentation-ownership#fact-type-routing` and `CAP-DOCS-documentation-ownership#maintenance`
  retain the same 17 rows and support rules. The docs instruction preserves the trigger, conditional
  reads and terminology rules of `ADR-writing-and-terminology-guidance`. Its UTF-8 size fell from
  12,276 to 11,704 bytes, leaving 584 under the 12,288-byte check.
- The synonym instruction and regression test retain the ownership rule from `ADR-namespace-steering-registers`
  §4. If only the root YAML exists, a package glossary adds no local spelling there. Search expansion
  in `CAP-DOCS-document-search#glossary-expansion` therefore keeps the same namespace boundaries.
- No new public syntax, result codes, screens or use case steps. Searches in architecture found no
  rule for either prompt or the instruction text. Agent output and the template path remain unchanged.
  No planned marker, decision, formal support artifact or entrypoint needs updating.

## Source feedback

`FB-living-spec-writing-at-size-limit` and `FB-nested-non-goals-miss-the-spec-section` remain promoted.
The full scope is covered. There is no deferred work.
