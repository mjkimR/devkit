---
id: FB-consolidated-distribution-dismissed
title: Distribution feedback, dismissed
summary: Bundle asset synchronization, template selection, presets, package distribution and command forms.
target: docs/behavior/capabilities/distribution/
status: dismissed
created_at: 2026-10-31
aliases:
  - FB-compacted-distribution-dismissed
  - FB-bundle-text-bare-devkit-commands
  - FB-common-exclusion-policy-helper
  - FB-maintenance-companion-playbooks
  - FB-parallel-pruning-cuts-both-owners
  - FB-presentation-fallback-field-unused
  - FB-spec-templates-only-preset
---

# [FB-consolidated-distribution-dismissed] Distribution feedback, dismissed

## FB-bundle-text-bare-devkit-commands

- **Symptom**: Bundle bodies name bare devkit commands while the documented agent form is uv run devkit
- **Response**: Dismissed by user decision in `SPEC-retire-stale-integration-clauses`
- **Reason**: `CAP-DIST-context-and-playbooks` scopes the `uv run devkit` rule to output-suggested invocations, and the spec bundle's constitution runs bare commands from bundle prose in the documented form, so rewriting bundle prose adds text without changing behavior.

## FB-common-exclusion-policy-helper

- **Symptom**: Centralize common exclusion policy for independent local services
- **Response**: dismissed. A speculative refactor with no observed failure
- **Reason**: only two services share the `devkit-mcp.lock` literal. Record new feedback when a third service joins the common exclusion.

## FB-maintenance-companion-playbooks

- **Symptom**: Track the independent maintenance review-refactor companion
- **Response**: Dismissed outcome
- **Reason**: dismissed. The maintenance operations milestone owns the `review-refactor` playbook of the `maintenance` bundle, so the roadmap already tracks this delivery.

## FB-parallel-pruning-cuts-both-owners

- **Symptom**: Parallel pruning deletes a rule from both files that point to each other
- **Response**: dismissed by the user's decision
- **Reason**: the failure needs parallel ownership-based pruning across files that point to each other, too narrow a case for standing guidance in `agent-asset-writing`; an independent review of the whole diff caught it in the observed run.

## FB-presentation-fallback-field-unused

- **Symptom**: The presentation language fallback field is now always false
- **Response**: Dismissed outcome
- **Reason**: Dismissed as moot. Under the user decision recorded with the return to build-verify (`decisions/02-return-build-verify.yaml`), an unsupported `[presentation] language` again resolves to `en` with `fallback=true`, and `language_notices` reads that field to return the `PRESENTATION_LANGUAGE_UNSUPPORTED` warning from `devkit sync`, `devkit status` and `devkit config show`. The field is no longer constant or unused.

## FB-spec-templates-only-preset

- **Symptom**: devkit-spec offers no templates-only selection for an adaptive-dev repository
- **Response**: Dismissed. Keep the existing preset selection.
- **Reason**: Document templates come from the docs bundle. The spec bundle offered only the proposal template. Revisit if a consumer needs that template alone.
