# Checks and landing

Beyond what must hold before landing, you decide what to check, when and who checks it. Match the effort to what a
mistake would cost.

## What must hold before landing

- The verification the project itself requires passes on the exact content you land, the task and batch checks its
  extensions declare for the changed paths included. List them with `uv run devkit adaptive plan --tier task --base <base>`
  and `--tier batch --base <base>`, and run each with the environment it prints. If it cannot pass, or the failure
  also exists on the base, land only when the user accepts that failure, and report it.
- Report the commit you checked, the commands, the outcomes and what stayed unverified. Never infer a combined pass
  from the passes of its parts.

## Checks you can use

- `uv run devkit adaptive plan --tier task --task <id>`: the checks declared for one recorded task's changes. `--paths <path>...` lists them
  without a record and prints no environment.
- `uv run devkit adaptive plan --tier batch --base <base>`: the checks, roles and document targets declared for a set of
  tasks that land together. `ADAPTIVE_PROJECT_CHECK_MISSING` means none of them is the project's complete verification.
- `uv run devkit adaptive plan --tier gate:<name> --paths <path>...`: a named gate, when a route or your judgment calls for it.
- `uv run devkit rules check <path>...`: the rules for changed documents.
- `uv run devkit adaptive boundary audit --task <id>`: edits outside a recorded scope.

Good defaults:

1. Run cheap checks on each result, and the complete verification once on the combined result.
2. When several writers contributed or the change is risky, have an independent `reviewer` read the combined diff.
3. Update the documents that describe what you kept, by `documents.md`.
4. After a repair, rerun what the repair could affect.
5. After landing, run the project's post-landing verification on the landed target.
6. When a change makes something mandatory, takes away an option or drops a result that people rely on, compare the
   combined result with the decision behind it by "Check a change" in
   `.devkit/managed/development/context/settled-decisions.md`.

## Failure and interruption

1. Stop or collect the running agents, and keep dirty and unmerged work until its result is kept or the user agrees to
   drop it.
2. Record what a later session needs in [current context](current-context.md). `uv run devkit adaptive boundary list` shows the recorded tasks.
