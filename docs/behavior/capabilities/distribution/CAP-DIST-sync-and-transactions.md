---
id: CAP-DIST-sync-and-transactions
title: "Synchronization & Transactions"
summary: "Transactional deployment, canonical receipts and effective shared/local configuration, including project default and task approach inspection and subagent model policy."
area: distribution
status: active
entrypoints:
  - packages/devkit-dist/src/devkit_dist/features/distribution/usecases/sync.py
  - packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/
  - packages/devkit-dist/src/devkit_dist/features/project/services/presentation.py
  - packages/devkit-dist/src/devkit_dist/features/distribution/cli/configuration.py
  - packages/devkit-dist/src/devkit_dist/features/project/usecases/task_approach.py
created_at: 2026-10-17
usecases:
  - UC-snapshot-bundle-sources
---

# [CAP-DIST-sync-and-transactions] Synchronization and Transactions

Scope: all
Applies: global/intent/standalone-distribution

## 1. The Installation Receipt (`.devkit/installation.json`)

The receipt is the single record of the installed state, committed to Git, `schema = 1`:

```json
{
  "schema": 1,
  "packages": [
    {
      "package": "devkit-starter",
      "package_version": "0.1.0",
      "bundle": "starter",
      "bundle_version": "0.1.0"
    }
  ],
  "selection": {
    "agents": ["codex", "claude-code"],
    "presets": {
      "starter": ["daily"]
    }
  },
  "assets": [
    {
      "bundle": "starter",
      "id": "review-flow",
      "kind": "playbook",
      "paths": [
        ".devkit/managed/starter/playbooks/review.md"
      ]
    }
  ],
  "overrides": {
    "starter": {
      "development": {
        "kind": "instruction",
        "relative_path": "instructions/development.md",
        "baseline_upstream_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
        "override_sha256": "8f434346648f6b96df8932b12bc85d0d12e624c92ee24041b6179b0051280879"
      }
    }
  },
  "files": {
    ".devkit/managed/starter/bundle.toml": {
      "mode": 420,
      "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    }
  },
  "guidance_block": "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08",
  "seeded": [
    { "bundle": "starter", "id": "docs-skeleton", "path": "docs/README.md" }
  ],
  "tool": { "package": "devkit-dist", "version": "0.1.1" }
}
```

- `packages`: package and bundle names and versions of **selected** bundles only.
- `selection`: the effective agents and presets the last sync applied. It is an audit record, never read back as a
  selection input.
- `assets`: each deployed asset's workspace paths. A seeded asset has an empty `paths` and a `seeded` array of its
  targets.
- `files`: SHA-256 and mode (`0644` or `0755`) of every deployed file. Modes are compared by their execute bit only.
- `overrides`: tracked overrides per asset, with the digests defined in
  `CAP-DIST-workspace-ownership`. An override of an asset that is later
  not deployed (its bundle deselected, its preset narrowed) keeps its record while its files remain, so drift is still
  reported when the asset is selected again.
- `guidance_block`: the SHA-256 of the root `AGENTS.md` block (markers included, LF line endings); absent under
  `guidance_block = false`. `AGENTS.md` itself is never listed under `files`.
- `seeded`: for every selected seeded asset, the paths it seeds (bundle, asset id, path), sorted by path; present
  only while such an asset is selected, informational, never a selection input.
  Older receipts may include `baseline_sha256`. Readers validate and discard this field.
  Seed digests never authorize replacement. Shared guide writes use the sync journal and a
  path-bound marker independent of the receipt (`DESIGN-starter-origins`).

- `tool`: the distributor that wrote the receipt, `devkit-dist` (`ADR-package-ownership-and-release-version`). A different
  running tool alone is not a change: a sync with nothing else to do keeps the receipt byte for byte (so
  `sync --check` stays clean across teammates on different versions); the next sync that writes anything records the
  running tool with a `TOOL_VERSION_CHANGED` notice, which names the package on both sides when it changed (a receipt
  written by the single `devkit-agt` wheel of earlier releases: `devkit-agt 0.1.1 -> devkit-dist 0.1.1`). A mismatch
  never refuses anything, an older receipt stays readable (the schema version does not change), and the version pin
  lives in `uv.lock`. Each bundle's `packages` record names the wheel that ships it.

- `execution_environment`: no longer written; a receipt that carries it with `local` or `cloud` is read and the value
  ignored. It is the one key the strict reader tolerates beyond the current schema. The next writing sync rewrites
  such a receipt without the key even when nothing else changes; until that sync is committed, `sync --check` reports
  it and `sync --locked` raises `RECEIPT_STALE`, while `devkit status` reports nothing for it. Personal render evidence
  written before the upgrade is stale (`CONFIG_LOCAL_RENDER_STALE`) until the same plain sync. An `[execution]` table
  an earlier `sync --cloud` or `--local` saved in `.devkit/config.local.toml` is refused like any unknown local key
  until the owner deletes it.

Selected lifecycle hooks also record an optional `host_hooks` array, each entry containing `host`, qualified
`asset`, `event`, `handler`, `command`, `matcher` and integer `timeout`. These records own exact groups in shared host
configuration; the shared file is never claimed by `files`. See `CAP-HOST-lifecycle-observation`.

The receipt format (`devkit_dist.features.project.repositories.receipt`) and its writer belong to `devkit-dist`, as does the
`.devkit/config.toml` schema below.

The receipt holds no absolute paths or timestamps: its paths are relative to the installation root, the workspace
root or, at global scope, the home directory (`CAP-DIST-global-scope`). It is read with the strict reader of `devkit_dist.features.project.repositories.receipt`
(unknown keys other than the tolerated `execution_environment`, wrong types, non-canonical or escaping paths are
`RECEIPT_INVALID`) plus distribution ownership
rules: `files` may only name managed or projected destinations, and asset `paths` only those or the bundle's own
`.devkit/overrides/<bundle>/` files. At global scope the owned destinations are `.config/devkit/managed/` and the
user asset directories of `CAP-DIST-global-scope`, and there are no override paths.

## 2. Asset Selection Model

For how availability, requested selection, conceptual assets, projected paths and receipt evidence relate, read
`DOMAIN-bundle-selection-and-installation`. Selection and receipt
contracts remain in this capability.

Installing a package makes its bundle **available**. A bundle that declares `auto_select`
(`CAP-DIST-manifest-spec`) is also **selected** with its
`default_preset` from then on, whether the package was added directly or arrived as a runtime dependency of another
one, until `.devkit/config.toml` names it (other presets) or sets it to `false` (opted out). Every other bundle is
selected only by an entry in `config.toml`. `CAP-DIST-content-packages` §4 lists which built-in bundles are
auto-selected; the rationale is recorded in `ARCH-08-2-resource-taxonomy`.

### Project Configuration (`.devkit/config.toml`, `schema = 1`)

```toml
schema = 1
agents = ["codex", "claude-code"]

[presets]
starter = "daily"                       # one preset
advisory = ["core", "python"]           # union of several presets
team-backend = "all"                    # reserved preset: every asset
devkit = false                          # opt out of an auto-selected bundle
```

- **Top-level keys**: `schema`, `agents`, `presets`, `playbooks`, `rules`, `workflow`, `gates`, `worktree`,
  `integration`, `guidance_block`, `override_drift`, `bundles`, `tool`, `execution`, `presentation`, `subagents`, `development`,
  plus the deprecated `maintenance` and `shared` tables ([below](#deprecated-configuration-tables)); anything else is `CONFIG_INVALID`. The list is
  the same whether or not `devkit-agt` is installed, so a configuration reads the same in both installations and
  typos are still caught.
- **`schema`**: optional; `1` is the only version. `devkit add` writes it when it creates the file.
- **`agents`**: the projection targets. Absent, every supported agent (`antigravity`, `claude-code`, `codex`);
  `[]` (written by `devkit sync --no-agents`) turns projection off while managed copies stay.
- **`[presets]`**: the selection. A bundle with an entry is synchronized with the presets it names; an
  auto-selected bundle without one is synchronized with its `default_preset`; no other bundle is synchronized. The value is a preset name or a
  nonempty array of unique preset names (the union of their assets); `all` is reserved in every bundle. `false`
  opts an auto-selected bundle out, and is allowed for a bundle that is not installed (it then takes effect if the
  package arrives later). A bundle selected by an entry that no installed package provides is an error: install it
  or `devkit remove` it. So is a bundle the receipt records as deployed without an entry, once its package is no
  longer installed ([below](#unselected-and-auto-selected-bundles)).
- **`guidance_block`**: `false` stops `devkit sync` from managing the root `AGENTS.md` block (default `true`).
- **`override_drift`**: `"warn"` (default) or `"block"`; see
  `CAP-DIST-workspace-ownership`.
- **`[playbooks]`**: search defaults; see `CAP-DIST-context-and-playbooks`.
- **`[rules]`, `[workflow]`, `[gates]`, `[worktree]`, `[integration]`**: reserved names owned by `devkit_agt.features.rules`,
  `devkit_agt.features.workflow`, `devkit_agt.features.gate`, `devkit_agt.features.worktree` and `devkit_agt.features.integration` (`devkit-agt`); passed through
  untouched, never read by distribution.
- **`[tool.<name>]`**: the extension namespace, as in `pyproject.toml`. A tool built on devkit keeps its own policy
  there and reads it itself; devkit only checks that `<name>` matches `[a-z][a-z0-9_-]*` and the value is a table,
  so a mistyped devkit key elsewhere is still an error.

### Shared subagent model policy

`[subagents]` is owned by distribution and controls common subagent contracts only. It is forbidden in
`.devkit/config.local.toml` (`CONFIG_LOCAL_KEY_FORBIDDEN`). All template keys remain commented, so refreshing
configuration activates no policy. Source levels and built-in host mappings are in `CAP-DIST-agent-projections`.

```toml
[subagents]
default_level = "inherit"                # optional; absence allows each contract's level
[subagents.levels.maximal.codex]
model = "gpt-6.1-sol"                     # partial override; effort remains high
effort = "inherit"                       # explicitly omit effort instead
[subagents.roles."essential:scout"]
level = "compact"
```

The accepted keys are `default_level`, `levels`, `roles`. Selection precedence is role override, explicitly
configured project default, source `level`, then implicit inheritance. Explicit `inherit` removes lower-precedence
model/effort, including authored native fields. Without any neutral selection, explicit native source fields stay.
`default_level` accepts `inherit`, `minimal`, `compact`, `lean`, `standard`, `deep`, `maximal`; custom levels and the
removed name `light` are invalid.

`levels.<minimal|compact|lean|standard|deep|maximal>.<claude-code|codex|antigravity>` accepts `model` and `effort` strings only. Omission
retains each built-in field. String `inherit` resets that field to omission; empty strings and null-like values
are invalid. Model-only overrides retain the built-in effort unless explicitly reset. The built-in per-host
settings and the Antigravity fallback are in `CAP-DIST-agent-projections` §3.
Antigravity model accepts `flash`, `pro`, `inherit` only; Claude Code/Codex accept opaque nonempty native identifiers
without control characters. Their actual existence and account availability are runtime-owned.

| Host | Allowed effort values, in addition to field reset `inherit` |
| --- | --- |
| `claude-code` | `low`, `medium`, `high`, `xhigh`, `max` |
| `codex` | `none`, `low`, `medium`, `high`, `xhigh`, `max` |
| `antigravity` | none; omit or reset the field |

Exact Codex identifiers `gpt-6.1-sol` and `gpt-6-astra` reject `none`; `gpt-6-luna` accepts it. Do not infer
capabilities from custom IDs, prefixes or provider-dependent Claude aliases. Other compatibility checks belong
to the host. Extending the accepted effort token set requires documented support, a contract change and tests.

`roles` uses bundle-qualified asset keys with a table containing only `level`. Names absent from installed discovery are invalid, including when no role is selected. For a selected bundle, a missing/non-subagent asset or native variant is invalid, even outside the
selected preset. Installed unselected bundles retain dormant well-formed entries, including discovery load failures;
selected unusable packages retain their existing package error. common assets excluded by a
preset also remain dormant. Invalid mapping fields always fail, including unused hosts and levels.

**Policy preflight**: IF shared policy is invalid, THEN distribution MUST raise `CONFIG_INVALID` with an
`INPUT_ERROR` directive before projection or receipt writes.
`packages/devkit-dist/tests/integration/features/distribution/test_subagent_contracts.py`.
Resolved bytes feed existing receipt hashes; no separate model policy receipt schema exists. Dry-run uses the
same resolution as sync. Status reports desired subagent projection changes through existing `NOT_SYNCHRONIZED`
errors; `sync --check` remains the general synchronization gate. Repeated sync is idempotent, and returning to
inheritance removes stale owned model fields without changing foreign files or unrelated configuration.
After editing shared policy, run `uv run devkit sync`; use `uv run devkit sync --check` to check desired state.

### Commented Template

A selection command that creates `config.toml`, and `devkit config template` for an existing one, write commented
managed-scope and update-policy keys, the tables installed engines register for the reserved names and the
registered tables of installed tools, at their defaults:

```toml
schema = 1

## devkit project configuration, tracked by Git. A commented key shows its default: uncomment it to change it. ...

## Managed scope: what devkit sync deploys, and for which agents.
## [presets] selects bundles: <bundle> = "<preset>", an array of presets, or "all"; ...
# agents = ["antigravity", "claude-code", "codex"]  # array of agent names; agents that skills and subagents ...
# guidance_block = true  # boolean; devkit sync manages the DEVKIT block of the root AGENTS.md

## Update policy: how devkit sync takes upstream changes.
# override_drift = "warn"  # "warn" or "block"; upstream changed a file a project override replaces: ...

[presets]
development = "core"

## pre-commit gate, on by default: Check the staged tree against the project's rules (devkit rules check --staged).
# [gates.settings.rules-check]
#   enabled = true  # boolean; false turns the gate off

## pre-commit gate, on by default: Run the project's verification commands (format, lint, type check, tests) ...
# [gates.settings.verify-commands]
#   enabled = true  # boolean; false turns the gate off
#   commands = []  # array of strings; Shell commands run in order from the repository root; empty skips the gate

## commit-msg gate, on by default: Refuse a commit message that is blank (whitespace only above any scissors line).
# [gates.settings.message-nonempty]
#   enabled = true  # boolean; false turns the gate off

## Workflow approval gates: names come from workflow definitions; the gate below is an example.
# [workflow.approvals]
#   integration = "ask"  # ask | auto | off; approve integrating the change into the base

## Workflow stages: policies apply by stage id; unset stages use on.
# [workflow.stages]
#   collect-feedback = "on"  # on | off; set off to skip feedback collection

## Git worktree behavior.
# [worktree]
#   pull_request = "auto"  # "auto" | "required"; required refuses local integration
#   delete_branch = true   # boolean; delete the merged branch with git branch -d
#   merge = "no-ff"        # "no-ff" | "ff-only"; no-ff: a merge commit per task
#   setup = "uv sync"      # example; string; unset: no setup command
#   stale_after = "14d"    # "<N>d" | "<N>w"; idle plan-*/dev-* branches are reported

## [tool.spec]: the settings of devkit-development; devkit passes [tool.*] tables through unread.
# [tool.spec]
#   worktree = "auto"  # "auto" | "required"; direct mode only: whether a spec or proposal activity branch runs in a separate worktree; ...

## The work-scope registry of `devkit spec scope`.
# [tool.spec.scope]
#   namespace = "team"  # example; string of letters, ...; unset: a hash of the Git common directory
#   timeout = 10  # integer from 1 to 300; seconds one registry command may wait
```

- **Layout**: as in the gate settings template (`CAP-GATE-commit-gates`), prose is commented twice
  (`##`), keys and table headers once (`#`), so uncommenting a whole table yields valid TOML and leaves the prose a
  comment. A key unset by default shows an example marked `example;`; an array of tables (`[[...]]`) shows example
  values.
- **devkit's keys**: `agents` and `guidance_block` (managed scope, with a note on `[presets]`) and `override_drift`
  (update policy), at the defaults `read_config` applies. They go right after the file's last top-level key, because
  TOML reads a key below a table header as part of that table; a file without top-level keys gets them first. A
  commented `agents` lists the agents devkit supports now; leaving it unset also projects for those a later devkit
  adds.
- **Reserved tables**: a package registers a callable under the `devkit.config_tables` entry-point group, named
  after a reserved top-level table, returning `list[devkit_dist.features.project.services.config_template.TemplateTable]` with paths below that table. devkit
  renders them after the project's tables and before tool tables, in entry-point name order and without an intro
  line. `devkit-agt` registers `gates` (one `[gates.settings.<id>]` table per built-in gate at its defaults),
  `workflow` (`[workflow.approvals]` with the gate name `integration` at `ask`,
  `[workflow.stages]` with `collect-feedback` at `on`: representative names, not a fixed schema) and `worktree`
  (`pull_request = "auto"`, `delete_branch = true`, `merge = "no-ff"`, `stale_after = "14d"`, no setup command;
  `setup = "uv sync"` is marked as an example), so each template lives with the engine that applies it and a
  standalone `devkit-dist` template shows no harness table; the example above shows their order and text
  (`ADR-package-ownership-and-release-version`). Their behavior: `CAP-DLV-workflow-orchestration`,
  `CAP-WT-task-worktrees`.
- **Tool tables**: a package registers a callable under the `devkit.config_template` entry-point group, named after
  its `[tool.<name>]` table. Called with no argument, it returns `list[devkit_dist.features.project.services.config_template.TemplateTable]`
  ([Core Reference](../../../reference/development/reference/core.md#modules)); devkit renders the headers from the entry-point name, so a tool
  never writes outside its own table, and the template is the same for every project. The tables go at the end of
  the file in entry-point name order, after one intro line per tool naming its package.
- **Append-only**: a key whose name the file mentions (set, or in any comment) and a table whose header the file
  mentions (commented or not) or defines (dotted keys included) are left out, so no line is changed or removed and
  an uncommented line stays where the developer put it. Existing lines keep their bytes, line endings included; the
  added lines end in CRLF when every line ending of the file is CRLF, and in LF otherwise. A part deleted from the file is added again by the next
  `devkit config template`. A file that cannot be read or does not validate (`CONFIG_INVALID`) is never written.
- **Selection edits**: a new `agents` or `[presets]` entry goes right after the last key-value entry of its table,
  not after the comments that follow it, so a commented tool table never takes the entry as its own once
  uncommented. The edit follows the line-ending rule of **Append-only**.
- **Failures**: an extension that fails to load, raises (`SystemExit` included), is not named like a `[tool.<name>]`
  table (`devkit.config_template`) or a reserved table (`devkit.config_tables`), or returns anything but valid tables
  is left out with a `CONFIG_TEMPLATE_EXTENSION_FAILED` warning, as is a group whose entry points cannot be listed
  (one warning named `discovery`), and the command succeeds; when a selection command created the file, the warning joins the sync result's `notices`.
- **Result**: `devkit config template` prints `path`, `state` and `added`. `state` is `unchanged` exactly when the
  file's bytes stay the same, and otherwise `created` or `updated`; `added` names every key and table written, in
  file order, the commented ones included. A second run after a write reports `unchanged` with `added: []`.
- **Preview**: `devkit config template --print` writes nothing (no file, no `.devkit/`, no lock file) and adds
  `text`, the whole file a write would produce, to the output; `state` and `added` are those the write would report,
  and an invalid file is `CONFIG_INVALID` as for a write.
- `devkit sync` never adds to the template; after installing a tool, `devkit config template` adds its tables.

### Resolution Order

1. **CLI selection**: `--agent`, `--no-agents` and `--preset` on `devkit sync`, and `devkit add` / `devkit remove`,
   edit the matching entries of `config.toml` (preserving unrelated tables, comments and formatting), then
   synchronize. `--no-save` applies the flags to one run; `--dry-run` and `--check` never edit the file.
2. **`config.toml`**: the only persistent selection input. The receipt is not a resolution tier.
3. **Defaults**: every supported agent, the installed auto-selected bundles with their default preset, no other
   bundles, playbook search `limit=5`, `min_score=0.1`, `max_bytes=8192`.

### Selecting a Bundle

```bash
devkit add starter                # records the resolved default preset, e.g. starter = "daily"
devkit add advisory:python        # joins the named preset: advisory = ["core", "python"]
devkit add starter:review starter:release  # several presets at once
devkit remove starter             # deselects; unchanged deployed files are removed
```

- `devkit add` joins the named presets to those the bundle already deploys (its entry, or the default preset of an
  auto-selected bundle), existing presets first, and never drops one; without a preset it uses `default_preset`
  (`CAP-DIST-manifest-spec`), and a bundle without one needs an
  explicit preset. `devkit add` replaces a `false` entry.
- `devkit sync --preset <bundle>:<preset>` replaces the bundle's presets.
- `devkit remove` deletes the entry of a bundle that is not auto-selected and writes `false` for an auto-selected
  one. A bundle the receipt keeps deployed without an installed package gets neither: the sync drops it from the
  receipt, and a later install of the package selects it again like any new one.
- The **resolved** preset name is written, never a symbolic default, so an upstream change to `default_preset`
  does not change an explicit selection. An auto-selected bundle without an entry follows its current
  `default_preset`; `devkit add <bundle>` pins it.
- Selection commands render their edit under the project lock, from `config.toml` as it is then (so concurrent
  selection commands never lose an edit), check that the file can be rewritten (a regular file, not a symlink, in a
  writable directory), and plan from that selection in memory. The configuration edit commits through the same journal as outputs. Post-sync extensions see the committed selection.

### Unselected and Auto-Selected Bundles

Every `devkit sync` lists installed bundles that are not selected under `unselected` (bundle, package, available
presets, default preset, and `opted_out` when set to `false`). The `BUNDLE_UNSELECTED` notice announces only the
bundles neither selected nor opted out of that this clone has not been told about: a writing sync (not `--dry-run`
or `--check`) records the installed names in the Git-ignored `.devkit/transient/seen-bundles.json`, and a missing or
unreadable record only repeats the announcement. An opted-out bundle is never announced, and `sync --locked` never
announces one: it restores a committed selection, so what that selection leaves out was decided.

The `BUNDLE_AUTO_SELECTED` notice names the auto-selected bundles of packages other than the first-party
`devkit-dist` and `devkit-agt` (whose bundles are built in, `harness` included) that a sync
deploys with their `default_preset` while the previous receipt does not record them: a package that was just
installed, or one whose new release declares `auto_select`. Its `[FIX]` names `devkit remove <bundle>`, which opts
out. Since the receipt is Git-tracked, a clone that receives the updated receipt is not told again.

A package that cannot be loaded, or is not installed, cannot be read for `auto_select`. When the receipt records its
bundle as deployed and `config.toml` neither names it nor opts it out, it stays selected with its recorded presets:
`devkit sync` (and every command that synchronizes, except `devkit remove` of that bundle) fails with
`BUNDLE_PACKAGE_INVALID` (cannot be loaded) or `SELECTION_INVALID` (not installed), so neither a broken upgrade nor a partial environment
(`uv sync --package`, `--no-dev`, `--only-group`) removes committed files. Removal is explicit: `devkit remove
<bundle>`, before or after the package leaves the lock. A package that cannot be loaded and is not deployed is the
usual warning.

## 3. Transaction Safety Guarantees

The user-global installation applies these guarantees at its own root (`CAP-DIST-global-scope`).

For how a managed file becomes a directory or the reverse, read
`DESIGN-distribution-file-directory-replacement`; it explains implementation while this section
retains eligibility, safety and recovery authority.


Every mutating command follows these steps:

1. **Pre-flight**: computes the desired inventory, the seeded files whose targets are absent and the guidance
   block; checks ownership and collisions on disk before writing a byte
   (`CAP-DIST-workspace-ownership`). If shared area guides or the docs skeleton target a project with previous document
   files, pre-flight MUST refuse with `SYNC_CONFLICT` before writing, including for checks and dry runs.
   Name the old path and direct the owner to move files manually without overwriting.
   For the docs skeleton, pre-flight MUST omit a missing architecture seed from preview, check
   and apply when a regular Markdown file directly under the project’s `docs/system/architecture/`
   has the same chapter number in its filename or frontmatter ID. Match the full leading
   ARCH number sequence, distinguishing chapter 05 from 05-1 and 05-2. Ignore symlinks
   and package chapters for identity. Keep target safety checks and the configured receipt path.
   For equivalents without a recognizable identity, owners review the preview by topic.
   Prior receipt entries alone do not trigger refusal. The result
   lists every planned write under `actions` (`create`, `update` or `remove` per path, `seed` for a seeded file,
   `AGENTS.md` included, and `.devkit/config.toml` when a selection command creates or changes it; a dry run renders
   that edit and lists it without writing it).
2. **Project lock**: `fcntl.flock` on `.devkit/transient/lock` (`devkit_core.core.locks.file_lock`, POSIX only). Writers
   (`sync`, `sync --recover`, `add`, `remove`, `override create|accept|remove`) take it exclusively and fail at once when it is held (`LOCK_HELD`,
   `DEFER`). Readers (`get-context`, `playbook search`, `playbook get`, `status`, `status --bundles`, `override list|diff`, and `sync`, `add`
   and `remove` under `--dry-run` or `--check`, which write nothing) share it and wait
   up to ten seconds for a writer; in a project without `.devkit/` they take no lock, so reading never creates it. A
   reader that gets `EROFS`, `EACCES` or `EPERM` creating or opening the lock (a read-only review sandbox) reads
   without it; writers still fail.
3. **Write-ahead journal**: pending operations, base64 backups of the files they replace, the directories the
   writes will create and those a written file replaces are flushed to `.devkit/transient/sync-journal.json` before
   the disk changes. A file standing where a destination's directory must be (a project file `.claude/skills/review`
   when a skill `review` is deployed) is `WORKSPACE_UNSAFE` before any write, already in the pre-flight (`--dry-run`
   and `--check` included); its `[FIX]` moves that file out of the way. A managed or projected file the same sync
   deletes is no obstacle (an upstream asset whose file became a directory): deletions are journaled and applied
   before writes, and a rollback restores the file in place of the directory. The reverse holds too (an upstream
   asset whose directory became a file, `notes/SKILL.md` to `notes`): a managed or projected directory whose files
   the same sync all deletes is removed once they are, just before the file is written in its place, and a rollback
   restores its files in place of the file. Such a directory that holds anything else (a file devkit does not own or
   does not delete, a symlink) is `WORKSPACE_UNSAFE` in the pre-flight, whose `[FIX]` moves it out of the way.
4. **Atomic replacement**: each file is written with `devkit_core.core.files.atomic_write_bytes` (a temporary sibling,
   `fchmod`ed, `fsync`ed and moved into place with `os.replace`); directory entries are `fsync`ed, deletions' too.
5. **Directory pruning**: removing a managed or projected file removes the directories it leaves empty, up to its
   owned prefix (`.claude/skills/<id>/` goes, `.claude/skills/` stays). Seeded targets' directories are never
   pruned by a committed sync. A rolled-back transaction (a failed write, or `devkit sync --recover`) also removes the
   directories it created, seeded targets' included, once they are empty again; a directory that existed before
   it, or that holds anything else, stays.
6. **Recovery**: a later `sync` that finds the journal stops with `TRANSACTION_PENDING` (fix:
   `uv run devkit sync --recover`) and never rolls the journal back on its own.
   `devkit sync --recover` restores every recorded file whose content has not changed since, prints
   `[RECOVER: files=<n>]` (`{"recovered_files": <n>}` under `--format json`, `0` without a journal) and exits `0`;
   it writes nothing else, so the user runs `devkit sync` afterwards. Combined with any other selection or mode flag
   (`--agent`, `--no-agents`, `--preset`, `--no-save`, `--dry-run`, `--check`, `--locked`) it is `ARGUMENT_INVALID`
   (exit `2`). A later edit stops it with
   `RECOVERY_BLOCKED` (`HALT`), restoring nothing. The journal format is not versioned across devkit releases: a journal an earlier
   devkit wrote (without `directories`) is `RECOVERY_BLOCKED` too, and its `[FIX]` says to run `sync --recover` with
   the version that wrote it, or to roll back by hand (write back the `before` of each listed file that equals its
   base64 `before` or `after`, deleting the file when `before` is null; a file that equals neither was edited after
   the sync, so decide which content to keep), delete the journal and run `devkit sync`.

### Post-Sync Extensions

After the transaction committed (with the configuration a selection command saved) and the lock is released (never
on `--dry-run` or `--check`), `devkit sync` (and
`devkit override create|remove`, which synchronize) calls every callable registered under the `devkit.post_sync`
entry-point group, in sorted entry-point name order, as
`extension(root: Path, result: dict) -> list[str | AdvisoryError] | None`, where `result` is `SyncResult.to_dict()`.
Each returned string becomes a `POST_SYNC_NOTICE` (its `details` name the extension); each returned `AdvisoryError`
keeps its code and level, except that an `ERROR` is lowered to `WARNING`. Both join the result's `notices` (for
`override create|remove`, the change's `notices`). An `AdvisoryError` an extension raises is kept the same way, with an
`extension: <name>` detail; any other exception (`SystemExit` included), a return value of another type, or a group
whose entry points cannot be listed (named `discovery`) becomes a `POST_SYNC_EXTENSION_FAILED` warning; an extension can never fail or roll back the sync, because the files are already on disk.
This is how a package built on devkit reacts to a changed workspace without devkit knowing it; since the lock is
released, an extension may call devkit reads such as `get_context`. `devkit-agt` registers one,
`gate-hooks`, which installs shared Git hook dispatchers and active gate entries and keeps the commented gate settings template current
(`CAP-GATE-commit-gates`); a standalone `devkit-dist` installation installs no Git hooks.

On `--dry-run`, `devkit sync` instead calls the callables of the `devkit.post_sync_preview` group with the same
signature and the same notice handling; each reports what its post-sync extension would change and writes nothing.
`--check` runs no preview: it is the read-only CI gate, and its answer (and its exit code under `--strict`) must not
depend on this checkout's Git hooks.
`devkit-agt` registers `gate-hooks` there too (`gate hooks would change: ...`).

### Optional Project Status Checks

1. **Optional providers**: WHEN `devkit status` runs, distribution MUST discover installed `devkit.status_checks`
   entry points without importing a harness module directly. It MUST call each provider once with the resolved
   project root in `(name, value)` order, including projects without a receipt.
2. **Advisory contract**: A provider MUST perform read-only inspection and return a list or tuple of
   `devkit.advisory.AdvisoryError` values at `WARNING` or `NOTICE`. Distribution MUST append valid results to
   `notices` in provider-result order, retaining their codes, levels and actionable advisory fields.
3. **Failure isolation**: IF discovery, loading, execution (including `SystemExit`) or whole-result validation
   fails, THEN distribution MUST append `STATUS_CHECK_EXTENSION_FAILED` at `WARNING`, identifying the provider
   and directing a report to its package maintainer. It MUST retain core status and continue later providers.
   An invalid result contributes none of its values. `KeyboardInterrupt` propagates.
4. **CLI behavior**: Status MUST retain its single JSON object with `errors` and `notices`, with no stderr.
   Warnings MUST leave a successful status exit at `0`, or `1` under `--strict`; core status errors still exit `1`.
5. **Optional harness**: Without a provider, distribution MUST add no check notice. The harness contributes only
   existing Git gate hook warnings through its gate-owned provider (`CAP-GATE-commit-gates`). Native host hooks
   remain a separate report under `host_hooks`; status MUST NOT execute gates or repair hooks.

The normative provider signature is `check(root: Path) -> list[AdvisoryError] | tuple[AdvisoryError, ...]`.
Provider absence requires no installation. Checks are enforced by
`packages/devkit-dist/tests/integration/features/distribution/test_status_checks.py` and
`packages/devkit-agt/tests/integration/features/gate/test_project_status.py`; `just test-dist` checks harness isolation.

### Projection Git diagnostics

WHEN sync can complete its plan in a Git workspace, it MUST return `PROJECTION_NOT_IGNORED` for desired native
files that are untracked and lack effective ignore coverage, and `PROJECTION_TRACKED` for indexed native files
owned by the desired or previous installation. Git evaluates nested rules and negations. The same diagnostics
apply to dry-run, check and successful locked sync; conflict and stale-receipt refusals keep precedence.
Each warning MUST report its total and at most ten sorted targets, with the omitted count and exact-file repair
advice. Tracked-file advice uses literal pathspecs and shell quoting; it never executes the command. Ignore
patterns are root-anchored and escape wildcard characters. Normal success stays exit `0`; `--strict` promotes
warnings through ARCH-08-1-agent-output. No root ignore file or Git index is modified.
Non-Git workspaces skip this check. IF a Git inspection query fails, THEN sync MUST return
`PROJECTION_GIT_CHECK_FAILED` without aborting an otherwise successful sync.
Verified by `packages/devkit-dist/tests/integration/features/distribution/test_projection_git.py`.

### Engine Notice

Rule, gate and workflow assets are deployed and recorded like any other kind, but only `devkit-agt` runs them.
When the deployed assets of a sync (`--dry-run`, `--check` and `--locked` included) or of the receipt `devkit status`
reads include such kinds and no `devkit.commands` entry point named after their engine (`rules`, `gate`,
`workflow`) is installed, the result's `notices` carry one `HARNESS_ENGINE_MISSING` warning naming each bundle with
its kinds, whose `[FIX]` adds `devkit-agt` to the installation (`CAP-DIST-content-packages`). It changes no exit code
except under `--strict`, and the assets are deployed as before. Engine presence is read from entry point names only;
distribution never imports or locates an engine.

The result fields and every notice code are listed in the
[reference](../../../reference/development/reference/distribution.md#sync-output-and-notices); warnings and notices never fail a sync except under `--strict`.

### Locked Synchronization

The receipt, the root `AGENTS.md` block, shared area guides and seeded files are Git-tracked state that every clone shares; the managed
copies under `.devkit/managed/` (and native projections a repository ignores) are rebuilt per clone. `devkit sync
--locked` rebuilds only the latter: it plans a plain sync, and commits it only when the receipt it would write is the
committed one (the `tool` version aside, which it leaves as committed) and every planned action restores an ignored
copy to it: a `create` of a missing file the receipt records, an `update` of a recorded file still as this clone's
last sync left it (`.devkit/transient/deployed.json`), or a `remove` of such an unchanged file the receipt no longer
records. The last two are a clone whose committed receipt moved under it (a pull of another clone's sync). Since the
receipt is unchanged, each written file carries its canonical or validated personal SHA-256 and the recorded mode; a hand-edited copy is a
`SYNC_CONFLICT` as in a plain sync. A seeded file the receipt records but the project deleted is left missing (a plain
sync seeds it again unless an equivalent project chapter exists). Any other plan (a seed, the guidance block, `.devkit/.gitignore`, a new or changed
receipt) writes nothing and raises `ReceiptStaleError` (`RECEIPT_STALE`): an `INTERACTION` error with exit code `1`,
since updating committed files is the user's decision and an agent must not retry it away with a plain sync. Its
`[TARGET]` names the committed paths that would change, its `[DETAIL]` lines the planned writes, its `[FIX]` is
`uv run devkit sync` and its `[REPORT]` asks whether to run it and commit what it changes.

An unchanged receipt may also restore an absent whole host hook file from its `host_hooks` registrations. Existing
shared host files require a plain sync for any change; see `CAP-HOST-lifecycle-observation`.

Ignored local render-evidence edits are also permitted under the eligibility rules below; they do
not alter the committed receipt.

A fresh clone (`just init`), `devkit worktree start` and CI run it; whoever changes a bundle source, the lock or
the selection runs a plain `devkit sync` and commits what it changes. In CI, `devkit sync --locked` after the
environment is installed both restores the managed copies the later steps read and fails when a bundle source or
an upgraded package no longer matches the committed receipt. `sync --check` stays the read-only check for a
workspace that is already synchronized: when a sync is needed it exits `1` with a `NOT_SYNCHRONIZED` error (fix
`uv run devkit sync`), the last stderr block in text and under `errors` in JSON.

### Readiness Gate

`uv run devkit sync --check` exiting `0` is the one readiness criterion of a synchronized checkout: it compares the
workspace with the desired state, what a plain sync would write now. Exit `1` (`NOT_SYNCHRONIZED`) and exit `2` (a
refusal such as `SYNC_CONFLICT`, `WORKSPACE_UNSAFE`, `TRANSACTION_PENDING` or `SELECTION_INVALID`) both mean not ready.
Completion criteria, guides and bundle instructions name this check alone (`SPEC-single-sync-readiness-gate`).

`devkit status` is a read-only diagnostic report of the installed state against the receipt, what the last sync wrote;
it lists every installed-state problem at once and reports installed facts (selection, file states, tool version,
host hooks), but it is not a readiness gate. Of desired-state changes it reports only subagent projection
changes (as `NOT_SYNCHRONIZED`); it misses a preset or `guidance_block` change without a sync, an
installed-package content change without a sync, a removed guidance block, a missing receipt and a receipt carrying the
retired `execution_environment` key. Every problem that fails
`status` also fails `sync --check`. A new problem class is therefore detected by the sync planner; reporting it in
`status` is optional. `devkit.status_checks` warnings are not part of readiness.

`devkit status --bundles` prints the bundle listing instead of the status report: one JSON object with `installed`
(installed bundles with their metadata, presets and selection state), `synchronized_assets`, `seeded`, `overrides`
and `notices`. It exits `0`, or `1` under `--strict` when a package the project does not deploy fails to load
(`BUNDLE_PACKAGE_INVALID` under `notices`). Hints that send the caller to the installed bundles name this command.

A clone is restored in this order: `uv sync`, `uv run devkit sync --locked`, then `uv run devkit sync --check`.

### Bundle template inputs

`bundles` is an additional accepted top-level configuration key. Each `[bundles.<bundle>.variables]` table supplies
only that bundle's declared inputs; bundle names use the bundle slug grammar and variable names use identifiers.
Values are strings, booleans or integers. Each bundle table accepts only `variables`. Shape/type errors are
`CONFIG_INVALID`; undeclared inputs, declaration-type mismatches and missing required inputs are `CONFIG_INVALID`
when planning a selected bundle. Unselected bundle settings remain stored without requiring installation or selection.

The synthetic `style` fixture declares a string variable named `language`.

```toml
[bundles.style.variables]
language = "ko"
```

Shared project values override manifest defaults and determine canonical inventory and receipt hashes. Eligible checkout-local values override shared values only for personal rendering, as described below. Changes to shared output hashes still require an ordinary sync.

Template overrides retain their `.md.jinja` source paths and raw-source digests; consumers read only the rendered
managed `.md` (`CAP-DIST-workspace-ownership` §3). A template error aborts before transaction writes; override
commands restore their preliminary writes when planning fails.


### Checkout-local configuration

`.devkit/config.local.toml` is an optional, ignored, regular TOML file. It accepts optional `schema = 1`,
`[presentation] language`, the existing `[playbooks]` search settings, scalar
`[bundles.<bundle>.variables]` inputs and the deprecated `[shared]` table
([below](#deprecated-configuration-tables)). Shared configuration also accepts `presentation`. The local file is not
a secret store.

Core `read_effective_config(root)` returns values and leaf-key source paths. Tables merge recursively; scalars and
arrays replace whole values without type coercion. Array replacement is a merge primitive, not permission to use
arrays in local fields. Every present local input is validated, including settings the immediate reader does not
use. Unknown local keys, including governance, selection and command settings, fail with
`CONFIG_LOCAL_KEY_FORBIDDEN` (exit 2). Invalid TOML, schema, types, symlinks and nonregular files fail with
`CONFIG_INVALID` (exit 2) naming the source. Unknown bundle variables are checked when that bundle is selected.
`read_project_config(root)` remains explicitly shared-only for policy and snapshots.

`devkit config show` prints one JSON object with `configuration`, per-key `sources`, `presentation_language` and
`notices` under the project read lock. The language metadata contains `requested`, `resolved`, `source` and
`fallback`; explicit bundle inputs and their leaf sources remain in the configuration/source maps. Missing local files
use shared/default values.

`--no-save` suppresses shared selection persistence. Locked sync permits eligible personal output only while
canonical receipt and tracked outputs remain fixed; otherwise `RECEIPT_STALE` writes nothing. Shared configuration
writers never edit local preferences. Shared/local input snapshots are rechecked before writes; concurrent changes
raise `CONFIG_LOCAL_CHANGED` (exit 1, rerun). Journal failures restore the prior output.

### Personal rendering and evidence

Sync builds canonical inventory from shared variables and shared presentation defaults, then compares a second
inventory using effective variables and effective presentation defaults. Per-key shared/local selection happens
before consumer inheritance (Presentation language below). A manifest's
`default_from` does not make otherwise forbidden outputs eligible.
Only bytes of assets with kind `skill`, `instruction`, `subagent` or `playbook` may differ, at ignored untracked
destinations. Asset selection, paths, modes, manifests, constitutions, executable asset kinds, hooks, guidance and
seeds remain canonical. A forbidden difference is `CONFIG_LOCAL_RENDER_FORBIDDEN` (exit 2), before any write.
Existing template-kind validation can reject an executable template earlier during bundle loading.

`.devkit/transient/local-render.json` records only differing file signatures, bound to the canonical receipt digest
and a digest of effective bundle variables and presentation preferences. The deployed ledger records actual output and personal destination provenance, so loss of render evidence cannot bypass ownership checks during restoration. Unknown provenance falls back conservatively to deployed signatures differing from canonical records. Context and status use a validated runtime
receipt view; core receipt loading, rule/workflow/gate engines and snapshot checks retain canonical authority.
Missing or stale evidence or changed variables/presentation preferences raise `CONFIG_LOCAL_RENDER_STALE` (exit 1; `devkit sync --locked`, a plain sync only when it reports `RECEIPT_STALE`). Missing outputs
use normal sync repair and hand edits retain conflict checks. Removing preferences restores canonical bytes and
removes obsolete local evidence. For the synthetic `style` fixture, a personal setting is
`[bundles.style.variables] language = "ko"`.

### Presentation language

Shared and allowed local `[presentation] language` accepts a string. Exact lowercase `auto`, `en` and `ko` are
supported; omission selects `auto`. Another string resolves to `en` with the original requested value, selected
source and `fallback=true` retained. The fallback is never silent: `devkit sync`, `devkit status` and
`devkit config show` return a `PRESENTATION_LANGUAGE_UNSUPPORTED` warning under `notices` for each configuration
file whose value fell back (the effective and the shared-only value are both checked), naming the file and the value,
with a `[FIX]` that names the accepted values `auto`, `en` and `ko` and the file to edit. The warning changes no exit
code except under `--strict`. Wrong types, malformed tables or files retain `CONFIG_INVALID`.
No locale aliases, OS/environment detection or conversation-language inference is performed. The preference grants
no execution authority. Core `resolve_language(root, effective=True)` uses only the explicit workspace; shared-only
resolution uses the same validated resolver with local input excluded. `read_effective_config(root, local=False)`
is the canonical shared-only variant. Worktrees copy the local file and then diverge independently.

For devkit-owned approval text, `auto` selects English. Values `ko` and `en` select static domain-owned copy.
Only a string variable declaring `default_from = "presentation.language"` inherits the resolved preference,
including `auto` or the English fallback for unsupported strings. Explicit bundle-variable values, including
`auto` and free text, MUST override inherited presentation defaults regardless of which layer supplied them.
Per-key shared/local selection happens first. In the synthetic `style` fixture a shared explicit
`[bundles.style.variables] language = "auto"` wins over a local `[presentation] language = "ko"`.
Templates still receive only `vars`. See `CAP-DLV-proposal-planning` for approval boundaries.

### Deprecated configuration tables

`[maintenance]` and `[shared]` configured features devkit no longer ships (`ADR-prune-dist-cli-surface`). A leftover
`[maintenance]` or `[shared]` table in `.devkit/config.toml`, or `[shared]` in `.devkit/config.local.toml`, of any
shape is accepted and never read: no reader sees it, it is absent from the effective configuration and its
`sources`, and it changes no exit code. `devkit config show`, `devkit status` (and `status --bundles`) and
`devkit sync` each report one `CONFIG_TABLE_DEPRECATED` notice per present table per file, `.devkit/config.toml`
first and each file's tables in the order `maintenance`, `shared`, right after the command's
presentation-language notices (in `status --bundles`, after its unusable-package notices), naming the table and
targeting the file; its fix is to remove the table. devkit never rewrites the file. A
`[maintenance]` table in `.devkit/config.local.toml` stays `CONFIG_LOCAL_KEY_FORBIDDEN`. Neither table appears in the
commented template or the template addition, and no `devkit.config_tables` entry point is looked up for them.


## Paired development assets

1. **Explicit pairing**: The `development` bundle MUST require explicit selection. Both `core` and `all` deploy
   both approaches. No preset selects only one.
2. **Upgrade preview**: Before live changes, the maintainer MUST rehearse dependency, preset, override, managed
   and projected path changes on an isolated copy and verify restoration of inputs and outputs.
3. **Legacy selection conflicts**: If an opt-out, ambiguous override, drift, mixed release or path conflict
   remains unresolved, adoption MUST stop before live writes with the conflicting choices and recovery options.
4. **Workflow binding preservation**: A missing, changed or shadowed stage contract MUST stop adoption until an
   explicit mapping preserves the intended generic subagent, contract and skill under workflow validation.
5. **Development removal**: On deselection, sync MUST withdraw receipt ownership of both sets together and
   remove unchanged owned paths while preserving work under `CAP-DIST-workspace-ownership`.
6. **Edited projection recovery**: If `ORPHAN_LEFT` identifies a surviving edited host entry, removal MUST
   report the path and require manual reconciliation and host discovery verification before claiming absence.

The [adoption guide](../../../../guides/install/paired-development.md) describes the separate package and sync
transactions. Consumer evidence lives in `packages/devkit-development/tests/e2e/package/test_adoption.py`.

## Shared development approach

`[development] approach = "sdd" | "adaptive-dev"` is shared project policy owned by devkit-dist's project feature.
The project value is the default at ordinary task intake. The absent table/key resolves to `sdd`. Selecting packages/assets or invoking skills does not change it.
`devkit config show` reports `configuration.development.approach` and `sources["development.approach"]`, whose source
is `default` or `.devkit/config.toml`. No environment override exists; local configuration rejects the table with
`CONFIG_LOCAL_KEY_FORBIDDEN`.

IF the development table has an unknown key, wrong shape, type or value, THEN policy-dependent operations MUST
refuse with `DEVELOPMENT_CONFIG_INVALID` (exit 2) before writing; its fix is
`Use [development] approach = "sdd" or "adaptive-dev" in .devkit/config.toml`. A committed snapshot is parsed the same
way, and a value outside the two gets no compatibility reading (`ADR-adaptive-development-and-research`). The commented
config template shows its default.
`packages/devkit-dist/tests/integration/features/project/test_development.py` and the dist-only suite enforce this.

Libraries import `DevelopmentApproach`, `read_development_approach(root)` and `development_approach(config)` from
`devkit_dist.features.project`; the pure parsed-config form supports committed snapshots without another reader.
Document namespaces and document operations retain their own configuration contracts.

## Task approach resolution

A task covers one request through completion, including follow-ups, delegates and retries.
`ResolveTaskApproach().execute(root, request)` in `devkit_dist.features.project` reads the effective checkout
policy and accepts a mapping or one UTF-8 JSON object. `devkit config task-approach` reads that object
from stdin and emits one JSON result or advisory. See the [distribution reference](../../../reference/development/reference/distribution.md#task-approach)
for the closed request format and recovery examples. The caller identifies active work independently,
supplies all attributable references and keeps the original result. Resolution grants no workflow,
installation or publication authority (`ADR-task-approach`).

1. **New task default**: WHEN a new task has no entry, the resolver MUST copy the project approach and
   its source at intake into the task approach and origin.
   `packages/devkit-dist/tests/integration/features/distribution/test_task_approach.py`
2. **Explicit task choice**: WHEN a new task names `/spec` or `/adaptive-dev`, the resolver MUST select
   `sdd` or `adaptive-dev` respectively with the exact entry as origin even if it matches the project value.
   `packages/devkit-dist/tests/integration/features/distribution/test_task_approach.py`
3. **Task continuity**: WHEN an active continuation carries no entry and all references agree on the
   expected task ID, approach and origin, the resolver MUST return that task unchanged across worktrees,
   delegation, follow-ups and valid default changes.
   `packages/devkit-dist/tests/integration/features/distribution/test_task_approach.py`
4. **Unresolved continuation**: IF a well-formed continuation supplies an entry, lacks an ID, active state
   or evidence, or has conflicting or mismatched evidence, THEN the resolver MUST refuse without a task
   choice using `TASK_APPROACH_UNRESOLVED` (exit 2).
   `packages/devkit-dist/tests/integration/features/distribution/test_task_approach.py`
5. **Task inspection**: WHEN resolution succeeds, the resolver MUST report the current `project`
   (`approach`, `source`) separately from the `task` (`task_id`, `approach`, `origin`).
   `packages/devkit-dist/tests/integration/features/distribution/test_task_approach.py`
6. **Read only resolution**: The resolver MUST leave workspace files and configuration unchanged.
   `packages/devkit-dist/tests/integration/features/distribution/test_task_approach.py`
7. **Project validation first**: IF effective checkout policy is invalid, THEN the resolver MUST report the
   existing configuration error before interpreting task input.
   `packages/devkit-dist/tests/integration/features/distribution/test_task_approach.py`
8. **Legacy task evidence**: WHEN a valid continuation identifies work predating task selection, the
   resolver MUST preserve its established approach with the supplied `legacy-record` or `legacy-confirmed` origin.
   `packages/devkit-dist/tests/integration/features/distribution/test_task_approach.py`
9. **Invalid task request**: IF the request violates the format, THEN the resolver MUST refuse with
   `ARGUMENT_INVALID` (exit 2) before assessing continuity.
   `packages/devkit-dist/tests/integration/features/distribution/test_task_approach.py`
10. **Independent project policy**: Task resolution MUST leave existing project inspection,
    committed policy and readiness inputs unchanged.
    `packages/devkit-dist/tests/integration/features/project/test_development.py`

## Source snapshot boundary

Source snapshot creation and refresh write only their generated package and leave selection and the receipt to a
later normal sync (`CAP-DIST-in-repo-bundles` §7).
