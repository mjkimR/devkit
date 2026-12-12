---
sources:
  CAP-GOV-spec-rules: 963361602636a489fd317ba47998cefbac5666c0
  CAP-HARN-agent-guidance: a691bcf13b2ce7cfaa4c12d6632ecc28cd566ce5
  CAP-HARN-command-mount: f0d2d107244c35c97e6b770930e45e2287c7c334
  UC-adopt-in-an-existing-repository: 0237013820ce8b739dfee5f0a3265efc515d7fe2
  UC-adopt-sdd-from-adaptive-development: 88b78c0c4fe761474ec1cc587a46a329b2c31f9b
title: Adopt devkit in an existing repository
---

# Adopt devkit in an existing repository

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.0` at source commit `a1fea1ae8816`, generated 2026-12-12. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

To use spec-driven delivery (SDD) for new work while migrating legacy documents gradually, start from a committed rollback point. If you are adopting SDD for a product built through adaptive development, [verify that product first](adopt-sdd-from-adaptive-development.md).

## 1. Install and check the project commands

In a project managed with `uv`, follow the [installation guide](https://github.com/mjkimR/devkit/blob/v0.2.0/guides/INSTALL_GUIDE.md) for `devkit-spec`. It brings the harness and `devkit-docs`. Use one consistent set of package sources.

```sh
uv run devkit sync
uv run devkit config show
uv run devkit spec --version
uv run devkit docs --version
uv run devkit rules check
```

Confirm that the shared approach is `sdd`. Default sync deploys the `spec` and `docs` core presets and adds guidance to the root `AGENTS.md`. Existing documents stay in place. To seed missing skeleton files, use `uv run devkit add docs:docs-skeleton`.

## 2. Separate legacy material

Review the initial rule findings. If the legacy files need to move, request the `brownfield-adoption` playbook or confirm its offer. Review the proposed file list, keeping formal documents and their supporting files together. The agent moves selected legacy Markdown to `docs/materials/_legacy/` and repairs references.

If a tool depends on the original location, decide which file to defer. Record your reason directly above the corresponding `.devkit/config.toml` entry. Keep the rules intact.

## 3. Verify the baseline

Rerun `uv run devkit rules check` and review the moves separately from content rewrites. Once the check passes, [route new requests through the spec skill](route-development-intent.md). Migrate useful legacy details into the relevant documents as you work on each area.

## Sources

- [UC-adopt-in-an-existing-repository](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/usecases/harness/UC-adopt-in-an-existing-repository.md)
- [UC-adopt-sdd-from-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/usecases/delivery/UC-adopt-sdd-from-adaptive-development.md)
- [CAP-HARN-agent-guidance](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/harness/CAP-HARN-agent-guidance.md)
- [CAP-HARN-command-mount](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/harness/CAP-HARN-command-mount.md)
- [CAP-GOV-spec-rules](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/governance/CAP-GOV-spec-rules.md)
