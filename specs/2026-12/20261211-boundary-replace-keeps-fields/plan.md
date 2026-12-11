---
id: PLAN-boundary-replace-keeps-fields
spec: SPEC-boundary-replace-keeps-fields
---

# [PLAN-boundary-replace-keeps-fields] Boundary replace keeps unrestated fields

## 1. Constitution & Invariant Review

None. `CAP-DLV-adaptive-kernel#boundary-snapshot` states what a record holds and that `--replace` overrides
`ADAPTIVE_BOUNDARY_EXISTS`, not that a replace rebuilds the record from its arguments; the fix adds that rule. No
`docs/architecture/` MUST covers boundary records (searched `docs/architecture/` for `boundary`, `snapshot` and
`replace`: only the feature placement of `devkit-adaptive` matches, which the change keeps). `ADR-adaptive-kernel-recast`
(ledger-free records, atomic replace, no history) still holds: the replace reads the one current record and writes it
back atomically.

## 2. Architecture Overview & Impact

- `devkit_adaptive.features.boundary.usecases.snapshot.SnapshotBoundaryUseCase`: on `replace` with a readable record,
  starts from that record. `scope`, `commit` and `worktree` become optional (`None` means "not restated"); a restated
  value replaces the kept one. `head` is read from the (kept or restated) worktree and `recorded_at` is new.
- `devkit_adaptive.features.boundary.cli.commands.snapshot_cmd`: `--scope` is no longer required by Click;
  `--commit` becomes `--commit/--no-commit` with no default, so `--no-commit` is the explicit way to revoke commit
  authority.
- No new dependency or feature edge.

### Chosen behavior and reason

Keep, not refuse. The documented use (re-recording HEAD after a base merge that passed the audit) grants nothing new,
so the Host should not have to restate the grant; refusing an incomplete `--replace` would still force the Host to
repeat every flag correctly, the same error-prone duty that caused the defect. A kept field is never weaker than the
recorded grant, and every field stays overridable.

- **Kept unless restated**: `worktree`, `scope`, `commit`.
- **Kept always**: `dirty_at_assign`. It describes the worktree at assignment, which a re-snapshot does not change; re-
  taking it would absorb the task's uncommitted work (for a task without commit authority, all of its work) into the
  set the audit ignores. Git refuses a merge that would overwrite a dirty path, so the kept digests stay comparable.
- **Re-recorded**: `head` (from the record's worktree), `recorded_at`; `schema` follows the scope.
- **Explicit forms**: `--scope` restates the whole scope; `--no-commit` revokes commit authority; `--worktree <path>`
  names another worktree. A fresh assignment (new dirty set) is `boundary clear` followed by `boundary snapshot`.
- **Unparseable record**: nothing can be kept, so the replace writes the record from its arguments (scope required)
  and warns `ADAPTIVE_BOUNDARY_RECORD_INVALID` that no field was kept. This keeps the documented recovery
  (`ADAPTIVE_BOUNDARY_RECORD_INVALID` fix: "Record the task again with `snapshot --replace`") and makes the loss
  visible.
- A kept worktree that is no longer a present worktree fails as before with `ADAPTIVE_WORKTREE_UNAVAILABLE`.

### Impact assessment

- **Design**: `DESIGN-adaptive-extension-schema` "Boundary record" `Lifetime` row says "replaced by `snapshot
  --replace`"; restate that a replace keeps the unrestated fields and `dirty_at_assign` and re-records `head` and
  `recorded_at`. The record format is unchanged.
- **Capability**: `CAP-DLV-adaptive-kernel#boundary-snapshot` gains the replace rule; its command table row shows
  `--scope` optional under `--replace` and `--commit|--no-commit`. One statement owner: the capability; the reference
  and the design restate it.
- **Reference**: `docs/development/reference/adaptive.md` flag rows for `--scope`, `--commit` and `--replace`.
- **Bundle guidance**: `adaptive-dev` `references/delegation.md` merge sentence drops the repeated `--scope`; its
  pinning test in `tests/integration/bundles/test_adaptive_dev_kernel.py` follows.
- **Other documents**: unaffected. No `docs/domain/` or operations document names boundary records or `snapshot`.
  `UC-advance-an-idea` and `CAP-DLV-adaptive-development` name `boundary snapshot` before dispatch and a new
  snapshot for a repair, never `--replace`; `ADR-adaptive-check-tiers` names a new snapshot for a repair. None states
  what a replace keeps.

## 3. Component & Interface Design

```python
def execute(
    self, root: Path, task: str, scope: list[str] | None = None, commit: bool | None = None,
    worktree: str | None = None, replace: bool = False,
) -> Result: ...
```

CLI: `boundary snapshot --task <id> [--scope <entry>...] [--commit|--no-commit] [--worktree <path>] [--replace]`.

## 5. Error Handling & Edge Cases

- No record and no `--scope` (with or without `--replace`): `ARGUMENT_INVALID`, exit `2` (the existing `normalize`
  refusal), no record written.
- Unparseable record with `--replace`: warning `ADAPTIVE_BOUNDARY_RECORD_INVALID`, exit `0` (`1` under `--strict`).
- Existing record without `--replace`: `ADAPTIVE_BOUNDARY_EXISTS`, exit `1`, unchanged. The existence check now runs
  before the worktree and scope are resolved (a replace needs the record first), so it also wins over an invalid
  `--scope` or an unavailable `--worktree` given for a recorded task; every one of those refusals writes nothing, so
  the order only changes which refusal is reported first.
- A restated `--worktree` keeps `dirty_at_assign`, whose digests then describe paths of the earlier worktree; to
  move a task to another worktree with a fresh dirty set, clear its record and snapshot it again.

## 6. Verification & Test Plan

- Regression test first (red): `packages/devkit-adaptive/tests/integration/features/boundary/test_snapshot.py`
  replace from the main worktree without restated flags keeps worktree, scope and commit (AC-01); then AC-02, AC-03 and
  AC-05 tests; existing tests prove AC-04.
- AC-06: `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_kernel.py` pins the new sentence.
- Commands: `just lint`, `just check`, `just test-affected`, `just test-e2e adaptive`, `devkit rules check`,
  `devkit sync --check`, `git diff --check`.
