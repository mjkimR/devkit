---
id: PLAN-unify-development-installation
spec: SPEC-unify-development-installation
---

# Technical plan for `SPEC-unify-development-installation`

## 1. Constitution & Invariant Review

The accepted `ADR-paired-development-installation` covers the ownership and overlay exceptions.
Preserve `CAP-DIST-sync-and-transactions` task selection and `CAP-DIST-workspace-ownership`.
The base already includes neutral workspaces and decision guidance. Move those sources intact.
The installed Adaptive wheel is unselected here. Explicitly adopt both to keep this repository usable.

## 2. Architecture Overview & Impact

US-1 and AC-01–03 use one Hatch wheel retaining both regular import packages, entry points, exact internal
pins and search extra. This avoids churn in Python callers. Retain feature edges and separate tests.
Use one coordinated cutover because old and new package owners cannot coexist. The release inventory,
workspace discovery and local selection must switch together. Preserve existing CLI flags, codes and payloads.

## 3. Component & Interface Design

    devkit-development -> devkit_spec + devkit_adaptive
    development:core|all -> context/{sdd,adaptive-dev}.md + both asset sets

The shared entry is development = "devkit_spec.bundles.development". Separate adaptive/roles and
adaptive/templates avoid collisions with workflow roles. Update `DESIGN-adaptive-extension-schema`
against role lookup tests and repair moved links across the target blueprint.

## 4. Storage & State Management

US-2 and AC-04–05 retain the receipt and override formats. Update `DOMAIN-bundle-selection-and-installation`
for explicit selection against configuration and receipt tests. Retain checkpoints and Unit paths verbatim.

## 5. Error Handling & Edge Cases

Use the preserved proposal rehearsal sequence in the install guide. Compare workflow bindings including
planner and implementer before replay. Reconcile ambiguous overrides against their original baseline.
Route transaction failures and ORPHAN_LEFT in `OPS-distribution-sync` to existing recovery operations.

## 6. Verification & Test Plan

Run wheel and paired bundle tests for AC-01–02, resolver and command suites for AC-03 and isolated
upgrade, rollback, deselection and reinstall tests for AC-04–05. Compare selected entry availability
to the pre-move status inventory. Run just lint-check, just check, just test-affected, affected E2E,
workflow validation, sync --check and committed rules checks. Reuse only unchanged source results.

The move invalidates indexed source links. Repair paths with the cutover because staged link and entrypoint
checks require both endpoints in the same commit. Reconcile behavior after code review.

AC-01 includes working search. A clean devkit-development[search] consumer resolved tokenizers 1.0.0
and failed on Tokenizer.get_vocab_size. Preserve the existing API with an upper bound in devkit-dist,
which owns the search dependency. Exercise the transitive extra directly in the wheel smoke test.
