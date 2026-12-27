# Depth changes and close

Read when a task's depth must change, or Development must end without a merge.

## Raising the depth

- Raise it yourself under `[ROUTING_POLICY: depth_escalation=auto]`; under `ask`, confirm with the user first. Workers report the need as a problem instead.
- Before Development, change the classification only.
- `session` → `spec` during Development keeps the work: no close, new slug or new worktree.
  1. On `dev-<slug>`, run `devkit spec new <slug>`. Without that branch, first run `devkit worktree start dev-<slug> --no-worktree` in this checkout, which keeps the uncommitted work.
  2. Record the agreed intent and the work so far.
  3. Record the depth escalation reason in `spec.md` with the agreed intent and retained work; under `depth_escalation = ask`, also name the user's confirmation.
  4. Continue from the workflow's next stage.
- To `proposal` (the direction must be decided first): a close by depth escalation.

## Close

Only a party that can talk to the user closes; a worker records a problem instead.

| Close | When | Steps | Who decides |
| --- | --- | --- | --- |
| Depth escalation | A `session` or `spec` task needs its direction decided first | Add a draft proposal under a new slug, with what the attempt learned in its `materials/` | You (`depth_escalation = ask`: the user confirms) |
| Supersede | An accepted proposal's direction is wrong | Add a draft proposal under a new slug with `--supersedes PROP-<old>` and the attempt's material in `materials/`; delete the old accepted proposal and its legacy planned rules in the same commit | The user |
| Abandon | The accepted work is dropped | Write a rejection ADR and delete the accepted proposal and its legacy planned rules in the same commit | The user |

A close changes no capability or invariant document except legacy planned rules: a `[planned]` marker names no work, so `devkit docs refs` does not find them. For a supersede or abandon of an accepted proposal, or an abandon of a spec whose rules still carry its ID, delete each rule whose marker names the closed work, found with `rg -n '\[planned: (PROP|SPEC)-<slug>\]' docs/`.

1. After [feedback retirement](feedback-retirement.md) and the prerequisite disposition in [repository Backlog](backlog.md), commit the close directly to the base as Backlog work, with the Intent record of each answer the user gave for later cases, even without a PADR.
   Check `target-docs.md`, answers and the development branch. Carry any supporting ADR, promoting a supporting PADR and repairing citations as needed. Only the rejection ADR names the dropped proposal. A new draft returns to Backlog and starts only on an explicit task instruction.
2. Close the dev PR and remote branch (`gh pr close`, `git push <remote> --delete dev-<slug>`).
3. Once what the branch learned is copied out, run `devkit worktree finish dev-<slug> --discard` from the base checkout, the only allowed way to delete an unmerged activity branch.
