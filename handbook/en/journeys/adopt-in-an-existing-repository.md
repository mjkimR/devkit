---
sources:
  CAP-GOV-spec-rules: bb7fc28bb358debab053a40df2f16a57279a42e3
  CAP-HARN-agent-guidance: 3452c085bf2520803ece39b59d882837513ff294
  CAP-HARN-command-mount: 9b5ce0832e0c0fab87c54ce60a7b076bddfc85ef
  UC-adopt-in-an-existing-repository: 3ffd322a9667feedb2acf07b9a8ce31e12c09dc0
  UC-adopt-sdd-from-adaptive-development: 6551c0f5aac098cba12495eaeb98050c56a15169
title: Adopt devkit in an existing repository
---

# Adopt devkit in an existing repository

<!-- handbook:provenance -->
> Snapshot of devkit `v0.3.0` at source commit `16248adfb316`, generated 2026-12-24. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

To use spec-driven delivery (SDD) for new work while migrating legacy documents gradually, start from a committed rollback point. If you are adopting SDD for a product built through adaptive development, [verify that product first](adopt-sdd-from-adaptive-development.md).

## 1. Install and check the project commands

In a project managed with `uv`, follow the [installation guide](https://github.com/mjkimR/devkit/blob/v0.3.0/guides/INSTALL_GUIDE.md) for `devkit-development`. It brings the harness and `devkit-docs`. Use one consistent set of package sources. If the project already has `devkit-spec` or `devkit-adaptive`, first follow the [paired upgrade](https://github.com/mjkimR/devkit/blob/v0.3.0/guides/install/paired-development.md).

```sh
uv run devkit add development
uv run devkit status --bundles
uv run devkit sync --check
uv run devkit config show
uv run devkit spec --version
uv run devkit docs --version
uv run devkit rules check
```

Confirm that the shared approach is `sdd`. Check that `development` and `docs` are selected and that the checkout matches the selection. The `docs` core preset is selected by default, while `development` needs the explicit `add`. The `development` bundle deploys both the `/spec` and `/adaptive-dev` entries and adds a guidance line to the root `AGENTS.md`. `uv run devkit spec --version` prints the `devkit-development` version under the label `devkit-spec`. Existing documents stay in place. To seed missing skeleton files, use `uv run devkit add docs:docs-skeleton`.

## 2. Separate legacy material

Review the initial rule findings. If the legacy files need to move, request the `brownfield-adoption` playbook or confirm its offer. Review the proposed file list, keeping formal documents and their supporting files together. The agent moves selected legacy Markdown to `docs/materials/_legacy/` and repairs references.

If a tool depends on the original location, decide which file to defer. Record your reason directly above the corresponding `.devkit/config.toml` entry. Keep the rules intact.

## 3. Verify the baseline

Rerun `uv run devkit rules check` and review the moves separately from content rewrites. Once the check passes, [route SDD requests through the spec skill](route-development-intent.md). Migrate useful legacy details into the relevant documents as you work on each area.

## Sources

- [UC-adopt-in-an-existing-repository](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/usecases/harness/UC-adopt-in-an-existing-repository.md)
- [UC-adopt-sdd-from-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/usecases/delivery/UC-adopt-sdd-from-adaptive-development.md)
- [CAP-HARN-agent-guidance](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/harness/CAP-HARN-agent-guidance.md)
- [CAP-HARN-command-mount](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/harness/CAP-HARN-command-mount.md)
- [CAP-GOV-spec-rules](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/governance/CAP-GOV-spec-rules.md)
