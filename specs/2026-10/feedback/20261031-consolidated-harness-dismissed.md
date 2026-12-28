---
id: FB-consolidated-harness-dismissed
title: Harness feedback, dismissed
summary: Developer scripts, isolated execution and intermittent failures during concurrent tests.
target: docs/behavior/capabilities/harness/
status: dismissed
created_at: 2026-10-31
aliases:
  - FB-compacted-harness-dismissed
  - FB-adr-standalone-rule-asset-claim
  - FB-isolated-execution-group-identity
  - FB-affected-tests-smoke-select-load-flake
  - FB-isolated-cleanup-retry-load-flake
---

# [FB-consolidated-harness-dismissed] Harness feedback, dismissed

## FB-adr-standalone-rule-asset-claim

- **Symptom**: Bundle compatibility ADR says no standalone first-party bundle ships rule assets
- **Response**: No change
- **Reason**: the ADR stays as accepted rationale, and the Living Spec already states the exception (CAP-DIST-manifest-spec, CAP-DIST-in-repo-bundles: rule assets deploy without devkit-agt with HARNESS_ENGINE_MISSING)

## FB-isolated-execution-group-identity

- **Symptom**: Isolated execution loses established group leader identity before tests
- **Response**: Dismissed: the historical incident is retired without claiming a fix, and the existing cleanup guards are retained
- **Reason**: Its underlying cause remains unverified; investigate only if Linux use produces a new occurrence with fresh execution and identity evidence.

## FB-affected-tests-smoke-select-load-flake

- **Symptom**: An affected-tests selection test failed once under concurrent load
- **Response**: Dismissed. Leave the selection test unchanged.
- **Reason**: The failure did not recur on a quiet tree. Reconsider with a traceback under those conditions.

## FB-isolated-cleanup-retry-load-flake

- **Symptom**: The isolated execution interrupted-cleanup test failed once under concurrent load
- **Response**: Dismissed. Leave the cleanup test unchanged.
- **Reason**: The failure did not recur on a quiet tree. Reconsider with a traceback under those conditions.
