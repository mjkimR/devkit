---
id: PLAN-author-guidance-clarity
spec: SPEC-author-guidance-clarity
---

# Technical Plan for `SPEC-author-guidance-clarity`

## 1. Constitution & Invariant Review

No conflicts. `INV-request-ownership` still governs pickup. `CAP-DLV-proposal-planning` §4.3 keeps
the same four scaffold sections and `CAP-DLV-proposal-authoring` keeps Purpose first.
`ADR-writing-and-terminology-guidance` and `CAP-DOCS-documentation-ownership` retain their terminology,
fact owners and conditional reading. No new decision or feature edge.

## 2. Architecture Overview & Impact

- US-1, AC-01. Tighten repeated subject names and cross-references in the docs instruction.
  Keep its trigger, fact table and checks intact. At d9182c73a, the size test leaves 12 bytes.
- US-2, AC-02. Put the same optional hint in a comment after the design prompt in both copies.
  The comment gives the literal heading without inserting an empty section or changing the acceptance
  criteria covered by `PROP-decision-handoff`. `CAP-HARN-agent-guidance` keeps the same template source.
- US-2, AC-03. Use `packages/devkit-development/tests/integration/features/proposals/test_proposal_handoff.py#_new`
  and the existing handoff fixture flow. `CAP-DLV-proposal-handoff` §4.2 routes H2 bodies.
  Verify an H3 inside design follows its parent. The default placeholder remains when exclusions are absent.
- At d9182c73a, the proposal body classifier ignores comments. No change to the mechanism or stored fields in
  `DESIGN-proposal-handoff`, domain identity or states, or operations and diagnostics.
  The architecture search for Non-Goals, proposal new, scaffold, template and living-spec-writing found no
  normative owner for this wording. `ARCH-08-1-agent-output` channels and codes stay unchanged.

## 6. Verification & Test Plan

Use the existing H2 and omitted cases with a new nested case before editing prompts. Compare generated
and annotated prompts and check the four headings. Run the docs guidance tests and compare UTF-8 byte
counts against d9182c73a. Run `uv run devkit sync --check`, `just lint-check`, `just check`,
`just test-affected --base 13dfe4cf1 --tier all` and `uv run devkit rules check --ci --base 13dfe4cf1`.
