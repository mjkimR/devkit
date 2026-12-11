---
id: SPEC-feedback-followups
title: feedback-followups
status: planned
created: 2026-12-11
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-feedback-followups] feedback-followups

## 1. Problem Statement & Motivation

The 2026-12-11 batch (SPEC-review-plan-completeness, SPEC-essential-package, SPEC-dist-global-scope,
SPEC-dispatch-package) left seven open feedback records whose fixes fell outside those units' write scopes. The user
asked to clear them as one follow-up unit after the batch landed.

### Source feedback

Agreed scope (Host intent; the user asked for the feedback work and follow-ups to proceed):

- `FB-dist-test-docstring-names-docs-bundle`: name the `essential` bundle in the devkit-dist test docstring.
- `FB-roadmap-names-retired-sweep-playbook`: replace the retired `sweep` playbook mentions in
  `MS-living-spec-status-simplification` with the `code-sweep` skill's docs drift area (wording only).
- `FB-reconcile-waiver-key-unnamed`: show a waived target with its `rationale:` key in the spec-sync step 2 example
  (edit the source bundle, not `.devkit/managed/`).
- `FB-e2e-wheel-lists-miss-new-pins`: let the installed-consumer e2e wheel helper add the workspace dependency closure
  of the named packages, so a test names only the packages under test.
- `FB-target-docs-scaffold-for-existing-proposal`: let `devkit spec proposal new <slug> --with-target-docs` (or a
  small subcommand) add only `target-docs.md` to an existing bundle, with capability/reference docs in step.
- `FB-global-scope-adr-follow-up`: item 1 was done by SPEC-dispatch-package (reference repair of
  `ADR-dist-global-scope-root`); item 2 records the user-global advisory exception (bare `devkit ... --global`) as a
  partial supersession of `ADR-keep-uv-run-as-the-agent-facing-devkit-invocation`, limited to user-global
  installations. This matches decision D1 already accepted in SPEC-dist-global-scope and
  `CAP-DIST-global-scope#global-advisory-commands`; no new decision.
- `FB-dispatch-adr-global-advisory-exception`: narrow the two sentences of `ADR-global-tool-dispatch-invocation` so
  they name the user-global advisory exception (same decision as above).

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement feedback-followups so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>
