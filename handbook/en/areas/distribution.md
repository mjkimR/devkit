---
sources:
  CAP-DIST-agent-projections: 5f4ac8d05b8beba4da442e08da5e1f8b423eff80
  CAP-DIST-content-packages: 32123818e6153302168cdab83e4b7ecbce4cc1c0
  CAP-DIST-context-and-playbooks: 5aa9ba6ca64419d64a48e5fadec7ef58473a1aca
  CAP-DIST-essential-bundle: ff550d8e6e51e5669dfb64f347f1254a2933faff
  CAP-DIST-global-scope: 99148b80a4359540e2717da49699bd373152493c
  CAP-DIST-in-repo-bundles: 165950f278aa87d4cede01b8b7d8144f68f8c135
  CAP-DIST-manifest-spec: e1b9b3ec6902befe65f9768fa5cf7b0618deec67
  CAP-DIST-sync-and-transactions: 35839dbb52be9ee0c4bf288b46c7669f2cfbd5cd
  CAP-DIST-workspace-ownership: 0c6798099c9efc13c7177ad8e68175abec151dec
title: Distribution
---

# Distribution

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.2` at source commit `6e07a1b3a50a`, generated 2026-12-22. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Choose a workspace installation for a team's tools. Choose user-global scope for personal skills you want in every repository. Each installation has its own configuration and receipt.

## Select project bundles

Use the wheel URLs in the release inventory or the install command in the release notes. A package can keep its earlier version and download URL across releases. Choose `devkit-dist` for distribution or `devkit-agt` for the [harness](harness.md). The latter depends on `devkit-dist`, which provides the `devkit` executable. Run it in the project environment so it can discover installed content packages.

```sh
uv run devkit status --bundles
uv run devkit sync --dry-run
uv run devkit sync
uv run devkit add advisory:python
```

A bundle's `bundle.toml` groups assets into presets. For example, the last command adds the Python advisory guide and rule to the selection and synchronizes it. An auto-selected bundle follows its default preset until you make an explicit selection. `add` records the resolved preset name. Before uninstalling a package, run `uv run devkit remove <bundle>` for each deployed bundle it provides. Otherwise sync reports `SELECTION_INVALID` to protect deployed files.

## Choose where agents find assets

The `agents` setting controls native projections. For example, Codex reads project skills from `.agents/skills/` and subagents from `.codex/agents/`. The `essential:subagents` preset comes with docs, spec, adaptive and catalog installations. It supplies `role-worker`, `scout`, `reviewer`, `implementer` and `moonshot` plus the project's orchestration guidance. If you configured these roles under `docs`, rename keys such as `docs:scout` to `essential:scout` and move corresponding overrides from `.devkit/overrides/docs/subagents/` to `.devkit/overrides/essential/subagents/`.

To choose a collaboration pattern, open `.devkit/managed/essential/orchestration.md`. If the task already names a pattern, read just that file, even for sequential work. For example, independent verification uses `.devkit/managed/essential/orchestration/builder-verifier.md`. Give each worker only its assignment. Simple tasks that need no pattern can skip these files.

The default preset supplies this guidance. To add the optional skills alongside the subagents in a project, select `essential:all`.

For personal use, install `devkit-essential` in the environment that runs your global `devkit`. Preview the selection, then apply it.

```sh
devkit add --global --dry-run essential:skills
devkit add --global essential:skills
devkit status --global
```

This selects seven skills you invoke explicitly. Use `orchestrate` to coordinate work, `decision-brief` to compare options and [`code-sweep`](../journeys/run-a-maintenance-sweep.md) to find maintenance work. Use `review-triage` for code review findings, `polish-skill` to improve a skill, `retro` to reflect on a task and `product-review` to evaluate a product.

Global selection is explicit even for bundles that projects select automatically. It accepts eligible standalone skills and subagents, plus unseeded documents. State lives under `~/.config/devkit/`. Host trust, permissions and project guidance stay untouched. Avoid selecting the same skills in a project while a global copy can shadow them. A workspace `GLOBAL_SKILL_OVERLAP` notice identifies names shared by the two receipts.

## Share a reproducible installation

Commit `.devkit/config.toml`, the receipt `.devkit/installation.json`, overrides, the managed block in `AGENTS.md` and seeded project files. Keep `.devkit/managed/`, `.devkit/transient/` and personal preferences in `.devkit/config.local.toml` out of Git. Use `uv run devkit config show` to trace each effective setting to its file.

| Situation | Next action |
| --- | --- |
| Fresh clone, worktree or CI | Run `uv sync` and `uv run devkit sync --locked` to restore ignored copies. |
| `RECEIPT_STALE` | Review the package and preset changes before running ordinary sync and committing the result. |
| Checking readiness | Run `uv run devkit sync --check`. For diagnostics against the receipt, use `uv run devkit status`. |
| `TRANSACTION_PENDING` | Run `uv run devkit sync --recover`, then sync again. If recovery stops, inspect the conflicting edits. |
| `SYNC_CONFLICT` | Review the existing file and preserve your edits before restoring the managed copy. |

To customize an asset, run `uv run devkit override create <bundle>:<asset>`. Edit the copy in `.devkit/overrides/` and sync. On `OVERRIDE_DRIFT`, inspect `uv run devkit override diff <bundle>:<asset>`, merge the upstream changes you need and record the baseline with `uv run devkit override accept <bundle>:<asset>`. To keep a whole provider in the repository, see [Adopt and refresh bundle sources locally](../journeys/snapshot-bundle-sources.md).

## Load guidance for a task

Follow the context instructions in the root `AGENTS.md`. For example, `uv run devkit get-context docs` lists instruction headers and steering documents so you can open the relevant files. Repeat required context loads after losing context.

Find an occasional procedure with `uv run devkit playbook search "adopt existing documents"`. Read it with `uv run devkit playbook get <bundle>/<playbook>` and check `context.required`. To start it, name the playbook in your request or confirm the entry skill's offer.

## Sources

- [CAP-DIST-agent-projections](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/distribution/CAP-DIST-agent-projections.md)
- [CAP-DIST-content-packages](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/distribution/CAP-DIST-content-packages.md)
- [CAP-DIST-context-and-playbooks](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md)
- [CAP-DIST-essential-bundle](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/distribution/CAP-DIST-essential-bundle.md)
- [CAP-DIST-global-scope](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/distribution/CAP-DIST-global-scope.md)
- [CAP-DIST-in-repo-bundles](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/distribution/CAP-DIST-in-repo-bundles.md)
- [CAP-DIST-manifest-spec](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/distribution/CAP-DIST-manifest-spec.md)
- [CAP-DIST-sync-and-transactions](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md)
- [CAP-DIST-workspace-ownership](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/distribution/CAP-DIST-workspace-ownership.md)
