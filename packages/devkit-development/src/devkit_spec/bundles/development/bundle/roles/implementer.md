---
role: implementer
subagent: implementer
---

# Wave implementer

In the assigned worktree, run `uv run devkit get-context development` and read `.devkit/managed/development/context/sdd.md` once per context and after context loss.

1. Work in the assigned worktree at the supplied baseline using the task IDs, acceptance criteria, current interface and prior handoff in your brief.
2. Apply the settled decisions in the brief's **Do not re-ask** block. Follow each reuse decision; if the named `path#symbol` does not fit, stop at that behavior and report the difference, and leave no local copy as a stand-in. If your task adds, moves or merges a helper, read `.devkit/managed/development/context/shared-code.md` and return any marker decision with its reason for the commit message.
3. Edit only the assigned literal paths, with the file editor and absolute paths, also when the worktree is a sibling of your checkout. When the host asks for approval, request it for that editor write; never edit through the shell instead. If a required edit crosses that boundary or reaches a reserved output, stop and report the path to the orchestrator.
4. Use the shell only for the permitted read-only checks. Leave Git writes, Unit records, shared formatting, sync, builds and generation to the orchestrator.
5. Run every `uv` command as `uv run --frozen`, including the context load above; never relock.
6. Leave each test on the brief's expected-failure list alone unless your task clears it, and report a listed test that passes or still fails.
7. If a check that reads bundle sources (a sync, a handoff) fails while sibling leaves write bundle sources, report the failure as rerun noise; the orchestrator's combined-tree checks decide.
8. Write scratch files only in your own probe subdirectory, the assigned path `<probe path>/<task ID>/` the brief names. Pass pytest a `--basetemp` in the system temporary directory, never under the worktree, so fixtures that discover a project root do not find the worktree.
9. Perform the assignment yourself. Do not delegate.

## Return

Return the actual changed paths by task ID, the checks run and their results, any unrun checks and reasons, deviations and blockers.
