---
reconcile_id: REC-handoff-conflict-resolution
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-proposal-handoff.md
    resolution: modified
formal_docs:
  design: "none: DESIGN-proposal-handoff walks the handoff itself and its reference-rewriting section is unchanged; no design document covers the base-merge recovery the new command serves"
  domain: "none: no new domain term; ID-only is defined in CAP-DLV-proposal-handoff rule 3"
  operations: "none: the command runs in an agent's task worktree; no repository operation, CI or release procedure changes"
---

# Reconcile: `SPEC-handoff-conflict-resolution`

## Living Spec changes

`CAP-DLV-proposal-handoff` (the blueprint `PROP-handoff-conflict-resolution-target`):

- Rules 3-5 (`id-only-conflicts`, `settled-result`, `settlement-report`) are delivered: their
  `[planned: SPEC-handoff-conflict-resolution]` markers are removed; no rule was replaced.
- Summary, section 1 and section 2 In-Scope name `settle-conflicts`; `entrypoints` adds
  `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/conflicts.py`.
- 4.3, last paragraph: the SHOULD recipe (`git checkout --theirs`, then `devkit rules fix`) is replaced by the command,
  citing `FB-handoff-rewrite-edits-sibling-draft` and `FB-handoff-rewrite-conflicts-recur-in-milestone`.
- 4.5 command line, 4.6 output lines and JSON, 4.7 library (`SettleConflictsUseCase`), 4.8 exit codes and the codes
  `SPEC_MERGE_NOT_IN_PROGRESS` and `SPEC_CONFLICTS_REMAIN` (kept as the blueprint named them).
- New 4.10 owns the classification order and reasons (including `conflict-type`, non-regular files as
  `outside-scan` and a non-UTF-8 path name as `unreadable`), the source of the declared `SPEC-` IDs, the mode rule
  and how a winner is staged, each statement from `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/conflicts.py`
  and `services/conflicts.py`.

Rule evidence: `devkit docs evidence CAP-DLV-proposal-handoff --uncovered` lists only `verification-boundary`, which
this change does not touch; rules 3-5 are covered by `contract` markers in
`packages/devkit-spec/tests/integration/features/proposals/test_settle_conflicts.py`.

## Unaffected, with reasons

- `UC-drive-development-to-integration` extension 7i says the Host merges the base and resolves conflicts; that stays
  true at its level of detail, and the procedure lives in the `spec-integrate` recovery reference, which now names the
  command.
- `CAP-HARN-agent-guidance` lists `spec-integrate/references/recovery.md` and `spec-next/references/post-handoff.md` by
  topic; both topics are unchanged.
- `UC-plan-and-hand-off-a-proposal`, `CAP-INT-mcp-services`, `CAP-GEN-tracked-artifacts` and
  `docs/development/reference/` describe integration and `devkit generated resolve`, which do not change; no
  `docs/development/reference/` page lists `devkit spec proposal` subcommands.
- Package documents: `packages/devkit-spec/README.md` names the command (in the change).

## Verification

AC-08 replay of the four milestone merges with the real command (scratch clone, first parent checked out,
`git merge --no-commit --no-ff` of the second parent): `ddd0dc4e6` 1/1, `8efdcf2cf` 3/3, `e1631e2ba` 3/3,
`4beac93d7` 3/3 settled, each exit `0`, sides as in
`docs/materials/2026-12/20261204-handoff-conflict-resolution/conflict-replay.md`; the code-reviewer reran it
independently with the same result. This is the spec's own baseline (3.6 of the carried notes): no base measurement
is needed, since the command did not exist on the base.

## Source feedback

`FB-handoff-rewrite-conflicts-recur-in-milestone` is `promoted` (terminal): referenced for traceability, no
disposition.

## Deferred work

None.
