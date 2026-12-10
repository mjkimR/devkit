---
reconcile_id: REC-worker-inspect-scope-add
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
    resolution: modified
formal_docs:
  design: "none: no DESIGN document describes worker inspection; the option adds one input to the existing worker feature without a new mechanism, layer or edge"
  domain: "none: no domain term, entity or lifecycle changes; host-added is a scope entry source label"
  operations: "none: OPS-spec-wave-recovery names worker inspection only generically (dirty-tree and committed-scope results) and its routes are unchanged"
---

# Reconciliation: `SPEC-worker-inspect-scope-add`

## Contract comparison

- `CAP-DLV-delivery-roles` §4.2 (modified): the synopsis adds `--scope-add <path>...` as an alternative to the
  replacement inputs; the scope paragraph states the additive contract (appended after derived entries in argument
  order with source `host-added`, refused with `--scope`/`--scope-file` as `ARGUMENT_INVALID`, invalid values as
  `SPEC_WORKER_SCOPE_UNRESOLVED` targeting `--scope-add`, not-run derivation never replaced, no effect on
  `scope_extensions`). This matches `_added()` and the conflict check in
  `packages/devkit-spec/src/devkit_spec/features/worker/usecases/inspect.py` and the CLI option in
  `packages/devkit-spec/src/devkit_spec/features/worker/cli/commands.py`. The error table row and the MUST NOT
  paragraph ("widen scope on its own; only the paths the Host names with `--scope-add` extend it") are updated.
- `CAP-DLV-delivery-roles` §4.1 sync-output paragraph (modified): the Host reruns inspection with each verified
  output as `--scope-add` and keeps those outputs off leaf boundaries, matching the bundle reference
  `spec-delegate/references/worker.md`.
- `ADR-orchestration-workers` stays unchanged: its "no union" statement concerns the replacement inputs, which keep
  that meaning; the additive option is a separate input.
- `UC-drive-development-to-integration` stays unchanged: its outside-scope scenario names no replacement flag and
  still holds.
- `packages/devkit-spec/README.md` (derived reference, not a Living Spec document) names the option in step.
- Entrypoints: `CAP-DLV-delivery-roles` already lists
  `packages/devkit-spec/src/devkit_spec/features/worker/cli/commands.py`; no entrypoint change. Derived candidates
  (README, the bundle reference, `usecases/inspect.py` and tests) were rejected as hub, helper or test paths.
- No `[planned]` rule or `status: planned` document in the target relates to this change.

## Source feedback

- `FB-wave-sync-output-fails-worker-inspect-scope`: `resolved`. The additive option and the Host guidance address the
  friction; the suggested automatic admission was rejected by the user. Verified by the worker inspection tests and
  the wave dispatch guidance test (review-01: PASS).

## Deferred work

None.
