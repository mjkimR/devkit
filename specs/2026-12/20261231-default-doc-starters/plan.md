---
id: PLAN-default-doc-starters
spec: SPEC-default-doc-starters
---

# Technical Plan for `SPEC-default-doc-starters`

## 1. Constitution & Invariant Review

AC-01 and AC-03 replace the opt-in selection in `ADR-document-system` and the two-preset assumption in `ADR-shared-area-guides` by partial supersession before implementation. Preserve six guides and optional local notes.
AC-02 retains grouped placement from `ADR-grouped-docs-only` and preflight safety in `CAP-DIST-sync-and-transactions`.
AC-04 retains the explicit review and approval boundaries of `CAP-DIST-essential-bundle`.

## 2. Architecture Overview & Impact

Reuse the manifest seed and packages/devkit-dist/src/devkit_dist/features/distribution/usecases/sync.py#_plan_seeds for all modes. Local project architecture recognition avoids a dependency on the document index in standalone distribution. No new feature edges. The orchestrator edits `.devkit/config.toml` in Wave 1 after writers stop to select core alone.
Update `ARCH-05-1-containers` for ownership wording. Existing seeded resource and sync interfaces remain unchanged. No runtime service, domain vocabulary, design artifact or operational state changes. Installation and recovery stay in the existing guides. Reconcile docs, distribution, harness, essential and adoption contracts against bundle and sync tests.

## 5. Error Handling & Edge Cases

Preserve existing conflicts and locked behavior. Avoid following symlinks. Review equivalents without stable identifiers manually before applying. Remove obsolete preset references during upgrade.

## 6. Verification & Test Plan

- AC-01 compare the previous core manifest (zero project starters) against installed consumer and docs bundle tests (13).
- AC-02 run distribution integration coverage for preview, check, apply, identity and conflict handling.
- AC-03 inspect guidance and exercise installed development and smoke paths.
- AC-04 check explicit skill tests and the unchanged code sweep diff.
- Run lint, pyright, affected tests, changed E2E and rules on the combined tree.
