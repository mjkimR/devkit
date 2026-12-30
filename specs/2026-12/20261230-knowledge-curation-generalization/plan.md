---
id: PLAN-knowledge-curation-generalization
spec: SPEC-knowledge-curation-generalization
---

# Technical Plan for `SPEC-knowledge-curation-generalization`

## 1. Constitution & Invariant Review

- AC-01, AC-02. Read global/intent/docs-materials and global/intent/docs-knowledge, Priority,
  the user’s explicit curation restriction and `ADR-knowledge-evidence-scope` §4. Preserve collection without a reuse test,
  `CAP-DOCS-documentation-ownership#knowledge-senses` and `CAP-DOCS-document-model#evidence-coverage`.
- AC-02, AC-03. Read global/intent/documents-in-development, Priority, and `ADR-documentation-purpose`
  §4. Share criteria across callers as in `SPEC-essential-kit-skillify` AC-08.
- AC-03, AC-04. Read `CAP-HARN-agent-guidance#curation-beyond-scope` and
  `CAP-DOCS-documentation-ownership#adoption-boundary`. No access or decision authority changes.
- AC-05. Read global/intent/skill-learning, Priority, and `SPEC-skillify-creation-and-learning`
  AC-05 and AC-06. Preserve consent, timing, independent use and procedure approval.

- AC-06. Read global/intent/essential-skill-invocation, Priority, and
  `CAP-DIST-essential-bundle#skills-preset`. Explicit invocation requests curation without
  changing write permissions. Extend the conditional docs guidance to this entry.

No conflicts or ADR changes.

## 2. Architecture Overview & Impact

US-1 and US-2 use the docs and development constitutions for discovery, with one procedure in
`knowledge-writing` using `knowledge-usage`. Separating lookup from requested or explicitly enabled curation
keeps ordinary investigation read-only even with write access. US-3 keeps caller timing and approval in the copied Skillify reference. No new
dependency on the creator. If docs is absent, report the gap and keep running independent checks.

Reflect these instructions in `CAP-DOCS-docs-bundle`, `CAP-HARN-agent-guidance`,
`CAP-DIST-essential-bundle` and the docs command reference. US-4 adds one user-only
`kit-knowledge` skill to the existing optional preset, including explicit global selection.
Update the inventories in `ARCH-05-1-containers` and `ARCH-05-2-components`. No runtime edge changes. No format or algorithm (design), term or identity (domain), or deployment or recovery
behavior (operations) changes.

## 6. Verification & Test Plan

- AC-01, AC-04. Compare the ordinary and development constitution cues against the starting
  revision 342e660c. Count explicit curation restrictions independent of write access and method uncertainty.
  Check installed guidance in `test_distribution.py` and `test_adaptive_dev.py`.
- AC-02, AC-03. Trace the atlas offset example across topics, new evidence, conflict and read-only
  cases. Check installed search, references and exact retrieval with the atlas fixture.
- AC-05. Check copied OFF and ON sections with `test_explicit_skills.py`. Compare the same trial
  before and after checks with docs available and missing.
- AC-06. Check project and global projection, default absence, both inputs and missing support
  in the Essential integration tests. Validate and plan the declared preset.
- Run `uv run devkit sync --check`, `uv run devkit rules check`, `just lint-check`, `just check`,
  `just test-affected` and the installed Adaptive consumer E2E on the changed sources.
