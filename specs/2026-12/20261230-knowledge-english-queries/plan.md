---
id: PLAN-knowledge-english-queries
spec: SPEC-knowledge-english-queries
---

# Technical Plan for `SPEC-knowledge-english-queries`

## 1. Constitution & Invariant Review

- AC-01, AC-02. The user's revision of `global/intent/english-search` Priority, Left open and Examples
  replaces the default pair in `CAP-DOCS-docs-bundle#knowledge-lookup-guidance` under
  `ADR-knowledge-english-queries`. Keep the English-only hybrid boundary and other searches intact.
- AC-03. Preserve `global/intent/docs-knowledge` Priority, `CAP-HARN-agent-guidance#knowledge-cue`
  and `CAP-DIST-agent-projections#scout-knowledge-discovery`. No other invariant or ADR conflict.

## 2. Architecture Overview & Impact

For US-1, keep the exact search pattern in the docs and development contexts, the generic Scout arguments
and document enrichment example. Teach the choice of words and exception once in `knowledge-usage`.
The SDD Scout follows the shared query after its early return. Use the docs rule as the normative owner.
Align the Intent, scenario 1i of `UC-find-the-right-documents`, harness summary and docs command reference.
Keep the distribution rule's existing link. Review affected full-file model spans because their triggers stay fixed.

The guidance diff changes no runtime search mechanism, persisted format, concept identity or error route.
No design, domain or operations document changes. Architecture search for Knowledge discovery, query
and search identifies no required query wording. Bundle ownership in `ARCH-05-2-components` and playbook
search requirements in `ARCH-08-2-resource-taxonomy` stay intact. No dependency or migration.

## 6. Verification & Test Plan

- AC-01, AC-02. Compare installed example inputs with the source at 3fde03d using Git object reads.
  Run the pair and a permitted fragment in the docs distribution test. Inspect the enrichment cue.
  Measure input counts only.
- AC-03. Run development integration, installed consumer wheel and all three generic Scout projections.
  Check the development context invariant model, its spans and source checks.
- Run `just lint-check`, `just check`, `just test-affected --base main --tier all -- -n 4 -rs`,
  `uv run devkit rules check --ci`, sync and workflow checks.
