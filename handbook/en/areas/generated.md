---
sources:
  CAP-DIST-sync-and-transactions: e195a9f7167374fd324338950aa90af2dbe2df41
  CAP-GATE-commit-gates: ea12b181971a89f6970341371b0af1df2a470f1c
  CAP-GEN-tracked-artifacts: f82e24cb0c666c7a7a8fa27904b25ca53ce32b52
title: Generated Files
---

# Generated Files

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Git can merge the inputs to a generated file cleanly and still leave conflicts in the output. For a tracked lockfile such as `uv.lock` or the devkit receipt (`.devkit/installation.json`), use `devkit generated resolve` to rerun the generator when Git stops on a conflict. Use `devkit generated check` in CI to catch stale output after a clean merge.

## Register an artifact

An artifact is a set of paths owned by one command. Declare it in `.devkit/generated.toml`, a tracked file beside
`.devkit/config.toml`:

```toml
# .devkit/generated.toml
[artifacts.uv-lock]
paths = ["uv.lock"]
inputs = [
    "pyproject.toml",
    "libs/*/pyproject.toml",
    "packages/*/pyproject.toml",
    "bundles/*/pyproject.toml",
    "extensions/*/pyproject.toml",
    "tools/*/pyproject.toml",
]
command = "uv lock && uv sync"

[artifacts.devkit-receipt]
after = ["uv-lock"]
```

- `paths` are the files the command owns; `command` runs with `sh -c` from the project root, and `{devkit}` stands
  for the running devkit.
- `inputs` are the files the command reads. Leave it empty only if any conflict should block `resolve`.
- `updates` lists files the command rewrites without owning them, such as the managed block of `AGENTS.md`.
- `after` orders artifacts; `seed` picks which side of a conflict the command starts from (`ours` by default);
  `optional` skips an artifact with no tracked paths; `enabled = false` drops one.

devkit registers one built-in artifact, `devkit-receipt`, whose command is `{devkit} sync`. Because the receipt
records installed packages, a uv project orders it after its lockfile as above, so the environment is updated before
the receipt is regenerated. A project that tracks native projections adds them to the receipt's `updates`, not its
`paths`. `uv run devkit generated list` shows the registered artifacts, built-in ones included.

Commands must be deterministic: the same inputs give the same bytes. A command that writes timestamps or absolute
paths makes `check` report it as always stale.

## Settle a merge conflict

When Git stops with conflicts:

```bash
uv run devkit generated resolve --dry-run   # show the plan, change nothing
uv run devkit generated resolve             # seed, regenerate, stage
```

`resolve` classifies each unmerged path as owned by an artifact or not, seeds every owned conflict to its `seed`
side, runs the commands in order and stages the result. It never commits. Then:

- with no conflicts left it prints `[NEXT_CMD: git <operation> --continue]`;
- with conflicts it does not own left, it lists them in a `GENERATED_CONFLICTS_REMAIN` warning for you to resolve
  by hand;
- during a rebase each replayed commit may stop again, so run `resolve` at each stop.

It refuses before changing anything when a conflict it does not own is an *input* of an artifact in the plan, or a
file one of them `updates` (`GENERATED_INPUTS_CONFLICTED`): resolve and stage those files first, then rerun, so no
command reads conflict markers or stages a file with markers inside. The refusal's `[FIX]` gives the exact `git add`
and `resolve` commands. A failed command is `GENERATED_COMMAND_FAILED`; a command that changed files it did not declare is
`GENERATED_OUTPUT_UNDECLARED`, and its changes stay in the work tree for review. Either way nothing is staged and a
rerun starts over cleanly.

## Check and regenerate outside a merge

A clean textual merge is not a conflict, so `resolve` does not touch it, yet the file may still be inconsistent with
the merged inputs. Two commands cover that:

- `uv run devkit generated check [ID...]` checks the selected artifacts, or all by default, in a temporary detached worktree of `HEAD` or `--rev REV`. A change to owned `paths` triggers `GENERATED_STALE` and exit `1` with the exact repair command. Changes limited to `updates` do not. Commands need to work from a fresh clone. A writing sync in this worktree can update shared Git hooks.

- `uv run devkit generated regen [ID...]` reruns the commands in place (or only the selected artifacts and their
  downstream dependents when IDs are given) and stages nothing. It refuses with `GENERATED_UNMERGED` while the index
  has conflicts, whose `[FIX]` is `uv run devkit generated resolve`. After an integration that kept declared seed sides
  for known generated conflicts, synchronize the landed runtime first, regenerate and commit the named outputs, then
  run the final target checks.

## Limits and trust

- An artifact owns whole files. A file that is partly yours, like the root `AGENTS.md`, is never an artifact; its
  conflicts are resolved by hand and the owning command rewrites its part through `updates`.
- There is no merge driver: Git runs one per file before the tree is merged, so it cannot regenerate. A CI bot that
  merges the base into pull requests and runs `resolve` is left to each repository, and a hosting service's merge
  button runs no custom resolution.
- Commands come from the tracked `.devkit/generated.toml` and run with your privileges, like gate commands
  (`CAP-GATE-commit-gates`). A CI job that runs `resolve` or `check` on untrusted contributions takes the
  configuration from a trusted commit.

How the receipt itself is written and kept in step across clones is described in [Distribution](distribution.md)
and `CAP-DIST-sync-and-transactions`.

## Sources

- [CAP-DIST-sync-and-transactions](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-sync-and-transactions.md)
- [CAP-GATE-commit-gates](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/gate/CAP-GATE-commit-gates.md)
- [CAP-GEN-tracked-artifacts](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/generated/CAP-GEN-tracked-artifacts.md)
