---
sources:
  CAP-DLV-sdd-baseline-adoption: 13a49ca1f1c122eb654b8e90a148a94d743cb1d2
  CAP-HARN-agent-guidance: a691bcf13b2ce7cfaa4c12d6632ecc28cd566ce5
  UC-adopt-sdd-from-adaptive-development: 88b78c0c4fe761474ec1cc587a46a329b2c31f9b
title: Adopt SDD from adaptive development
---

# Adopt SDD from adaptive development

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.0` at source commit `a1fea1ae8816`, generated 2026-12-12. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

When you want future changes to follow spec-driven development (SDD), ask your agent to run `spec/sdd-baseline`.
You can keep using adaptive development for as long as it suits your project. If the project already uses SDD,
[check its documents against the implementation](run-a-maintenance-sweep.md) or follow the
[existing repository guide](adopt-in-an-existing-repository.md).

## Agree on what to keep

1. Check the effective approach with `uv run devkit config show`. The agent identifies the exact commit and
   uncommitted changes. Installing missing spec assets leaves the approach at `adaptive-dev`.
2. Choose the behavior, structure and decisions to retain. The agent compares the code and current documents,
   consulting `.devkit/adaptive-dev.md` if available. It corrects the agreed documents without inventing a history
   for earlier experiments.
3. Run the project's checks and exercise representative user flows. The report links each retained item to its
   implementation, documentation and results. It records exclusions separately with a reason.

The default report is `docs/materials/<YYYY-MM>/<YYYYMMDD>-sdd-baseline/report.md`. A mismatch or a missing,
skipped or failed required check leaves a gap. Resolve the gap, narrow the scope or postpone adoption.

## Approve the switch

Review the source, scope and exact configuration changes. If the source changed, the agent rechecks affected
evidence. Once all retained items are verified and your approval covers those exact effects, the agent sets
`approach = "sdd"` under `[development]` in `.devkit/config.toml`. No integration provider is required.

The agent runs `uv run devkit sync`, `uv run devkit config show`, `uv run devkit spec policy` and
`uv run devkit sync --check` to confirm the [next request](route-development-intent.md) follows SDD.
If a step fails, check the reported state and recovery steps before resuming. Earlier steps may still have taken effect.

## Sources

- [UC-adopt-sdd-from-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/usecases/delivery/UC-adopt-sdd-from-adaptive-development.md)
- [CAP-DLV-sdd-baseline-adoption](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-sdd-baseline-adoption.md)
- [CAP-HARN-agent-guidance](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/harness/CAP-HARN-agent-guidance.md)
