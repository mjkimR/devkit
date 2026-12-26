---
id: PLAN-devkit-project-steering
spec: SPEC-devkit-project-steering
---

# Plan for `SPEC-devkit-project-steering`

## 1. Constitution & Invariant Review

- AC-01 follows the owner's five goals in this task, `CAP-DOCS-document-model#project-steering-topics`,
  `ARCH-01-introduction-and-goals` §§1–3 and the Guardrails section of `AGENTS.md`.
- AC-02 follows `CAP-DOCS-documentation-ownership#steering-values` and §4 of both
  `ADR-human-decision-authority` and `ADR-project-steering-reading`. Keep full reads and the exceptions
  for routine work. Keep the four delegation Intent records intact, including the accepted overhead of
  explicit orchestration. The goals leave these decisions intact.

## 2. Architecture Overview & Impact

For US-1, put one practical choice per file. State common limits once in the human agency topic
because designers read the whole collection. Keep reasons, exceptions and procedures with their owners.
The direct prose adds inputs to the existing read in `ARCH-04-delivery-strategy` §1. It changes no
bundle responsibility, roadmap link, design mechanism, domain identity or operational response.

## 6. Verification & Test Plan

- AC-01. Compare the direct files and word count with the same tree excluding the five additions.
  Read all five together and check each against its goal. Run `uv run devkit rules check` on the changed
  paths and `uv run devkit rules check --ci --base main` on committed work.
- AC-02. Check that a designer can revise a reversible method but cannot skip a required read,
  avoid required delegation or spend more under these goals. Inspect the full diff for copied contracts.
- Run `just lint-check`, `just check`, `just test-affected -- -n 4` and the existing Steering guidance
  integration test. Check E2E selection for the committed range.
