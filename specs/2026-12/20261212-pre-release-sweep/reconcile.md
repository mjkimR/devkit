---
reconcile_id: REC-pre-release-sweep
status: resolved
targets:
  - file: docs/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/development/reference/dispatch.md
    resolution: modified
  - file: docs/usecases/delivery/UC-drive-development-to-integration.md
    resolution: modified
  - file: README.md
    resolution: modified
formal_docs:
  design: "none: the shared adaptive common_dir query retains the exact Git arguments and changed-file location in DESIGN-adaptive-extension-schema. The command table and proposal option map are process-local."
  domain: "none: no change to proposal identity, accepted creation options, revision semantics or the scope of a live run."
  operations: "none: module discovery and verification procedures still run the same commands. The dispatch example describes the existing workspace filter."
---

# Reconciliation for `SPEC-pre-release-sweep`

## Contract comparison

- The plugin target and seven spec command names are unchanged. Only lookup timing changes under
  `CAP-CLI-agent-cli-toolkit#lazy-commands`. The shared adapter supplies the toolkit class without a new wheel
  dependency. Policy output, version, help and errors match the original checkout.
- `CAP-DLV-proposal-authoring` still refuses creation options on an existing bundle. The ordered mapping
  preserves all 2,047 nonempty combinations. The same empty selection allows the blueprint.
- `CAP-DLV-adaptive-kernel` retains the same Git results and errors for plans and boundaries.
  The shared helpers use the same revision validation and common directory query.
- `ARCH-05-1-containers` now accounts for the content package's shared source index as declared in
  `.devkit/architecture.toml` and imported by both structure rules.
- The dispatch reference now shows the existing optional status filter from `CAP-DLV-codex-dispatch`
  and the CLI. The README points to the module names and aliases in `scripts/_lib.sh` and keeps a working example.
- `UC-drive-development-to-integration` keeps the synchronous fallback and execution sequence. Eligibility
  remains in `CAP-DLV-delivery-workflows` §4.8. This wording change introduces no new use-case entrypoint.
  No target has a planned rule delivered here.

## Verification

At the implementation revision, interleaving ten warm pairs of `.venv/bin/devkit spec policy` from the initial
and updated checkouts gave medians of 151.37 and 111.20 ms. The 40.17 ms difference exceeds the larger 17.85 ms
noise floor. Both exited zero with identical output. The comparison used the same working directory and one
discarded warm-up per checkout. CLI comparisons covered 31 invocations and 11 configuration and proposal edges.
Both Git callers matched on 64 comparisons including linked worktrees, SHA-1 and SHA-256, and invalid input.
No follow-up was deferred.
