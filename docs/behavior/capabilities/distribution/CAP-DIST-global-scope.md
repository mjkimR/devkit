---
id: CAP-DIST-global-scope
title: "User-Global Installation Scope"
summary: "Installs standalone, global-eligible skills, subagents and documents once per home directory with --global, into each host's user asset directory, with the workspace receipt, transaction and ownership guarantees."
area: distribution
status: active
entrypoints:
  - packages/devkit-dist/src/devkit_dist/features/distribution/usecases/global_sync.py
  - packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/global_scope.py
  - packages/devkit-dist/src/devkit_dist/features/distribution/models/layout.py
  - packages/devkit-dist/src/devkit_dist/features/distribution/models/settings.py
  - packages/devkit-dist/src/devkit_dist/features/distribution/cli/selection.py
created_at: 2026-12-11
---

# [CAP-DIST-global-scope] User-Global Installation Scope

## 1. Summary

`--global` points `devkit sync`, `devkit add`, `devkit remove` and `devkit status` at one installation per home
directory instead of a workspace: personal skills and subagents a bundle marks as standalone reach every repository
through each host's user asset directory, with a receipt, pruning and recovery (`ADR-dist-global-scope-root`).

## 2. Scope & Boundary

- **In-Scope**: the `--global` interface; the global state directory and its layout; the global destinations;
  global selection and eligibility; the global advisory command form; the skill overlap and bundle downgrade
  notices.
- **Out-of-Scope**:
  - Workspace layout and ownership: `CAP-DIST-workspace-ownership`.
  - Lock, journal, replacement, pruning and recovery mechanics: `CAP-DIST-sync-and-transactions`.
  - Projection contents (variants, invocation settings, role contract rendering): `CAP-DIST-agent-projections`.
  - Asset kinds and manifest keys, `global_eligible` included: `CAP-DIST-manifest-spec`.
  - Host settings, credentials, permissions and user-level instruction files: never written.
  - Global overrides and a global form of `devkit config`: not provided.

## 3. Business Rules & Policies

1. **Global flag**: WHERE `--global` is given to `devkit sync`, `devkit add`, `devkit remove` or `devkit status`,
   devkit-dist MUST read and write the user-global installation instead of a workspace
   (`packages/devkit-dist/tests/integration/features/distribution/test_global_scope.py`).
2. **Global flag exclusivity**: IF `--global` is combined with `--workspace-root`, or `devkit sync --global` with
   `--locked`, THEN devkit-dist MUST exit with `ARGUMENT_INVALID` naming both flags and write nothing.
3. **Global state directory**: devkit-dist MUST keep the global `config.toml`, `installation.json`, `managed/` and
   `transient/` in `.config/devkit/` under the home directory, whatever `XDG_CONFIG_HOME` holds.
4. **Global transaction root**: WHILE operating at global scope, devkit-dist MUST use the home directory as the
   installation root, so receipt, journal and deployed-record paths are canonical paths relative to it.
5. **Global write boundary**: WHILE operating at global scope, devkit-dist MUST write only in the global state
   directory, in the asset entries of the destination table and in the per-host asset directories it creates for an
   agent in `agents` that receives an asset.
6. **No workspace steps at global scope**: WHILE operating at global scope, devkit-dist MUST NOT run the devkit-root,
   Git, Git policy, ignore or projection Git checks, or any post-sync or preview extension.
7. **Explicit global selection**: WHILE operating at global scope, devkit-dist MUST select only the bundles the global
   `config.toml` names (and deployed bundles whose package no longer loads, as a workspace keeps them) and MUST
   ignore `auto_select`.
8. **No constitution at global scope**: WHILE operating at global scope, devkit-dist MUST deploy no bundle
   constitution and no guidance block.
9. **Global eligibility**: IF a global selection would deploy an asset other than an eligible skill, an eligible
   subagent or an unseeded document, THEN devkit-dist MUST refuse the selection before any write, the installation
   lock and the state directory included, with `GLOBAL_ASSET_INELIGIBLE`, naming each `<bundle>:<asset>` with its reason, and leave the
   global `config.toml` unchanged. A skill or subagent is eligible when its manifest entry sets
   `global_eligible = true`, and a skill only when it also receives no generated context prerequisite.
10. **Global configuration tables**: IF the global `config.toml` holds a top-level key other than `schema`,
    `agents`, `[presets]`, `[bundles]` variables, `[subagents]` or `[presentation]`, THEN devkit-dist MUST refuse it
    with `CONFIG_INVALID`.
11. **Global ownership**: WHILE operating at global scope, devkit-dist MUST apply
    `CAP-DIST-workspace-ownership#foreign-files` and `CAP-DIST-workspace-ownership#user-modifications` to the global
    destinations and the global receipt.
12. **Global transactions**: WHILE operating at global scope, devkit-dist MUST lock, journal, replace, prune and
    recover as `CAP-DIST-sync-and-transactions#project-lock`, `CAP-DIST-sync-and-transactions#write-ahead-journal`,
    `CAP-DIST-sync-and-transactions#atomic-replacement`, `CAP-DIST-sync-and-transactions#directory-pruning` and
    `CAP-DIST-sync-and-transactions#recovery` state, with the lock and journal under the global `transient/`;
   `--check`, `--dry-run` and `status --global` write nothing, and a pending journal stops a global sync even when no
   global `config.toml` or receipt exists yet.
13. **Global symlink boundary**: IF any component of a managed path below the home directory is a symbolic link, THEN
    `devkit sync|add|remove --global` MUST stop with `WORKSPACE_UNSAFE` before any write, naming every such path, and
    leave the link in place. Every global command MUST stop with `WORKSPACE_UNSAFE` on a link at a component of the
    global state directory, its `transient/` or `managed/` directory, or its `config.toml`, receipt, lock, journal or
    deployed record. A link deeper under `managed/` on the path of a file the receipt, the selection or the deployed
    record names is a managed path: `devkit sync|add|remove --global` stop on it as above, `status --global` MUST
    report each managed file behind a link as `WORKSPACE_UNSAFE` under `errors` (exit `1`), and `status --global
    --bundles` does not check managed paths; a link under `managed/` on no such path is neither checked nor reported.
    `--recover` MUST also stop on a link at a journaled path.
14. **Global contract citation**: WHEN a subagent is projected at global scope, its `Role contract:` line MUST cite
    the absolute path of its managed contract in the global state directory, under the home directory as given with
    a leading `//` collapsed and no symbolic link resolved; IF the home directory is not an absolute path to a
    directory, THEN every global command MUST stop with `ARGUMENT_INVALID` targeting `HOME`.
15. **Global advisory commands**: WHEN devkit-dist names a devkit command in an advisory raised at global scope, the
    command MUST carry `--global` and use the bare `devkit` form, never `uv run devkit`, and an installation step it
    names MUST address the environment that runs `devkit`, never `uv sync`: a project environment is not the global
    installation's environment. Its home-relative `target_files` MUST read `~/<path>`, and the global configuration
    and receipt it names MUST be `~/.config/devkit/config.toml` and `~/.config/devkit/installation.json`; result
    fields (`files`, `actions`) keep paths relative to the home directory.
16. **Global skill overlap notice**: WHEN workspace `devkit sync` or `devkit status` runs and the global receipt
    exists and parses, devkit-dist MUST add one `GLOBAL_SKILL_OVERLAP` NOTICE naming each skill ID that the two
    receipts record in directories one host reads: `.claude/skills/<id>` with `~/.claude/skills/<id>`, and
    `.agents/skills/<id>` with `~/.agents/skills/<id>` or `~/.gemini/config/skills/<id>`, in skill ID order with one
    `[DETAIL]` per skill listing each pair
    (`packages/devkit-dist/tests/integration/features/distribution/test_global_overlap.py`).
17. **Overlap read failure**: IF the home directory cannot be determined, or the global receipt is absent, cannot be
    parsed or is unsafe to read (`RECEIPT_INVALID` or `WORKSPACE_UNSAFE`), THEN workspace `devkit sync` and `devkit status` MUST report nothing about it and keep
    their result; the overlap read checks no global file on disk.
18. **Global bundle downgrade notice**: WHEN a global sync replaces the files of a bundle whose global receipt records
    a higher `bundle_version` than the running environment provides, devkit-dist MUST add one
    `GLOBAL_BUNDLE_DOWNGRADE` NOTICE naming each bundle with both versions (one `[DETAIL]` each) and, last, the
    environment running `devkit`, and naming no command.
19. **Global status**: WHEN `devkit status --global` runs, devkit-dist MUST report the global installation with the
    fields the Interface table keeps and read no workspace.
20. **Global edited-file fix**: IF a global sync stops with `SYNC_CONFLICT` for an edited file, THEN its fix MUST
    offer only restoring or deleting the edited file and syncing again, and name no `devkit override` command.

## 4. Interfaces & Data Contracts

| Item | Contract |
| --- | --- |
| Commands | `devkit sync --global [--check \| --recover \| --dry-run] [--agent <name>]... [--no-agents] [--preset <bundle[:preset]>]... [--no-save]`; `devkit add --global [--dry-run] <bundle[:preset]>...`; `devkit remove --global [--dry-run] <bundle>...`; `devkit status --global [--bundles]` |
| Refused combinations | `--global` with `--workspace-root`; `sync --global --locked` (both `ARGUMENT_INVALID`) |
| State | `~/.config/devkit/`: `config.toml`, `installation.json`, `managed/<bundle>/`, `transient/` |
| Destinations | see the table below; `agents` in the global `config.toml` narrows the hosts as in a workspace |
| Errors | `ARGUMENT_INVALID`, `GLOBAL_ASSET_INELIGIBLE`, `CONFIG_INVALID`, `RECEIPT_INVALID` (the global receipt, fixed by moving it aside), and the workspace codes `SYNC_CONFLICT`, `WORKSPACE_UNSAFE`, `SELECTION_INVALID`, `BUNDLE_PACKAGE_INVALID`, `NOT_SYNCHRONIZED` (`sync --global --check`, `status --global`), `TRANSACTION_PENDING`, `RECOVERY_BLOCKED`, `LOCK_HELD` |
| Notices | `GLOBAL_SKILL_OVERLAP` (NOTICE, workspace `sync` and `status`), `GLOBAL_BUNDLE_DOWNGRADE` (NOTICE, global `sync`), and the workspace notices that apply (`ORPHAN_LEFT`, `ASSET_UNPROJECTED`, `MANAGED_FILE_STRAY`, `TOOL_VERSION_CHANGED`, `PRESENTATION_LANGUAGE_UNSUPPORTED`, and `BUNDLE_PACKAGE_INVALID` as a `WARNING` for an unselected bundle) |
| `status --global` result | The workspace `devkit status` object without `guidance_block`, `seeded`, `override_drift`, `host_hooks` and `opted_out`; `receipt`, `schema`, `selection`, `files`, `pending_journal`, `tool`, `errors` and `notices` are kept |

| Agent | Skills | Subagents |
| --- | --- | --- |
| `claude-code` | `~/.claude/skills/<asset-id>/` | `~/.claude/agents/<asset-id>.md` |
| `codex` | `~/.agents/skills/<asset-id>/` | `~/.codex/agents/<asset-id>.toml` |
| `antigravity` | `~/.gemini/config/skills/<asset-id>/` | `~/.gemini/config/agents/<asset-id>.md` |

A global sync with no global `config.toml`, no global receipt and no one-run selection does nothing. `devkit add
--global` creates the file with `schema` and the edited entries only. Flags and error fixes are listed in the
[distribution reference](../../../reference/development/reference/distribution.md#user-global-scope).
