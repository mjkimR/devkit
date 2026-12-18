# Context loss and returning to direct

## After context loss

- Recover the original task objects from the conversation or handoff. Match each project, request and live work
  identity independently before resuming. Verify `devkit spec policy --task-context JSON` with all attributable
  evidence. If attribution is missing or ambiguous, stop and recover it before dispatch.

- Rebuild state from `devkit worktree status`, `devkit spec scope collect` and per-unit `devkit workflow next --unit <dir>`.
- Recover the batch start from the first parent of the earliest merge in this run; when unclear, use the selector's full fallback.

## Returning to direct

Stop starting workers, validate running ones' results and continue the remaining units one at a time.

## Resume a wave

1. Stop all writers. From the activity worktree root set `tasks` to the Unit's repository-relative `tasks.md`. Run `devkit spec wave check --unit <dir>` and inspect `git show "HEAD:$tasks"`. Recover release evidence from the committed journal.
2. Run this read-only script on stdin as `<python> - "$tasks"`, where `<python>` is the interpreter that runs `devkit` and imports `devkit_spec`: `uv run python` when the project runs `uv run devkit`, otherwise the interpreter on the first line of `command -v devkit`. It prints each green or red entry with its introducing commit, then the state of each declared wave at HEAD. On any failed Git command, unreadable snapshot, invalid entry or failed comparison, hold dispatch.

```python
import json
import re
import subprocess
import sys

from devkit_spec.base.errors import WaveGraphInvalidError
from devkit_spec.features.entrypoints.repositories.bundle import parse_wave_handoffs, task_prose

path = sys.argv[1]
pathspec = ":(literal)" + path


def git(*args):
    return subprocess.check_output(["git", *args]).decode("utf-8")


def snapshot(commit):
    try:
        text = git("show", f"{commit}:{path}")
    except (subprocess.CalledProcessError, UnicodeDecodeError):
        sys.exit(f"Hold: unreadable snapshot at {commit}")
    waves = {int(m[1]) for line in task_prose(text) if (m := re.fullmatch(r"## Wave ([0-9]+)", line.text.rstrip()))}
    try:
        return waves, parse_wave_handoffs(text, waves)
    except WaveGraphInvalidError as error:
        sys.exit(f"Hold: invalid entry ({error}) at {commit}")


head = git("rev-parse", "HEAD").strip()
waves, expected = snapshot(head)
history = git("log", "--first-parent", "--reverse", "--format=%H", head, "--", pathspec).splitlines()
prior = ()
released = []
state = {wave: "absent" for wave in sorted(waves)}
for index, commit in enumerate(history):
    headers = git("cat-file", "-p", commit).partition("\n\n")[0].splitlines()
    parent = next((s.removeprefix("parent ") for s in headers if s.startswith("parent ")), None)
    if parent and git("ls-tree", parent, "--", pathspec):
        _, before = snapshot(parent)
    elif index == 0:
        before = ()
    else:
        sys.exit(f"Hold: missing parent task file at {commit}")
    _, after = snapshot(commit)
    if before != prior or after[: len(before)] != before:
        sys.exit(f"Hold: journal changed at {commit}")
    for entry in after[len(before) :]:
        if entry.status in ("green", "red"):
            released.append({"commit": commit, "wave": entry.wave, "attempt": entry.attempt, "entry": entry.content})
            for later in state:
                if later > entry.wave and state[later] in ("green", "red"):
                    state[later] = "stale"
        state[entry.wave] = entry.status
    prior = after
if prior != expected:
    sys.exit("Hold: first-parent entries differ from HEAD")
for introduction in released:
    print(json.dumps(introduction))
print(json.dumps({"head": head, "waves": state}))
```

3. For every green or red entry at HEAD, read its starting HEAD into `start` and its unique introducing commit into `G`. Hold if its starting HEAD, observed base, task IDs or five handoff items are missing or ambiguous. Verify both ancestry relations before relying on the entry:

```sh
git merge-base --is-ancestor "$start" "$G" && git merge-base --is-ancestor "$G" HEAD
```

4. From each relied-on `G`, inspect each intervening first-parent commit and the net range. Compare deletions and additions (including both rename endpoints), index, unstaged changes and untracked paths against the admitted scopes and orchestrator-owned outputs:

```sh
git log --first-parent -m --name-status --no-renames "$G..HEAD"
git diff --no-renames "$G" HEAD
git diff --cached --no-renames
git diff --no-renames
git status --porcelain=v1 --untracked-files=all
```

5. Hold dependents for any interrupted writer, unexplained path, unaccounted return, unrun or failed exit, changed prerequisite, or prerequisite whose state is absent, held or stale. A later green or red clears only its own wave's hold. After an earlier green or red repair, recheck each stale wave against the repaired input and record a new green or red attempt in order. Repair in the earlier task's admitted boundary and retain every ordinal with scope-extension evidence. If it cannot fit, hold for Host disposition.
6. Before release, verify HEAD and index against the observed baseline, inspect shared tool outputs, and rerun the wave's check tier (step 5 of the wave procedure) on the combined tree, deduplicated in task order. Append the disposition under the [worker records procedure](../../spec/references/worker-records.md). Release dependents only from a verified, committed green or red handoff; a red handoff releases with its expected-failure list. Complete the final declared wave only on a current green.
