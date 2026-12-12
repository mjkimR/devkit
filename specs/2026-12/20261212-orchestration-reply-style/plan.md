---
id: PLAN-orchestration-reply-style
spec: SPEC-orchestration-reply-style
---

# Technical Plan: `SPEC-orchestration-reply-style` Move lightweight reply guidance into orchestration stance and retire response-style bundle

## 1. Constitution & Invariant Review

`ADR-orchestration-replies` replaces `ADR-response-style` and only the conversation clauses of
`ADR-configuration-language-and-rendering`. Treat this external selection loss as a breaking change for the
next minor release under `ARCH-07-deployment`. High effort includes independent code and reconciliation reviews.

## 2. Architecture Overview & Impact

At d98ea8a the registered skill, pointer, installation and inherited variable still match Planning evidence.
Preserve the P3 review changes and all other selections including app-uiux-improve. Architecture searches for
the catalog, stance, orchestration, response-style and presentation language confirm that
`ARCH-04-1-ecosystem-boundaries`, `ARCH-05-1-containers`, `ARCH-05-2-components` and `ARCH-07-deployment`
require the existing ownership, eligibility and pins. Only the retired data root leaves the architecture table.

- US-1 / AC-01. Use static text in both essential assets. Check exact deployed wording and carried bytes to detect extra directives. No reader, persisted format, dependency or projection changes.
- US-2 / AC-02. Remove the provider after explicit deselection so the normal teardown owns cleanup. Check absence in sources, discovery and smoke.
- US-2 / AC-03. Reproduce the four Planning deployments before deleting the provider. Use the existing remove operation and sync failure path. Compare pointer and skill counts against Planning and check retained settings after workspace refresh.
- US-2 / AC-04. Repair live examples and instructions. Reconcile `PROP-orchestration-reply-style-target` and the promoted ADR, using the synthetic style manifest for inheritance examples only.

Domain, design and operations follow the blueprint responsibility table. The catalog registration changes inventory
only. Existing installation selection meaning, template resolver, receipt encoding and `CAP-DIST-workspace-ownership`
conflict handling stay fixed. Verify with inventory, local config and ownership tests.

## 6. Verification & Test Plan

Run essential, catalog, maintained inventory, template, local config, ownership and rules snapshot integration tests.
Exercise the AC-03 matrix and review AC-01 examples from the spec. Check guides for stale claims.
Run `just lint-check`, `just check`, `just test-affected --base main`, `just test-affected --base main --tier e2e`,
`just smoke`, `uv run devkit sync --check` and committed `uv run devkit rules check --ci --base main`.
Reuse passing checks for unchanged sources after record-only commits. Recheck documentation rules after reconciliation.
