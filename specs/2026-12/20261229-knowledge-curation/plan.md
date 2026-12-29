---
id: PLAN-knowledge-curation
spec: SPEC-knowledge-curation
---

# Technical plan for `SPEC-knowledge-curation`

## 1. Constitution & Invariant Review

- AC-01. Read `global/intent/adaptive-evidence` Priority and Left open and
  `CAP-HARN-agent-guidance#reference-first`. Preserve local and settled shortcuts and verification.
- AC-02. Read `ADR-direct-scout-discovery` §4, `CAP-HARN-agent-guidance#supplementary-search`
  and `CAP-DLV-deep-research#no-suggestion`. Preserve the metadata route and explicit invocation.
- AC-03. Read `ADR-knowledge-entry-references` §§4–5, `global/intent/documents-in-development`
  Priority and `CAP-DLV-deep-research#research-completion`. Preserve exact identities and committed sources.

No conflict or ADR change. The handoff follows the routing changes. Reassess the reviewed passages for
`INV-development-context-verification` without introducing a required context read.

## 2. Architecture Overview & Impact

- US-1 and US-2. Ship two on-demand instructions in docs core so docs-only consumers can use both.
  `CAP-DOCS-docs-bundle` owns the cue and instructions. `CAP-HARN-agent-guidance` owns the development
  cue, role limit and method guidance. Keep the separate decision path. Compare both installed contexts.
- `ARCH-05-2-components` §2 and `ARCH-05-1-containers` place document instructions in docs and the
  two approaches in development. No dependency or role moves. The lifecycle boundary in
  `ARCH-04-1-ecosystem-boundaries` §3 remains intact. No intake, data or migration change.
- Domain stays with `CAP-DOCS-document-model#entry-extent`. Test the existing key through a heading edit.
  Design stays with `CAP-DOCS-document-search#knowledge-hit-context` and
  `CAP-DOCS-document-lookup#sense-lookup`. Exercise the mounted commands without changing ranking.
  Operations stay with `CAP-DOCS-document-lookup#entry-lookup-errors`. Compare ambiguity, missing identity
  and an empty result. No service changes.
- Use `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py#invoke` for installation
  and the mounted CLI for retrieval. Keep evidence data separate from the lookup unit fixtures because
  this scenario needs a consumer commit and independent passage checks.
  Use `packages/devkit-development/tests/support/spec_support/context_sources.py#check_spans`
  for reviewed and installed text. Extend the existing decision checks in their module.

## 6. Verification & Test Plan

1. AC-01. Run the docs bundle tests on the shipped Korean example and repeat it. Check ordering, two
   senses, the narrowed address and frame limits. Compare the Planning measurement in curation.md.
2. AC-02. Run the installed consumer, Adaptive and decision tests. Check the two Scout assignments and
   linked tooltip question. Compare owner lookup and retries with and without a model.
3. AC-03. Compare committed inputs, references and files before and after correction and promotion.
   Have an independent reader trace another query. Check the local-only, access and authority cases.
4. Run context source and model tests including stale text and
   `uv run devkit docs model check INV-development-context-verification --workers 3`.
   Run lint, type checks, `just test-affected --base main --tier all`, sync, generation and CI rules.
   Reuse only checks with unchanged inputs. Record behavioral observations separately from text checks.
