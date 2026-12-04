---
id: FB-consolidated-harness-dismissed
title: Harness feedback, dismissed
summary: Developer harness, scripts, runtime execution, and isolated execution identity.
target: docs/capabilities/harness/
status: dismissed
created_at: 2026-10-31
aliases:
  - FB-compacted-harness-dismissed
  - FB-adr-standalone-rule-asset-claim
  - FB-isolated-execution-group-identity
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
