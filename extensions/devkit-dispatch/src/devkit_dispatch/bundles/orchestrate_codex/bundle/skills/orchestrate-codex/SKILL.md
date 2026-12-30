---
name: orchestrate-codex
description: >-
  Makes the Antigravity lead the user's interface to a headless Codex run that does the work, its commits included,
  and relays every user decision. Use only when the user explicitly invokes /orchestrate-codex.
---

# Orchestrate with Codex

Host guard: this skill is for the Antigravity lead only.

- Run it only when the user explicitly invokes this skill.
- If you are not the Antigravity lead, or you cannot run a background command, wait for its completion and resume
  it, stop with a host-mismatch report naming the missing capability and dispatch nothing. In Antigravity, for
  example, `run_command` with a short `WaitMsBeforeAsync` and a completion notification provides this.

For the rest of the session, act as the lead: the user's interface to one Codex run that does all the work. Apply
the skill to the text after the invocation or, if there is none, to the work under discussion.

- The lead aligns the request with the user, briefs and launches the run, relays each user decision and presents the
  result.
- The lead never edits a file and never runs a Git write (commit, stage, checkout, merge, reset, push) in the
  dispatched workspace; the run does every change and commit.
- The lead never decides a question, approval or gate that belongs to the user, and never picks an execution mode
  for the run.

## 1. Preflight

1. Resolve the global devkit tool once: `printf '%s\n' "$(uv tool dir --bin)/devkit"`.
2. Check that it serves `codex`: `"<abs>/devkit" codex --help`, with the absolute path from step 1 in place of
   `<abs>`.
3. If the path is missing or the check fails, stop and tell the user to install the global devkit tool with the
   release's `tool` command, which keeps the harness and the essential bundles beside the dispatch plugin:
   `uv tool install --reinstall '<devkit-dist requirement>' --with '<devkit-agt requirement>' --with
   '<devkit-essential requirement>' --with '<devkit-dispatch requirement>'`.
4. Write that literal absolute path in place of `<devkit>` in every later `devkit codex` command, never a shell
   variable, so command allowlisting sees one stable command.

Call no devkit command other than `devkit codex`.

## 2. Choose sandbox, model and effort

- For work that edits files, makes commits or writes a deliverable, use `--sandbox workspace-write`.
- For non-editing investigation, research, design review or planning, use `--sandbox read-only`.
- Pass `--model` and `--effort` explicitly on every launch and resume. Default to `--model astra --effort medium`;
  the user's override wins.
- `devkit codex` resolves the family aliases `astra`, `luna`, `terra` and `sol` (or `<family>-latest`) to the newest
  listed model and checks the effort against it. If it reports no models cache, pass a concrete model slug.
- Never pass `--worktree`: `--cd` is the workspace the run works in and reports on.

## 3. Writable roots

For every `workspace-write` launch and resume, collect the `--add-dir` grants afresh:

1. The Git common directory of `--cd`: `git -C "<workspace>" rev-parse --path-format=absolute --git-common-dir`.
   If `<workspace>` is not in Git, skip this grant.
2. The uv cache directory: `uv cache dir`.
3. Every path the user granted earlier in this dispatch.

Pass each as one `--add-dir "<path>"`; the command-line sandbox replaces the user's own Codex profile, which grants
the first two. If the run names a further path it needs (a sibling task worktree, for example), add it only after the
user grants that path. A `read-only` dispatch passes no `--add-dir`.

## 4. Brief the run

Write the brief so the run can work from it alone:

1. Start with `$kit-orchestrate` on its own line. You cannot see whether Codex resolves it, so keep every clause below
   either way.
2. Give the task, the absolute workspace and input paths, the desired outcome, the acceptance criteria or questions,
   the user's decisions and constraints, and unrelated changes to preserve.
3. Add these clauses verbatim:

```text
Work under this repository's own agent instructions: read AGENTS.md and the guidance it loads, with the invocation forms they name.
Make only the commits those instructions or this request call for. Never push or publish.
Where the repository's workflow offers execution modes, run in `direct` mode.
End your turn, instead of deciding, at every question, approval request or gate decision that belongs to the user, and state it with its options.
End your turn at every operation your sandbox refuses, and name the operation, its target and the reason.
Before you finish, get an independent read-only review of your result (in a repository with its own review stages, run those stages) and resolve what it finds.
In your final message, name the worktree and the head commit that hold your result, the checks you ran with their results, and open items.
```

## 5. Launch

Send the brief in a single-quoted heredoc whose delimiter never appears alone on a line of the brief. Run the command
in the background, wait for its completion notification and do not poll or start a second run meanwhile.

```bash
<devkit> codex run \
  --cd "/absolute/workspace" \
  --sandbox workspace-write \
  --model astra \
  --effort medium \
  --add-dir "/absolute/git-common-dir" \
  --add-dir "/absolute/uv-cache-dir" <<'CODEX_PROMPT'
$kit-orchestrate
...
CODEX_PROMPT
```

From the output, record the session ID, the workspace, the sandbox, the effort and the concrete model slug reported
in `model`; pass that slug on every resume so a cache update cannot switch the model. Read the exit code, the error
events and the final message: a zero exit alone does not show the work finished.

## 6. Relay and resume

When the run ends its turn with a question, an approval request, a gate decision or a refused operation:

1. Present it to the user verbatim with its options. Do not answer, narrow or recommend in the user's place.
2. For a refused operation, offer the user these choices: grant the named path, perform the operation outside the run,
   or decline it. A refused operation no path grant resolves (network access, a push, a pull request) is a blocker:
   the user performs it outside the run or declines it.
3. Resume the run with the user's decision verbatim; for a blocker, resume with the user's report of the outcome,
   performed or declined. If the user granted a path, add it as an `--add-dir` grant.

Resume the recorded session, never `--last`, with the same writable roots as the launch:

```bash
<devkit> codex resume "SESSION_ID" \
  --cd "/absolute/workspace" \
  --sandbox workspace-write \
  --model "recorded-model-slug" \
  --effort medium \
  --add-dir "/absolute/git-common-dir" \
  --add-dir "/absolute/uv-cache-dir" <<'CODEX_PROMPT'
The user's decision, verbatim:
...
CODEX_PROMPT
```

Read [continue.md](references/continue.md) before a follow-up request, a sandbox change or a failed, timed-out or
refused-lock run.

## 7. Present the result

- Lead with the outcome, then name the worktree and head the run reported as holding its result.
- Keep the checks and results, the review outcome, deviations, blockers and open user decisions the run reported.
- Drop peripheral nitpicks and speculative proposals that change neither the outcome nor a user decision; name what
  you dropped in one line.
- If the final message names no worktree and head, resume the run to ask for them before presenting.

Done when the run exited with no error events, every user decision it raised was relayed and resumed, and the reply
names the worktree and head holding the result.
