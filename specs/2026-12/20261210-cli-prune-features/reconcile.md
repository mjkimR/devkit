---
reconcile_id: REC-cli-prune-features
status: resolved
targets:
  - file: docs/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-assignments.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-cli-and-output.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-workflow-definitions.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-contract-evidence.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-namespaces.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-volatile-remarks.md
    resolution: modified
  - file: docs/capabilities/governance/CAP-GOV-rules-engine.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-command-mount.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-isolated-execution.md
    resolution: modified
  - file: docs/capabilities/viewer/CAP-VIEW-repository-viewer.md
    resolution: modified
  - file: docs/decisions/2026-11/20261106-isolated-test-runs.md
    resolution: modified
  - file: docs/decisions/2026-11/20261110-adaptive-assignment-commands.md
    resolution: modified
  - file: docs/decisions/2026-11/20261113-change-scoped-rule-notices.md
    resolution: modified
  - file: docs/decisions/2026-12/20261209-area-rollup.md
    resolution: modified
  - file: docs/decisions/2026-12/20261209-blockers-overlay.md
    resolution: modified
  - file: docs/decisions/2026-12/20261209-viewer-area-status-data-path.md
    resolution: modified
  - file: docs/decisions/2026-12/20261209-volatile-remark-store.md
    resolution: modified
  - file: docs/decisions/2026-12/20261210-cli-leaf-pruning.md
    resolution: modified
  - file: docs/development/reference/adaptive.md
    resolution: modified
  - file: docs/development/reference/exec.md
    resolution: modified
  - file: docs/development/reference/rules.md
    resolution: modified
  - file: docs/development/reference/viewer.md
    resolution: modified
  - file: docs/development/reference/workflow.md
    resolution: modified
  - file: docs/operations/OPS-assignment-attention-routing.md
    resolution: modified
  - file: docs/usecases/delivery/UC-advance-an-idea.md
    resolution: modified
  - file: docs/usecases/documents/UC-find-the-right-documents.md
    resolution: modified
  - file: docs/usecases/viewer/UC-read-area-status.md
    resolution: modified
related_operations: [OPS-assignment-attention-routing]
formal_docs:
  design: "none: no docs/designs document names rules context, workflow checks, exec logs, docs area, docs supersession or assignment show/return (rg over docs/designs for each command)"
  domain: "none: no docs/domain document names a removed command, assignment events, supersession pairs or read context (rg over docs/domain)"
---

# Reconcile: `SPEC-cli-prune-features`

## Living Spec reflection

- AC-01 `rules context`: `CAP-GOV-rules-engine` retires rules 3-6 of the severity section (explicit read companion,
  bounded excerpts, transient reminder suppression, bounded memo failure), renames the section "Rule finding
  severity", drops the `usecases/context.py` entrypoint and the read-notice memo layout; rules 1-2
  (`#nonblocking-consideration`, `#no-repair-obligation`) and their tests stay. `docs/development/reference/rules.md`
  drops the usage line and the read-context paragraphs. Removed paths `usecases/context.py` and
  `repositories/read_sessions.py` have no replacement: the behavior is retired.
- AC-02 `workflow checks`: `CAP-DLV-cli-and-output` drops the hidden command from the synopsis, text and JSON tables;
  `CAP-DLV-workflow-definitions` states that `workflow validate` reports an unregistered check;
  `docs/development/reference/workflow.md` drops `just workflow checks`.
- AC-03 `exec logs`: `CAP-HARN-isolated-execution` §4 lists start/list/status/wait/cancel/clean, drops
  `EXECUTION_LOG_LINE` and states that status and wait return the `log` evidence path;
  `docs/development/reference/exec.md` follows and drops `EXECUTION_TAIL_INVALID`.
- AC-04 `docs area`: `CAP-DOCS-document-lookup` §3.7-§3.9 describe the rollup as `AreaRollupUseCase`/`AreaListUseCase`
  options (`with_evidence`, `active_work`, `blockers`, `with_remarks`, namespaces) with unchanged rule names; the
  deleted `evidence/cli/area.py` entrypoint is removed and its replacement is the existing `evidence/usecases/area.py`.
  `CAP-DOCS-namespaces`, `CAP-DOCS-volatile-remarks`, `CAP-DOCS-document-model`, `CAP-DOCS-contract-evidence`,
  `CAP-VIEW-repository-viewer` (`#area-rollup-endpoint`, `#area-list` now define the object by the use case),
  `ARCH-05-1-containers`, `ARCH-05-2-components`, `CAP-DLV-proposal-planning`, `UC-read-area-status` and
  `docs/development/reference/viewer.md` follow.
- AC-05/AC-06 `docs supersession`: `CAP-DOCS-document-lookup` §3.3a becomes `devkit docs refs ID --supersedes` with
  the same rule names (`#decision-identity`, `#both-directions`, `#scope`, `#source-text`); the JSON table, text
  output and `ARGUMENT_INVALID` row follow. `CAP-DOCS-document-model`, `CAP-HARN-command-mount`,
  `UC-find-the-right-documents` (scope, extension 3a, scenario 9) and `ARCH-05-2-components` follow.
- AC-07..AC-09 adaptive: `CAP-DLV-adaptive-assignments` folds `return` into `verify --status`, adds rule **Return with
  verification**, removes `show` and its output rows, and updates the code table and ledger section;
  `docs/development/reference/adaptive.md`, `OPS-assignment-attention-routing` (reads from the `list --format json`
  item; §4 `verify`) and `UC-advance-an-idea` follow. `CAP-DLV-adaptive-development` names no removed verb and is
  unchanged.
- AC-10: `ADR-cli-leaf-pruning` supersedes in part `ADR-change-scoped-rule-notices`, `ADR-isolated-test-runs`,
  `ADR-adaptive-assignment-commands`, `ADR-area-rollup`, `ADR-blockers-overlay`, `ADR-volatile-remark-store` and
  `ADR-viewer-area-status-data-path`; each carries the matching pointer.
- Reference repair from the merged sibling unit: `CAP-DLV-proposal-planning` and `CAP-DLV-proposal-acceptance` drop the
  removed shared-artifact wording (Host recovery grant); meaning unchanged.

## Design, domain and operations

- Operations: `OPS-assignment-attention-routing` changed (its reads move from `show <id>` to the `list --format json`
  item). No other `docs/operations` document names a removed command.
- Design and domain: unaffected; see `formal_docs`.

## Planned direction

No target holds a `[planned]` rule or a `status: planned` document that this change delivers; none was touched.

## Remaining outside the write scope

- Viewer code comments still name `devkit docs area` (outside the granted scope):
  `packages/devkit-viewer/src/devkit_viewer/features/browse/usecases/area.py:51`,
  `packages/devkit-viewer/src/devkit_viewer/features/browse/http/server.py:13`,
  `packages/devkit-viewer/frontend/src/api/repository.ts:68`,
  `packages/devkit-viewer/frontend/src/features/areas/AreasView.test.ts:8` (review-01 finding 2, reported to the Host).

## Entrypoints

`devkit spec entrypoints derive` reports `missing=0` and 590 candidates, the cross product of every task boundary
with every target. None was applied: the change removes commands and adds no new doorway file, and the entrypoints
that named deleted files (`rules/usecases/context.py`, `evidence/cli/area.py`) were removed from their documents.

## Reconcile check fixes

reconcile-check-01 finding 1: `OPS-assignment-attention-routing` (worktree-missing row and the closing paragraph),
the adaptive-dev `current-context.md` resume step and `ADR-cli-leaf-pruning` §5 now state that no return can be
recorded while an assignment's worktree is missing. Finding 2: `packages/devkit/README.md` (Host-granted, T-03
boundary) drops `logs <id> --tail 100` and points to the `log` path that `status` and `wait` return.
