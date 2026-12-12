---
sources:
  CAP-DIST-content-packages: 84fb2feb5b5d6e40f5d9fecbd0f8a70e996c953e
  CAP-DIST-in-repo-bundles: 165950f278aa87d4cede01b8b7d8144f68f8c135
  CAP-DIST-sync-and-transactions: 0f26deb3c972f9bddc14010a57802de609cabecd
  CAP-DIST-workspace-ownership: 0c6798099c9efc13c7177ad8e68175abec151dec
  UC-snapshot-bundle-sources: be2a579c482919ed08f25457afdb82f94d72774d
title: Adopt and refresh bundle sources locally
---

# Adopt and refresh bundle sources locally

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.0` at source commit `a1fea1ae8816`, generated 2026-12-12. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

A bundle source snapshot lets a fresh clone use private content without contacting the original provider once the build and runtime prerequisites are available. Start with an authorized local checkout of a content-only provider. A package with runtime dependencies, such as `devkit-catalog`, is ineligible.

## Adopt the provider

Replace `SOURCE` with the checkout path. Choose an unused directory inside the consumer repository and a distinct package name.

```sh
uv run devkit bundle snapshot SOURCE --to tools/local-content --package local-content
```

Inspect the complete set of copied bundles, license files and `snapshot.json`. The command reports follow-up actions for you to perform.

1. Replace the original provider in its dependency group with the editable local package. If there is no direct requirement, resolve any remaining transitive dependency on the original provider.
2. Run `uv run devkit sync`. Keep project adaptations in overrides so the copied sources remain reproducible.
3. Commit the local sources, provenance and installation changes together.

## Review an upstream update

```sh
uv run devkit bundle refresh tools/local-content --source SOURCE
uv run devkit bundle refresh tools/local-content --source SOURCE --expect CURRENT --candidate REVIEWED
```

The first command previews changes without writing. After review, substitute `current_digest` for `CURRENT` and `candidate_digest` for `REVIEWED` in the second command. On `BUNDLE_SNAPSHOT_CONFLICT`, preserve any local edits and review a fresh preview. Reinstall if package metadata changed, explicitly deselect removed bundles and sync again.

## Sources

- [UC-snapshot-bundle-sources](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/usecases/distribution/UC-snapshot-bundle-sources.md)
- [CAP-DIST-in-repo-bundles](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/distribution/CAP-DIST-in-repo-bundles.md)
- [CAP-DIST-content-packages](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/distribution/CAP-DIST-content-packages.md)
- [CAP-DIST-workspace-ownership](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/distribution/CAP-DIST-workspace-ownership.md)
- [CAP-DIST-sync-and-transactions](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md)
