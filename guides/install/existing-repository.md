# Route: Existing Repository

For a repository with code, build files, CI or agent configuration: analyze (read-only), present a plan, then
install with a dry run first. Entry point: [Installation Guide](../INSTALL_GUIDE.md).

## 1. Analyze (read-only)

Keep the evidence (file paths, command output) for the plan. Check existing devkit requirements,
extras, sources and pins even if the first sync has never run. If the directory still needs Git,
defer hook and history checks until after approved initialization.

### Python environment

| Finding | Meaning |
| --- | --- |
| `pyproject.toml` and `uv.lock` | uv project: add devkit to its dev group. |
| `[tool.uv.workspace]` in the root `pyproject.toml` | uv workspace: add devkit at the root, never to a member. |
| `pyproject.toml` with `poetry.lock`, `pdm.lock`, `Pipfile` or only `requirements*.txt` | Another manager owns Python dependencies. Ask the user (see section 3). |
| No `pyproject.toml` | Non-Python or unmanaged: devkit gets its own minimal tooling manifest. |
| Several projects below the top level (a monorepo), or a request to install into a subdirectory | See [Monorepo or nested project](#monorepo-or-nested-project). |
| `requires-python` that allows versions below 3.12 (for example `>=3.10`) | `uv add` fails: devkit needs 3.12+. Ask the user (see section 3). |

### Agent configuration

- Which agents are in use: `AGENTS.md` (Codex, Antigravity and others), `CLAUDE.md` or `.claude/` (Claude Code),
  `.codex/` (Codex), `.agents/` (Codex and Antigravity skills). devkit projects for `codex`, `claude-code` and
  `antigravity`; other agents (Cursor, Copilot, Gemini CLI) can still read the `AGENTS.md` block.
- Existing skills and subagents under `.agents/skills/`, `.claude/skills/`, `.claude/agents/`, `.codex/agents/`:
  a bundle asset with the same name stops the sync with `SYNC_CONFLICT`.
- `AGENTS.md`: its size and whether it already has `DEVKIT` markers. A symlinked `AGENTS.md` needs a decision
  (`WORKSPACE_UNSAFE`).
- `CLAUDE.md`: whether it already has an `@AGENTS.md` import line. A Markdown link to `AGENTS.md` is not an import.

### Git hooks

```bash
git config --get core.hooksPath     # set by husky, lefthook and similar tools
ls "$(git rev-parse --git-common-dir)/hooks"
```

- `core.hooksPath` set: devkit leaves it alone and skips its hooks (`GATE_HOOK_INSTALL_SKIPPED`), so commit gates
  do not run; report it, do not change the setting.
- Existing executable hooks (for example from the `pre-commit` framework): devkit keeps running existing hooks before
  its gates; `uv run devkit gate status` shows the installed layout. Tell the user.
- A project that uses the `pre-commit` framework: each teammate runs `pre-commit install` and
  `uv run devkit sync --locked`, in either order. Do not run `pre-commit install -f` (it replaces devkit's dispatcher;
  `uv run devkit gate status` then reports `GATE_HOOK_ENTRY_MISSING`), and remove the hooks with
  `uv run devkit gate uninstall` before `pre-commit uninstall`.

### Verification and conventions

- Verification commands (`justfile`, `Makefile`, `package.json` scripts, `pyproject.toml`, `.github/workflows/`):
  note the fast ones as commit gate candidates.
- `.pre-commit-config.yaml`: list the checks its hooks run. Drop those from the gate candidates, because the existing
  hooks keep running on every commit and the gate would repeat them.
- Commit style: `git log --format=%s -n 50`; mostly `type(scope): subject` means Conventional Commits.
- Agent-authored content: `SKILL.md` files, playbooks, a long root `AGENTS.md` or `CLAUDE.md`.
- Documentation: check the README, `docs/`, existing specs and linked guides for coverage and naming.
  Note any documents that already cover a topic under a different path or ID.

## 2. Present the plan

Summarize for the user, then wait for approval:

- where devkit is added (`pyproject.toml` dev group, workspace root, or a new minimal manifest at the Git top level);
- the [runtime](../INSTALL_GUIDE.md#choose-the-runtime), optional extras and target agents for `--agent`.
- for document projects, whether to enable Cypher or check the staged graph on commit.
  Both are optional and independent. Existing UX tables work without adding item keys.
- which [initial project documents](../INSTALL_GUIDE.md#create-the-initial-project-documents) are missing,
  which existing files to keep and which workflow to document first if the user wants a draft.
  For explicit alignment requests, include the [migration map](#align-existing-documents).
- what changes in `AGENTS.md` (a managed block appended at the end) and in Git hooks;
- conflicts or decisions found (other Python managers, `requires-python`, `core.hooksPath`, name clashes);
- recommended bundles from [Bundle Recommendations](bundle-recommendations.md), with evidence.

## 3. Decisions that belong to the user

Ask; do not choose for them:

- **Another Python manager**: adding devkit with uv writes `[dependency-groups]` and a `uv.lock` next to the existing
  lock. Offer that, or stop. Never migrate the project to uv on your own.
- **`requires-python` below 3.12**: devkit cannot be added to a project that supports older Python. Options: raise
  the floor to `>=3.12` (a project decision), or stop. Do not create a second project or virtual environment inside
  the repository as a workaround.
- **Commit gate commands**: the `verify-commands` gate runs its commands on every commit. Propose only fast commands
  that `.pre-commit-config.yaml` does not already run, and let the user choose. After first sync, merge approved commands into the tracked
  `.devkit/config.toml`. Preserve existing commands in one table.

  ```toml
  [gates.settings.verify-commands]
  commands = ["just lint-check", "uv run pytest -q tests/unit"]
  ```

  The commands run in order with `sh -c` from the Git top level. Call tools through `uv run` or a recipe runner,
  because Git hooks do not have `.venv/bin` on `PATH`.

### Reuse native verification commands

Use existing commands before adding a task runner or wrapper. For example, a Node repository with an existing
`lint` script can configure the following after verifying that `npm run lint` works from the Git root and is
fast enough for each commit:

```toml
[gates.settings.verify-commands]
commands = ["npm run lint"]
```

Install its dependencies using the project's existing lockfile and package manager; ensure that command is on
the hook's `PATH`. In a nested project, use its existing root command or specify the directory explicitly,
for example `cd web && npm run lint`. A `package.json` alone does not prove a `lint` script exists.
The gate runs native commands as written; no runtime adapter or Python wrapper is needed. Keep full test suites
in the existing full verification/CI command. Do not add `devkit rules check` here: the enabled `rules-check`
gate already checks the staged tree. Do not select `just verify` merely because a justfile exists.

## 4. Install

In a monorepo, or when asked to install into a subdirectory, first follow
[Monorepo or nested project](#monorepo-or-nested-project); it decides which `pyproject.toml` receives devkit.

No `pyproject.toml` yet (non-Python repository):

```bash
uv init --bare --python 3.12 --no-workspace --name <repository-name>
```

Install and verify the approved packages once with [step 3](../INSTALL_GUIDE.md#step-3-package-sources).
[Check saved seeds](#check-saved-seeds) before applying sync.
Preview sync with the approved targets. This example targets Codex alone.

```bash
uv run devkit sync --dry-run --agent codex
```

- Repeat `--agent` per target. Omit it on first sync for all supported agents.
- On `SYNC_CONFLICT`, show the named paths and stop before applying sync. The earlier package
  and lockfile changes remain.
- Once the preview matches the plan, apply the same command without `--dry-run`, for example
  `uv run devkit sync --agent codex`. Review the managed block, receipt and settings.
- Add `.venv/` to the root `.gitignore` when it is not ignored yet.
- `CLAUDE.md`: when Claude Code is a target and `CLAUDE.md` has no `@AGENTS.md` line, offer to add that line. A
  Markdown link such as `[AGENTS.md](AGENTS.md)` does not import the file into Claude Code, so it does not count. Do
  not rewrite its other content.
- Check Git coverage for generated native files as described in
  [New Repository, section 4](new-repository.md#4-ignore-the-native-projections).

## 5. First rules check

Select the approved [bundles](bundle-recommendations.md) before checking their rules.
If approved and still pending, [create the initial project documents](../INSTALL_GUIDE.md#create-the-initial-project-documents).
With distribution alone, skip rules and gates. With the harness, run the following command.

```bash
uv run devkit rules check
```

The built-in rules may report findings in existing files. This runs the `linter` phase. Also run the `hygiene` phase
(for example `RULE-file-length`), which no commit gate runs:

```bash
uv run devkit rules check --phase hygiene
```

Report the counts by rule and phase to the user; do not fix them in bulk as part of the installation. The
`rules-check` commit gate refuses a commit that touches a file with an error-severity finding, so offer the choices:
fix the findings, park a rule in the `hygiene` phase or lower its severity in `[rules]`, or set `enabled = false` in
`[gates.settings.rules-check]` until they are resolved.

Then continue with [Installation Guide, step 5](../INSTALL_GUIDE.md#step-5-verify-and-report).

### Draft from existing evidence

1. Use the inventory from step 1. Link to existing guides where they already cover a topic.
   Limit moves to the [approved map](#align-existing-documents).
2. Check the README's setup commands against the package manifest, task runner and CI configuration.
   Record verified steps in `docs/reference/development/setup.md` and CI checks in
   `docs/reference/development/ci-cd.md` where those guides are missing or incomplete.
3. Trace one common workflow from its entry point through the implementation and tests. Use that
   evidence to fill in `ARCH-03-context` and `ARCH-05-1-containers`. Add terms from the code and
   their identifiers to `docs/reference/background/glossary.md`.
4. Reuse the matching use case and capability, or [draft the missing ones](../INSTALL_GUIDE.md#create-the-initial-project-documents).
   For example, compare the CSV export handler with its tests before documenting which orders a merchant
   can export. Cite the relevant code and tests. If the README and implementation disagree, show the
   discrepancy to the user and ask which behavior is intended. Mark only verified current documents `active`.

### Align existing documents

Use this procedure only when the user explicitly asks to reorganize existing documentation.

1. Map each in-scope source to a destination or record why it stays. Include package roots,
   assets and referring files. Check the pinned version's directory map and writing instructions.
   For example, with grouped paths, move a setup guide to `docs/reference/development/setup.md`.
   For a previous devkit layout, follow [grouped document paths](../MIGRATION.md#grouped-document-paths)
   only when the target revision uses them. Check that migration before the first sync.
2. Preserve a restorable copy of affected files, including untracked edits. After approval, move the
   content with its examples and assets. Keep document IDs, history and project-specific instructions.
   If a destination exists, merge unique content only within the approved scope. Leave unresolved
   collisions in place and report both paths. Keep one authoritative copy per topic.
3. Update indexes, relative links in both directions, anchors, image paths and references in scripts
   or CI. Flag references outside the approved scope. Check each changed link and search for old paths.
   Run the project's documentation checks. Compare the result with the map and report exceptions.
4. If restoring, resume the sync preview first. Otherwise return to
   [initial project documents](../INSTALL_GUIDE.md#create-the-initial-project-documents)
   for remaining gaps. Verify the combined result in [step 5](../INSTALL_GUIDE.md#step-5-verify-and-report).

### Check saved seeds

For either docs preset, [review existing area READMEs](../MIGRATION.md#shared-documentation-guides)
before syncing, even when the project relies on automatic core selection.
Check `[presets]` in `.devkit/config.toml` before any bootstrap step that runs plain devkit sync.
If `docs` includes `docs-skeleton` or `all`, separate dependency preparation from sync.
Once the runtime is ready, compare the [installed seed tree](../INSTALL_GUIDE.md#create-the-initial-project-documents)
and `uv run devkit sync --dry-run --format json` actions with the plan.

If a seed would occupy an approved move destination, complete just those
[approved moves](#align-existing-documents) before applying sync. Repeat the preview.
If seeds still exceed the plan, pause sync for approval of the extra files or a selection
change that preserves the other assets. Preview again after any change.

## Monorepo or nested project

devkit has one root per Git repository: the top level that `git rev-parse --show-toplevel` prints.

- devkit's files always live at the top level: `.devkit/`, the root `AGENTS.md`, the agent projections (`.claude/`,
  `.codex/`, `.agents/`), `specs/` and `docs/`, and the Git hooks. A `.devkit/` below the top level stops every command
  with `DEVKIT_ROOT_NESTED`.
- `uv run devkit` uses the environment of the nearest `pyproject.toml` at or above the current directory, and works
  only where that `pyproject.toml` declares devkit.

Install devkit into a root tooling manifest, so every agent and every teammate runs `uv run devkit ...` from the top
level:

1. If the top level has no `pyproject.toml`, create one there:

   ```bash
   uv init --bare --python 3.12 --no-workspace --name <repository-name>
   ```

2. Add devkit to the top-level `pyproject.toml` as a dev dependency, as in [section 4](#4-install). When the top
   level already has a `pyproject.toml` (a uv workspace root or the main project), add devkit there.

Do not add devkit to a subproject's `pyproject.toml`; it is not supported:

- `uv run devkit` from the top level does not find it, so the managed `AGENTS.md` block and every skill that calls
  `uv run devkit` fail there.
- The commit hooks record that subproject's interpreter path when they are installed, a machine-specific path the
  rest of the team does not have.

Repository-wide effects to present in the plan:

- Commit gates apply to the whole repository. `verify-commands` runs every configured command from the top level on
  every commit, whichever package the commit touches.
- With a document runtime, a package can have its own Living Spec under `docs/packages/<name>/`. Register it as a
  namespace in the tracked `.devkit/config.toml`, one table per package:

  ```toml
  [[tool.docs.namespaces]]
  name = "api"            # lowercase words joined by -, not "global"
  path = "services/api"   # the package's source directory, relative to the top level
  ```

  Document IDs and references stay repository-wide; `devkit docs list` and `devkit docs search` take
  `--namespace <name>` or `--all-namespaces`.

## Already installed

If the user requested document work, complete the [inventory](#1-analyze-read-only) and
[plan](#2-present-the-plan) before writes.
Inspect the manifest, lockfile, setup recipes and agent instructions. Check what a clone receives.

```bash
git status --short
git ls-files -- uv.lock .devkit/config.toml .devkit/installation.json
git check-ignore -v .devkit/installation.json
```

No ignore match returns exit 1. Resolve a locally deleted tracked file before restoring.
For local or editable sources, check `[tool.uv.sources]` and `uv.lock` for required paths.
Include the project's bootstrap in the plan if it prepares those checkouts or links.
If it also runs plain devkit sync, [check saved seeds](#check-saved-seeds) before running it.
After approval, run that preparation before `uv sync --locked`. Verify that the local source
matches the project's intended revision. Report missing prerequisites instead of replacing
the source or regenerating the lock. Keep the [project's group](../INSTALL_GUIDE.md#keep-the-projects-dependency-group)
throughout. If the bootstrap already ran a step, verify its result and resume there.

- **First sync never completed.** Preserve the existing settings. For an interrupted sync, follow
  its journal diagnostic and the approved `uv run devkit sync --recover` procedure before retrying.
  Otherwise resume [analysis](#1-analyze-read-only) and [first sync](#4-install) with the existing
  manifest and approved agents. Skip dependency additions already satisfied. Do not request
  locked receipt restoration until a receipt exists.
- **Tracked settings and lockfile, deliberately ignored receipt.** Run `uv sync --locked`.
  If the local receipt is missing, [check saved seeds](#check-saved-seeds) and preview the saved selection
  with `uv run devkit sync --dry-run`.
  Review changes to tracked files, projections and seeds against the plan. If they match,
  run `uv run devkit sync` and `uv run devkit sync --check`. Keep the receipt ignored.
  If it already exists, check the environment below before deciding whether sync is needed.
- **Fresh clone with a tracked lockfile and receipt.** After approval, restore the pinned runtime
  and the ignored files recorded by the project.

  ```bash
  uv sync --locked
  uv run devkit sync --locked
  uv run devkit sync --check
  ```

  Include the [project's group](../INSTALL_GUIDE.md#keep-the-projects-dependency-group)
  on all three commands if needed. A lockfile failure needs dependency review. On `RECEIPT_STALE`, check that the checkout,
  dependency sources and installed versions agree. Return a proposed repair to the user before
  refreshing tracked files with plain sync.
- **Check an existing environment.** If the environment exists, run `uv run --no-sync devkit status`,
  `uv run --no-sync devkit status --bundles` and `uv run --no-sync devkit config show`.
  If it is missing, use the approved restore procedure first. Preview approved selection changes
  and review the receipt and new projections afterwards.
- **Legacy development installation.** Before changing the lock or selection, follow
  [paired development migration](paired-development.md) for either standalone wheel or its assets.
- **Upgrade.** Follow [the upgrade procedure](../INSTALL_GUIDE.md#upgrade-an-existing-installation)
  including [applicable migrations](../MIGRATION.md). Review [bundle recommendations](bundle-recommendations.md)
  against the installed providers. Keep optional extras and the chosen development approach.

After restoring the runtime, [verify it](../INSTALL_GUIDE.md#verify-the-runtime).
For requested document work, propose any missing docs package or selection at the same revision.
Continue with [initial project documents](../INSTALL_GUIDE.md#create-the-initial-project-documents)
even when sync reports no changes. Then run the [rules checks](#5-first-rules-check).
For a restore alone, go straight to [verification and reporting](../INSTALL_GUIDE.md#step-5-verify-and-report).

### Development entries

If the user approved SDD or Adaptive, follow [Select development](../INSTALL_GUIDE.md#select-development)
for both entries. Keep the [project default](../INSTALL_GUIDE.md#adaptive-development) separate.

Recommend selecting discovery and research with `uv run devkit add deep-research` during installation; follow
[Bundle Recommendations](bundle-recommendations.md) for its optional packages and selection approval.

## Private content without recurring origin access

Obtain an authorized local supported content checkout and create its complete local copy:

    uv run devkit bundle snapshot /checkout/team-assets --to tools/team-assets-copy --package team-assets-copy

Review returned actions and the replacement set. Remove a direct original-provider requirement from its actual
dependency group (--dev only for the dev group); skip removal when absent and resolve transitive origin requirements
separately. Install the wrapper as an editable dev dependency and run normal selection/sync. Keep required devkit,
harness and build dependencies separately installed. Unsupported source closure or a mixed runtime provider refuses.

Include copied sources, provenance and deliberate bootstrap changes in the proposed commit list.
Leave staging and commits to the user. The wrapper stays at 0.0.0. Original versions, digest and
adoption commit identify its sources. Keep adaptations in project overrides.

Verify a fresh consumer can install/sync without the private content origin given runtime/build prerequisites;
copying content does not promise an all-network-free bootstrap. For a later update from the source, run
`uv run devkit playbook get devkit/content-snapshot` and follow the returned procedure.

For delegated work or verification-guidance upgrades, apply [Verification ownership](verification-ownership.md).
Keep the project's native commands and CI requirements; sync does not rewrite project-owned verification prose.
