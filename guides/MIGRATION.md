# devkit migration guide

Before changing dependencies, use the guide at the target revision. Compare `pyproject.toml`,
`uv.lock`, project settings and `.devkit/installation.json` with **every** applicable row.
`devkit --version` reports only `devkit-dist`. Other packages can have different versions.

| Change | Check this if the project has… |
| --- | --- |
| [Assignment reminders](#assignment-reminders) | Callers of `devkit context` |
| [Reserved context command](#reserved-context-command) | Third-party `context` commands or `context-reminder` bundles or handlers |
| [Shared documentation guides](#shared-documentation-guides) | Automatic or explicit docs selection |
| [0.4.0 Knowledge search](#knowledge-search) | Callers grouping Knowledge hits by path or document ID |
| [0.4.0 milestone membership](#milestone-membership) | Proposal placement, milestone references or proposal creation scripts |
| [0.4.0 essential skills](#essential-skill-names) | Essential skills, a custom moonshot role or a separate moonshot selection |
| [0.4.0 grouped document paths](#grouped-document-paths) | Documents under old paths, including package roots and archives |
| [0.3.0](#030-paired-development) | Standalone SDD or Adaptive packages, selections, overrides or receipts |
| [0.2.1](#021-response-style) | A `response-style` selection or deployment |
| [0.2.0 Git paths](#020-path-migration) | Git requirements or source entries with old subdirectories |
| [0.2.0 settings and tools](#020-settings-and-tools) | Legacy bundles, subagent overrides, MCP, old commands or a pytest `contract` marker |
| [0.1.2 run preset](#012-run-preset) | A `devkit:run` selection |

Use the [installation ground rules](INSTALL_GUIDE.md#ground-rules). Include the applicable steps in
one [upgrade plan](INSTALL_GUIDE.md#upgrade-an-existing-installation). For standalone development
packages, use the paired procedure in place of the ordinary upgrade. Complete removals that need the
old runtime before replacing it. Check document paths before the first sync with the new runtime.

## Assignment reminders

If using an earlier working-context build, preserve useful delegate findings in an authorized
handoff before upgrading. Retire stopped delegate bindings with that version while task evidence
is active. Existing delegate files stay private and cannot be opened or reassigned by the new CLI.
Keep their keys reserved. Host notes need no conversion. Version 1 requires `refresh --confirm`.

Sync matching development guidance. Stop sending child note instructions and remove `correct`
and `bind --replace` calls. Use the original Host thread. Remove explicit location, caller, role,
scope, previous caller and Host fields. Use `confirmed: true` instead of `authorized`.
Follow the [Host example](../docs/reference/development/reference/working-context.md#example).
Read `instruction` for a corrected summary and `brief` otherwise. Full detail retains both after a
correction. Follow `page.next` while `more_decisions` is true, and inspect clipped values or
`progress_hint` with `--detail`. Verify decisions and completion against original evidence before acting.

Before moving a repository, stop and drain note writes. Preserve and independently verify each
assignment, its contents and exact generation and revision in an authorized handoff. Retire only
that version while task evidence is active. The common Git directory and checkout root are absolute.
After a move, notes do not automatically reattach. Use the verified handoff, check the new paths and
live task, and follow [offline recovery](../docs/reference/development/reference/working-context.md#offline-recovery)
for stranded records. Never recreate paths or rewrite records to claim them.

If removing the optional compaction reminder, [check each checkout](../docs/reference/development/reference/host.md#remove-the-reminder-in-each-checkout).
After pulling a removal, a successful sync check alone cannot rule out a stale local hook.

## Reserved context command

Before upgrading, also check third-party entry points for `context-reminder` under both
`devkit.bundles` and `devkit.host.handlers`. The built-in bundle and its handler use that key even
when the reminder is unselected. With the old runtime, remove the conflicting selection after
preserving local customizations. Rename or remove the third-party registrations before upgrading.
For a rename, align the bundle ID, handler key, hook references, configuration and callers under a
free name, then reinstall the provider. Verify `uv run devkit status --bundles` and inspect the
[host registration](../docs/reference/development/reference/host.md#compaction-reminder)
after restoring the intended selections and syncing.

`devkit context` is a built-in and takes precedence over plugins. If your package registers
`context` under `[project.entry-points."devkit.commands"]`, rename that key to an unused name
such as `team-context`, keeping its target unchanged. Reinstall the package and
update callers to the chosen name. Verify with `uv run devkit <new-name> --help`.

## Shared documentation guides

Before running the upgraded CLI, check `[presets]` in `.devkit/config.toml`.
Replace `docs = ["docs-skeleton"]` or `docs = ["core", "docs-skeleton"]` with `docs = ["core"]`.
Keep automatic selection, explicit opt-outs and `all` unchanged. Replace `docs:docs-skeleton` in scripts
with `docs:core`. Core creates missing project-owned starters and maintains [six area READMEs](INSTALL_GUIDE.md#maintain-shared-guides).
Replace the retired `docs skeleton` command and its `--fix` and `--diff` options in automation with sync preview, sync and checks.

1. Back up existing guides and notes, including untracked files. Run `uv run devkit sync --dry-run`.
   An exact match to the installed body can be adopted. Edited or unknown content stops sync.
2. Compare each conflict with the same relative file under the installed guide directory.
   Locate that directory with the command below. Merge useful project details into a sibling
   `LOCAL.md`, preserving existing notes. Update links to moved sections. Move the conflicting
   README aside only after checking the backup. Inspect unsafe paths separately before proceeding.
3. [Review proposed starters](INSTALL_GUIDE.md#create-the-initial-project-documents) against existing topics.
   Check equivalents without a matching project chapter number or ID manually before applying sync.
4. Preview again and run `uv run devkit sync`. Verify with `uv run devkit sync --check` and
   `uv run devkit rules check`. Commit the generated guides, notes and updated links together.
   Follow the project's receipt policy. Remove an old `.devkit/docs-skeleton.json` after review.
   Sync leaves that unused file alone.

```bash
uv run --no-sync python -c "from importlib.resources import files; print(files('devkit_docs') / 'bundles/docs/bundle/guides')"
```

## 0.4.0

### Knowledge search

For `devkit docs search --kind knowledge`, group hits by `address`. Two entries such as
KN-animation#pivot and KN-animation#offset share a path and a parent `id`.
Check that both survive deduplication and open each address with `devkit docs show`.
Use `devkit docs list knowledge` for a file inventory. Default and mixed searches keep
their existing file keys. No source conversion is needed.

### Milestone membership

After [grouping document paths](#grouped-document-paths), migrate placement and references together.
Keep a restorable copy of the affected documents, including untracked changes.

1. Inventory each proposal's `milestone` value. Resolve each value, including aliases, against
   `work/roadmap/` and `_archive/work/roadmap/` in the global and registered package docs roots.
   Resolve missing or conflicting assignments before removing any placement data.
2. In the owning milestone's frontmatter, append the proposal anchor's exact ID to `proposals`,
   for example `proposals: [PROP-import, PROP-export]`. Keep existing entries. A proposal may appear
   once across all milestones, even across namespaces. Keep milestone aliases and `depends_on` intact.
3. Compare each assignment with the inventory, then remove the proposal's `milestone` field.
   Remove that field from historical specs too. Specs never become members. Preserve prior placement
   in Git and leave existing non-Markdown pickup evidence intact.
4. Outside milestone documents, replace concrete milestone IDs in Markdown metadata, prose, links
   and code examples with the facts readers need. Include archived documents and completed specs.
   Use `MS-<slug>` to illustrate the syntax. Keep literal change paths in `targets[].file` in
   `reconcile.md` and `target-docs.md`.
5. Remove `--milestone` and `-m` from `devkit spec proposal new` calls. After creating a proposal,
   edit the milestone's list to assign it. After syncing, run `uv run devkit rules check`.
   For each moved proposal, use `uv run devkit docs refs PROP-<slug> --direction in -n 0`
   with its actual ID and verify its entry in the intended milestone's `proposals` list.

### Essential skill names

The eight renamed skills in `essential:skills` use the `kit-` prefix. Keep your preset selection.
Update slash commands, Codex mentions and saved prompts for `kit-orchestrate`, `kit-moonshot`,
`kit-decision-brief`, `kit-code-sweep`, `kit-review-triage`, `kit-polish-skill`, `kit-retro` and
`kit-product-review`. For example, change `$orchestrate` to `$kit-orchestrate`.

Before upgrading, move any custom `.devkit/overrides/essential/skills/<old-name>/` and matching
`.devkit/overrides/.baseline/essential/skills/<old-name>/` to a fresh backup outside the project.
After upgrading, migrate any custom moonshot role or separate moonshot bundle as described below
before creating overrides. The create command also syncs the project.
For each saved skill, create a missing override with `uv run devkit override create essential:kit-<old-name>`.
Reapply only your changes, preserving the new frontmatter name and invocation examples.
Review them with `uv run devkit override diff essential:kit-<old-name>`.
Run `uv run devkit sync` for the project or `devkit sync --global` for a global installation.
Check that the host lists the prefixed skills. The old names have no aliases.

### Moonshot in essential

The `essential:skills` preset includes both `/kit-orchestrate` and `/kit-moonshot`. The default
`essential:subagents` preset supplies `moonshot-designer` and the shared guidance.

1. Before syncing, change any `[subagents.roles."essential:moonshot"]` key to
   `[subagents.roles."essential:moonshot-designer"]`. For older `docs:moonshot` keys use the same destination.
   Move a custom `subagents/moonshot.md` from the `docs` or `essential` override directory to
   `.devkit/overrides/essential/subagents/moonshot-designer.md` without overwriting an existing file.
   Update its `role` field to `moonshot-designer` and use that name in custom callers.
2. If you never selected the separate `moonshot` bundle, keep your presets and skip to step 4.
   Otherwise, save any customized skill files before removing the bundle.
   For a project override of `moonshot:moonshot`, move `.devkit/overrides/moonshot/skills/moonshot/`
   to a fresh backup outside `.devkit/overrides/` to avoid `OVERRIDE_ORPHANED`.
   Save its originals from `.devkit/overrides/.baseline/moonshot/skills/moonshot/` separately.
   Run `uv run devkit remove moonshot` to clear its installation record, then
   `uv run devkit add essential:skills` to select the shared preset. Keep the subagents preset for the designer.
   For a global installation, use `devkit remove --global moonshot` and
   `devkit add --global essential:subagents essential:skills` instead.
3. If you saved a project skill override, check `.devkit/overrides/essential/skills/kit-moonshot/`.
   If the directory is absent, run `uv run devkit override create essential:kit-moonshot`.
   Merge only your saved changes into the files there, preserving existing edits and the new baseline.
   In `SKILL.md` and `references/core.md`, use `moonshot-designer` for the subagent and use `/kit-moonshot` for the skill.
   Review `uv run devkit override diff essential:kit-moonshot` for the intended changes.
4. Run `uv run devkit sync` for a project or `devkit sync --global` for a global installation.
   If you restored an override, verify your edits in each configured host's `.agents/skills/kit-moonshot/`
   or `.claude/skills/kit-moonshot/` files.
   Check that the host offers `moonshot-designer` where subagents are supported and selected.
   The old agent name is retired. Restart the session to reload the roster.

### Grouped document paths

Use these steps only if the target revision uses grouped paths. Before its first sync or document
write, save a restorable copy of the affected roots and referring files, including untracked work.

1. Inventory files under `docs/` and each registered `docs/packages/<name>/` separately.
   Include each root's `_archive/`. Compare old and grouped paths.
   Sync leaves existing documents in place. A dependent write can stop at the first old file.
2. Map `roadmap/_archive/` and `work/roadmap/_archive/` to `_archive/work/roadmap/` first.
   For other files, replace only the prefixes below. Keep each root, archive prefix and remaining path, including support
   files and models.

   | Previous prefix | Destination |
   | --- | --- |
   | `steering/` | `reference/background/` |
   | `development/` | `reference/development/` |
   | `operations/` | `reference/operations/` |
   | `capabilities/` | `behavior/capabilities/` |
   | `usecases/` | `behavior/usecases/` |
   | `ux/` | `behavior/ux/` |
   | `architecture/` | `system/architecture/` |
   | `designs/` | `system/designs/` |
   | `domain/` | `system/domain/` |
   | `decisions/YYYY-MM/` | `direction/decisions/YYYY-MM/` |
   | `materials/` | `reference/materials/` |
   | `roadmap/` | `work/roadmap/` |
   | `proposals/` | `work/proposals/` |
   | `invariants/` | `direction/invariants/` |

   Old `steering/` held background. Reserve `direction/steering/` for values and goals.
3. If a destination exists or two sources map to one file, stop before moving either.
   Compare their contents and resolve the collision manually without overwriting files.
   Stop at symlinks. Create missing destination directories and move files individually in the
   filesystem, leaving the Git index unchanged. Preserve IDs, statuses and historical text.
   Repair relative links in both directions and update live path settings and entrypoints.
4. Repeat the inventory until no old files remain. Preview with `uv run devkit sync --dry-run`.
   After the upgrade route runs `uv run devkit sync`, run
   `uv run devkit sync --check`, `uv run devkit rules check` and `uv run devkit get-context docs`.
   Check background summaries from each package too. Run `uv run devkit docs resolve <ID>` on moved
   documents, including archived IDs, and verify their new paths before retrying any blocked write.

If verification fails, pause document writes. Compare the inventory with the saved copy. Restore affected
files and references from that copy before retrying, preserving any intervening edits.

## 0.3.0 paired development

`devkit-development` replaces `devkit-spec` and `devkit-adaptive`. If either package, a `spec` or
`adaptive-dev` selection, an override or a receipt entry remains,
follow [Move to paired development](install/paired-development.md)
for the isolated rehearsal, replacement, verification and recovery. Resolve explicit opt-outs before
adopting both workflows. Projects using neither can leave development uninstalled.

## 0.2.1 response-style

The catalog no longer provides `response-style`. The orchestration stance gives direct user replies a short
format preference. Host and project instructions govern the conversation language.

- If `[presets]` selects the bundle, run `uv run devkit remove response-style` before upgrading when possible.
  The same command works after upgrading.
- If you deleted the preset but `.devkit/installation.json` still records the deployment, check the provider.
  While it still loads, run `uv run devkit sync`. Removal would refuse an unselected bundle.
  If the provider is gone, the receipt keeps the selection and sync fails with `SELECTION_INVALID`.
  Run `uv run devkit remove response-style` to clear it.
- If the bundle is explicitly deselected or neither selected nor deployed, skip removal.

Keep the catalog package, other selections, `[presentation]` and user overrides. You can prune unused
`[bundles.response-style.variables]` settings. After the upgrade route syncs the project, run
`uv run devkit sync --check`. Inspect conflicts and any `ORPHAN_LEFT`, `OVERRIDE_RETAINED` or
`OVERRIDE_ORPHANED` warnings before reporting cleanup. Confirm that unchanged managed and projected skills,
the root pointer and the deployment record are gone.

## 0.2.0 settings and tools

### 0.2.0 path migration

Release 0.2.0 moved these packages in the repository, so a Git URL or `[tool.uv.sources]` entry written for an
earlier release names a `subdirectory` that no longer exists. Replace the old path with the new one before relocking. Keep the
distribution names. After relocking, check the new paths and target revision in `uv.lock`.

| Distribution | Old `subdirectory=` | New `subdirectory=` |
| --- | --- | --- |
| `devkit-agt` | `packages/devkit` | `packages/devkit-agt` |
| `devkit-advisory` | `packages/devkit-advisory` | `libs/devkit-advisory` |
| `devkit-cli` | `packages/devkit-cli` | `libs/devkit-cli` |
| `devkit-core` | `packages/devkit-core` | `libs/devkit-core` |
| `devkit-essential` | `packages/devkit-essential` | `bundles/devkit-essential` |
| `devkit-catalog` | `packages/devkit-catalog` | `bundles/devkit-catalog` |
| `devkit-starter` | `packages/devkit-starter` | `bundles/devkit-starter` |
| `devkit-dispatch` | `packages/devkit-dispatch` | `extensions/devkit-dispatch` |
| `devkit-viewer` | `packages/devkit-viewer` | `extensions/devkit-viewer` |

### Bundles and subagents

- Before upgrading `devkit-catalog`, remove a selected `maintenance` bundle with
  `uv run devkit remove maintenance`. For its replacement, `kit-code-sweep`, check for user-global
  skills that can shadow project skills before selecting `essential:skills`. See
  [Bundle Recommendations](install/bundle-recommendations.md) and `CAP-DIST-essential-bundle`.
- If `docs` supplied generic subagents, rename each generic `[subagents.roles."docs:<subagent>"]`
  to `[subagents.roles."essential:<subagent>"]` before sync. Old keys block sync. Move their overrides
  from `.devkit/overrides/docs/subagents/` to `.devkit/overrides/essential/subagents/` without
  overwriting existing files. Keep `doc-writer` in `docs`.
- After sync, check the selected presets with `uv run devkit status --bundles` and confirm that the
  enabled generic roles and their overrides load from `essential`.

### Retired MCP server

1. Before relocking, remove the `devkit-mcp` requirement and just the `mcp` extra from `devkit-agt`
   in `pyproject.toml`. For example, `devkit-agt[mcp]` becomes `devkit-agt`.
2. Remove `[mcp]` from `.devkit/config.toml` and `.devkit/config.local.toml`. The old table causes
   `CONFIG_INVALID` or, in local settings, `CONFIG_LOCAL_KEY_FORBIDDEN`.
3. Remove only the `devkit` server entry from `.mcp.json`, `.codex/config.toml` or
   `.agents/mcp_config.json`. Check that every other server remains and `uv run devkit config show`
   succeeds after the upgrade.

### Commands and configuration

Update scripts to list bundles with `uv run devkit status --bundles` and read host hook reports
with `uv run devkit status`. Use `uv run devkit sync --recover` only to roll back an interrupted sync.
Remove calls to the retired shared store and maintenance run record commands. Delete obsolete
`[shared]` and `[maintenance]` tables from `.devkit/config.toml` and any obsolete `[shared]` table from
`.devkit/config.local.toml`. Confirm that `CONFIG_TABLE_DEPRECATED` clears on the next status check.

### Pytest contract markers

`devkit-docs` installs the `devkit-contract` pytest plugin. If your project uses an unrelated
`@pytest.mark.contract`, add `-p no:devkit-contract` to pytest `addopts` and keep your own `contract`
registration in `markers`. For devkit rule IDs, invalid markers warn by default. Use `--contract-strict`
or `contract_strict = true` to fail collection. `filterwarnings = error` also turns warnings into errors.

After `uv sync --locked`, run `uv run pytest --collect-only` and check the affected modules.
Unresolved devkit IDs from managed tests run by `devkit rules test` in consumer projects need no action.
See the [plugin reference](../docs/reference/development/reference/docs.md#contract-marker-plugin)
for details. [External evidence sources](../docs/reference/development/reference/docs.md#configuration)
remain optional. The [diagnostic codes](../docs/reference/development/reference/docs.md#codes)
cover missing sources, invalid keys and failed commands.

## 0.1.2 run preset

If the project selected `devkit:run`, move just the `run` preset to `harness:run` before sync.
For example, replace `devkit = "run"` with `harness = "run"` under `[presets]` in `.devkit/config.toml`.
Preserve any other presets. If the project opted out of `harness` or uses only `devkit-dist`,
confirm whether to use `devkit-agt` and enable the harness before changing that choice.
Verify `harness:run` with `uv run devkit status --bundles` and check that sync clears `SELECTION_INVALID`.
