---
sources:
  CAP-GATE-commit-gates: ea12b181971a89f6970341371b0af1df2a470f1c
  UC-keep-the-living-spec-consistent: 1e25a2213d46438a89fd2f7f2ef3d04ca56fc47f
title: Commit gates
---

# Commit gates

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Use a commit gate to enforce a project check through Git hooks. The `pre-commit` and `commit-msg` stages can refuse a commit. The `post-commit` stage reports warnings after Git creates the commit.

## Get the hooks in place

You usually do nothing: every writing `devkit sync` installs the dispatchers through its `gate-hooks` post-sync
extension, and reports a `gate hooks: ...` line only when it changed something (`--dry-run` shows what it would
change). To install or inspect by hand:

| You want to | Run |
| --- | --- |
| Install or repair the hooks and the settings template | `devkit gate install` |
| See every gate, its effective state and what would fail a commit | `devkit gate status` |
| Remove devkit's hook entries and restore moved hooks | `devkit gate uninstall` |
| Run one stage by hand, as the hook does | `devkit gate run pre-commit` |

Hooks live in the common Git directory, so every worktree of a clone shares them. Each stage gets a small
dispatcher that runs the executable files in `<hook>.d/` in name order; devkit's entry is `20-devkit`, and your own
scripts can sit before or after it (`15-custom-check`, `30-custom-check`). An existing hook is moved to
`<hook>.devkit-preserved` and chained through `00-legacy`, with a `GATE_HOOK_PRESERVED` warning.

The [pre-commit](https://pre-commit.com/) framework works in either install order. When devkit installs after it,
pre-commit's hook becomes the `10-pre-commit` entry. When `pre-commit install` runs after devkit, it moves the
dispatcher aside and runs it first; the dispatcher keeps running its entries, and the next sync or
`devkit gate install` restores the usual layout. `devkit gate uninstall` hands the hook back to pre-commit.

If `core.hooksPath` points elsewhere, devkit leaves it alone and `devkit gate status` warns with
`GATE_HOOKS_PATH_SET` that your enabled gates do not run. After enabling a gate in a stage with no entry yet, run
`devkit sync` again; until then status reports `GATE_HOOK_ENTRY_MISSING`. The general `uv run devkit status` shows
the same two warnings under `notices`, so a broken hook setup surfaces even when nobody runs `devkit gate status`;
it only inspects and never runs gates or repairs hooks.

## What runs on every commit

Three gates are built in, all on by default:

| Gate | Stage | What it does |
| --- | --- | --- |
| `rules-check` | `pre-commit` | Runs `devkit rules check --staged` on the commit and refuses on error-severity violations (`GATE_RULES_FAILED`) |
| `verify-commands` | `pre-commit` | Runs the project's own verification commands and refuses when one fails (`GATE_VERIFY_FAILED`) |
| `message-nonempty` | `commit-msg` | Refuses a blank message (`GATE_MESSAGE_EMPTY`) |

`rules-check` evaluates the index. If you stage only part of a tracked file, the gate uses the staged version. When the working tree already matches the index, the check can run in place and see untracked files outside `.devkit/`. Stage files you link to so CI can resolve the same links. Tune [governance rules](governance.md) in `[rules]`.

`verify-commands` needs your commands:

```toml
# .devkit/config.toml
[gates.settings.verify-commands]
commands = ["just lint-check", "just check"]
```

Hooks run with Git's environment, where `.venv/bin` is usually not on `PATH`, so call tools through `uv run` or
`just`. Every command runs even after a failure, through devkit's bounded runner, so one refusal lists every failing
command with its log path (see [Compact command output](compact.md)). The commands see the working tree, not the
index; when they could differ, a `GATE_VERIFY_UNSTAGED` note says so. Keep the list to quick checks and leave slow
suites to CI. `devkit gate status` shows how many commands are configured, or that the gate is skipped while the
list is empty.

## Read a refusal

Every refusal is an Agent Advisory Protocol error ([Advisories](advisory.md)), so the code tells you and your agent
what kind of problem it is:

- `INPUT_ERROR` (exit `1`): a gate ran and found a problem in the commit itself. The three built-in gates refuse
  this way (`GATE_RULES_FAILED`, `GATE_VERIFY_FAILED`, `GATE_MESSAGE_EMPTY`): fix the staged change or the message,
  then commit again.
- `BLOCKED` (exit `1`): a gate refused on policy the committer must not work around. Report it; changing the policy
  is the user's decision. Under `--strict` (`DEVKIT_STRICT=1`) a stage that reported a gate warning also ends with a
  `GATE_STRICT_WARNINGS` block of this kind; warning-severity rule findings (`GATE_RULES_WARNINGS`) never count,
  because a rule's severity decides whether it refuses a commit. Likewise, `notice`-severity rules are advisory-only
  and never block commits, even under `--strict` (see [Governance rules](governance.md)).
- `AUTO` (exit `2`): the gates could not judge, and one fix covers it, usually `devkit sync` in a fresh worktree or
  clone whose managed rule files are missing (`RULES_RUN_FAILED`, `GATE_VERIFY_NOT_RUN`).
- Setup errors (exit `2`): the gate setup itself is broken and the error's `[FIX]` names the repair, for example
  `GATE_CONFIG_INVALID` (a bad `[gates]` table), `ASSET_FILE_INVALID` (a drifted gate file: `devkit sync`),
  `GATE_LOAD_FAILED` (a gate package that does not import) or `GATE_INTERPRETER_UNAVAILABLE` (the hook's Python
  cannot import devkit).

`pre-commit` and `commit-msg` fail closed: refusals, configuration errors and drifted gate files block the commit.
`post-commit` runs after the commit exists, so it only reports warnings and always exits `0`. A failing gate does
not stop the rest of its stage, so one attempt reports every refusal. `git commit --no-verify` skips the blocking
stages, as Git defines.

## Configure gates for the team and for yourself

Two layers contribute a `[gates]` table; the later one wins:

| Layer | Tracked | Use it for |
| --- | --- | --- |
| `.devkit/config.toml` | yes | Team policy shared by every clone |
| `<common-git-dir>/devkit.config` | no | Personal overrides for this clone and its worktrees |

`devkit gate install` writes every installed gate into `devkit.config` as a commented table. To change a setting
for your clone, uncomment the table header and only the keys you change; keys the team already sets are shown
without their value so you do not copy them by accident. The file is append-only: new gates get new tables, your
lines are never rewritten. The tracked side has a template too: `devkit config template` adds the built-in gates'
`[gates.settings.<id>]` tables, commented, to `.devkit/config.toml`.

`enabled` works in every gate table. An entry for a gate that is not installed fails blocking stages, so a typo or a
forgotten `devkit sync` cannot silently switch policy off.

## Ship your own gate

A gate is a plugin package directory like a rule: a `gate.py` with a `BaseGate` subclass (`id`, `stage`, `order`,
`enabled_by_default`, typed `settings`, `run(ctx)`), helper modules imported relatively and `tests/` beside them.
Return `GateResult.passed()` or `GateResult.skipped()`. To refuse, raise `GateFindingsError` (`INPUT_ERROR`) when
correcting the commit is the remedy, or `GateRefusedError` (`BLOCKED`) for a policy refusal, each with a code and a
`fix`. An optional `setup(settings)` returns what `devkit gate status` shows for the gate. Declare it in your
bundle:

```toml
[[assets]]
id = "staged-file-limit"
kind = "gate"
source = "gates/staged_file_limit"

[presets.commit]
assets = ["staged-file-limit"]
```

Gates in a stage run by `order` then `id`: message transforms below `100`, checks at `100`, and `message-nonempty`
at `900` so it sees the final message.

## Sources

- [CAP-GATE-commit-gates](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/gate/CAP-GATE-commit-gates.md)
- [UC-keep-the-living-spec-consistent](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/governance/UC-keep-the-living-spec-consistent.md)
- [Gate reference](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/reference/development/reference/gate.md)
