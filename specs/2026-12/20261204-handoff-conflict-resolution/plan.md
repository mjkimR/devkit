---
id: PLAN-handoff-conflict-resolution
spec: SPEC-handoff-conflict-resolution
---

# Technical Plan: `SPEC-handoff-conflict-resolution` Settle handoff reference-rewrite conflicts at integration without a manual base merge

## 1. Constitution & Invariant Review

None. The command lives in the `proposals` feature of `devkit-spec`, whose declared feature dependencies already cover
`devkit_agt.features.worktree` and `devkit_docs.features.documents`; it uses only `devkit_docs.features.documents`
and `devkit_core.core.run_git`. The `delivery` CLI reaches it through the `devkit_spec.features.proposals` facade, so
no `public_modules` entry and no feature edge are added. Integration (`packages/devkit/`), `RULE-document-reference`
and `docs/decisions/` do not change. Output follows `ARCH-08-1-agent-output`.

## 2. Architecture Overview & Impact

- Target Area: capabilities/delivery/
- Target Docs Blueprint: `PROP-handoff-conflict-resolution-target` (Living Spec targets for this plan and reconcile.md)

| Component | Change |
| --- | --- |
| `features/proposals/models/conflicts.py` | New: `SettledPath`, `UnsettledPath`, `SettleResult` (`to_dict`) and the feature's advisories `MergeNotInProgressError` (`SPEC_MERGE_NOT_IN_PROGRESS`) and `ConflictsRemainNotice` (`SPEC_CONFLICTS_REMAIN`), kept in the feature like `SPEC_LIFECYCLE_INACTIVE` |
| `features/proposals/services/conflicts.py` | New: pure classifier: scan-set membership, the replacement map (`normalize`), side states and the decision |
| `features/proposals/usecases/conflicts.py` | New: `SettleConflictsUseCase` reads the merge state with Git, classifies and stages the winners |
| `features/proposals/__init__.py` | Export `SettleConflictsUseCase` |
| `features/delivery/cli/proposals.py` | `settle-conflicts` subcommand |
| `spec-integrate/references/recovery.md.jinja`, `spec-next/references/post-handoff.md` | Name the command |
| `CAP-DLV-proposal-handoff` | Rules 3-5 current; 4.3, 4.5-4.8 document the command |

## 3. Component & Interface Design

```text
settle-conflicts
  MERGE_HEAD absent ──> MergeNotInProgressError (exit 2)
  git ls-files -u -z ──> {path: {stage: (mode, sha)}}
  declared SPEC IDs  <── spec.md of HEAD and MERGE_HEAD trees (ls-tree + cat-file --batch, parse_document)
  per path: scan_reason() ─> conflict_reason() ─> side_state(task), side_state(base) ─> decide()
  winners: git checkout HEAD|MERGE_HEAD -- <paths>   deletions: git rm -q -f -- <paths>
  remaining = git ls-files -u
```

```python
class SettleConflictsUseCase(BaseUseCase):
    def execute(self, root: Path) -> SettleResult: ...

@dataclass(frozen=True)
class SettleResult:
    settled: list[SettledPath]      # path, kept ("base"|"task"), result ("content"|"deleted")
    unsettled: list[UnsettledPath]  # path, reason
    notices: list[AdvisoryError]    # ConflictsRemainNotice when unsettled
    @property
    def next_command(self) -> str | None: ...  # "uv run devkit rules fix" when nothing remains
```

Classifier (rules 3-4):

- Scan set (4.3): `.md` (else `not-markdown`), first component `docs` or `specs`, no component starting with `.`, not
  in a bundle whose `spec.md` is `status: completed` in either committed tree unless under its `feedback/`
  (else `outside-scan`); every stage a regular file (`100644`/`100755`, else `outside-scan`).
- Conflict type: no stage 1 is `no-base`; stage 1 not equal to the blob at the path in a merge base, or a present side
  stage not equal to its commit's blob at the path, or neither side present, is `conflict-type`.
- Side state: absent is `deleted`; mode or bytes equal to the base and identical is `same`; text that is not UTF-8 or
  whose frontmatter does not parse (base or side) is `unreadable`; equal under `normalize` is `id-only`; else
  `content`.
- `normalize(path, text, declared)`: references are the parsed document's `references` and `provenance` (body
  references when it declares no ID), the handoff's reference positions; the map sends `PROP-<slug>` to
  `SPEC-<slug>` when declared and maps every bracket reference to its (mapped) ID, so `devkit_docs`' `rewrite`
  writes `[ID]` as `` `ID` ``.
- Decision: both `id-only` keeps base; task `id-only` keeps base; base `id-only` keeps task; else `unreadable` when a
  stage was unreadable, otherwise `content`.

Output (`ARCH-08-1-agent-output`): `[SETTLED: <path> kept= result=]`, `[UNSETTLED: <path> reason=]`,
`[CONFLICTS: settled= unsettled=]`, `[NEXT_CMD: uv run devkit rules fix]`; JSON
`{"settled", "unsettled", "next_command", "notices"}`. Exit `0` none remains, `1` some remain (`SPEC_CONFLICTS_REMAIN`
notice, a negative result that `--strict` does not change), `2` refused.

## 4. Error Handling & Edge Cases

- No merge in progress: refuse before reading anything else; nothing changes.
- Git failures (`GitError`) pass through the CLI boundary as devkit's error.
- Paths are given to Git with `--literal-pathspecs`, so pathspec magic in a file name is never interpreted.
- Only paths in `git ls-files -u` are touched; a staged winner equals the side's committed blob (checked before
  staging), so the result is that side's commit exactly.
- Criss-cross merges: stage 1 is a virtual base no single merge base holds, so the path is `conflict-type`.

## 5. Design, Domain and Operations Impact

- Design: unaffected; `DESIGN-proposal-handoff` walks the handoff itself and no design document covers the base-merge
  recovery.
- Domain: unaffected; "ID-only" is defined in `CAP-DLV-proposal-handoff` rule 3.
- Operations: unaffected; the command runs in a task worktree, with no repository operation or CI change.

## 6. Verification & Test Plan

- `packages/devkit-spec/tests/unit/features/proposals/test_conflict_classifier.py`: `normalize`, side states, the
  decision and scan-set membership (AC-02, AC-03, AC-04).
- `packages/devkit-spec/tests/integration/features/proposals/test_settle_conflicts.py`: real Git fixtures in
  `tmp_path` built from the replay shapes (AC-01 to AC-06), through the use case and the CLI.
- `packages/devkit-spec/tests/integration/bundles/spec/test_post_handoff_guidance.py`: guidance text (AC-07).
- AC-08: replay of the four merges in a scratch clone under the ignored `scratch/` directory; result recorded in
  `reconcile.md` and the worker envelope.
- `uv run ruff check`, `uv run pyright packages/devkit-spec`, `uv run devkit rules check --ci --base 3eb34b346`,
  `just test-affected --base 3eb34b346`, `git diff --check`, `uv run devkit sync --check`.
