# devkit Installation Guide (for AI coding agents)

You are an AI coding agent asked to install devkit into the repository you are working in. Follow this guide and
the documents it links in order, run the commands yourself and stop only where a step says to ask the user.

Run devkit from the repository root with `uv run devkit ...`. The Python packages provide commands.
The selected bundles supply agent instructions, skills, rules and workflows. Sync records its managed
files in `.devkit/installation.json` and maintains a marked block in the root `AGENTS.md`.

## Reading these guides

If you were given a GitHub page link, fetch the raw files instead of the rendered HTML:

```text
https://raw.githubusercontent.com/mjkimR/devkit/main/guides/INSTALL_GUIDE.md
https://raw.githubusercontent.com/mjkimR/devkit/main/guides/install/<document>.md
```

Resolve relative links against the same revision. For a pinned installation, read the guide at that
tag or commit. Follow only the route and optional sections that apply to this repository.

## Ground rules

1. **Ask before changing the repository.** Present the plan (route, packages, agents, bundles) and wait for the
   user's approval before the first write. Read-only analysis needs no approval.
2. **Never commit or push.** When the installation is verified, list the files to commit and stop.
3. **Preserve what exists.** Merge approved changes into existing settings. Keep unrelated files and edits. devkit edits only the block
   between `<!-- DEVKIT:START -->` and `<!-- DEVKIT:END -->` in `AGENTS.md`; leave everything outside it alone.
4. **Follow advisory codes.** devkit reports problems on stderr as blocks such as `[ERROR]  (SYNC_CONFLICT) ...` with
   `[ACTION]` and `[FIX]` lines. Follow `[ACTION]`. For `CONTINUE`, report the warning and keep going.
   Run a suggested repair only within the approved scope.
5. **Do not install tools silently.** If `git` or `uv` is missing, tell the user and ask before installing it.

## Step 1: Preflight

Run from the directory you were asked to install into:

```bash
git rev-parse --show-toplevel   # the repository root; work from there
uv --version                    # uv must be available
git --version                   # check compatibility before proposing worktree integration
git status --porcelain          # uncommitted changes, if any
```

- Not a Git repository: an empty directory follows the new-repository route, which initializes Git after approval;
  for a non-empty one, ask the user whether to run `git init` first (commit gates and `--locked` restores need Git).
- Uncommitted changes: suggest committing or stashing first, so the installation is a separate, reviewable change.
  Continue only with the user's agreement.
- The top level differs from the directory you were asked to install into, or it holds several projects (a
  monorepo): devkit still installs at the top level. Follow
  [Monorepo or nested project](install/existing-repository.md#monorepo-or-nested-project) when you reach the install
  step.
- If `.devkit/` exists, [inspect the installation state](install/existing-repository.md#already-installed).
  A configuration alone can precede the first sync. Choose first sync, restoration or upgrade from the evidence.

## Step 2: Choose the route

| Situation | Route |
| --- | --- |
| Empty directory or only boilerplate such as a README, LICENSE or `.gitignore` | [New repository](install/new-repository.md) |
| Source code, build files, CI or agent configuration already present | [Existing repository](install/existing-repository.md) |

Read the route before installing. Use step 3 to choose the packages for its plan. Run the package
commands once, at the route's install step, after approval. If unsure, use the existing-repository route. A monorepo, or a
request to install into a subdirectory, always takes the existing-repository route and its
[Monorepo or nested project](install/existing-repository.md#monorepo-or-nested-project) section.

## Step 3: Package sources

### Keep the project's dependency group

The examples assume the `dev` group is enabled by default. Check `[dependency-groups]` and
`default-groups` under `[tool.uv]` in `pyproject.toml`. Keep the actual group for installation and upgrades.
If devkit lives in a non-default group such as `tooling`, replace `--dev` with `--group tooling`
on `uv add`. Carry that group through **every** sync and run, including runtime checks, gate
commands and the fresh-clone recipe. This example restores a clone using the `tooling` group.

```bash
uv sync --locked --group tooling
uv run --group tooling devkit sync --locked
uv run --group tooling devkit sync --check
```

Check the command prefix used by existing recipes, CI and agent guidance. If they assume plain
`uv run devkit`, agree on a working default group or invocation before changing project settings.

### Choose the runtime

Use Python 3.12 or newer. Check the whole `requires-python` range, including its lower bound.
Use Git 2.38 or newer for local integration or composed acceptance against a moved target
(`git merge-tree --write-tree`). Older Git refuses that case with `WORKTREE_GIT_UNSUPPORTED`.

Pick the row that covers the requested work. uv resolves its devkit dependencies from the same
Git commit. The default for a new installation is the harness.

| Need | Direct Git package | What to expect after sync |
| --- | --- | --- |
| Distribute assets only | `devkit-dist` | The executable, sync, context, playbooks, `devkit` and `advisory`. No harness commands or commit gates. |
| Rules, gates, workflows, worktrees and bounded command output | `devkit-agt` | Distribution plus the `harness` bundle and `devkit run`. |
| Document lookup, graph navigation and document rules | `devkit-docs` | Harness plus `docs:core` and `essential:subagents`. No SDD lifecycle. |
| Spec-driven delivery (SDD) and Adaptive | `devkit-development` | Documents, `devkit spec`, `devkit adaptive` and SDD extensions. [Select both entries](#select-development) explicitly. |

For a new Git installation set `package` to the chosen row. This example installs the harness.

```bash
package=devkit-agt
uv add --no-build-package pyyaml --dev "$package @ git+https://github.com/mjkimR/devkit.git#subdirectory=packages/$package"
```

- Use one Git repository and ref across all devkit packages. To pin a revision, insert `@<ref>` after
  `.git` and before `#subdirectory=` in every Git URL. Review the resolved commit in `uv.lock`.
- Keep existing dependency groups. Replace a redundant base when moving up the table. For example,
  replace `devkit-agt` with `devkit-development` in the same group. Keep required extras.
  For a legacy development installation, [rehearse the migration](install/paired-development.md)
  before changing dependencies.
- Add `devkit-catalog` only for an approved [catalog bundle](install/bundle-recommendations.md).
  It brings `essential:subagents`. Its own bundles need explicit selection.
  For `uv run devkit add deep-research`, include a runtime that provides `devkit-docs`.
- For an approved project installation of `orchestrate-codex`, the package is `devkit-dispatch`
  and the Git subdirectory is `extensions/devkit-dispatch`. For personal use, follow
  [user-global installation](#user-global-installation).
- For release wheels, use the chosen release's `release-inventory.json` and its generated install
  command. Include each required devkit wheel with its inventory URL. An unchanged wheel can belong
  to an earlier tag. Keep Git and release installs separate.
  See [wheel examples](../README.md#using-devkit-in-another-project).

```bash
# Only for approved catalog bundles, using the same ref as the runtime
uv add --no-build-package pyyaml --dev "devkit-catalog @ git+https://github.com/mjkimR/devkit.git#subdirectory=bundles/devkit-catalog"
```

### Document graphs and optional extras

With `devkit-docs` or `devkit-development`, document paths, citation detail, Git comparisons
and both UX matrices work out of the box. Markdown remains authoritative. There is no database service
to start or database file to commit.

Only read-only Cypher queries require the `graph` extra on **devkit-docs** and Python with
extension-enabled SQLite 3.45 or newer. If approved, use the following Git requirement in place of
plain `devkit-docs`. With `devkit-development`, keep that runtime and add this requirement at the same ref.
For release wheels put `[graph]` on the inventory's `devkit-docs` requirement.

```bash
uv add --no-build-package pyyaml --dev "devkit-docs[graph] @ git+https://github.com/mjkimR/devkit.git#subdirectory=packages/devkit-docs"
```

Dense and hybrid search use the separate `search` extra on `devkit-docs` or `devkit-development`. Preserve it as `devkit-docs[graph,search]`
when the same requirement supplies both. The search extra alone does not enable Cypher.

### Verify the runtime

After installing the approved packages, check the binding even when uv reused a cached wheel.
`--no-build-package pyyaml` prevents a fresh source build.

```bash
uv run python -c "import yaml; assert hasattr(yaml, 'CSafeLoader'), 'PyYAML LibYAML binding is unavailable'"
uv run devkit --version
```

Return to the route for first sync. For an [upgrade](#upgrade-an-existing-installation), resume at configuration review.

### Select development

With `devkit-development` installed, the commands and SDD providers are available immediately.
Without an explicit selection, first sync leaves development assets unselected. For approved adoption, run these commands.

```bash
uv run devkit add development
uv run devkit status --bundles
uv run devkit get-context development
uv run devkit workflow validate
uv run devkit sync --check
```

Check that `docs:core` and `development:core` are available. The reserved `all` preset also supplies
both entries. There is no single-approach preset. If a prerequisite is missing, report it and the
installation or selection needed to restore it. Keep any explicit opt-out until resolved.

For each new request, the Host sends JSON to `uv run devkit config task-approach` once.
An ordinary task inherits the project default. A new `/spec Fix the checkout race` chooses SDD
even on an Adaptive project. A new `/adaptive-dev Explore the search UI` chooses Adaptive even
on an SDD project. Neither changes the next ordinary request. Keep the original task evidence
on resume, including after a change to the default.

Each agent, including a delegated role, loads the common guidance with
`uv run devkit get-context development` and reads the selected file once per context and after
context loss. For SDD read `.devkit/managed/development/context/sdd.md` and follow intake discovery.
For Adaptive read `.devkit/managed/development/context/adaptive-dev.md`. Inspecting another entry
grants no authority to change tasks. See [removal and recovery](install/paired-development.md#remove-or-reinstall).

### Adaptive development

Inspect the project default with `uv run devkit config show`. If the user chooses Adaptive as the
project default, set the following in shared `.devkit/config.toml`.

```toml
[development]
approach = "adaptive-dev"
```

`/adaptive-dev` handles adaptive discovery, research, implementation and
actual-usage verification. Kernel roles are delegated where useful and are not mandatory phases. The coordinator keeps
`.devkit/adaptive-dev.md` current with the template's headings and a `Source:` line, which
`uv run devkit adaptive context check` checks. Leave that project-owned file available to normal version control and preserve
its bytes during installation. No complete backlog or SDD Unit is needed before the first useful action.

During an active adaptive task, mentioning caching leaves the current work running.
Use `/steer consider caching` to request a decision or `/steer converge` to finish existing results
and leave follow-ups as notes. Restoring a session keeps convergence until `/steer resume`.
See [the steering controls](../packages/devkit-development/README.md#steering-an-active-task).

An unset approach defaults to `sdd` and has no local or environment override.
Selecting `development` leaves that value unchanged. Adaptive development requires no eventual graduation or reconstructed delivery history. Do
not implicitly remove existing SDD assets or reopen its history. An adaptive task creates no SDD lifecycle records. Independent SDD work keeps its approvals and bound artifact checks. The Host independently verifies the
branch, integrates its explicit name under ordinary approval, route and cleanup safeguards, then verifies the
synchronized landed runtime before completion. Retain project checks and use a separately requested verified
[baseline procedure](install/adaptive-dev-sdd-adoption.md) for voluntary SDD adoption; installing assets or changing
the approach establishes no verified SDD baseline.

Recommend selecting discovery and research with `uv run devkit add deep-research` during installation; follow
[Bundle Recommendations](install/bundle-recommendations.md) for its optional packages and selection approval.

## Step 4: Recommend bundles

After syncing the approved runtime, follow [Bundle Recommendations](install/bundle-recommendations.md): match the repository
against each opt-in bundle, present the recommendations with their evidence, and select the approved ones.
Strongly recommend selecting `uv run devkit add deep-research` as an optional addition, even before the user asks
for research or idea discovery. Explain that it requires devkit-catalog and devkit-docs, which brings the harness.
Its two entries require explicit user invocation; selection starts no research and adds no always-loaded guidance
or registered research subagents. Declining it does not block installation.

## Step 5: Verify and report

```bash
uv run devkit sync --check   # readiness: exit 0 means the workspace matches the selection
uv run devkit gate status    # hooks installed (devkit-agt in Git repositories only)
git status --short           # what the installation changed
```

If `sync --check` fails, run `uv run devkit status` to diagnose: it lists every problem in the installed state at
once. It is a report, not a second readiness check.

Before reporting success, recheck [native projection coverage](install/new-repository.md#4-ignore-the-native-projections).
Check `uv run devkit config show` and `uv run devkit status --bundles` against the approved plan.

### Verify document graphs

Only run these checks with a document runtime that includes the graph commands. Use
`uv run devkit docs graph --help` to check the installed revision. If a pinned version predates graph support, report the gap before proposing an upgrade.

Run `uv run devkit docs graph paths ID --direction in` with the ID of an existing document. In a Git project,
`uv run devkit docs graph changes --staged` lists the staged citation changes. It writes no file, and an empty change
list is valid. The rules decide link validity. See
[following a citation](../docs/reference/development/reference/docs.md#follow-a-citation) and
[UX matrix examples](../docs/reference/development/reference/docs.md#trace-an-action-to-its-source).

When Cypher was requested, test the engine itself. An empty repository can return zero rows.

```bash
uv run devkit docs graph query 'MATCH (d:Document) RETURN d.id AS id LIMIT 1'
```

### Report the installation

- Name the route, skipped steps and remaining decisions.
- List installed packages, extras, selected bundles, presets, agent targets and the effective development approach.
- Explain each warning and its impact.
- Identify the changed project files to commit. Check `pyproject.toml`, `uv.lock`, `.devkit/config.toml`,
  `.devkit/installation.json`, `.devkit/.gitignore`, `AGENTS.md`, `.gitignore` and any seeded files.
- Give the fresh-clone commands `uv sync --locked` and then `uv run devkit sync --locked`,
  including the [project's dependency group](#keep-the-projects-dependency-group) where needed.

Stop with the reviewed file list. Leave staging, commits and pushes to the user.

## Upgrade an existing installation

Inspect `pyproject.toml`, `uv.lock`, `.devkit/config.toml` and the applicable migration notes below
before changing dependencies. Preserve extras, package groups, agent targets, selected presets and
local overrides. Check the [response-style migration](#upgrading-a-project-that-used-response-style)
if that bundle was selected. For either upgrade route, [inventory document paths](#grouped-document-paths) before sync.

If the installation contains `devkit-spec`, `devkit-adaptive` or their selections, overrides or receipt
entries, use [paired development migration](install/paired-development.md) in place of the ordinary
upgrade below. Projects using neither can keep development absent.

- For unpinned Git sources, upgrade the installed devkit packages together. For example, for a
  docs-only runtime use the following command. Add `--upgrade-package devkit-development`
  or `--upgrade-package devkit-catalog` for installed providers.
  Adjust the list to the devkit packages in the lockfile.
  ```bash
  uv lock --upgrade-package devkit-docs --upgrade-package devkit-essential \
    --upgrade-package devkit-agt --upgrade-package devkit-dist \
    --upgrade-package devkit-core --upgrade-package devkit-cli --upgrade-package devkit-advisory
  ```
- For pinned Git sources, update each direct requirement to the chosen ref before relocking.
  For wheels, replace the inventory-selected requirements together.
- After the approved dependency update, run `uv sync --locked` and [verify the runtime](#verify-the-runtime).
  Preview new configuration keys with `uv run devkit config template --print`. If the user wants the
  commented defaults added to the shared file, run `uv run devkit config template`. It preserves existing
  lines. Review the effective settings with `uv run devkit config show`.
- Preview `uv run devkit sync --dry-run`, then run `uv run devkit sync`. Review the receipt, managed
  block, seeds and [native projections](install/new-repository.md#4-ignore-the-native-projections).
  Finish with [step 5](#step-5-verify-and-report). A fresh clone uses the locked restore instead.

### Grouped document paths

1. Inventory files under `docs/` and each registered `docs/packages/<name>/` separately.
   Include each root's `_archive/`. Compare old and grouped paths before the first sync or document write.
   Sync leaves existing documents in place. A dependent write can stop at the first old file.
2. Replace only the prefixes below. Keep each root, archive prefix and remaining path, including support
   files and models. Leave `decisions/records/` and `decisions/materials/` in place.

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
   | `decisions/YYYY-MM/` | `decisions/records/YYYY-MM/` |
   | `materials/` | `decisions/materials/` |
   | `roadmap/` | `work/roadmap/` |
   | `proposals/` | `work/proposals/` |
   | `invariants/` | `direction/invariants/` |

   Move `roadmap/_archive/` and `work/roadmap/_archive/` to `_archive/work/roadmap/` in the same root.
   Old `steering/` held background. Reserve `direction/steering/` for values and goals.
3. If a destination exists or two sources map to one file, stop before moving either.
   Compare their contents and resolve the collision manually without overwriting files.
   Stop at symlinks. Create missing destination directories and move files individually in the
   filesystem, leaving the Git index unchanged. Preserve IDs, statuses and historical text.
   Repair relative links in both directions and update live path settings and entrypoints.
4. Repeat the inventory until no old files remain. Preview and run sync as below, then run
   `uv run devkit sync --check`, `uv run devkit rules check` and `uv run devkit get-context docs`.
   Check background summaries from each package too. Run `uv run devkit docs resolve <ID>` on moved
   documents, including archived IDs, and verify their new paths before retrying any blocked write.

### Migration notes

- Upgrading from a release whose `docs` bundle carried the generic subagents: one `uv run devkit sync` deploys them
  from the `essential` bundle. Rename each `[subagents.roles."docs:<subagent>"]` entry to `"essential:<subagent>"`,
  because a remaining `docs:<subagent>` key fails `devkit sync`, and move each override under
  `.devkit/overrides/docs/subagents/` to `.devkit/overrides/essential/subagents/`
  (migration table in `CAP-DIST-essential-bundle`). `doc-writer` stays in
  the `docs` bundle.
- The catalog's `maintenance` bundle is removed: before upgrading devkit-catalog, drop a `maintenance` selection with
  `uv run devkit remove maintenance`. Its sweep is the `code-sweep` skill of `essential:skills`
  ([Bundle Recommendations](install/bundle-recommendations.md) states when to select it). A user-global skill of the
  same name can shadow the project copy, so first make the check in
  [`CAP-DIST-essential-bundle`](../docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md).
- Upgrading across 0.2.0: the moved packages' Git URLs change their `subdirectory=` path
  ([0.2.0 path migration](#020-path-migration)). Re-declare each requirement whose path changed with the new path.
- For a project with the retired MCP server, include these manual cleanup steps in the upgrade plan.
  - Before relocking, drop a `devkit-mcp` requirement and the `mcp` extra of `devkit-agt` (`devkit-agt[mcp]` becomes
    `devkit-agt`) from `pyproject.toml`.
  - Delete an `[mcp]` table from `.devkit/config.toml` and `.devkit/config.local.toml`: devkit now rejects it as an
    unknown key (`CONFIG_INVALID`, or `CONFIG_LOCAL_KEY_FORBIDDEN` in the local file).
  - Delete the `devkit` server entry from `.mcp.json`, `.codex/config.toml` or `.agents/mcp_config.json` and keep every
    other entry.
- When upgrading, list bundles with `devkit status --bundles`, read host hook reports in `devkit status` and roll back
  an interrupted sync with `devkit sync --recover`; the shared store and maintenance run record commands are gone.
  A leftover `[shared]` or `[maintenance]` table in `.devkit/config.toml` is ignored with a
  `CONFIG_TABLE_DEPRECATED` notice; delete it.
- `devkit-docs` (installed with `devkit-development`) brings the pytest plugin `devkit-contract`, which
  every pytest run of that environment loads and which validates `@pytest.mark.contract` markers as rule
  IDs. An invalid marker now warns and its test still runs; `--contract-strict` (or the ini option
  `contract_strict = true`) restores the collection error, and under `filterwarnings = error` an invalid marker fails
  its module's collection. A test carrying the project's own `contract` marker warns too: add `-p no:devkit-contract`
  to the project's pytest `addopts` and keep `contract` in its own `markers`. Managed rule tests that
  `devkit rules test` runs carry devkit's own rule IDs, so in a consumer project they warn as unresolved and need no
  action. After upgrading, run `uv sync` before testing.
- Evidence sources are optional: `devkit docs evidence` reads the pytest collection alone until the project declares
  a suite pytest does not collect in `[[tool.docs.evidence.sources]]` of `.devkit/config.toml` (`name`, `command`,
  optional `cwd`, `setup` and `capabilities`). A source with `capabilities` runs only when the report or lookup
  selects one of them, and a key it writes outside them never counts. A source that exits `69`, or whose bare
  command is not on `PATH`, is unavailable: the report continues with the warning `EVIDENCE_SOURCE_UNAVAILABLE` and
  its `setup` as the fix. An invalid, unresolved or out-of-scope key warns `EVIDENCE_MARKER_INVALID` and is dropped.
  Every other failure of a source stops the report with `EVIDENCE_SOURCE_FAILED`.

### 0.2.0 path migration

Release 0.2.0 moved these packages in the repository, so a Git URL or `[tool.uv.sources]` entry written for an
earlier release names a `subdirectory` that no longer exists. Replace the old path with the new one; the distribution
names stay the same. For legacy development packages, also apply the [paired migration](install/paired-development.md).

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

## Upgrading a project that used response-style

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
`[bundles.response-style.variables]` settings. After upgrading, run `uv run devkit sync` and
`uv run devkit sync --check`. Inspect conflicts and any `ORPHAN_LEFT`, `OVERRIDE_RETAINED` or
`OVERRIDE_ORPHANED` warnings before reporting cleanup. Confirm that unchanged managed and projected skills,
the root pointer and the deployment record are gone.

## Personal checkout preferences

Keep personal settings in ignored `.devkit/config.local.toml`, for example:

```toml
[presentation]
language = "ko"
```

This sets the approval text preference. Run `uv run devkit sync` to update any selected templates that
inherit `presentation.language`. Explicit bundle variables take precedence. Personal output must be ignored and
untracked, including affected native projections. Shared receipt and root guidance remain canonical. Inspect the
result with `uv run devkit config show`. Governance and selection keys cannot be local.

`devkit worktree start` copies local preferences before setup into each new worktree; later edits
are independent and attach preserves an existing file or intentional absence. Raw Git worktrees and clones need
explicit provisioning. Do not commit the local file or render ledger.

## User-global installation

Only when the user asks for personal skills or subagents in every repository, outside any project: install devkit
once as a uv tool with the harness and the content package (`uv tool install <devkit-dist requirement> --with
<devkit-agt requirement> --with <content package requirement>`, each the Git requirement or wheel path of Step 3,
never a bare package name), then run `devkit add --global <bundle>[:<preset>]` (bare `devkit`: no project runs it). It
writes `~/.config/devkit/` and each host's user asset directories (`~/.claude/skills/`, `~/.agents/skills/`,
`~/.gemini/config/skills/` and their agent directories) and nothing in a repository. Only assets a bundle marks
`global_eligible` qualify; `GLOBAL_ASSET_INELIGIBLE` names the rest, so offer another preset instead. Check it with
`devkit status --global`; the [distribution reference](../docs/reference/development/reference/distribution.md#user-global-scope)
has the details. Never move or delete an existing link or file under those directories yourself: report the paths a
`WORKSPACE_UNSAFE` or `SYNC_CONFLICT` names.

## Troubleshooting

| Code or symptom | Meaning | What to do |
| --- | --- | --- |
| `DOCS_GRAPH_ENGINE` on the smoke query | The optional engine could not run | Follow `[ACTION]` before changing anything. Report the installed `devkit-docs[graph]` dependency and Python SQLite version and extension support. Ordinary navigation remains available. |
| `PROJECTION_NOT_IGNORED`, `PROJECTION_TRACKED` | Managed agent files lack ignore coverage or are indexed | Follow [projection checks](install/new-repository.md#4-ignore-the-native-projections). Report tracked files without changing the index. |
| `SYNC_CONFLICT` | A file devkit must write already exists with other content | List the named paths to the user; never delete them yourself. |
| `GUIDANCE_BLOCK_INVALID` | `AGENTS.md` has broken or duplicate `DEVKIT` markers | Show the markers to the user and fix them together. |
| `WORKSPACE_UNSAFE` | `AGENTS.md` is a symlink | Ask the user: make `AGENTS.md` the real file, or set `guidance_block = false`. |
| `GATE_HOOK_INSTALL_SKIPPED`, `GATE_HOOKS_PATH_SET` | `core.hooksPath` or a foreign hook layout keeps devkit's hooks out, so no gate runs | Report it; the installation is otherwise complete. |
| `GATE_HOOK_ENTRY_MISSING` from `devkit gate status` | An enabled gate's stage has no devkit hook entry | Run `uv run devkit gate install`, then `uv run devkit gate status` again; if hooks were skipped (`GATE_HOOK_INSTALL_SKIPPED`), report that instead. |
| `GLOBAL_SKILL_OVERLAP` | A skill is installed both in this workspace and globally, so a host sees two copies | Tell the user; removing one installation is their decision. |
| `SELECTION_INVALID` | A selected bundle's package is not installed, or a selected preset does not exist | Run `uv sync`, or remove the bundle with `uv run devkit remove <bundle>`. |
| `HARNESS_COMMAND_UNAVAILABLE`, `HARNESS_ENGINE_MISSING` | A harness command, or deployed rule, gate or workflow assets, with `devkit-dist` only | Tell the user; apply the `[FIX]` (switch to `devkit-agt`) only once they agree. |
| `RECEIPT_STALE` from `devkit sync --locked` | The committed receipt does not match the installed packages | Verify the pinned environment first. Follow the [restore procedure](install/existing-repository.md#already-installed) before refreshing the receipt. |
| uv reports `requires-python` incompatible | The project allows Python below 3.12 | Stop and ask the user (see the route document). |

## Verification ownership

When the repository delegates work or upgrades verification instructions, follow
[Verification ownership](install/verification-ownership.md) to separate worker-native checks from Host-owned
post-integration asynchronous verification without changing existing required commands.
