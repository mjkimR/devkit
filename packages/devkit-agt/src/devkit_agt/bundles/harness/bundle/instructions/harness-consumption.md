---
name: harness-consumption
description: Read before running, configuring or troubleshooting rules, commit gates or delivery workflows, including their .devkit/config.toml tables and per-clone gate settings.
---

# Running the devkit harness

- The engines own `[rules]`, `[gates]`, `[workflow]` and `[worktree]` in
  `.devkit/config.toml`; `uv run devkit config template --print` lists their
  defaults.
- If a selected bundle deploys workflows (for example `development` from `devkit-development`),
  sync generates the `devkit-workflow` entry skill: follow it instead of
  inferring a work unit's stage yourself; it runs `devkit workflow next`. Without
  deployed workflows, that skill does not exist.
- Run `uv run devkit rules check` for the working tree, `--staged` for exactly
  what a commit would contain, and `uv run devkit rules explain <RULE-id>` for a
  rule's guide.
- The built-in `rules-check` gate runs the `--staged` evaluation on every commit;
  `enabled = false` in `[gates.settings.rules-check]` turns it off.
- For per-clone gate settings, run `git rev-parse --path-format=absolute --git-common-dir`
  to find the directory shared by all worktrees of the clone.
  In `<common-git-dir>/devkit.config`, uncomment the gate's table header and only the keys you change.

Done when `uv run devkit rules check --staged` exits `0` for the change you commit.
