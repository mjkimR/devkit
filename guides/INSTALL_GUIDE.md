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
https://raw.githubusercontent.com/mjkimR/devkit/main/guides/MIGRATION.md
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
- If `.devkit/` or a devkit dependency exists, [inspect the installation state](install/existing-repository.md#already-installed).
  Reuse the project's pinned runtime for document work. An initialization request alone authorizes no upgrade.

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
Git commit. The default for a new installation is the harness. For document initialization or
alignment, choose at least `devkit-docs`. Keep `devkit-development` if it already supplies docs.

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

Return to the route for first sync or resume the existing installation. For an [upgrade](#upgrade-an-existing-installation), resume at configuration review.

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

### Codex compaction reminder

For projects using local Codex CLI on POSIX, recommend the optional `context-reminder` in the
installation or upgrade plan. The hook sends a short reminder after compaction without saving
or injecting note contents. Even `development:all` leaves it off.

After the user approves the selection and Codex is a project target, preview with
`uv run devkit add --dry-run context-reminder`, then run `uv run devkit add context-reminder`.
If declined, continue the installation.

With or without the hook, `devkit-dist` lets the Host [save private working notes](../docs/reference/development/reference/working-context.md#example)
with `uv run devkit context bind`. After compaction, reload project guidance. On the same distinct
Codex thread with read access, run `uv run devkit context refresh` without a task ID in the retained
checkout. Verify the original request before acting. If the thread is shared or uncertain, or no note
is available, use the independent handoff.

### Create the initial project documents

With `devkit-docs` or `devkit-development`, the default `docs:core` supplies writing instructions,
templates and [six shared guides](#maintain-shared-guides). Sync creates up to 13 project-owned
starters. Include them in the installation plan.

Before applying sync, compare `uv run devkit sync --dry-run --format json` with existing documents.
Sync skips a renamed project architecture chapter with a matching chapter number or ID.
Package chapters do not count. Check other paths by topic, including guides without IDs.
Resolve overlaps with the owner before applying. Complete any
[approved moves](install/existing-repository.md#align-existing-documents) and repeat the preview
until every addition fits the plan. Locate the installed starters with the following command.

```bash
uv run --no-sync python -c "from importlib.resources import files; print(files('devkit_docs') / 'bundles/docs/bundle/seed/docs')"
```

Sync preserves existing starters and restores missing ones, including `docs/README.md`,
architecture chapters, glossary files and development guides. After sync, confirm the selection
with `uv run devkit status --bundles`. Run `uv run devkit get-context docs` and read the applicable
writing instructions. Check the root index against actual paths. For installation alone, return
to the installation route.

For an approved draft, follow the
[new repository](install/new-repository.md#draft-the-first-documents) or
[existing repository](install/existing-repository.md#draft-from-existing-evidence) route.

For missing use cases and capabilities,
copy missing files from `.devkit/managed/docs/templates/` using the following paths.
Leave the managed originals untouched.

| Template | Project file |
| --- | --- |
| `usecase.md` | `docs/behavior/usecases/<area>/UC-<slug>.md` |
| `capability.md` | `docs/behavior/capabilities/<area>/CAP-<AREA>-<slug>.md` |

Fill in the frontmatter. List the capability ID in the use case's `capabilities` and the use case ID
in the capability's `usecases`. Replace placeholders and remove authoring comments in completed drafts.

### Maintain shared guides

Sync maintains the README in each of these directories under `docs/` with `docs:core`.

- `behavior/capabilities/`, `behavior/usecases/` and `behavior/ux/`
- `direction/decisions/`, `reference/materials/` and `system/architecture/`

Keep these six guides as generated. Prefer existing project documents for project details.
Only these six project directories support an optional sibling `LOCAL.md` for recurring guidance
that has no other home. If the root index exists, link to those notes from `docs/README.md`.
Read the notes alongside the guide.

On an existing project, [migrate local additions](MIGRATION.md#shared-documentation-guides)
before the first sync. After upgrades, review `uv run devkit sync --dry-run` and run
`uv run devkit sync` to restore missing guides and update unchanged copies. Verify with
`uv run devkit sync --check` and `uv run devkit rules check`. The starter documents,
root index, Steering and local notes remain under project control.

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
If you created, drafted or moved documents, check their IDs with `uv run devkit docs list` and run
`uv run devkit rules check`. Reuse the [existing repository check](install/existing-repository.md#5-first-rules-check)
if the documents have not changed since that check. Report which files still need project input.

If `context-reminder` is selected, check each checkout. In `uv run devkit status`, verify that
`host_hooks` lists `context-reminder:refresh` with state `ok`. Review the `SessionStart` registration
for `^compact$` in `.codex/hooks.json`. Check project and hook trust, enablement and execution
permissions in Codex.
Make sure Codex can find `devkit` on its launch `PATH` (project `.venv/bin` first for a local install).
Report any unverified host settings separately. A clean sync alone cannot confirm delivery.
See [hook verification and removal across checkouts](../docs/reference/development/reference/host.md#compaction-reminder).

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
  `.devkit/installation.json`, `.devkit/.gitignore`, `AGENTS.md` and `.gitignore`.
  With `docs:core`, include the [six shared guides](#maintain-shared-guides) as generated,
  any project starters and any local notes in the commit list.
- Give the tested [restore commands](install/existing-repository.md#already-installed), including local
  prerequisites, the dependency group and whether the project tracks its receipt.

Stop with the reviewed file list. Leave staging, commits and pushes to the user.

## Upgrade an existing installation

Before changing dependencies, check the [migration guide](MIGRATION.md) at the target revision.
Preserve extras, package groups, agent targets, supported presets and local overrides. For either
route, [inventory document paths](MIGRATION.md#grouped-document-paths) before sync if the layout changes.

For local Codex CLI on POSIX, include the [optional compaction reminder](#codex-compaction-reminder)
in the upgrade plan if available at the target revision and not already selected. Preserve existing
selections. Apply an approved addition after the upgrade sync, then repeat [verification](#step-5-verify-and-report).
A locked restore alone keeps the recorded selection.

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
- After the approved dependency update, run `uv sync --locked`. Before invoking the upgraded CLI,
  [migrate retired docs selections](MIGRATION.md#shared-documentation-guides) and [verify the runtime](#verify-the-runtime).
  Preview new configuration keys with `uv run devkit config template --print`. If the user wants the
  commented defaults added to the shared file, run `uv run devkit config template`. It preserves existing
  lines. Review the effective settings with `uv run devkit config show`.
- Preview `uv run devkit sync --dry-run`. With docs, [review proposed starters](#create-the-initial-project-documents).
  If a shared guide conflicts, [preserve project additions](MIGRATION.md#shared-documentation-guides)
  and repeat the preview. Run `uv run devkit sync` and review the receipt, managed block,
  [shared guides](#maintain-shared-guides), starters and [native projections](install/new-repository.md#4-ignore-the-native-projections).
  Finish with [step 5](#step-5-verify-and-report). A fresh clone uses the locked restore instead.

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
