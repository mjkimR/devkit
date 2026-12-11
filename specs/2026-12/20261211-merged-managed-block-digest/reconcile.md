---
reconcile_id: REC-merged-managed-block-digest
status: resolved
targets:
  - file: docs/capabilities/distribution/CAP-DIST-workspace-ownership.md
    resolution: modified
  - file: docs/development/reference/distribution.md
    resolution: modified
formal_docs:
  design: "none: no design document covers the guidance block ownership check; CAP-DIST-workspace-ownership section 6 owns it"
  domain: "none: no domain term is introduced or renamed; guidance block, receipt and plain sync are existing terms"
  operations: "none: no operating procedure changes; the commands, their codes and outputs are unchanged apart from the modified-block fix text"
---

# Reconcile: `SPEC-merged-managed-block-digest`

## Reflection

- `CAP-DIST-workspace-ownership#host-guidance-block-root-agents-md` (section 6, Ownership): a recorded block whose
  digest differs is no user modification when it is identical to the block this sync writes or to the block a plain
  `devkit sync` writes from the configuration's own selection; the sync records the digest of the block it writes,
  the receipt's recorded selection is never compared, and `devkit status` applies the same rule. This matches
  `block_conflict`, `_plain_block` and the `disk_config` capture in `commit_locked` (`usecases/sync.py`) and
  `_block_state` (`usecases/status.py`).
- `docs/development/reference/distribution.md` (`devkit status`): the `modified` state excludes a block identical to
  the plain sync block, which is `ok`, while `sync --check` and `sync --locked` still report the receipt behind
  (pinned by `test_merged_block_identical_to_the_sync_rendering_is_adopted`).
- The `modified` fix text in `BLOCK_CONFLICTS` is not restated in any document; the fix text is owned by the code.
- Planned direction: neither target has a `[planned]` rule or `status: planned` frontmatter this change delivers.
- Entrypoints: `CAP-DIST-workspace-ownership` already lists `usecases/sync.py`, the doorway of this check; `status.py`
  is a consumer of the same rule, so no entrypoint is added.
- Use cases, architecture and glossary: unaffected; no flow, structure or term changes.

## Source feedback

- `FB-merged-managed-block-misread-as-user-edit`: `resolved` with a Disposition naming this spec, the regression
  tests and the review.

## Deferred work

- Version skew between a branch's and the base's renderings stays out of scope (spec Non-Goal 2); no handoff is
  opened, since the feedback named no version-skew case and the conservative `modified` conflict remains correct
  there.
